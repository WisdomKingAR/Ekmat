"""The ONLY place in Ekmat that calls a model: Param 2 Embedding (event API).

Verified against the event API on 16 Dec 2026: OpenAI style /v1/embeddings, input may be a
list, 2048 normalised values per text, and the "instruction" field is honoured.
The model card says documents get no instruction.
"""

from pathlib import Path
from typing import Literal, Protocol

import httpx
import numpy as np

from app.core.config import Settings
from app.core.errors import UpstreamError

QUERY_INSTRUCTION = "Retrieve text based on user query."  # documents get no instruction
MODEL_NAME = "Param2-Embedding-1.4B"
API_MODEL = "param2-embedding"
Kind = Literal["query", "document"]
QUERY_TIMEOUTS_S = (5.0, 9.0)
SAVED_QUERIES_FILE = "example_vectors.npz"


class Embedder(Protocol):
    def embed(self, texts: list[str], kind: Kind) -> np.ndarray:
        """One L2 normalised float32 row per text, in order. Raises UpstreamError."""
        ...


def validate_vectors(vectors, expected_rows: int) -> np.ndarray:
    """Reject any reply that could silently become a wrong result, then L2 normalise."""
    try:
        array = np.asarray(vectors, dtype=np.float32)
    except (TypeError, ValueError):
        raise UpstreamError("Embedding reply was not a number array") from None
    if array.ndim != 2 or array.shape[0] != expected_rows or array.shape[1] == 0:
        raise UpstreamError("Embedding reply had the wrong shape")
    if not np.isfinite(array).all():
        raise UpstreamError("Embedding reply had non finite values")
    norms = np.linalg.norm(array, axis=1, keepdims=True)
    if (norms == 0).any():
        raise UpstreamError("Embedding reply had an empty vector")
    return array / norms


def _load_saved(path: Path) -> dict[str, np.ndarray]:
    """Query vectors of the example questions. Ignored if the instruction has changed since."""
    if not path.exists():
        return {}
    with np.load(path, allow_pickle=False) as data:
        if str(data["instruction"]) != QUERY_INSTRUCTION:
            return {}
        return {str(t): v for t, v in zip(data["texts"], data["vectors"])}


class Param2Client:
    def __init__(self, settings: Settings, transport: httpx.BaseTransport | None = None):
        self.settings = settings
        self._http = httpx.Client(timeout=settings.upstream_timeout_s, transport=transport)
        self._saved = _load_saved(settings.data_dir / SAVED_QUERIES_FILE)

    def build_request(self, texts: list[str], kind: Kind) -> dict:
        """Keyword arguments for httpx.Client.post."""
        url, key = self.settings.event_api_url.strip(), self.settings.event_api_key.get_secret_value().strip()
        if not url or not key:
            raise UpstreamError("Embedding API is not configured: set EVENT_API_URL and EVENT_API_KEY")
        body = {"model": API_MODEL, "input": texts}
        if kind == "query":
            body["instruction"] = QUERY_INSTRUCTION
        return {"url": url, "headers": {"Authorization": f"Bearer {key}"}, "json": body}

    def parse_response(self, body: dict) -> list[list[float]]:
        """Vectors in the order the texts were sent, using the reply's index field."""
        items = sorted(body["data"], key=lambda item: item["index"])
        if [item["index"] for item in items] != list(range(len(items))):
            raise UpstreamError("Embedding reply had missing or repeated items")
        return [item["embedding"] for item in items]

    def _post(self, batch: list[str], kind: Kind) -> httpx.Response:
        """A query gets a second try when the API stalls. Total stays under the frontend's 15 s."""
        request = self.build_request(batch, kind)
        if kind == "query" and len(batch) == 1:
            try:
                return self._http.post(**request, timeout=QUERY_TIMEOUTS_S[0])
            except httpx.TransportError:
                return self._http.post(**request, timeout=QUERY_TIMEOUTS_S[1])
        return self._http.post(**request)

    def embed(self, texts: list[str], kind: Kind) -> np.ndarray:
        if not texts:
            raise ValueError("embed needs at least one text")
        if kind == "query" and len(texts) == 1 and texts[0] in self._saved:
            return self._saved[texts[0]][None, :].copy()  # Param 2 output saved earlier, no call
        size = self.settings.embed_batch_size
        parts = []
        for start in range(0, len(texts), size):
            batch = texts[start : start + size]
            try:
                response = self._post(batch, kind)
                response.raise_for_status()
                vectors = self.parse_response(response.json())
            except UpstreamError:
                raise
            except (httpx.HTTPError, ValueError, KeyError, TypeError, IndexError):
                raise UpstreamError() from None  # drop the cause: it may hold the key or query
            except Exception:
                raise UpstreamError() from None
            parts.append(validate_vectors(vectors, len(batch)))
        if len({p.shape[1] for p in parts}) != 1:
            raise UpstreamError("Embedding reply changed vector size between batches")
        return np.vstack(parts)
