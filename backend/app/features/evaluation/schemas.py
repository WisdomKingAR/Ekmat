"""API contract for GET /evaluation (frontend handbook section 5, E1). Change only with Tejas.

No field has a default: a file with a missing or extra key is rejected.
"""

from typing import Literal

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel

Lang = Literal["mr", "hi", "en"]


class Model(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, extra="forbid",
                              allow_inf_nan=False)


class LangResult(Model):
    lang: Lang
    n: int | None
    baseline_top1: float | None
    product_top1: float | None
    baseline_top3: float | None
    product_top3: float | None


class EvaluationSet(Model):
    id: str
    name: str
    size: int | None
    by_lang: list[LangResult]


class CurvePoint(Model):
    threshold: float
    coverage: float | None
    accuracy_when_answered: float | None


class Ablation(Model):
    name: str
    metric: str
    a: float | None
    b: float | None


class Failure(Model):
    query: str
    lang: Lang
    reason: str
    shown: str


class Scale(Model):
    rows_indexed: int | None
    total_rows_available: int | None
    vector_dim: int | None
    index_size_mb: float | None
    search_p50_ms: float | None
    search_p95_ms: float | None
    est_hours_to_embed_all: float | None


class Evaluation(Model):
    generated_at: str | None
    sets: list[EvaluationSet]
    curve: list[CurvePoint]
    ablations: list[Ablation]
    failures: list[Failure]
    scale: Scale
