"""Adds rows to a built index without embedding the old ones again.

The new rows are chosen so that old plus new follow the mix of year, crop and question type in all
the rows that pass the quality rules. Nothing is favoured. Writes data/big/.

    python scripts/grow_index.py --add 20000
"""

import argparse
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402

from app.core.config import BACKEND_DIR, Settings  # noqa: E402
from app.core.embed_client import Param2Client  # noqa: E402
from app.core.text import clean  # noqa: E402
from app.corpus.store import Corpus, write_corpus  # noqa: E402
from app.features.indexing.embed_job import _embed_column, read_rows  # noqa: E402
from app.features.indexing.ingest import ingest  # noqa: E402


def stratum(row) -> tuple:
    return (row.year, row.crop.casefold(), row.query_type.casefold())


def choose(pool: list, have: list, add: int) -> list:
    """Deterministic. Each stratum gets what it is short of, scaled so the total is `add`."""
    old = {r.id for r in have}
    free = defaultdict(list)
    for row in pool:
        if row.id not in old:
            free[stratum(row)].append(row)
    total = len(have) + add
    target = {k: n * total / len(pool) for k, n in Counter(map(stratum, pool)).items()}
    got = Counter(map(stratum, have))
    need = {k: min(len(v), max(0.0, target[k] - got[k])) for k, v in free.items()}
    scale = add / sum(need.values())
    wanted = {k: min(len(free[k]), n * scale) for k, n in need.items()}
    counts = {k: int(n) for k, n in wanted.items()}
    for key in sorted(wanted, key=lambda k: (counts[k] - wanted[k], k))[: add - sum(counts.values())]:
        if counts[key] < len(free[key]):
            counts[key] += 1
    chosen = []
    for key, count in sorted(counts.items()):
        group = sorted(free[key], key=lambda r: (r.district, r.month, r.id))  # spread over districts
        chosen += [group[i * len(group) // count] for i in range(count)]
    return chosen


def distance(rows: list, pool: list, field) -> float:
    """Share of rows that would have to move to match the pool: 0 is a perfect match."""
    a, b = Counter(map(field, rows)), Counter(map(field, pool))
    return sum(abs(a[k] / len(rows) - b[k] / len(pool)) for k in set(a) | set(b)) / 2


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser()
    parser.add_argument("--add", type=int, default=20000)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    settings = Settings(upstream_timeout_s=60)
    data = settings.data_dir
    have = read_rows(data)
    pool = ingest(sorted(data.glob("kcc_mh_*.csv"))).rows
    new = choose(pool, have, args.add)
    print(f"pool {len(pool)}, have {len(have)}, adding {len(new)}")
    for name, field in (("year", lambda r: r.year), ("crop", lambda r: r.crop), ("type", lambda r: r.query_type),
                        ("district", lambda r: r.district)):
        print(f"  {name}: distance from all good data {distance(have, pool, field):.3f} -> "
              f"{distance(have + new, pool, field):.3f}")
    if args.dry_run:
        return

    old = Corpus.load(BACKEND_DIR / "deploy" / "index")
    if [r.id for r in old.rows] != [r.id for r in have]:
        raise SystemExit("deploy/index does not hold the same rows as data/ingested.jsonl")
    api, vectors = Param2Client(settings), {}
    for label, texts in (("questions", [clean(r.question) for r in new]), ("answers", [clean(r.answer) for r in new])):
        full, _ = _embed_column(label, texts, api, data / "shards", 500, __import__("time").sleep, print, workers=8)
        cut = full[:, : old.dim] / np.linalg.norm(full[:, : old.dim], axis=1, keepdims=True)
        vectors[label] = np.vstack([np.load(BACKEND_DIR / "deploy" / "index" / f"{label}.npy"), cut.astype(np.float16)])

    out = data / "big"
    meta = dict(old.manifest.get("meta", {}), rowsIndexed=len(old.rows) + len(new))
    write_corpus(out, old.rows + new, vectors["questions"], vectors["answers"], meta=meta)  # old rows stay redacted
    shutil.copy(BACKEND_DIR / "deploy" / "index" / "example_vectors.npz", out / "example_vectors.npz")
    (out / "new_ids.txt").write_text("\n".join(r.id for r in new), encoding="utf-8")
    print(f"wrote {out} with {len(old.rows) + len(new)} rows")


if __name__ == "__main__":
    main()
