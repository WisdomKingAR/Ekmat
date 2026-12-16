import pytest

from app.core.text import numbers


@pytest.mark.parametrize("a,b", [
    ("spray .5 ml", "spray 5 ml"), ("apply ½ kg", "apply ¼ kg"), ("2 ml per litre", "2 gm per litre"),
    ("2 ml every 15 days", "15 ml every 2 days"),
])
def test_different_doses_differ(a, b):
    assert numbers(a) != numbers(b)


def test_same_dose_in_two_scripts_matches():
    assert numbers("2.50 ml") == numbers("२.५ मिली")
