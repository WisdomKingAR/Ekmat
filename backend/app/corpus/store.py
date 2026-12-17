"""Rows in SQLite, vectors in .npy files, guarded by manifest.json.

Callers use filter, top_k, vectors and rows. Nothing else knows how data is stored,
so a vector database could replace this module.
"""

import hashlib
import json
import sqlite3
from contextlib import closing
from dataclasses import astuple, fields
from pathlib import Path

import numpy as np

from app.core.embed_client import MODEL_NAME, QUERY_INSTRUCTION
from app.core.text import slug
from app.corpus.fields import Row

_CHUNK = 4096
_NAMES = [f.name for f in fields(Row)]


class CorpusError(RuntimeError):
    pass


def _rows_hash(rows: list[Row]) -> str:
    digest = hashlib.sha256()
    for row in rows:
        digest.update(json.dumps(astuple(row), ensure_ascii=False).encode("utf-8"))
    return digest.hexdigest()


def _file_hash(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def write_corpus(data_dir: Path, rows: list[Row], question_vectors: np.ndarray,
                 answer_vectors: np.ndarray | None = None, meta: dict | None = None) -> None:
    """Row i belongs to vector i. meta is free form (speed, total rows available, source)."""
    for vectors in (question_vectors, answer_vectors):
        if vectors is not None and (vectors.ndim != 2 or len(vectors) != len(rows)):
            raise CorpusError("vector count does not match row count")
    if answer_vectors is not None and answer_vectors.shape[1] != question_vectors.shape[1]:
        raise CorpusError("question and answer vector sizes differ")
    if len({r.id for r in rows}) != len(rows):
        raise CorpusError("row ids are not unique")
    data_dir.mkdir(parents=True, exist_ok=True)
    path = data_dir / "manifest.json"
    previous = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
    path.unlink(missing_ok=True)  # a half written index must not load

    with closing(sqlite3.connect(data_dir / "rows.sqlite")) as db, db:
        db.execute("DROP TABLE IF EXISTS rows")
        db.execute(f"CREATE TABLE rows (position INTEGER PRIMARY KEY, {', '.join(_NAMES)})")
        marks = ",".join("?" * (len(_NAMES) + 1))
        db.executemany(f"INSERT INTO rows VALUES ({marks})", ((i, *astuple(r)) for i, r in enumerate(rows)))

    files = {"questions.npy": question_vectors, "answers.npy": answer_vectors}
    hashes = {}
    for name, vectors in files.items():
        path = data_dir / name
        if vectors is None:
            path.unlink(missing_ok=True)
            continue
        np.save(path, vectors.astype(np.float16))
        hashes[name] = _file_hash(path)

    manifest = {"rowCount": len(rows), "vectorDim": int(question_vectors.shape[1]), "model": MODEL_NAME,
                "queryInstruction": QUERY_INSTRUCTION, "rowsSha256": _rows_hash(rows), "files": hashes,
                "meta": meta or {}}
    # Thresholds tuned on a different index are meaningless, so remove them.
    keys = ("rowsSha256", "files")
    if previous is None or any(previous.get(k) != manifest[k] for k in keys):
        (data_dir / "thresholds.json").unlink(missing_ok=True)
    (data_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


class Corpus:
    def __init__(self, rows, question_vectors, answer_vectors, manifest):
        self.rows: list[Row] = rows
        self.manifest: dict = manifest
        self._questions = question_vectors
        self._answers = answer_vectors
        self._columns = {
            "district_id": np.array([slug(r.district) for r in rows]),
            "crop_id": np.array([slug(r.crop) for r in rows]),
            "season": np.array([r.season for r in rows]),
            "query_type_id": np.array([slug(r.query_type) for r in rows]),
        }

    @classmethod
    def load(cls, data_dir: Path) -> "Corpus":
        """Raises CorpusError if anything differs from what was indexed."""
        path = data_dir / "manifest.json"
        if not path.exists():
            raise CorpusError("no manifest.json: the index has not been built")
        manifest = json.loads(path.read_text(encoding="utf-8"))
        if manifest["model"] != MODEL_NAME or manifest["queryInstruction"] != QUERY_INSTRUCTION:
            raise CorpusError("index was built with a different model or instruction")
        with closing(sqlite3.connect(data_dir / "rows.sqlite")) as db:
            found = db.execute(f"SELECT {', '.join(_NAMES)} FROM rows ORDER BY position")
            rows = [Row(*values) for values in found]
        if len(rows) != manifest["rowCount"] or _rows_hash(rows) != manifest["rowsSha256"]:
            raise CorpusError("rows.sqlite does not match the manifest")
        loaded = {}
        for name, expected in manifest["files"].items():
            file = data_dir / name
            if not file.exists() or _file_hash(file) != expected:
                raise CorpusError(f"{name} does not match the manifest")
            loaded[name] = np.load(file)
            if loaded[name].shape != (len(rows), manifest["vectorDim"]):
                raise CorpusError(f"{name} has the wrong shape")
        return cls(rows, loaded["questions.npy"], loaded.get("answers.npy"), manifest)

    @property
    def dim(self) -> int:
        return self._questions.shape[1]

    @property
    def has_answer_vectors(self) -> bool:
        return self._answers is not None

    def filter(self, district_id: str | None = None, crop_id: str | None = None,
               season: str | None = None, query_type_id: str | None = None) -> np.ndarray:
        """Positions of rows matching every given value."""
        wanted = {"district_id": district_id, "crop_id": crop_id, "season": season, "query_type_id": query_type_id}
        mask = np.ones(len(self.rows), dtype=bool)
        for column, value in wanted.items():
            if value:
                mask &= self._columns[column] == value
        return np.flatnonzero(mask)

    def top_k(self, vector: np.ndarray, positions: np.ndarray, k: int,
              dim: int | None = None) -> list[tuple[int, float]]:
        """Best (position, score) among positions, highest first, against question vectors."""
        if vector.ndim != 1 or len(vector) < self.dim:  # longer vectors are cut to fit
            raise CorpusError("query vector size does not match the index")
        if len(positions) == 0:
            return []
        dim = dim or self.dim  # smaller dim: keep the first values and renormalise
        query = vector[:dim].astype(np.float32)
        query = query / np.linalg.norm(query)
        # float32 in chunks: fast BLAS dot without holding a float32 copy of the whole index
        parts = []
        for i in range(0, len(positions), _CHUNK):
            block = self._questions[positions[i : i + _CHUNK], :dim].astype(np.float32)
            if dim != self.dim:
                block /= np.linalg.norm(block, axis=1, keepdims=True)
            parts.append(block @ query)
        scores = np.concatenate(parts)
        order = np.argsort(-scores, kind="stable")[:k]
        return [(int(positions[i]), float(scores[i])) for i in order]

    def vectors(self, positions) -> np.ndarray:
        """Normalised float32 vectors used for grouping: answers, else questions."""
        source = self._answers if self._answers is not None else self._questions
        array = source[np.asarray(positions, dtype=int)].astype(np.float32)
        return array / np.linalg.norm(array, axis=1, keepdims=True)
