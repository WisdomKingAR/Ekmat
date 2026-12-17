"""python scripts/ingest.py SOURCE.csv [more.csv] [--state Maharashtra] [--limit N] [--out DIR]"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.config import Settings  # noqa: E402
from app.features.indexing.ingest import IngestError, ingest, read_header, write_outputs  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):  # Windows consoles cannot print Devanagari by default
        stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description="Build ingested.jsonl from source CSV files.")
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--encoding", default="utf-8-sig")
    parser.add_argument("--state", default="Maharashtra", help='state to keep; "" keeps all')
    parser.add_argument("--limit", type=int, help="keep a sample of N rows spread across the input")
    parser.add_argument("--out", type=Path, help="output folder (default: the data folder)")
    parser.add_argument("--print-columns", action="store_true", help="print each file's header and stop")
    args = parser.parse_args(argv)

    try:
        if args.print_columns:
            for path in args.files:
                print(f"{path.name}: {read_header(path, args.encoding)!r}")
            return 0
        result = ingest(args.files, state=args.state, encoding=args.encoding, limit=args.limit)
        report = result.report
        print(f"read {report['totalRowsRead']} rows, {report['totalRowsAvailable']} for the chosen state")
        for reason, count in report["dropped"].items():
            print(f"dropped {reason}: {count}")
        print(f"merged duplicates: {report['duplicatesMerged']}")
        if report["numericCropRows"]:
            print(f"warning: {report['numericCropRows']} rows have a numeric code as crop (shown with no crop)")
        if not result.rows:
            print("No rows left, nothing written. Check --state and the counts above.", file=sys.stderr)
            return 1
        out_dir = args.out or Settings().data_dir
        write_outputs(result, out_dir)
        print(f"kept {report['kept']} rows -> {out_dir}")
        return 0
    except IngestError as exc:
        print(exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
