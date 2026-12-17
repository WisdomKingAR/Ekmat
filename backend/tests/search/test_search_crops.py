import pytest

from app.features.search.crops import named_crops


@pytest.mark.parametrize("query, expected", [
    ("कांद्यावरील थ्रिप्स साठी काय फवारावे", ("onion",)),
    ("How can I control thrips on onion?", ("onion",)),
    ("कापूस पाते गळ", ("cotton",)),
    ("सोयाबीन में पत्ते पीले पड़ रहे हैं", ("soybean",)),
    ("ऊस पिकाला खत", ("sugarcane",)),
    ("भुईमूग वरील मावा", ("groundnut",)),
])
def test_named(query, expected):
    assert named_crops(query) == expected


@pytest.mark.parametrize("query", ["पाऊस कधी पडेल", "फवारणी केली आहे, काय करावे", "रचना कशी असावी", "how to control aphids"])
def test_no_crop_in_ordinary_words(query):
    assert named_crops(query) == ()
