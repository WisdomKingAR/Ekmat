import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import Settings
from app.core.embed_client import Embedder, Param2Client
from app.core.errors import install_error_handlers
from app.core.rate_limit import RateLimiter
from app.core.thresholds import load_thresholds
from app.corpus.store import Corpus
from app.features.evaluation.router import router as evaluation_router
from app.features.health.router import router as health_router
from app.features.options.router import router as options_router
from app.features.search.router import router as search_router
from app.features.search.service import SearchService

API = "/api/v1"
log = logging.getLogger("ekmat")


def create_app(settings: Settings | None = None, embedder: Embedder | None = None) -> FastAPI:
    settings = settings or Settings()
    app = FastAPI(title="Ekmat API", version="0.1.0")
    install_error_handlers(app)
    app.add_middleware(CORSMiddleware, allow_origins=[settings.frontend_origin],
                       allow_methods=["GET", "POST"], allow_headers=["Content-Type"])

    # No index yet is a normal state. A damaged index is not: CorpusError stops startup.
    corpus = None
    if (settings.data_dir / "manifest.json").exists():
        corpus = Corpus.load(settings.data_dir)
    else:
        log.warning("no index in %s: search is unavailable", settings.data_dir)

    state = app.state
    state.settings = settings
    state.corpus = corpus
    state.thresholds = load_thresholds(settings.data_dir)
    state.rate_limiter = RateLimiter(settings.rate_limit_per_minute)
    state.global_limiter = RateLimiter(settings.global_rate_limit_per_minute)
    state.search_service = None
    if corpus is not None:
        state.search_service = SearchService(corpus, embedder or Param2Client(settings), settings, state.thresholds)

    for router in (health_router, options_router, search_router, evaluation_router):
        app.include_router(router, prefix=API)
    app.include_router(health_router)  # plain /health for the keep alive ping
    return app
