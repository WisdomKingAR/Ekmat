"""ingested.jsonl -> resumable vector shards -> the index (app.corpus.store.write_corpus).

A shard file is named by a hash of the model name and its exact input texts, so it can
only ever be reused for the same input.
"""

import hashlib
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from app.core.embed_client import MODEL_NAME, Embedder, validate_vectors
from app.core.errors import UpstreamError
from app.core.text import clean
from app.corpus.fields import Row
from app.corpus.store import write_corpus
from app.features.indexing.ingest import REPORT_FILE, ROWS_FILE

RETRY_WAITS_S = (2, 5, 15, 60, 120, 300)


class EmbedJobError(RuntimeError):
    pass


@dataclass
class ProbeResult:
    rows: int
    texts: int
    seconds: float
    rows_per_second: float | None
    vector_dim: int


def read_rows(data_dir: Path) -> list[Row]:
    path = data_dir / ROWS_FILE
    if not path.exists():
        raise EmbedJobError(f"no {ROWS_FILE} in {data_dir}: run scripts/ingest.py first")
    with path.open(encoding="utf-8") as handle:  # not splitlines: answers may hold U+2028
        rows = [Row(**json.loads(line)) for line in handle if line.strip()]
    if not rows:
        raise EmbedJobError(f"{ROWS_FILE} has no rows")
    return rows


def _embed_with_retry(embedder: Embedder, texts: list[str], sleep: Callable[[float], None],
                      log: Callable[[str], None]) -> tuple[np.ndarray, float]:
    """(vectors, seconds of the successful call)."""
    for attempt in range(len(RETRY_WAITS_S) + 1):
        try:
            started = time.perf_counter()
            vectors = validate_vectors(embedder.embed(texts, "document"), len(texts))
            return vectors, time.perf_counter() - started
        except UpstreamError as exc:
            if "not configured" in exc.message:  # waiting cannot fix this
                raise EmbedJobError(f"{exc.message}. Finished shards are kept; rerun to resume.") from None
            if attempt == len(RETRY_WAITS_S):
                raise EmbedJobError(f"Embedding failed after {attempt + 1} tries: {exc.message}. "
                                    "Finished shards are kept; rerun the same command to resume.") from None
            log(f"{exc.message}. Retrying in {RETRY_WAITS_S[attempt]}s")
            sleep(RETRY_WAITS_S[attempt])


def _atomic_write(path: Path, write: Callable) -> None:
    temp = path.with_name(path.name + ".tmp")
    with temp.open("wb") as handle:
        write(handle)
    os.replace(temp, path)


def _load_shard(path: Path, count: int) -> np.ndarray | None:
    try:
        array = np.load(path, allow_pickle=False)
    except (OSError, ValueError, EOFError):
        return None
    return array if array.ndim == 2 and len(array) == count and np.isfinite(array).all() else None


def _load_seconds(path: Path) -> float | None:
    try:
        return float(json.loads(path.read_text(encoding="utf-8"))["seconds"])
    except (OSError, ValueError, KeyError, TypeError):
        return None


def _embed_parallel(embedder, texts, sleep, log, workers: int) -> tuple[np.ndarray, float]:
    """Several requests at once. Order is preserved. seconds is wall time."""
    if workers <= 1:
        return _embed_with_retry(embedder, texts, sleep, log)
    size = max(1, min(16, len(texts) // workers))
    chunks = [texts[i : i + size] for i in range(0, len(texts), size)]
    started = time.perf_counter()
    with ThreadPoolExecutor(workers) as pool:
        parts = list(pool.map(lambda c: _embed_with_retry(embedder, c, sleep, log)[0], chunks))
    return np.vstack(parts), time.perf_counter() - started


def _embed_column(label: str, texts: list[str], embedder: Embedder, shard_dir: Path, shard_size: int,
                  sleep, log, workers: int = 1) -> tuple[np.ndarray, float | None]:
    """(one vector per input text, seconds spent embedding these shards or None if unknown)."""
    unique = list(dict.fromkeys(texts))
    parts, timings = [], []
    shards = range(0, len(unique), shard_size)
    for number, start in enumerate(shards, 1):
        batch = unique[start : start + shard_size]
        tag = hashlib.sha256(json.dumps([MODEL_NAME, batch], ensure_ascii=False).encode("utf-8")).hexdigest()[:32]
        path = shard_dir / f"{label}-{tag}.npy"
        timing = path.with_suffix(".json")
        vectors = _load_shard(path, len(batch))
        if vectors is None:
            vectors, seconds = _embed_parallel(embedder, batch, sleep, log, workers)
            # timing first: a .npy on disk then always has its timing
            _atomic_write(timing, lambda h: h.write(json.dumps({"seconds": seconds, "texts": len(batch)}).encode()))
            _atomic_write(path, lambda h: np.save(h, vectors))
            rate = f"{len(batch) / seconds:.1f} rows/s" if seconds > 0 else "speed not measurable"
            log(f"{label} shard {number}/{len(shards)}: {len(batch)} texts, {rate}")
        else:
            seconds = _load_seconds(timing)
            log(f"{label} shard {number}/{len(shards)}: already done, skipped")
        parts.append(vectors)
        timings.append(seconds)
    if len({p.shape[1] for p in parts}) != 1:
        raise EmbedJobError(f"shards have different vector sizes: delete {shard_dir} and rerun")
    by_text = {text: i for i, text in enumerate(unique)}
    matrix = np.vstack(parts)[[by_text[t] for t in texts]]
    return matrix, None if None in timings else sum(timings)


def _texts(rows: list[Row], answers: bool) -> dict[str, list[str]]:
    columns = {"questions": [clean(r.question) for r in rows]}
    if answers:
        columns["answers"] = [clean(r.answer) for r in rows]
    return columns


def _ingest_meta(data_dir: Path, row_count: int, log) -> tuple[int | None, list | None]:
    """(totalRowsAvailable, sources) from the ingest report, null when it cannot be trusted."""
    try:
        report = json.loads((data_dir / REPORT_FILE).read_text(encoding="utf-8"))
        if report["kept"] != row_count:
            raise ValueError
        return report["totalRowsAvailable"], report["sources"]
    except (OSError, ValueError, KeyError, TypeError):
        log(f"warning: {REPORT_FILE} is missing or does not match {ROWS_FILE}; totals are left null")
        return None, None


def run_embed_job(data_dir: Path, embedder: Embedder, shard_size: int = 500, answers: bool = True,
                  sleep: Callable[[float], None] = time.sleep, log: Callable[[str], None] = print,
                  workers: int = 1, dim: int | None = None) -> dict:
    """Embed every row and write the index. Returns the manifest meta."""
    if shard_size < 1:
        raise EmbedJobError("--shard-size must be 1 or more")
    rows = read_rows(data_dir)
    shard_dir = data_dir / "shards"
    shard_dir.mkdir(parents=True, exist_ok=True)

    vectors, seconds = {}, []
    for label, texts in _texts(rows, answers).items():
        vectors[label], spent = _embed_column(label, texts, embedder, shard_dir, shard_size, sleep, log, workers)
        seconds.append(spent)

    rate = None if None in seconds or sum(seconds) <= 0 else len(rows) / sum(seconds)
    available, sources = _ingest_meta(data_dir, len(rows), log)
    meta = {
        "rowsIndexed": len(rows),
        "totalRowsAvailable": available,
        "rowsPerSecond": rate,
        "estHoursToEmbedAll": available / rate / 3600 if rate and available is not None else None,
        "sources": sources,
    }
    if dim:  # shards stay full size, so this can be changed without embedding again
        vectors = {k: v[:, :dim] / np.linalg.norm(v[:, :dim], axis=1, keepdims=True) for k, v in vectors.items()}
    write_corpus(data_dir, rows, vectors["questions"], vectors.get("answers"), meta=meta)
    log(f"index written to {data_dir}: {len(rows)} rows, vector size {vectors['questions'].shape[1]}, "
        + ("speed not measured" if rate is None else f"{rate:.1f} rows/s"))
    return meta


def probe(data_dir: Path, embedder: Embedder, count: int, answers: bool = True,
          sleep: Callable[[float], None] = time.sleep, log: Callable[[str], None] = print) -> ProbeResult:
    """Time the first `count` rows the way the job would embed them. Writes nothing."""
    if count < 1:
        raise EmbedJobError("--probe must be 1 or more")
    rows = read_rows(data_dir)[:count]
    total_texts, total_seconds, dim = 0, 0.0, 0
    for texts in _texts(rows, answers).values():
        unique = list(dict.fromkeys(texts))
        vectors, seconds = _embed_with_retry(embedder, unique, sleep, log)
        total_texts += len(unique)
        total_seconds += seconds
        dim = vectors.shape[1]
    rate = len(rows) / total_seconds if total_seconds > 0 else None
    return ProbeResult(len(rows), total_texts, total_seconds, rate, dim)
