"""Greedy grouping of retrieved rows by answer similarity. Deterministic NumPy, no model."""

import numpy as np

from app.core.text import numbers


def greedy_groups(vectors: np.ndarray, answers: list[str], threshold: float,
                  number_guard: bool = True) -> list[list[int]]:
    """vectors: normalised, one per candidate, in score order (best first).

    Each candidate joins the first group whose seed it is at least `threshold` similar to,
    else it seeds a new group. With number_guard, it may only join a group whose seed answer
    holds exactly the same numbers, so answers with different doses never merge.
    Returns lists of candidate indices; each group's first index is its seed.
    """
    groups: list[list[int]] = []
    seed_numbers: list[tuple[str, ...]] = []
    for i in range(len(answers)):
        own = numbers(answers[i]) if number_guard else ()
        for group, seed_nums in zip(groups, seed_numbers):
            if number_guard and own != seed_nums:
                continue
            if float(vectors[group[0]] @ vectors[i]) >= threshold:
                group.append(i)
                break
        else:
            groups.append([i])
            seed_numbers.append(own)
    return groups


def representative(vectors: np.ndarray) -> int:
    """Index of the member closest to the group centre. Ties go to the earlier (better scored) one."""
    centre = vectors.mean(axis=0)
    return int(np.argmax(vectors @ centre))
