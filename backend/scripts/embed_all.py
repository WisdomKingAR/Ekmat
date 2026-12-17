"""python scripts/embed_all.py [--probe N] [--shard-size 500] [--no-answers] [--data-dir DIR]"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.config import Settings  # noqa: E402
from app.core.embed_client import Param2Client  # noqa: E402
from app.features.indexing.embed_job import EmbedJobError, probe, run_embed_job  # noqa: E402


def _say(message: str) -> None:
    print(message, flush=True)  # progress must show up in a redirected log as it happens


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description="Embed ingested rows and build the index. Rerun to resume.")
    parser.add_argument("--data-dir", type=Path, help="folder holding ingested.jsonl (default: the data folder)")
    parser.add_argument("--shard-size", type=int, default=500)
    parser.add_argument("--no-answers", action="store_true")
    parser.add_argument("--workers", type=int, default=8, help="parallel API requests")
    parser.add_argument("--probe", type=int, metavar="N", help="time the first N rows and write nothing")
    args = parser.parse_args(argv)

    settings = Settings(upstream_timeout_s=60)  # document batches are slower than one query
    data_dir = args.data_dir or settings.data_dir
    embedder = Param2Client(settings)
    try:
        if args.probe is not None:
            result = probe(data_dir, embedder, args.probe, answers=not args.no_answers, log=_say)
            speed = "not measurable" if result.rows_per_second is None else f"{result.rows_per_second:.1f}"
            _say(f"{result.rows} rows ({result.texts} texts): seconds {result.seconds:.2f}, "
                 f"rows per second {speed}, vector size {result.vector_dim}")
        else:
            run_embed_job(data_dir, embedder, shard_size=args.shard_size, answers=not args.no_answers, log=_say,
                          workers=args.workers, dim=settings.index_dim)
        return 0
    except EmbedJobError as exc:
        print(exc, file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Stopped. Finished shards are kept; rerun the same command to resume.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
