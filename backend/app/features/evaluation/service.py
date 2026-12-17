"""Reading evaluation.json for the API, and producing it from the hand written gold set.

The only model calls are embedder.embed calls in run_evaluation and label_candidates.
The ranker is anything with SearchService.rank, which calls no model.
"""

import csv
import json
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from itertools import product
from pathlib import Path

import numpy as np

from app.core.errors import AppError
from app.core.text import clean
from app.core.thresholds import Thresholds, index_fingerprint
from app.corpus.fields import SEASONS
from app.corpus.store import Corpus
from app.features.evaluation import metrics
from app.features.evaluation.metrics import Outcome
from app.features.evaluation.schemas import Evaluation
from app.features.search.schemas import Profile, SearchRequest

GOLD_COLUMNS = ["id", "lang", "query", "correct_ids", "district_id", "crop_id", "season", "split"]
LANGS = ("mr", "hi", "en")
SET_NAME = "Team questions, AI assisted, labelled by hand"
REFUSE = "NONE"  # correct_ids value for a question that should get no answer
MARGINS = (0.02, 0.04, 0.08)
INDEX_FILES = ("rows.sqlite", "questions.npy", "answers.npy", "manifest.json")


class GoldError(ValueError):
    pass


@dataclass(frozen=True)
class GoldQuery:
    id: str
    lang: str
    query: str
    correct: frozenset[str]
    district_id: str | None
    crop_id: str | None
    season: str | None
    split: str
    refuse: bool = False

    @property
    def has_profile(self) -> bool:
        return bool(self.district_id or self.crop_id or self.season)

    def request(self, with_profile: bool = True) -> SearchRequest:
        profile = Profile(district_id=self.district_id, crop_id=self.crop_id, season=self.season)
        return SearchRequest(query=self.query, ui_lang=self.lang,
                             profile=profile if with_profile else Profile())


# ---- endpoint ----

def empty_report() -> dict:
    by_lang = [{"lang": lang, "n": None, "baselineTop1": None, "productTop1": None,
                "baselineTop3": None, "productTop3": None} for lang in LANGS]
    scale = dict.fromkeys(["rowsIndexed", "totalRowsAvailable", "vectorDim", "indexSizeMb",
                           "searchP50Ms", "searchP95Ms", "estHoursToEmbedAll"])
    return {"generatedAt": None, "sets": [{"id": "gold", "name": SET_NAME, "size": None, "byLang": by_lang}],
            "curve": [], "ablations": [], "failures": [], "scale": scale}


def load_report(data_dir: Path) -> dict:
    path = data_dir / "evaluation.json"
    try:
        raw = json.loads(path.read_text(encoding="utf-8")) if path.exists() else empty_report()
        return Evaluation.model_validate(raw).model_dump(by_alias=True)
    except (OSError, ValueError):  # bad JSON, bad encoding and pydantic errors are all ValueError
        raise AppError("SERVER_ERROR", "Something went wrong") from None


# ---- gold set ----

def load_gold(path: Path) -> list[GoldQuery]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != GOLD_COLUMNS:
            raise GoldError(f"gold header must be exactly: {','.join(GOLD_COLUMNS)}")
        records = list(reader)
    gold, ids, splits = [], set(), {}
    for line, record in enumerate(records, start=2):
        if None in record or None in record.values():
            raise GoldError(f"line {line}: wrong number of columns (put quotes around text with commas)")
        v = {key: value.strip() for key, value in record.items()}
        where = f"line {line} (id {v['id'] or '?'})"
        if not v["id"] or v["id"] in ids:
            raise GoldError(f"{where}: id is empty or repeated")
        if v["lang"] not in LANGS:
            raise GoldError(f"{where}: lang must be mr, hi or en")
        if v["split"] not in ("tune", "test"):
            raise GoldError(f"{where}: split must be tune or test")
        if v["season"] and v["season"] not in SEASONS:
            raise GoldError(f"{where}: season must be empty or one of {', '.join(SEASONS)}")
        if not 2 <= len(v["query"]) <= 500:
            raise GoldError(f"{where}: query must be 2 to 500 characters")
        if splits.setdefault(clean(v["query"]).casefold(), v["split"]) != v["split"]:
            raise GoldError(f"{where}: the same query is in both tune and test")
        ids.add(v["id"])
        correct = frozenset(part.strip() for part in v["correct_ids"].split(";") if part.strip())
        refuse = correct == {REFUSE}
        correct = frozenset() if refuse else correct
        gold.append(GoldQuery(v["id"], v["lang"], v["query"], correct, v["district_id"] or None,
                              v["crop_id"] or None, v["season"] or None, v["split"], refuse))
    return gold


# ---- labelling help ----

def label_candidates(corpus: Corpus, embedder, gold: list[GoldQuery], out: Path, k: int = 10) -> int:
    """Write the nearest k rows of every gold query so a human can fill correct_ids."""
    if not gold:
        return 0
    vectors = embedder.embed([clean(q.query) for q in gold], "query")
    everything = np.arange(len(corpus.rows))
    written = 0
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["gold_id", "query", "id", "score", "question", "answer"])
        for query, vector in zip(gold, vectors):
            for position, score in corpus.top_k(vector, everything, k):
                row = corpus.rows[position]
                writer.writerow([query.id, query.query, row.id, f"{score:.4f}", row.question, row.answer])
                written += 1
    return written


# ---- main run ----

def run_evaluation(corpus: Corpus, embedder, ranker, settings, gold: list[GoldQuery], say=print) -> dict:
    """Tune on the tune split, report on the test split, write thresholds.json and evaluation.json."""
    data_dir = settings.data_dir
    everything = np.arange(len(corpus.rows))
    known = {row.id for row in corpus.rows}
    unknown = sorted({i for q in gold for i in q.correct} - known - {"MISSING"})  # MISSING: nothing stored is right
    if unknown:
        raise GoldError(f"correct_ids not found in the index: {', '.join(unknown[:10])}")

    labelled = [q for q in gold if q.correct]
    refusals = [q for q in gold if q.refuse]
    if len(labelled) + len(refusals) < len(gold):
        say(f"{len(gold) - len(labelled) - len(refusals)} gold queries have no correct_ids and are left out")
    tune = [q for q in labelled if q.split == "tune"]
    test = [q for q in labelled if q.split == "test"]

    vectors = _embed(embedder, labelled + refusals, "query")
    refuse_tune = [q for q in refusals if q.split == "tune"]
    refuse_test = [q for q in refusals if q.split == "test"]
    plain_vectors = _embed(embedder, test, "document")  # instruction off

    def retrieve(vector, k):
        return corpus.top_k(vector, everything, k)

    def outcome(query, thresholds, number_guard=True, with_profile=True, timings=None, scope_rule=True):
        request = query.request(with_profile)
        start = time.perf_counter()
        data = ranker.rank(vectors[query.id], request, thresholds=thresholds, number_guard=number_guard,
                           **({} if scope_rule else {"scope_rule": False}))
        if timings is not None:
            timings.append((time.perf_counter() - start) * 1000)
        ids = tuple(g.representative.id for g in data.groups)
        return Outcome(data.status, ids, query.correct, float(data.confidence.score)), data

    thresholds, t_low_grid = _tune(corpus, settings, tune, vectors, retrieve, outcome, say, refuse_tune)
    if thresholds is not None:
        data_dir.mkdir(parents=True, exist_ok=True)
        (data_dir / "thresholds.json").write_text(json.dumps(
            {"t_low": thresholds.t_low, "t_high": thresholds.t_high, "group": thresholds.group,
             "source": "evaluation", "margin": thresholds.margin,
             "index": index_fingerprint(corpus.manifest)}, indent=2), encoding="utf-8")
        say(f"wrote thresholds.json: t_low={thresholds.t_low:.4f} t_high={thresholds.t_high:.4f} "
            f"group={thresholds.group:.4f} margin={thresholds.margin}")

    else:
        (data_dir / "thresholds.json").unlink(missing_ok=True)  # never leave an older tuning active

    baseline = {q.id: [corpus.rows[p].id for p, _ in retrieve(vectors[q.id], 3)] for q in test}
    timings, outcomes, failures = [], {}, []
    if thresholds is not None:
        for query in test:
            result, data = outcome(query, thresholds, timings=timings)
            outcomes[query.id] = result
            if not result.hit(1):
                failures.append(_failure(query, result, data))

    by_lang = []
    for lang in LANGS:
        group = [q for q in test if q.lang == lang]
        product_known = thresholds is not None
        by_lang.append({
            "lang": lang,
            "n": len(group) or None,
            "baselineTop1": metrics.share([metrics.hit(baseline[q.id], q.correct, 1) for q in group]),
            "productTop1": metrics.share([outcomes[q.id].hit(1) for q in group]) if product_known else None,
            "baselineTop3": metrics.share([metrics.hit(baseline[q.id], q.correct, 3) for q in group]),
            "productTop3": metrics.share([outcomes[q.id].hit(3) for q in group]) if product_known else None,
        })

    curve = []
    if thresholds is not None and test:
        for t_low in t_low_grid:
            at = Thresholds(t_low, max(thresholds.t_high, t_low), thresholds.group, "evaluation", thresholds.margin)
            results = [outcome(q, at)[0] for q in test]
            curve.append({"threshold": round(t_low, 4), "coverage": metrics.coverage(results),
                          "accuracyWhenAnswered": metrics.accuracy_when_answered(results)})

    def product_top1(queries, **options):
        if thresholds is None:
            return None
        return metrics.share([outcome(q, thresholds, **options)[0].hit(1) for q in queries])

    def refused(**options):
        if thresholds is None:
            return None
        return metrics.share([not outcome(q, thresholds, **options)[0].answered for q in refuse_test])

    plain = {q.id: [corpus.rows[p].id for p, _ in retrieve(plain_vectors[q.id], 1)] for q in test}
    profiled = [q for q in test if q.has_profile]
    ablations = [
        {"name": "Query instruction on versus off (retrieval only)", "metric": "top1",
         "a": metrics.share([metrics.hit(baseline[q.id], q.correct, 1) for q in test]),
         "b": metrics.share([metrics.hit(plain[q.id], q.correct, 1) for q in test])},
        {"name": "Number guard on versus off", "metric": "top1",
         "a": product_top1(test), "b": product_top1(test, number_guard=False)},
        {"name": "With versus without profile", "metric": "top1",
         "a": product_top1(profiled), "b": product_top1(profiled, with_profile=False)},
        {"name": f"512 versus {corpus.dim} dimensions, retrieval only", "metric": "top1",
         "a": _top1_at(corpus, test, vectors, 512), "b": _top1_at(corpus, test, vectors, corpus.dim)},
        {"name": "Out of scope questions refused, with versus without the keyword rule", "metric": "share",
         "a": refused(), "b": refused(scope_rule=False)},
    ]

    report = {
        "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "sets": [{"id": "gold", "name": f"{SET_NAME} (test split)", "size": len(test) or None,
                  "byLang": by_lang}],
        "curve": curve,
        "ablations": ablations,
        "failures": failures,
        "scale": _scale(corpus, data_dir, timings),
    }
    report = Evaluation.model_validate(report).model_dump(by_alias=True)
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / "evaluation.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def _embed(embedder, queries: list[GoldQuery], kind: str) -> dict:
    if not queries:
        return {}
    return {q.id: v for q, v in zip(queries, embedder.embed([clean(q.query) for q in queries], kind))}


def _tune(corpus, settings, tune, vectors, retrieve, outcome, say, refusals=()):
    """Returns (Thresholds or None, t_low grid). Sees tune queries only."""
    if not tune:
        say("tune split has no labelled queries: no thresholds written, product numbers stay null")
        return None, []
    best_scores, candidate_scores, similarities = [], [], []
    for query in tune:
        found = retrieve(vectors[query.id], settings.top_k)
        if not found:
            continue
        best_scores.append(found[0][1])
        candidate_scores.extend(score for _, score in found)
        if len(found) > 1:
            matrix = corpus.vectors([p for p, _ in found])
            similarities.extend(float(s) for s in (matrix @ matrix.T)[np.triu_indices(len(found), k=1)])
    t_low_grid = sorted(set(metrics.quantile_grid(best_scores, 11) + metrics.quantile_grid(candidate_scores, 6)))
    for query in refusals:
        found = retrieve(vectors[query.id], 1)
        if found:
            best_scores.append(found[0][1])
    t_low_grid = sorted(set(metrics.quantile_grid(best_scores, 8)))
    group_grid = metrics.quantile_grid(similarities, 6, lowest=0.5) or [1.0]  # upper half: lower merges most pairs
    group_grid = [g for g in group_grid if g < 0.98] or group_grid  # 1.0 would switch grouping off
    say(f"sweeping {len(t_low_grid)} t_low x {len(group_grid)} group x {len(MARGINS)} margin values "
        f"on {len(tune)} tune and {len(refusals)} refusal queries")

    sweep = []
    for t_low, group, margin in product(t_low_grid, group_grid, MARGINS):
        at = Thresholds(t_low, t_low, group, "evaluation", margin)
        sweep.append((t_low, (group, margin), [outcome(q, at)[0] for q in tune],
                      [outcome(q, at)[0] for q in refusals]))
    chosen = metrics.choose(sweep)
    if chosen is None:
        say(f"no setting answers at least {metrics.MIN_COVERAGE:.0%} of the tune queries: "
            "no thresholds written, product numbers stay null")
        return None, t_low_grid
    t_low, (group, margin) = chosen
    results = next(entry[2] for entry in sweep if entry[:2] == chosen)
    return Thresholds(t_low, metrics.choose_t_high(results, t_low), group, "evaluation", margin), t_low_grid


def _top1_at(corpus: Corpus, queries, vectors, dim: int) -> float | None:
    if not queries or corpus.dim <= 512:
        return None
    everything = np.arange(len(corpus.rows))
    hits = [corpus.rows[corpus.top_k(vectors[q.id], everything, 1, dim=dim)[0][0]].id in q.correct for q in queries]
    return metrics.share(hits)


def _failure(query: GoldQuery, result: Outcome, data) -> dict:
    if not result.answered:
        reason = "No match shown, although a correct row exists"
    elif result.hit(3):
        reason = "Correct row was ranked 2 or 3, not first"
    else:
        reason = "None of the top 3 groups is a labelled correct row"
    shown = data.groups[0].representative.answer_text if result.answered and data.groups else ""
    return {"query": query.query, "lang": query.lang, "reason": reason, "shown": shown}


def _scale(corpus: Corpus, data_dir: Path, timings: list[float]) -> dict:
    meta = corpus.manifest.get("meta") or {}
    sizes = [(data_dir / name).stat().st_size for name in INDEX_FILES if (data_dir / name).exists()]
    return {
        "rowsIndexed": meta.get("rowsIndexed"),
        "totalRowsAvailable": meta.get("totalRowsAvailable"),
        "vectorDim": corpus.dim,
        "indexSizeMb": round(sum(sizes) / 1024 ** 2, 3) if sizes else None,
        "searchP50Ms": metrics.percentile(timings, 50),
        "searchP95Ms": metrics.percentile(timings, 95),
        "estHoursToEmbedAll": meta.get("estHoursToEmbedAll"),
    }
