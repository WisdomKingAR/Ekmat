import numpy as np
import pytest

from app.core.text import clean
from app.core.thresholds import Thresholds, load_thresholds
from app.corpus.store import Corpus
from app.features.search.schemas import SearchRequest
from app.features.search.service import SearchService
from conftest import FakeEmbedder, make_row, unit

QUERY = "field question"  # names no crop, see test_named_crop_hides_other_crops
Q = unit(1)
A = unit(0, 0, 0, 1)  # answer meaning A
B = unit(0, 0, 0, 0, 1)  # answer meaning B


def qvec(k: int) -> np.ndarray:
    """Question vectors close to Q, slightly worse as k grows, so score order is row order."""
    return unit(1, 0.01 * k)


def make_service(build_index, rows, answer_vectors, thresholds="default", question_vectors=None, **changes):
    question_vectors = question_vectors or [qvec(i) for i in range(len(rows))]
    settings = build_index(rows, question_vectors, answer_vectors, thresholds)
    settings = settings.model_copy(update=changes)
    embedder = FakeEmbedder({QUERY: Q})
    service = SearchService(Corpus.load(settings.data_dir), embedder, settings, load_thresholds(settings.data_dir))
    return service, embedder


def two_groups(**b_changes):
    """Rows 0 to 3 share answer A, rows 4 and 5 share answer B."""
    rows = [make_row(i, answer="answer A") for i in range(4)]
    rows += [make_row(i, answer="answer B", **b_changes) for i in range(4, 6)]
    return rows, [A] * 4 + [B] * 2


def request(**kwargs) -> SearchRequest:
    return SearchRequest.model_validate({"query": QUERY, **kwargs})


# statuses

def test_answered_two_groups(build_index):
    rows, answers = two_groups(district="Nashik", year=2019, year_first=2015)
    service, embedder = make_service(build_index, rows, answers)
    data = service.search(request())

    assert data.status == "answered"
    assert data.question is None
    assert data.confidence.level == "high"  # score ~0.99 >= t_high, top share 4/6 >= 0.5
    assert data.confidence.score == pytest.approx(1.0, abs=0.01)
    assert data.stats.candidates == 6
    assert len(data.query_id) == 32
    assert [g.group_id for g in data.groups] == ["g1", "g2"]
    assert [g.rank for g in data.groups] == [1, 2]
    assert [g.size for g in data.groups] == [4, 2]
    assert [g.share for g in data.groups] == pytest.approx([4 / 6, 2 / 6])
    second = data.groups[1]
    assert (second.year_first, second.year_last, second.stale) == (2015, 2019, True)
    assert second.districts == ["Nashik"]
    rep = second.representative
    assert rep.district == "NASHIK" and rep.crop == "Soybean" and rep.season == "KHARIF"
    assert data.groups[0].stale is False
    assert embedder.calls == [([QUERY], "query")]


def test_needs_question_on_crop(build_index):
    rows, answers = two_groups(crop="Cotton")
    service, _ = make_service(build_index, rows, answers)
    data = service.search(request())

    assert data.status == "needs_question"
    assert data.confidence.level == "low"
    assert [g.size for g in data.groups] == [4, 2]  # groups still returned
    assert data.question.attribute == "cropId"
    options = [(o.value, o.label_en, o.count) for o in data.question.options]
    assert options == [("SOYBEAN", "Soybean", 4), ("COTTON", "Cotton", 2)]


def test_question_skips_attribute_fixed_by_profile(build_index):
    rows, answers = two_groups(season="RABI")
    service, _ = make_service(build_index, rows, answers)
    data = service.search(request(profile={"cropId": "SOYBEAN"}))

    assert data.status == "needs_question"
    assert data.question.attribute == "season"
    assert [(o.value, o.label_en) for o in data.question.options] == [("KHARIF", "Kharif"), ("RABI", "Rabi")]


def test_empty_attribute_values_are_ignored(build_index):
    rows, answers = two_groups(season="")
    service, _ = make_service(build_index, rows, answers)
    data = service.search(request())
    assert data.status == "answered"
    assert data.groups[1].representative.season is None


def test_weak_query_is_no_match(build_index):
    rows, answers = two_groups()
    service, embedder = make_service(build_index, rows, answers)
    embedder.table[QUERY] = unit(0, 0, 0, 0, 0, 0, 0, 1)  # orthogonal to every question
    data = service.search(request())

    assert data.status == "no_match"
    assert data.groups == [] and data.question is None
    assert data.confidence.level == "low"
    assert data.confidence.score == pytest.approx(0.0, abs=0.01)
    assert data.stats.candidates == 6


def test_no_group_big_enough_is_no_match(build_index):
    rows = [make_row(i) for i in range(4)]
    answers = [unit(*([0] * (i + 2) + [1])) for i in range(4)]  # four different answers
    service, _ = make_service(build_index, rows, answers)
    service.settings = service.settings.model_copy(update={"min_group_size": 2})
    data = service.search(request())
    assert data.status == "no_match" and data.groups == []


def test_missing_thresholds_is_no_match(build_index):
    rows, answers = two_groups()
    service, _ = make_service(build_index, rows, answers, thresholds=None)
    assert service.thresholds is None
    data = service.search(request())
    assert data.status == "no_match"
    assert data.confidence.level == "low"
    assert data.groups == []


def test_manual_thresholds_keep_confidence_low(build_index):
    rows, answers = two_groups()
    manual = {"t_low": 0.5, "t_high": 0.8, "group": 0.9, "source": "manual"}
    service, _ = make_service(build_index, rows, answers, thresholds=manual)
    data = service.search(request())
    assert data.status == "answered"
    assert data.confidence.level == "low"


def test_medium_confidence_when_score_below_t_high(build_index):
    rows, answers = two_groups()
    tuned_high = {"t_low": 0.5, "t_high": 0.999, "group": 0.9, "source": "evaluation"}
    service, embedder = make_service(build_index, rows, answers, thresholds=tuned_high)
    embedder.table[QUERY] = unit(1, 0.5)  # best score about 0.9
    data = service.search(request())
    assert data.status == "answered"
    assert data.confidence.level == "medium"


# profile and narrowing

def test_profile_relaxes_district_when_too_few(build_index):
    rows = [make_row(i, answer="answer A", district="Pune" if i < 2 else "Nashik") for i in range(12)]
    service, _ = make_service(build_index, rows, [A] * 12)
    data = service.search(request(profile={"districtId": "PUNE", "cropId": "SOYBEAN", "season": "KHARIF"}))

    assert data.profile_relaxed is True
    assert data.profile_applied.district_id is None
    assert data.profile_applied.crop_id == "SOYBEAN" and data.profile_applied.season == "KHARIF"
    assert data.stats.candidates == 12
    assert data.groups[0].districts == ["Nashik", "Pune"]


def test_profile_district_kept_when_enough(build_index):
    rows = [make_row(i, answer="answer A", district="Pune" if i < 10 else "Nashik") for i in range(12)]
    service, _ = make_service(build_index, rows, [A] * 12)
    data = service.search(request(profile={"districtId": "PUNE"}))

    assert data.profile_relaxed is False
    assert data.profile_applied.district_id == "PUNE"
    assert data.stats.candidates == 10
    assert data.groups[0].districts == ["Pune"]


def test_narrowing_filters_and_overrides_profile(build_index):
    rows, answers = two_groups(crop="Cotton")
    service, _ = make_service(build_index, rows, answers)
    data = service.search(request(profile={"cropId": "COTTON"}, narrowing=[{"attribute": "cropId", "value": "SOYBEAN"}]))

    assert data.status == "answered"
    assert data.stats.candidates == 4
    assert data.profile_applied.crop_id == "SOYBEAN"
    assert [g.size for g in data.groups] == [4]
    assert data.groups[0].representative.crop == "Soybean"


def test_query_type_narrowing_filters(build_index):
    rows, answers = two_groups(query_type="Water Management")
    service, _ = make_service(build_index, rows, answers)
    data = service.search(request(narrowing=[{"attribute": "queryType", "value": "WATER_MANAGEMENT"}]))
    assert data.stats.candidates == 2
    assert data.groups[0].representative.query_type == "Water Management"


def test_max_narrowing_steps_gives_no_match(build_index):
    rows, answers = two_groups(crop="Cotton")
    service, _ = make_service(build_index, rows, answers)
    steps = [{"attribute": "season", "value": "KHARIF"},
             {"attribute": "queryType", "value": "PLANT_PROTECTION"},
             {"attribute": "queryType", "value": "PLANT_PROTECTION"}]
    data = service.search(request(narrowing=steps))
    assert data.status == "no_match"
    assert data.groups == [] and data.question is None
    assert data.confidence.level == "low"


def test_fewer_steps_still_asks(build_index):
    rows, answers = two_groups(crop="Cotton")
    service, _ = make_service(build_index, rows, answers)
    data = service.search(request(narrowing=[{"attribute": "season", "value": "KHARIF"}]))
    assert data.status == "needs_question"
    assert data.question.attribute == "cropId"


# grouping

def dose_rows():
    texts = ["Spray 2 ml per litre", "फवारणी २ मिली प्रति लिटर", "Spray 5 ml per litre", "फवारणी ५ मिली प्रति लिटर"]
    return [make_row(i, answer=t) for i, t in enumerate(texts)], [A] * 4


def test_number_guard_keeps_doses_apart(build_index):
    rows, answers = dose_rows()
    service, _ = make_service(build_index, rows, answers)
    data = service.rank(Q, request())
    assert [g.size for g in data.groups] == [2, 2]
    assert {g.representative.id for g in data.groups} <= {"r0", "r1", "r2", "r3"}
    members = [{"r0", "r1"}, {"r2", "r3"}]
    assert data.groups[0].representative.id in members[0]  # Devanagari २ grouped with 2
    assert data.groups[1].representative.id in members[1]  # Devanagari ५ grouped with 5


def test_number_guard_off_merges(build_index):
    rows, answers = dose_rows()
    service, _ = make_service(build_index, rows, answers)
    data = service.rank(Q, request(), number_guard=False)
    assert [g.size for g in data.groups] == [4]


def test_representative_is_closest_to_centre(build_index):
    rows = [make_row(i) for i in range(3)]
    answers = [unit(0, 0, 0, 1, 0), unit(0, 0, 0, 1, 0.2), unit(0, 0, 0, 1, 0.4)]
    service, _ = make_service(build_index, rows, answers)
    data = service.rank(Q, request(), number_guard=False)
    assert data.groups[0].size == 3
    assert data.groups[0].representative.id == "r1"


def test_rows_below_t_low_are_not_grouped(build_index):
    rows, answers = two_groups()
    question_vectors = [qvec(i) for i in range(4)] + [unit(0, 0, 0, 0, 0, 0, 1)] * 2
    service, _ = make_service(build_index, rows, answers, question_vectors=question_vectors)
    data = service.search(request())
    assert data.stats.candidates == 6
    assert [g.size for g in data.groups] == [4]
    assert data.groups[0].share == 1.0


def test_answer_text_is_byte_identical(build_index):
    odd = "  फवारणी   करावी​  २ मिली\tप्रति  लिटर\n"
    rows = [make_row(i, answer=odd, question="  प्रश्न   एक ") for i in range(2)]
    service, _ = make_service(build_index, rows, [A] * 2)
    rep = service.search(request()).groups[0].representative
    assert rep.answer_text == odd
    assert rep.answer_text.encode("utf-8") == odd.encode("utf-8")
    assert rep.query_text == "  प्रश्न   एक "


def test_questions_fall_back_when_no_answer_vectors(build_index):
    rows = [make_row(i, answer="same") for i in range(3)]
    service, _ = make_service(build_index, rows, None)
    data = service.search(request())
    assert data.status == "answered" and data.groups[0].size == 3


# interface

def test_search_embeds_cleaned_query_once(build_index):
    rows, answers = two_groups()
    service, embedder = make_service(build_index, rows, answers)
    embedder.table[clean("पीक  रोग​ उपाय")] = Q
    service.search(SearchRequest(query="  पीक  रोग​ उपाय  "))
    assert embedder.calls == [(["पीक रोग उपाय"], "query")]


def test_rank_never_embeds_and_takes_thresholds(build_index):
    rows, answers = two_groups()
    service, embedder = make_service(build_index, rows, answers, thresholds=None)
    assert service.rank(Q, request()).status == "no_match"
    data = service.rank(Q, request(), thresholds=Thresholds(0.5, 0.8, 0.9, "evaluation"))
    assert data.status == "answered"
    assert embedder.calls == []


def test_wrong_vector_size_from_embedder_is_upstream_error(build_index):
    from app.core.errors import UpstreamError

    rows, answers = two_groups()
    service, embedder = make_service(build_index, rows, answers)
    embedder.table[QUERY] = np.ones(3, dtype=np.float32) / np.sqrt(3)
    with pytest.raises(UpstreamError):
        service.search(request())


def test_named_crop_hides_other_crops(build_index):
    rows, answers = two_groups(crop="Cotton")  # the first four rows are not cotton
    service, embedder = make_service(build_index, rows, answers)
    embedder.table["cotton field question"] = Q
    data = service.search(SearchRequest(query="cotton field question"))
    assert [g.representative.crop for g in data.groups] == ["Cotton"]
