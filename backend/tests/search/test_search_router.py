import importlib.util

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.errors import UpstreamError, install_error_handlers
from app.core.rate_limit import RateLimiter
from app.core.thresholds import load_thresholds
from app.corpus.store import Corpus
from app.features.search.router import router
from app.features.search.service import SearchService
from conftest import FakeEmbedder, make_row, unit

QUERY = "soybean field question"
ODD_ANSWER = "  फवारणी   करावी​  २ मिली\tप्रति  लिटर\n"


class FailingEmbedder:
    def embed(self, texts, kind):
        raise UpstreamError()


def build(build_index):
    rows = [make_row(i, answer=ODD_ANSWER) for i in range(3)]
    return build_index(rows, [unit(1, 0.01 * i) for i in range(3)], [unit(0, 0, 0, 1)] * 3)


def make_client(settings, embedder=None, with_service=True) -> TestClient:
    app = FastAPI()
    install_error_handlers(app)
    app.include_router(router, prefix="/api/v1")
    app.state.settings = settings
    app.state.rate_limiter = RateLimiter(settings.rate_limit_per_minute)
    app.state.search_service = None
    if with_service:
        app.state.search_service = SearchService(Corpus.load(settings.data_dir),
                                                 embedder or FakeEmbedder({QUERY: unit(1)}),
                                                 settings, load_thresholds(settings.data_dir))
    return TestClient(app, raise_server_exceptions=False)


def test_search_envelope_and_camel_case(build_index):
    client = make_client(build(build_index))
    response = client.post("/api/v1/search", json={"query": QUERY, "uiLang": "en",
                                                   "profile": {"districtId": None, "cropId": None, "season": None},
                                                   "narrowing": []})
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True and body["message"] == "OK"
    data = body["data"]
    assert set(data) == {"queryId", "status", "confidence", "profileApplied", "profileRelaxed", "stats",
                         "groups", "question", "contextQuery"}
    assert data["status"] == "answered"
    assert set(data["stats"]) == {"candidates", "latencyMs"}
    assert set(data["profileApplied"]) == {"districtId", "cropId", "season"}
    group = data["groups"][0]
    assert {"groupId", "yearFirst", "yearLast", "representative"} <= set(group)
    assert group["representative"]["answerText"] == ODD_ANSWER  # byte identical through JSON
    assert group["representative"]["district"] == "PUNE"


@pytest.mark.parametrize("payload", [
    {"query": "SECRETQUERY " * 50},  # over 500 characters
    {"query": "S"},
    {"query": "SECRETQUERY here", "extra": 1},
    {"query": "SECRETQUERY here", "narrowing": [{"attribute": "district", "value": "PUNE"}]},
    {"query": "SECRETQUERY here", "profile": {"season": "SUMMER"}},
    {"query": "SECRETQUERY here", "narrowing": [{"attribute": "season", "value": "KHARIF"}] * 4},
])
def test_validation_error_does_not_echo_query(build_index, payload):
    client = make_client(build(build_index))
    response = client.post("/api/v1/search", json=payload)
    assert response.status_code == 400
    body = response.json()
    assert body["success"] is False
    assert body["error"]["code"] == "VALIDATION_ERROR"
    assert "SECRETQUERY" not in response.text
    assert "fields" in body["error"]["details"]


def test_rate_limit_on_21st_request(build_index):
    client = make_client(build(build_index))
    for _ in range(20):
        assert client.post("/api/v1/search", json={"query": QUERY}).status_code == 200
    response = client.post("/api/v1/search", json={"query": QUERY})
    assert response.status_code == 429
    assert response.json()["error"]["code"] == "RATE_LIMITED"
    assert int(response.headers["Retry-After"]) >= 1


def test_upstream_failure_gives_502(build_index):
    client = make_client(build(build_index), embedder=FailingEmbedder())
    response = client.post("/api/v1/search", json={"query": QUERY})
    assert response.status_code == 502
    body = response.json()
    assert body["success"] is False and body["error"]["code"] == "UPSTREAM_FAILED"
    assert QUERY not in response.text


def test_no_index_gives_server_error(build_index):
    client = make_client(build(build_index), with_service=False)
    response = client.post("/api/v1/search", json={"query": QUERY})
    assert response.status_code == 500
    assert response.json()["error"]["code"] == "SERVER_ERROR"


def test_create_app_serves_search(build_index):
    if importlib.util.find_spec("app.features.evaluation.router") is None:
        pytest.skip("app.features.evaluation.router does not exist yet, so app.main cannot import")
    from app.main import create_app

    client = TestClient(create_app(build(build_index), embedder=FakeEmbedder({QUERY: unit(1)})))
    response = client.post("/api/v1/search", json={"query": QUERY})
    assert response.status_code == 200
    assert response.json()["data"]["status"] == "answered"
