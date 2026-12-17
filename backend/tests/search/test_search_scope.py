import pytest
from conftest import FakeEmbedder, make_row, unit

from app.core.thresholds import Thresholds
from app.corpus.store import Corpus
from app.features.search.schemas import SearchRequest
from app.features.search.scope import out_of_scope
from app.features.search.service import SearchService


@pytest.mark.parametrize("query", [
    "How do I get a Kisan Credit Card?", "what is today's mandi price", "पीक विमा कसा काढायचा", "पीक विम्यासाठी अर्ज कसा करावा?", "फसल बीमे का पैसा",
    "ठिबकसाठी अनुदान किती", "पीएम किसान का हप्ता नहीं आया", "तूर बाजारभाव काय आहे", "सोलर पंप योजना",
])
def test_out_of_scope(query):
    assert out_of_scope(query)


@pytest.mark.parametrize("query", [
    "कापसासाठी खत नियोजन सांगा", "सोयाबीन बियाणे दर किती", "What should I spray against stem borer in soybean?",
    "गेहूं में खरपतवार कैसे रोकें", "टोमॅटोवरील रोगाचा प्रभाव कमी करा", "which variety is good for high yield",
])
def test_farming_questions_stay_in_scope(query):
    assert not out_of_scope(query)


def _service(build_index, rows, vectors, answers, **settings_changes):
    settings = build_index(rows, vectors, answers).model_copy(update=settings_changes)
    return SearchService(Corpus.load(settings.data_dir), FakeEmbedder({}), settings, None)


def test_scope_rule_gives_no_match(build_index):
    service = _service(build_index, [make_row(0)], [unit(1)], [unit(1)])
    limits = Thresholds(0.5, 0.9, 0.9, "manual")
    request = SearchRequest(query="crop loan for soybean")
    assert service.rank(unit(1), request, limits).status == "no_match"
    assert service.rank(unit(1), request, limits, scope_rule=False).status == "answered"


def test_margin_drops_rows_far_below_the_best(build_index):
    far = unit(0.6, 0.8)
    rows = [make_row(i, answer="spray neem") for i in range(3)]
    service = _service(build_index, rows, [unit(1), far, far], [unit(0, 0, 1), unit(0, 1), unit(0, 1)])
    request = SearchRequest(query="field question")
    wide = service.rank(unit(1), request, Thresholds(0.5, 0.9, 0.9, "manual"))
    near = service.rank(unit(1), request, Thresholds(0.5, 0.9, 0.9, "manual", margin=0.05))
    assert [g.size for g in wide.groups] == [2, 1]
    assert [g.representative.id for g in near.groups] == ["r0"]


def test_narrowing_needs_two_rows_in_both_top_groups(build_index):
    rows = [make_row(0, crop="Cotton"), make_row(1, crop="Soybean")]
    service = _service(build_index, rows, [unit(1), unit(1)], [unit(1), unit(0, 1)])
    data = service.rank(unit(1), SearchRequest(query="field question"), Thresholds(0.5, 0.9, 0.9, "manual"))
    assert data.status == "answered" and len(data.groups) == 2
