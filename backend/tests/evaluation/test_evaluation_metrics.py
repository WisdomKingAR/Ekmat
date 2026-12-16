from app.features.evaluation import metrics
from app.features.evaluation.metrics import Outcome


def out(status, ids, correct, score=0.0):
    return Outcome(status, tuple(ids), frozenset(correct), score)


# Four queries: right first; right second; wrong; abstained (its ids must not count).
HAND = [
    out("answered", ["a", "b"], ["a"], 0.9),
    out("needs_question", ["x", "b"], ["b"], 0.7),
    out("answered", ["x", "y", "z", "c"], ["c"], 0.6),
    out("no_match", ["d"], ["d"], 0.2),
]


def test_hand_computed_metrics():
    assert metrics.share([o.hit(1) for o in HAND]) == 0.25
    assert metrics.share([o.hit(3) for o in HAND]) == 0.5
    assert metrics.coverage(HAND) == 0.75
    assert metrics.accuracy_when_answered(HAND) == 0.3333
    assert metrics.percentile([10, 20, 30, 40], 50) == 25.0


def test_nothing_to_measure_is_none():
    assert metrics.share([]) is None
    assert metrics.coverage([]) is None
    assert metrics.accuracy_when_answered([out("no_match", [], ["a"])]) is None
    assert metrics.percentile([], 95) is None
    assert metrics.quantile_grid([], 5) == []


def test_grid_holds_only_observed_values():
    values = [0.11, 0.42, 0.43, 0.9]
    grid = metrics.quantile_grid(values, 11)
    assert set(grid) <= set(values) and grid[0] == 0.11 and grid[-1] == 0.9


def test_choose_needs_half_coverage_then_accuracy_then_coverage():
    right, wrong = out("answered", ["a"], ["a"]), out("answered", ["b"], ["a"])
    none = out("no_match", [], ["a"])
    too_shy = (0.9, 0.5, [right, none, none, none])       # accuracy 1, coverage 0.25
    accurate = (0.6, 0.5, [right, right, none, none])     # accuracy 1, coverage 0.5
    wider = (0.5, 0.5, [right, right, right, none])       # accuracy 1, coverage 0.75
    loose = (0.1, 0.5, [right, right, right, wrong])      # accuracy 0.75
    assert metrics.choose([too_shy, accurate, wider, loose]) == (0.5, 0.5)
    assert metrics.choose([too_shy]) is None


def test_t_high_is_lowest_score_reaching_best_accuracy():
    outcomes = [out("answered", ["b"], ["a"], 0.5), out("answered", ["a"], ["a"], 0.7),
                out("answered", ["a"], ["a"], 0.9)]
    assert metrics.choose_t_high(outcomes, 0.4) == 0.7
