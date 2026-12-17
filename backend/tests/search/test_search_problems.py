import numpy as np

from app.features.search import problems

ROWS = ["white fly in soybean? पांढरी माशी नियंत्रण", "fungal disease in soybean? बुरशीनाशक फवारावे",
        "thrips on onion? थ्रिप्स", "weed control? तण नाशक"]


def matching(query, rows):
    mask = problems.matching(query, np.array([problems.tags(r) for r in rows], dtype=np.int64))
    return None if mask is None else list(np.flatnonzero(mask))


def test_disease_question_drops_insect_and_weed_rows():
    assert matching("white fungus on soyabean", ROWS) == [1]


def test_named_pest_must_appear():
    assert matching("कांद्यावरील थ्रिप्स", ROWS) == [2]


def test_no_problem_named_filters_nothing():
    assert matching("खत किती द्यावे", ROWS) is None
