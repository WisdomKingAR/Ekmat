from fastapi import APIRouter, Request

from app.core.errors import ok
from app.features.options.service import build_options

router = APIRouter()


@router.get("/options")
def options(request: Request):
    return ok(build_options(request.app.state.corpus))
