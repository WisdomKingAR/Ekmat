"""API contract for POST /search (frontend handbook section 5). Change only with Tejas."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from pydantic.alias_generators import to_camel

Season = Literal["KHARIF", "RABI", "JAYAD"]
Attribute = Literal["cropId", "season", "queryType"]


class Model(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, extra="forbid")


class Profile(Model):
    district_id: str | None = None
    crop_id: str | None = None
    season: Season | None = None


class Narrowing(Model):
    attribute: Attribute
    value: str


class SearchRequest(Model):
    query: Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=500)]
    previous_query: Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)] | None = None
    ui_lang: Literal["mr", "hi", "en"] = "mr"
    profile: Profile = Field(default_factory=Profile)
    narrowing: list[Narrowing] = Field(default_factory=list, max_length=3)


class Confidence(Model):
    level: Literal["high", "medium", "low"]
    score: float


class Stats(Model):
    candidates: int
    latency_ms: int


class Representative(Model):
    id: str
    query_text: str
    answer_text: str
    query_lang: str
    answer_lang: str
    state: str
    district: str  # district id, e.g. "PUNE"
    crop: str
    query_type: str
    season: str | None
    year: int


class Group(Model):
    group_id: str
    rank: int
    size: int
    share: float
    year_first: int
    year_last: int
    stale: bool
    districts: list[str]  # display names
    representative: Representative


class QuestionOption(Model):
    value: str
    label_en: str
    count: int


class Question(Model):
    attribute: Attribute
    options: list[QuestionOption]


class SearchData(Model):
    query_id: str
    status: Literal["answered", "needs_question", "no_match"]
    confidence: Confidence
    profile_applied: Profile
    profile_relaxed: bool
    stats: Stats
    groups: list[Group]
    question: Question | None = None
    context_query: str | None = None  # the earlier question used for a chat follow up
