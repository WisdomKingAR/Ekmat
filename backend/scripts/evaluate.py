"""Run from the backend folder.

    python scripts/evaluate.py --label-candidates   # help for filling correct_ids
    python scripts/evaluate.py                      # tune, then write data/evaluation.json
"""

import argparse
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from app.core.config import Settings  # noqa: E402
from app.core.embed_client import Param2Client  # noqa: E402
from app.core.errors import UpstreamError  # noqa: E402
from app.core.thresholds import load_thresholds  # noqa: E402
from app.corpus.store import Corpus, CorpusError  # noqa: E402
from app.features.evaluation.service import GoldError, label_candidates, load_gold, run_evaluation  # noqa: E402

GOLD_PATH = BACKEND_DIR / "gold" / "gold_queries.csv"


def main(argv=None, settings: Settings | None = None, embedder=None, gold_path: Path = GOLD_PATH) -> int:
    parser = argparse.ArgumentParser(description="Evaluate Ekmat on the hand written gold set")
    parser.add_argument("--label-candidates", action="store_true",
                        help="write data/label_candidates.csv to help fill correct_ids")
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows console and Devanagari

    settings = settings or Settings()
    try:
        corpus = Corpus.load(settings.data_dir)
        gold = load_gold(gold_path)
        if not gold:
            print(f"{gold_path} has no queries yet. Write them first (see gold/README.md). Nothing written.")
            return 1
        embedder = embedder or Param2Client(settings)
        if args.label_candidates:
            out = settings.data_dir / "label_candidates.csv"
            count = label_candidates(corpus, embedder, gold, out)
            print(f"wrote {count} candidate rows to {out}")
            return 0
        from app.features.search.service import SearchService

        ranker = SearchService(corpus, embedder, settings, load_thresholds(settings.data_dir))
        report = run_evaluation(corpus, embedder, ranker, settings, gold)
    except (CorpusError, GoldError) as error:
        print(f"stopped: {error}")
        return 1
    except UpstreamError as error:
        print(f"stopped, nothing written: {error.message}")
        return 1

    for entry in report["sets"][0]["byLang"]:
        print(entry)
    for entry in report["ablations"]:
        print(entry)
    print(report["scale"])
    print(f"wrote {settings.data_dir / 'evaluation.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
