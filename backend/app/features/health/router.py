from fastapi import APIRouter, Request

from app.core.errors import ok

router = APIRouter()


@router.api_route("/health", methods=["GET", "HEAD"])  # uptime monitors send HEAD
def health(request: Request):
    state = request.app.state
    thresholds = state.thresholds
    return ok({
        "status": "ok",
        "indexLoaded": state.corpus is not None,
        "thresholds": thresholds.source if thresholds else "untuned",
    })
