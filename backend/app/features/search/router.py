import logging

from fastapi import APIRouter, Depends, Request

from app.core.errors import AppError, ok
from app.core.rate_limit import rate_limited
from app.features.search.schemas import SearchRequest

router = APIRouter()
log = logging.getLogger("ekmat")


@router.post("/search", dependencies=[Depends(rate_limited)])
def search(body: SearchRequest, request: Request):
    service = request.app.state.search_service
    if service is None:
        raise AppError("SERVER_ERROR", "Search is not available: the index has not been built")
    try:
        data = service.search(body)
    except AppError:
        raise
    except Exception as exc:  # the server would otherwise log a traceback holding the query
        log.error("search failed: %s", type(exc).__name__)
        raise AppError("SERVER_ERROR", "Something went wrong") from None
    return ok(data.model_dump(by_alias=True))
