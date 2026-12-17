import csv
import importlib.util
import json
from types import SimpleNamespace

import pytest
from conftest import FakeEmbedder, make_row, unit

from app.core.config import BACKEND_DIR
from app.core.thresholds import load_thresholds
from app.corpus.store import Corpus
from app.features.evaluation.service import (GOLD_COLUMNS, GoldError, label_candidates, load_gold,
                                             load_report, run_evaluation)

spec = importlib.util.spec_from_file_location("evaluate_script", BACKEND_DIR / "scripts" / "evaluate.py")
evaluate_script = importlib.util.module_from_spec(spec)
spec.loader.exec_module(evaluate_script)


class FakeRanker:
    """One group per candidate row. Stands in for SearchService.rank."""

    def __init__(self, corpus):
        self.corpus = corpus
        self.calls = []

    def rank(self, vector, request, thresholds=None, number_guard=True):
        self.calls.append(request.query)
        found = self.corpus.top_k(vector, self.corpus.filter(), 3)
        score = found[0][1]
        kept = [p for p, s in found if thresholds and s >= thresholds.t_low]
        groups = [SimpleNamespace(representative=SimpleNamespace(
            id=self.corpus.rows[p].id, answer_text=self.corpus.rows[p].answer)) for p in kept]
        return SimpleNamespace(status="answered" if groups else "no_match", groups=groups,
                               confidence=SimpleNamespace(score=score))


# query text -> vector. Rows r0, r1, r2 sit on the first three axes.
VECTORS = {
    "tune one": unit(1, 0.1), "tune two": unit(0.1, 1), "tune junk": unit(0.3, 0.3, 0.3, 1),
    "test one": unit(1, 0.2), "test two": unit(1, 0.4), "test three": unit(0.2, 0.1, 1),
}
ROWS_GOLD = [
    ["t1", "en", "tune one", "r0", "", "", "", "tune"],
    ["t2", "mr", "tune two", "r1", "", "", "", "tune"],
    ["t3", "en", "tune junk", "r0", "", "", "", "tune"],
    ["e1", "en", "test one", "r0", "PUNE", "", "", "test"],
    ["e2", "en", "test two", "r1", "", "", "", "test"],      # baseline puts r0 first
    ["m1", "mr", "test three", "r2", "", "", "KHARIF", "test"],
]


def write_gold(path, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        csv.writer(handle).writerows([GOLD_COLUMNS, *rows])
    return path


@pytest.fixture
def setup(build_index, tmp_path):
    settings = build_index([make_row(i) for i in range(3)], [unit(1), unit(0, 1), unit(0, 0, 1)],
                           thresholds=None)
    corpus = Corpus.load(tmp_path)

    def run(gold_rows, ranker=None, embedder=None):
        gold = load_gold(write_gold(tmp_path / "gold.csv", gold_rows))
        return run_evaluation(corpus, embedder or FakeEmbedder(VECTORS), ranker or FakeRanker(corpus),
                              settings, gold, say=lambda _: None)

    return SimpleNamespace(run=run, settings=settings, corpus=corpus, path=tmp_path)


def test_full_run_reports_hand_computed_numbers(setup):
    embedder = FakeEmbedder(VECTORS)
    report = setup.run(ROWS_GOLD, embedder=embedder)

    # one batch per variant: every labelled query once with the instruction, test ones once without
    assert [(len(texts), kind) for texts, kind in embedder.calls] == [(6, "query"), (3, "document")]
    mr, hi, en = report["sets"][0]["byLang"]
    assert report["sets"][0]["name"] == "Team questions, AI assisted, labelled by hand (test split)"
    assert report["sets"][0]["size"] == 3
    assert (en["n"], en["baselineTop1"], en["baselineTop3"], en["productTop1"]) == (2, 0.5, 1.0, 0.5)
    assert (mr["n"], mr["baselineTop1"]) == (1, 1.0)
    assert (hi["n"], hi["baselineTop1"], hi["productTop1"]) == (None, None, None)
    assert [f["query"] for f in report["failures"]] == ["test two"]
    assert report["failures"][0]["shown"] == "answer 0"

    thresholds = load_thresholds(setup.path)
    assert thresholds.source == "evaluation" and thresholds.t_high >= thresholds.t_low
    assert report["curve"] and all(0 <= p["coverage"] <= 1 for p in report["curve"])
    profile = report["ablations"][2]
    assert profile["name"] == "With versus without profile" and profile["a"] is not None
    assert (report["ablations"][3]["a"], report["ablations"][3]["b"]) == (None, None)
    scale = report["scale"]
    assert scale["vectorDim"] == 8 and scale["indexSizeMb"] > 0 and scale["searchP95Ms"] >= scale["searchP50Ms"]
    assert scale["rowsIndexed"] is None and scale["estHoursToEmbedAll"] is None
    assert load_report(setup.path) == report


def test_tuning_never_sees_test_queries(setup):
    ranker = FakeRanker(setup.corpus)
    setup.run(ROWS_GOLD, ranker=ranker)
    first_test = next(i for i, q in enumerate(ranker.calls) if q.startswith("test"))
    assert all(q.startswith("tune") for q in ranker.calls[:first_test])
    assert all(q.startswith("test") for q in ranker.calls[first_test:])

    # changing the test labels must not move the thresholds
    before = (setup.path / "thresholds.json").read_text()
    changed = [r[:3] + ["r2"] + r[4:] if r[-1] == "test" else r for r in ROWS_GOLD]
    setup.run(changed)
    assert (setup.path / "thresholds.json").read_text() == before


def test_empty_labels_give_nulls_and_no_thresholds(setup):
    report = setup.run([r[:3] + [""] + r[4:] for r in ROWS_GOLD])
    assert not (setup.path / "thresholds.json").exists()
    entry = report["sets"][0]
    assert entry["size"] is None
    assert all(v is None for row in entry["byLang"] for k, v in row.items() if k != "lang")
    assert report["curve"] == [] and report["failures"] == []
    assert all(a["a"] is None and a["b"] is None for a in report["ablations"])
    assert report["scale"]["searchP50Ms"] is None


def test_no_tune_split_keeps_baseline_but_no_product_numbers(setup):
    report = setup.run([r for r in ROWS_GOLD if r[-1] == "test"])
    assert not (setup.path / "thresholds.json").exists()
    en = report["sets"][0]["byLang"][2]
    assert en["baselineTop1"] == 0.5 and en["productTop1"] is None


@pytest.mark.parametrize("bad", [
    [["a", "en", "same words", "", "", "", "", "tune"], ["b", "en", "Same  words", "", "", "", "", "test"]],
    [["a", "en", "words", "", "", "", "", "dev"]],
    [["a", "en", "words", "", "", "", "Kharif", "test"]],
    [["a", "en", "words", "", "", "", "", "test"], ["a", "en", "other", "", "", "", "", "test"]],
])
def test_bad_gold_lines_stop(tmp_path, bad):
    with pytest.raises(GoldError):
        load_gold(write_gold(tmp_path / "g.csv", bad))


def test_unknown_correct_id_stops(setup):
    with pytest.raises(GoldError, match="r99"):
        setup.run([["a", "en", "tune one", "r99", "", "", "", "tune"]])


def test_shipped_gold_file_is_header_only():
    header = (BACKEND_DIR / "gold" / "gold_queries.csv").read_text(encoding="utf-8-sig").splitlines()[0]
    assert header == ",".join(GOLD_COLUMNS)


def test_label_candidates_file(setup, tmp_path):
    gold = load_gold(write_gold(tmp_path / "g.csv", [["a", "en", "tune one", "", "", "", "", "tune"]]))
    out = tmp_path / "label_candidates.csv"
    assert label_candidates(setup.corpus, FakeEmbedder(VECTORS), gold, out) == 3
    with out.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert rows[0]["id"] == "r0" and rows[0]["question"] == "question 0" and rows[0]["answer"] == "answer 0"


def test_script_says_api_not_configured(setup, tmp_path, capsys):
    gold = write_gold(tmp_path / "g.csv", ROWS_GOLD)
    assert evaluate_script.main([], settings=setup.settings, gold_path=gold) == 1
    assert "not configured" in capsys.readouterr().out
    assert not (tmp_path / "evaluation.json").exists()


def test_real_search_service_integration(build_index, tmp_path):
    """Real SearchService.rank. Pairs of rows share an answer, because it shows no group of one."""
    pytest.importorskip("app.features.search.service")
    answers = ["spray neem", "spray neem", "add compost", "add compost", "drain water", "drain water"]
    vectors = [unit(1), unit(1, 0.05), unit(0, 1), unit(0.05, 1), unit(0, 0, 1), unit(0, 0.05, 1)]
    settings = build_index([make_row(i, answer=a) for i, a in enumerate(answers)], vectors, thresholds=None)
    pairs = {"r0": "r0;r1", "r1": "r2;r3", "r2": "r4;r5"}
    gold = write_gold(tmp_path / "g.csv", [r[:3] + [pairs[r[3]]] + r[4:] for r in ROWS_GOLD])

    assert evaluate_script.main([], settings=settings, embedder=FakeEmbedder(VECTORS), gold_path=gold) == 0

    report = load_report(tmp_path)
    assert json.loads((tmp_path / "thresholds.json").read_text())["source"] == "evaluation"
    mr, _, en = report["sets"][0]["byLang"]
    assert (en["n"], en["baselineTop1"], en["productTop3"] is not None) == (2, 0.5, True)
    assert en["productTop1"] is not None and mr["productTop1"] is not None
    assert report["curve"] and report["scale"]["searchP50Ms"] is not None
