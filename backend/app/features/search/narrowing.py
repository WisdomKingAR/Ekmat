"""Profile and narrowing filters, and the Ask to Narrow rule. No model, plain counting."""

from collections import Counter

from app.core.text import slug
from app.corpus.fields import SEASONS, Row
from app.features.search.schemas import Question, QuestionOption, SearchRequest

ATTRIBUTES = ("cropId", "season", "queryType")  # order in which a question is considered
_FILTER_KEY = {"cropId": "crop_id", "season": "season", "queryType": "query_type_id"}


def _key_and_label(row: Row, attribute: str) -> tuple[str, str]:
    if attribute == "cropId":
        return slug(row.crop), row.crop
    if attribute == "season":
        return row.season, row.season.title()  # "KHARIF" -> "Kharif"
    return slug(row.query_type), row.query_type


def requested_filters(request: SearchRequest) -> dict[str, str | None]:
    """Profile values first, then narrowing items override the same attribute (last item wins)."""
    filters = {
        "district_id": request.profile.district_id or None,
        "crop_id": request.profile.crop_id or None,
        "season": request.profile.season or None,
        "query_type_id": None,
    }
    for item in request.narrowing:
        filters[_FILTER_KEY[item.attribute]] = item.value or None
    return filters


def applied_season(value: str | None) -> str | None:
    """Profile.season only accepts the three codes; anything else cannot be reported there."""
    return value if value in SEASONS else None


def fixed_attributes(filters: dict[str, str | None]) -> set[str]:
    return {attribute for attribute, key in _FILTER_KEY.items() if filters.get(key)}


def _most_common(rows: list[Row], attribute: str) -> str | None:
    counts = Counter(key for key, _ in (_key_and_label(r, attribute) for r in rows) if key)
    return counts.most_common(1)[0][0] if counts else None


def pick_question(first: list[Row], second: list[Row], fixed: set[str]) -> Question | None:
    """First attribute, in ATTRIBUTES order and not already fixed, on which the most common
    value of the top two groups differs. Options are the values present in both groups."""
    for attribute in ATTRIBUTES:
        if attribute in fixed:
            continue
        top_a, top_b = _most_common(first, attribute), _most_common(second, attribute)
        if top_a is None or top_b is None or top_a == top_b:
            continue
        counts: Counter[str] = Counter()
        labels: dict[str, str] = {}
        for row in first + second:
            key, label = _key_and_label(row, attribute)
            if key:
                counts[key] += 1
                labels.setdefault(key, label)
        options = [QuestionOption(value=key, label_en=labels[key], count=n)
                   for key, n in sorted(counts.items(), key=lambda kv: (-kv[1], labels[kv[0]]))]
        return Question(attribute=attribute, options=options)
    return None
