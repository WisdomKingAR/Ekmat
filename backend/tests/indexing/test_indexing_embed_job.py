import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from app.core.errors import UpstreamError
from app.corpus.store import Corpus
from app.features.indexing import embed_job
from app.features.indexing.embed_job import EmbedJobError, probe, run_embed_job
from app.features.indexing.ingest import IngestResult, write_outputs
from tests.conftest import FakeEmbedder, make_row

BACKEND = Path(__file__).resolve().parents[2]


def save(data_dir: Path, rows, available=None):
    report = {"kept": len(rows), "totalRowsAvailable": available or len(rows), "sources": ["fake.csv"]}
    write_outputs(IngestResult(rows, report), data_dir)


def quiet(data_dir, embedder, **options):
    return run_embed_job(data_dir, embedder, sleep=lambda _: None, log=lambda _: None, **options)


def embedded(embedder) -> list[str]:
    return [text for texts, _ in embedder.calls for text in texts]


class Failing(FakeEmbedder):
    """Works for `good` calls, then always raises."""

    def __init__(self, good: int):
        super().__init__()
        self.good = good

    def embed(self, texts, kind):
        if len(self.calls) >= self.good:
            raise UpstreamError()
        return super().embed(texts, kind)


def test_index_loads_and_rows_match_vectors(tmp_path):
    rows = [make_row(i, answer=f"  same\n answer {i % 2} ") for i in range(5)]
    save(tmp_path, rows, available=50)
    embedder = FakeEmbedder()
    meta = quiet(tmp_path, embedder, shard_size=2)

    corpus = Corpus.load(tmp_path)
    assert corpus.rows == rows
    assert {kind for _, kind in embedder.calls} == {"document"}
    assert len(embedded(embedder)) == 7  # 5 questions + 2 distinct cleaned answers
    assert "same answer 0" in embedded(embedder)
    for i, row in enumerate(rows):
        question = FakeEmbedder().embed([row.question], "document")[0]
        answer = FakeEmbedder().embed([f"same answer {i % 2}"], "document")[0]
        assert corpus.top_k(question, np.array([i]), 1)[0][1] == pytest.approx(1.0, abs=1e-3)
        np.testing.assert_allclose(corpus.vectors([i])[0], answer, atol=1e-3)

    assert corpus.manifest["meta"] == meta
    assert meta["totalRowsAvailable"] == 50 and meta["sources"] == ["fake.csv"]
    assert meta["estHoursToEmbedAll"] == pytest.approx(50 / meta["rowsPerSecond"] / 3600)


def test_resume_does_not_embed_finished_shards_again(tmp_path):
    save(tmp_path, [make_row(i) for i in range(6)])
    first = Failing(good=2)
    with pytest.raises(EmbedJobError, match="resume"):
        quiet(tmp_path, first, shard_size=2, answers=False)
    assert not (tmp_path / "manifest.json").exists()
    assert len(list((tmp_path / "shards").glob("*.npy"))) == 2

    second = FakeEmbedder()
    meta = quiet(tmp_path, second, shard_size=2, answers=False)
    assert embedded(second) == ["question 4", "question 5"]
    assert meta["rowsPerSecond"] > 0
    assert not Corpus.load(tmp_path).has_answer_vectors

    third = FakeEmbedder()
    assert quiet(tmp_path, third, shard_size=2, answers=False) == meta  # timing is persisted
    assert third.calls == []


def test_changed_text_or_model_invalidates_shards(tmp_path, monkeypatch):
    rows = [make_row(i) for i in range(4)]
    save(tmp_path, rows)
    quiet(tmp_path, FakeEmbedder(), shard_size=2, answers=False)

    save(tmp_path, rows[:3] + [make_row(3, question="changed question")])
    changed = FakeEmbedder()
    quiet(tmp_path, changed, shard_size=2, answers=False)
    assert embedded(changed) == ["question 2", "changed question"]
    np.testing.assert_allclose(np.load(tmp_path / "questions.npy")[3],
                               FakeEmbedder().embed(["changed question"], "document")[0], atol=1e-3)

    monkeypatch.setattr(embed_job, "MODEL_NAME", "another-fake-model")
    other = FakeEmbedder()
    quiet(tmp_path, other, shard_size=2, answers=False)
    assert len(embedded(other)) == 4


def test_damaged_shard_is_redone_and_lost_timing_is_null(tmp_path):
    save(tmp_path, [make_row(i) for i in range(4)])
    quiet(tmp_path, FakeEmbedder(), shard_size=2, answers=False)
    first, second = sorted((tmp_path / "shards").glob("*.npy"))
    first.write_bytes(b"broken")
    second.with_suffix(".json").unlink()
    again = FakeEmbedder()
    meta = quiet(tmp_path, again, shard_size=2, answers=False)
    assert len(again.calls) == 1
    assert meta["rowsPerSecond"] is None and meta["estHoursToEmbedAll"] is None


def test_missing_report_leaves_totals_null(tmp_path):
    save(tmp_path, [make_row(0)])
    (tmp_path / "ingest_report.json").unlink()
    meta = quiet(tmp_path, FakeEmbedder())
    assert meta["totalRowsAvailable"] is None and meta["sources"] is None
    assert meta["estHoursToEmbedAll"] is None


def test_retry_then_success(tmp_path):
    class Flaky(FakeEmbedder):
        failures = 2

        def embed(self, texts, kind):
            if self.failures:
                self.failures -= 1
                raise UpstreamError()
            return super().embed(texts, kind)

    save(tmp_path, [make_row(0)])
    waits = []
    run_embed_job(tmp_path, Flaky(), answers=False, sleep=waits.append, log=lambda _: None)
    assert waits == [2, 5]


def test_probe_writes_nothing(tmp_path):
    save(tmp_path, [make_row(i) for i in range(5)])
    before = sorted(p.name for p in tmp_path.iterdir())
    result = probe(tmp_path, FakeEmbedder(), 3)
    assert (result.rows, result.texts, result.vector_dim) == (3, 6, 8)
    assert sorted(p.name for p in tmp_path.iterdir()) == before


def test_script_says_plainly_that_the_api_is_not_configured(tmp_path):
    save(tmp_path, [make_row(0)])
    for args in (["--probe", "1"], []):
        done = subprocess.run([sys.executable, "scripts/embed_all.py", "--data-dir", str(tmp_path), *args],
                              cwd=BACKEND, capture_output=True, encoding="utf-8")
        assert done.returncode == 1
        assert "not configured" in done.stderr and "Traceback" not in done.stderr
    assert not (tmp_path / "manifest.json").exists()
    assert json.loads((tmp_path / "ingest_report.json").read_text(encoding="utf-8"))["kept"] == 1
