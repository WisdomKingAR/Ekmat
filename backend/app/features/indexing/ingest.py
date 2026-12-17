"""Source CSV files -> ingested.jsonl (one Row per line) + ingest_report.json.

The answer (and question) are stored exactly as read. Cleaned copies exist only to find
duplicates here and to feed the embedder in embed_job.
"""

import csv
import hashlib
import json
import os
import re
from collections.abc import Iterator
from dataclasses import asdict, dataclass
from pathlib import Path

from app.features.indexing.quality import blank_to_empty, rejection
from app.core.text import clean, detect_lang
from app.corpus.fields import COLUMNS, SEASONS, Row

ROWS_FILE = "ingested.jsonl"
REPORT_FILE = "ingest_report.json"
DROP_REASONS = ("malformed", "other_state", "empty_question", "empty_answer", "bad_year",
                "repeated_call_id", "no_answer", "off_topic",
                "referral_only", "too_long")
_SEASON_ALIASES = {**{s: s for s in SEASONS}, "ZAID": "JAYAD"}

csv.field_size_limit(10_000_000)


class IngestError(RuntimeError):
    pass


@dataclass
class IngestResult:
    rows: list[Row]
    report: dict


def _records(path: Path, encoding: str) -> Iterator[list[str]]:
    """Header first, then every non blank record."""
    try:
        with path.open(encoding=encoding, newline="") as handle:  # newline="" keeps line breaks in cells
            for record in csv.reader(handle):
                if record:
                    yield record
    except OSError as exc:
        raise IngestError(f"cannot read {path}: {exc.strerror}") from None
    except LookupError:
        raise IngestError(f"unknown encoding: {encoding}") from None
    except UnicodeError:
        raise IngestError(f"{path.name} is not valid {encoding}: pass the right one with --encoding") from None
    except csv.Error as exc:
        raise IngestError(f"{path.name} is not a readable CSV: {exc}") from None


def read_header(path: Path, encoding: str = "utf-8-sig") -> list[str]:
    records = _records(path, encoding)
    try:
        return next(records, [])
    finally:
        records.close()


def _column_positions(path: Path, header: list[str]) -> dict[str, int]:
    missing = [name for name in COLUMNS.values() if name not in header]
    repeated = [name for name in COLUMNS.values() if header.count(name) > 1]
    if missing or repeated:
        problem = f"missing columns {missing}" if missing else f"columns appear more than once {repeated}"
        raise IngestError(f"{path.name}: {problem}\n"
                          f"Real header of this file: {header!r}\n"
                          "Edit COLUMNS in app/corpus/fields.py to match it. Columns are never guessed.")
    return {key: header.index(name) for key, name in COLUMNS.items()}


def _row_id(key: tuple[str, ...]) -> str:
    return hashlib.sha256(json.dumps(key, ensure_ascii=False).encode("utf-8")).hexdigest()[:16]


def _sample(rows: list, limit: int) -> list:
    """All rows of the newest year, then every nth older row ordered by crop and query type,
    so each crop keeps its share. Deterministic. Proportional, so agreement shares survive."""
    if limit >= len(rows):
        return rows

    def every_nth(group: list, count: int) -> list:
        ordered = sorted(group, key=lambda r: (r.crop, r.query_type))
        return [ordered[i * len(ordered) // count] for i in range(count)]

    newest = max(r.year for r in rows)
    recent = [r for r in rows if r.year == newest]
    if len(recent) >= limit:
        return every_nth(recent, limit)
    return recent + every_nth([r for r in rows if r.year != newest], limit - len(recent))


def ingest(paths: list[Path], state: str = "Maharashtra", encoding: str = "utf-8-sig",
           limit: int | None = None) -> IngestResult:
    """state="" keeps every state."""
    if limit is not None and limit < 1:
        raise IngestError("--limit must be 1 or more")
    # Check every header before reading any data, so a bad second file fails at once.
    layouts = []
    for path in paths:
        header = read_header(path, encoding)
        if not header:
            raise IngestError(f"{path.name} is empty")
        layouts.append((path, len(header), _column_positions(path, header)))

    wanted_state = clean(state).casefold()
    dropped = dict.fromkeys(DROP_REASONS, 0)
    total = available = 0
    merged: dict[tuple[str, ...], dict] = {}
    seen_calls: set[str] = set()

    for path, width, positions in layouts:
        records = _records(path, encoding)
        header = next(records)
        # Overlapping downloads repeat calls; counting one twice would fake agreement.
        call_id = header.index("KCCCallID") if "KCCCallID" in header else None
        for record in records:
            total += 1
            if len(record) != width:  # usually an unquoted comma, which would cut the answer short
                dropped["malformed"] += 1
                continue
            raw = {key: record[i] for key, i in positions.items()}
            if wanted_state and clean(raw["state"]).casefold() != wanted_state:
                dropped["other_state"] += 1
                continue
            available += 1
            if call_id is not None and record[call_id].strip():
                if record[call_id].strip() in seen_calls:
                    dropped["repeated_call_id"] += 1
                    continue
                seen_calls.add(record[call_id].strip())
            question, answer = clean(raw["question"]), clean(raw["answer"])
            if not question:
                dropped["empty_question"] += 1
                continue
            if not answer:
                dropped["empty_answer"] += 1
                continue
            year_text, month_text = raw["year"].strip(), raw["month"].strip()
            if not re.fullmatch(r"\d{4}", year_text):
                dropped["bad_year"] += 1
                continue
            reason = rejection(question, answer, raw["query_type"])
            if reason:
                dropped[reason] += 1
                continue
            for name in ("district", "crop", "category", "query_type"):
                raw[name] = blank_to_empty(raw[name])
            year = int(year_text)
            month = int(month_text) if re.fullmatch(r"\d{1,2}", month_text) else 0
            month = month if 1 <= month <= 12 else 0
            season = _SEASON_ALIASES.get(raw["season"].strip().upper(), "")

            key = (question.casefold(), answer, clean(raw["district"]).casefold(),
                   clean(raw["crop"]).casefold(), season, clean(raw["query_type"]).casefold())
            values = dict(state=raw["state"].strip(), district=raw["district"].strip(), crop="" if raw["crop"].strip().isdigit() else raw["crop"].strip(),
                          category=raw["category"].strip(), query_type=raw["query_type"].strip(), season=season,
                          question=raw["question"], answer=raw["answer"], month=month)
            entry = merged.get(key)
            if entry is None:
                merged[key] = {"values": values, "newest": (year, month), "first": year, "count": 1}
                continue
            entry["count"] += 1
            entry["first"] = min(entry["first"], year)
            if (year, month) >= entry["newest"]:  # a tie goes to the record read later
                entry["values"], entry["newest"] = values, (year, month)

    rows = [
        Row(id=_row_id(key), year=entry["newest"][0], year_first=entry["first"], dup_count=entry["count"],
            question_lang=detect_lang(clean(entry["values"]["question"])),
            answer_lang=detect_lang(clean(entry["values"]["answer"])), **entry["values"])
        for key, entry in merged.items()
    ]
    before_limit = len(rows)
    if limit is not None:
        rows = _sample(rows, limit)
    report = {
        "totalRowsRead": total,
        "totalRowsAvailable": available,  # rows of the chosen state, before drops, merging and limit
        "kept": len(rows),
        "keptBeforeLimit": before_limit,
        "duplicatesMerged": sum(e["count"] - 1 for e in merged.values()),
        "dropped": dropped,
        "numericCropRows": sum(1 for r in rows if not r.crop),
        "stateFilter": state,
        "limit": limit,
        "sources": [p.name for p in paths],
    }
    return IngestResult(rows, report)


def write_outputs(result: IngestResult, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    texts = {
        ROWS_FILE: "".join(json.dumps(asdict(r), ensure_ascii=False) + "\n" for r in result.rows),
        REPORT_FILE: json.dumps(result.report, ensure_ascii=False, indent=2),
    }
    for name, text in texts.items():
        temp = out_dir / (name + ".tmp")
        temp.write_bytes(text.encode("utf-8"))
        os.replace(temp, out_dir / name)
