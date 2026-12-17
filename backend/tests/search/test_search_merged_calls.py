from conftest import FakeEmbedder, make_row, unit

from app.core.thresholds import load_thresholds
from app.corpus.store import Corpus
from app.features.search.schemas import SearchRequest
from app.features.search.service import SearchService


def _run(build_index, dup_count):
    settings = build_index([make_row(1, dup_count=dup_count)], [unit(1)], [unit(1)])
    settings = settings.model_copy(update={"min_group_size": 2})
    service = SearchService(Corpus.load(settings.data_dir), FakeEmbedder({"my question": unit(1)}),
                            settings, load_thresholds(settings.data_dir))
    return service.search(SearchRequest(query="my question"))


def test_answer_given_many_times_is_not_rejected_as_a_lone_row(build_index):
    data = _run(build_index, dup_count=40)
    assert data.status == "answered"
    assert data.groups[0].size == 1  # each duplicate still counted once


def test_answer_given_once_is_still_rejected(build_index):
    assert _run(build_index, dup_count=1).status == "no_match"


def test_weak_group_never_borrows_confidence_from_a_dropped_row(build_index):
    rows = [make_row(0, answer="alone"), make_row(1, answer="other"), make_row(2, answer="other")]
    weak = unit(0.55, 0.83516)
    settings = build_index(rows, [unit(1), weak, weak], [unit(0, 0, 1), unit(0, 1), unit(0, 1)])
    settings = settings.model_copy(update={"min_group_size": 2})
    service = SearchService(Corpus.load(settings.data_dir), FakeEmbedder({"my question": unit(1)}),
                            settings, load_thresholds(settings.data_dir))
    data = service.search(SearchRequest(query="my question"))
    assert data.confidence.level == "low" and data.confidence.score < 0.6
