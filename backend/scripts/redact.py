"""Removes people's mobile numbers and personal email addresses from a built index.

Run after scripts/embed_all.py, before the index is shared: python scripts/redact.py deploy/index
Vectors are kept. The manifest and thresholds fingerprints are updated to match the new rows.
"""

import json
import re
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.corpus import store  # noqa: E402
from app.corpus.fields import Row  # noqa: E402

MOBILE = re.compile(r"(?<!\d)(?:\+?91[\s-]?|0)?[6-9६-९]\d{4}[\s-]?\d{5}(?!\d)")
EMAIL = re.compile(r"[\w.+-]+@(?:gmail|yahoo|rediffmail|hotmail|outlook|ymail|live)\.[a-z.]+", re.IGNORECASE)
NUMBER_GONE, EMAIL_GONE = "[क्रमांक काढला]", "[ईमेल काढला]"
# Answers that are nothing but a list of private people, found by review.
CONTACT_LISTS = (re.compile(r"(?:वाशिम वाशिम .+){2,}", re.DOTALL),)
LIST_GONE = "[खाजगी संपर्क यादी काढली]"


def redact(text: str) -> str:
    if any(p.search(text) and MOBILE.search(text) for p in CONTACT_LISTS):
        return LIST_GONE
    return EMAIL.sub(EMAIL_GONE, MOBILE.sub(NUMBER_GONE, text))


def main(data_dir: Path) -> None:
    changed = 0
    with closing(sqlite3.connect(data_dir / "rows.sqlite")) as db, db:
        for position, question, answer in db.execute("SELECT position, question, answer FROM rows").fetchall():
            new = (redact(question), redact(answer))
            if new != (question, answer):
                db.execute("UPDATE rows SET question=?, answer=? WHERE position=?", (*new, position))
                changed += 1
    with closing(sqlite3.connect(data_dir / "rows.sqlite")) as db:
        db.execute("VACUUM")  # drop the old text from the file itself
        rows = [Row(*v) for v in db.execute(f"SELECT {', '.join(store._NAMES)} FROM rows ORDER BY position")]
    digest = store._rows_hash(rows)
    for name, key in (("manifest.json", None), ("thresholds.json", "index")):
        path = data_dir / name
        if path.exists():
            content = json.loads(path.read_text(encoding="utf-8"))
            target = content.get(key) if key else content
            if target and "rowsSha256" in target:
                target["rowsSha256"] = digest
                path.write_text(json.dumps(content, indent=2), encoding="utf-8")
    print(f"{data_dir}: {changed} rows redacted")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
