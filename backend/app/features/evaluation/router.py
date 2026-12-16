from fastapi import APIRouter, Request

from app.core.errors import ok
from app.features.evaluation.service import load_report

router = APIRouter()


@router.get("/evaluation")
def evaluation(request: Request):
    return ok(load_report(request.app.state.settings.data_dir))
