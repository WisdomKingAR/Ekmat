"""In memory sliding window, per client IP. One process only."""

import math
import threading
import time
from collections import deque

from fastapi import Request

from app.core.errors import AppError


class RateLimiter:
    def __init__(self, limit: int, window_s: float = 60.0, clock=time.monotonic):
        self.limit, self.window_s, self.clock = limit, window_s, clock
        self._hits: dict[str, deque[float]] = {}
        self._lock = threading.Lock()

    def check(self, key: str) -> None:
        now = self.clock()
        with self._lock:
            if len(self._hits) > 10_000:
                self._hits = {k: v for k, v in self._hits.items() if v and v[-1] > now - self.window_s}
            hits = self._hits.setdefault(key, deque())
            while hits and hits[0] <= now - self.window_s:
                hits.popleft()
            if len(hits) >= self.limit:
                wait = max(1, math.ceil(hits[0] + self.window_s - now))
                raise AppError("RATE_LIMITED", "Too many searches", {"retryAfterSeconds": wait})
            hits.append(now)


def rate_limited(request: Request) -> None:
    """FastAPI dependency."""
    ip = request.client.host if request.client else "unknown"
    if request.app.state.settings.trust_proxy:
        ip = request.headers.get("x-forwarded-for", ip).split(",")[0].strip()
    request.app.state.rate_limiter.check(ip)
    overall = getattr(request.app.state, "global_limiter", None)
    if overall:
        overall.check("*")
