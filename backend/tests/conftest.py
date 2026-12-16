"""Shared test helpers. FakeEmbedder is test only and must never be imported by app code."""

import hashlib
import json

import numpy as np
import pytest

from app.core.config import Settings
from app.corpus.fields import Row
from app.corpus.store import write_corpus

DIM = 8


def unit(*values) -> np.ndarray:
    vector = np.zeros(DIM, dtype=np.float32)
    vector[: len(values)] = values
    return vector / np.linalg.norm(vector)


class FakeEmbedder:
    """Returns the vector registered for a text, else a stable pseudo random one."""

    def __init__(self, table: dict[str, np.ndarray] | None = None):
        self.table = table or {}
        self.calls: list[tuple[list[str], str]] = []

    def embed(self, texts, kind):
        self.calls.append((list(texts), kind))
        out = []
        for text in texts:
            if text not in self.table:
                seed = int.from_bytes(hashlib.sha256(text.encode()).digest()[:4])
                raw = np.random.default_rng(seed).normal(size=DIM).astype(np.float32)
                out.append(raw / np.linalg.norm(raw))
            else:
                out.append(self.table[text])
        return np.vstack(out)


def make_row(i: int, **changes) -> Row:
    values = dict(id=f"r{i}", state="MAHARASHTRA", district="Pune", crop="Soybean", category="Cereals",
                  query_type="Plant Protection", season="KHARIF", question=f"question {i}",
                  answer=f"answer {i}", year=2023, year_first=2023, month=7, question_lang="en",
                  answer_lang="mr", dup_count=1)
    values.update(changes)
    return Row(**values)


@pytest.fixture(autouse=True)
def no_real_api(monkeypatch):
    """Environment beats .env, and subprocesses inherit it: tests can never call the event API."""
    monkeypatch.setenv("EVENT_API_URL", " ")  # a space: Windows drops empty variables
    monkeypatch.setenv("EVENT_API_KEY", " ")


@pytest.fixture
def build_index(tmp_path):
    """build_index(rows, question_vectors, answer_vectors=None, thresholds=...) -> Settings"""

    def build(rows, question_vectors, answer_vectors=None, thresholds="default"):
        write_corpus(tmp_path, rows, np.vstack(question_vectors),
                     None if answer_vectors is None else np.vstack(answer_vectors))
        if thresholds == "default":
            thresholds = {"t_low": 0.5, "t_high": 0.8, "group": 0.9, "source": "evaluation"}
        if thresholds:
            (tmp_path / "thresholds.json").write_text(json.dumps(thresholds), encoding="utf-8")
        return Settings(_env_file=None, data_dir=tmp_path)

    return build
