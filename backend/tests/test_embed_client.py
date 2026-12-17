import json

import httpx
import numpy as np
import pytest

from app.core.config import Settings
from app.core.embed_client import QUERY_INSTRUCTION, Param2Client
from app.core.errors import UpstreamError


def client(reply, seen=None, status=200, **settings):
    def handle(request):
        if seen is not None:
            seen.append((request.headers["authorization"], json.loads(request.content)))
        return httpx.Response(status, json=reply)

    config = Settings(_env_file=None, event_api_url="https://example.test/v1/embeddings",
                      event_api_key="test-key", **settings)
    return Param2Client(config, transport=httpx.MockTransport(handle))


def items(*pairs):
    return {"data": [{"index": i, "embedding": v} for i, v in pairs]}


def test_only_queries_carry_the_instruction():
    seen = []
    api = client(items((0, [3, 4])), seen)
    np.testing.assert_allclose(api.embed(["a"], "query"), [[0.6, 0.8]])
    api.embed(["a"], "document")
    assert seen[0] == ("Bearer test-key", {"model": "param2-embedding", "input": ["a"],
                                           "instruction": QUERY_INSTRUCTION})
    assert "instruction" not in seen[1][1]


def test_reply_order_follows_index():
    out = client(items((1, [0, 1]), (0, [1, 0]))).embed(["a", "b"], "document")
    np.testing.assert_allclose(out, [[1, 0], [0, 1]])


@pytest.mark.parametrize("reply", [
    items(), items((0, [1, 0]), (0, [0, 1])), items((0, [0, 0])), items((0, "abc")), {"error": "x"},
])
def test_bad_replies_are_upstream_errors(reply):
    with pytest.raises(UpstreamError):
        client(reply).embed(["a"], "document")


def test_http_failure_hides_key_and_text():
    with pytest.raises(UpstreamError) as caught:
        client({}, status=401).embed(["secret question"], "query")
    assert "test-key" not in str(caught.value) and "secret question" not in str(caught.value)


def test_not_configured():
    with pytest.raises(UpstreamError, match="not configured"):
        Param2Client(Settings(_env_file=None, event_api_url="", event_api_key="")).embed(["a"], "query")


def test_a_stalled_query_is_retried_once():
    calls = []

    def handle(request):
        calls.append(1)
        if len(calls) == 1:
            raise httpx.ReadTimeout("slow", request=request)
        return httpx.Response(200, json=items((0, [1, 0])))

    config = Settings(_env_file=None, event_api_url="https://example.test/v1/embeddings", event_api_key="test-key")
    Param2Client(config, transport=httpx.MockTransport(handle)).embed(["a"], "query")
    assert len(calls) == 2


def test_saved_example_needs_no_call(tmp_path):
    np.savez(tmp_path / "example_vectors.npz", texts=np.array(["ex"]), vectors=np.array([[1.0, 0.0]], np.float32),
             instruction=np.array(QUERY_INSTRUCTION))
    seen = []
    api = client(items((0, [0, 1])), seen, data_dir=tmp_path)
    np.testing.assert_allclose(api.embed(["ex"], "query"), [[1, 0]])
    assert seen == []
    api.embed(["other"], "query")
    api.embed(["ex"], "document")
    assert len(seen) == 2
