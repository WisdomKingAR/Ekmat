import json

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.errors import install_error_handlers
from app.features.evaluation.router import router
from app.features.evaluation.service import empty_report

SCALE_KEYS = {"rowsIndexed", "totalRowsAvailable", "vectorDim", "indexSizeMb", "searchP50Ms",
              "searchP95Ms", "estHoursToEmbedAll"}


def get(data_dir):
    app = FastAPI()
    install_error_handlers(app)
    app.state.settings = Settings(_env_file=None, data_dir=data_dir)
    app.include_router(router, prefix="/api/v1")
    return TestClient(app).get("/api/v1/evaluation")


def test_shape_without_file(tmp_path):
    body = get(tmp_path).json()
    assert body["success"] is True
    data = body["data"]
    assert set(data) == {"generatedAt", "sets", "curve", "ablations", "failures", "scale"}
    assert data["generatedAt"] is None
    assert data["curve"] == data["ablations"] == data["failures"] == []
    assert set(data["scale"]) == SCALE_KEYS and set(data["scale"].values()) == {None}
    assert set(data["sets"][0]) == {"id", "name", "size", "byLang"}
    assert [r["lang"] for r in data["sets"][0]["byLang"]] == ["mr", "hi", "en"]
    assert set(data["sets"][0]["byLang"][0]) == {"lang", "n", "baselineTop1", "productTop1",
                                                 "baselineTop3", "productTop3"}


def test_file_contents_are_returned_unchanged(tmp_path):
    report = empty_report()
    report["generatedAt"] = "2026-12-17T03:00:00Z"
    report["curve"] = [{"threshold": 0.5, "coverage": 0.75, "accuracyWhenAnswered": None}]
    report["ablations"] = [{"name": "x", "metric": "top1", "a": 1.0, "b": None}]
    report["failures"] = [{"query": "पाणी कधी", "lang": "mr", "reason": "r", "shown": "s"}]
    report["scale"]["searchP50Ms"] = 3.5
    (tmp_path / "evaluation.json").write_text(json.dumps(report, ensure_ascii=False), encoding="utf-8")
    assert get(tmp_path).json()["data"] == report


@pytest.mark.parametrize("content", [
    "not json",
    "[]",
    json.dumps({**empty_report(), "extra": 1}),
    json.dumps({k: v for k, v in empty_report().items() if k != "scale"}),
    json.dumps({**empty_report(), "curve": [{"threshold": float("nan"), "coverage": None,
                                            "accuracyWhenAnswered": None}]}),
])
def test_malformed_file_is_server_error(tmp_path, content):
    (tmp_path / "evaluation.json").write_text(content, encoding="utf-8")
    response = get(tmp_path)
    assert response.status_code == 500
    assert response.json()["error"]["code"] == "SERVER_ERROR"
