"""Plain maths for the evaluation. Every function returns None when there is nothing to measure.

An "outcome" is (status, ids, correct): the search status, the representative ids of the
shown groups in rank order, and the labelled correct row ids of that query.
"""

from dataclasses import dataclass

import numpy as np

MIN_COVERAGE = 0.5


@dataclass(frozen=True)
class Outcome:
    status: str
    ids: tuple[str, ...]
    correct: frozenset[str]
    score: float = 0.0

    @property
    def answered(self) -> bool:
        """needs_question counts as answered: its groups are on screen."""
        return self.status != "no_match"

    def hit(self, k: int) -> bool:
        return self.answered and hit(self.ids, self.correct, k)


def hit(ids, correct, k: int) -> bool:
    return any(i in correct for i in ids[:k])


def share(flags: list[bool]) -> float | None:
    return round(sum(flags) / len(flags), 4) if flags else None


def coverage(outcomes: list[Outcome]) -> float | None:
    return share([o.answered for o in outcomes])


def accuracy_when_answered(outcomes: list[Outcome]) -> float | None:
    return share([o.hit(1) for o in outcomes if o.answered])


def percentile(values: list[float], q: float) -> float | None:
    return round(float(np.percentile(values, q)), 3) if values else None


def quantile_grid(values: list[float], steps: int, lowest: float = 0.0) -> list[float]:
    """Evenly spaced quantiles from `lowest` to the maximum. Only observed values are returned."""
    if not values:
        return []
    picked = np.quantile(values, np.linspace(lowest, 1, steps), method="nearest")
    return sorted({float(v) for v in picked})


def choose(sweep: list[tuple]) -> tuple | None:
    """Pick the settings from (t_low, group, outcomes) or (t_low, group, outcomes, refusals) entries.

    With questions that should be refused, the share of right decisions over all of them comes first.

    Rule: coverage at least 0.5; then highest accuracy when answered; ties go to higher
    coverage, then higher top 3 accuracy, then the higher t_low (rejects more unseen junk),
    then the higher group threshold (mixes fewer different answers).
    """
    ranked = []
    for index, (t_low, group, outcomes, *rest) in enumerate(sweep):
        covered, accuracy = coverage(outcomes), accuracy_when_answered(outcomes)
        if covered is None or covered < MIN_COVERAGE or accuracy is None:
            continue
        top3 = share([o.hit(3) for o in outcomes if o.answered])
        refusals = rest[0] if rest else []
        right = 0.0
        if refusals:
            right = share([o.hit(1) for o in outcomes] + [not o.answered for o in refusals])
        ranked.append((right, accuracy, covered, top3, t_low, group, index))
    if not ranked:
        return None
    best = max(ranked)
    return best[4], best[5]


def choose_t_high(outcomes: list[Outcome], t_low: float) -> float:
    """t_high changes only the confidence label, so it is picked after t_low and group.

    Rule: the lowest observed score s such that the answered tune queries scoring at
    least s reach the highest top 1 accuracy seen at any s.
    """
    answered = [o for o in outcomes if o.answered]
    best_accuracy, best_score = -1.0, t_low
    for score in sorted({o.score for o in answered}):
        accuracy = sum(o.hit(1) for o in answered if o.score >= score) / sum(o.score >= score for o in answered)
        if accuracy > best_accuracy:
            best_accuracy, best_score = accuracy, score
    return max(best_score, t_low)
