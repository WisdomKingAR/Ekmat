"""Writes ../evaluation: each test query, what Ekmat returned, and what keyword search (BM25) returned.

Keyword results are not scored: they were never on the labelling page, so nobody has judged them.
"""

import csv
import json
import math
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.config import BACKEND_DIR, Settings  # noqa: E402
from app.core.embed_client import Param2Client  # noqa: E402
from app.core.text import clean  # noqa: E402
from app.core.thresholds import load_thresholds  # noqa: E402
from app.corpus.store import Corpus  # noqa: E402
from app.features.search.schemas import SearchRequest  # noqa: E402
from app.features.search.service import SearchService  # noqa: E402

TOKEN = re.compile(r"[^\s.,?!()\[\]\-+/:;'\"=|]+")


def bm25(documents: list[str], k1: float = 1.5, b: float = 0.75):
    docs = [Counter(TOKEN.findall(d.lower())) for d in documents]
    lengths = [sum(d.values()) for d in docs]
    average = sum(lengths) / len(lengths)
    index: dict[str, list[int]] = {}
    for i, doc in enumerate(docs):
        for word in doc:
            index.setdefault(word, []).append(i)

    def top(query: str, n: int = 3) -> list[int]:
        scores: Counter = Counter()
        for word in set(TOKEN.findall(query.lower())):
            found = index.get(word, [])
            idf = math.log(1 + (len(docs) - len(found) + 0.5) / (len(found) + 0.5))
            for i in found:
                tf = docs[i][word]
                scores[i] += idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * lengths[i] / average))
        return [i for i, _ in scores.most_common(n)]

    return top


def main() -> None:
    settings = Settings(upstream_timeout_s=60, data_dir=BACKEND_DIR / "deploy" / "index")
    corpus, api = Corpus.load(settings.data_dir), Param2Client(settings)
    service = SearchService(corpus, api, settings, load_thresholds(settings.data_dir))
    gold = list(csv.DictReader((BACKEND_DIR / "gold" / "gold_queries.csv").open(encoding="utf-8-sig")))
    test = [g for g in gold if g["split"] == "test"]
    vectors = api.embed([clean(g["query"]) for g in test], "query")
    keyword = bm25([f"{r.question} {r.answer}" for r in corpus.rows])

    out, totals = [], Counter()
    for g, vector in zip(test, vectors):
        correct = set(g["correct_ids"].split(";"))
        result = service.rank(vector, SearchRequest(query=g["query"]))
        shown = [group.representative for group in result.groups]
        words = [corpus.rows[i] for i in keyword(g["query"])]
        row = {"id": g["id"], "lang": g["lang"], "query": g["query"], "status": result.status,
               "ekmat_first_answer": clean(shown[0].answer_text) if shown else "",
               "keyword_first_answer": clean(words[0].answer) if words else ""}
        if "NONE" in correct:
            row["ekmat_correct"] = result.status == "no_match"
            totals["refuse_n"] += 1
            totals["refused"] += row["ekmat_correct"]
        else:
            row["ekmat_correct"] = bool(shown) and shown[0].id in correct
            row["ekmat_top3_correct"] = any(r.id in correct for r in shown[:3])
            nearest = [corpus.rows[p].id for p, _ in corpus.top_k(vector, np.arange(len(corpus.rows)), 3)]
            row["nearest_only_correct"] = nearest[0] in correct
            row["nearest_only_top3_correct"] = bool(correct & set(nearest))
            totals["n"] += 1
            totals["ekmat1"] += row["ekmat_correct"]
            totals["ekmat3"] += row["ekmat_top3_correct"]
            totals["nearest1"] += row["nearest_only_correct"]
            totals["nearest3"] += row["nearest_only_top3_correct"]
            totals["asked_first"] += row["ekmat_correct"] and result.status == "needs_question"
        out.append(row)

    folder = ROOT / "evaluation"
    columns = ["id", "lang", "query", "status", "ekmat_correct", "ekmat_top3_correct", "nearest_only_correct",
               "nearest_only_top3_correct",
               "ekmat_first_answer", "keyword_first_answer"]
    with (folder / "outputs.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, columns)
        writer.writeheader()
        writer.writerows(out)
    shutil.copy(BACKEND_DIR / "gold" / "gold_queries.csv", folder / "queries.csv")
    shutil.copy(settings.data_dir / "evaluation.json", folder / "results.json")
    print(json.dumps(totals))


if __name__ == "__main__":
    main()
