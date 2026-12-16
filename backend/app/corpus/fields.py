"""Row shape and the column names of the source file.

COLUMNS is ASSUMED (see docs/ASSUMPTIONS.md). Nobody has opened a real government
file yet. Ingest stops and prints the real header when these do not match.
"""

from dataclasses import dataclass

COLUMNS = {
    "state": "StateName",
    "district": "DistrictName",
    "crop": "Crop",
    "category": "Category",
    "query_type": "QueryType",
    "season": "Season",
    "question": "QueryText",
    "answer": "KccAns",
    "year": "year",
    "month": "month",
}
SEASONS = ("KHARIF", "RABI", "JAYAD")


@dataclass(frozen=True)
class Row:
    id: str
    state: str
    district: str  # display name, e.g. "Pune"
    crop: str
    category: str
    query_type: str
    season: str  # one of SEASONS, or "" when unknown
    question: str
    answer: str  # exactly as in the source file, never edited
    year: int  # latest year among merged duplicates
    year_first: int
    month: int  # 0 when unknown
    question_lang: str
    answer_lang: str
    dup_count: int = 1
