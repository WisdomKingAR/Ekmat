import pytest

from app.features.indexing.quality import blank_to_empty, rejection


@pytest.mark.parametrize("question,answer,query_type,expected", [
    ("INCOMPLETE CALL", "INCOMPLETE CALL", "NA", "no_answer"),
    ("leaf curl", "--", "Insect Management", "no_answer"),
    ("rain today", "heavy rain expected tomorrow", "Weather", "off_topic"),
    ("PM KISAN status", "visit the tehsil office", "NA", "off_topic"),
    ("status", "पी.एम.किसान योजनेचे स्टेटस", "NA", "off_topic"),
    ("aphids on chilli", "spray neem oil 30 ml per 15 litre", "Insect Management", None),
])
def test_rejection(question, answer, query_type, expected):
    assert rejection(question, answer, query_type) == expected


def test_placeholder_values_become_blank():
    assert blank_to_empty(" NA ") == "" and blank_to_empty("Others") == "" and blank_to_empty("Onion") == "Onion"


@pytest.mark.parametrize("answer", [
    "पपई खत नियोजन १२:६१:०० ५ किलो प्रति एकर", "युरियाचा दुसरा हप्ता ५० किलो द्यावा",
    "हवामान पाहून ३० मिली फवारणी करावी",
])
def test_farming_advice_is_not_mistaken_for_a_scheme(answer):
    assert rejection("fertilizer management", answer, "Nutrient Management") is None


def test_referral_without_advice_is_dropped():
    assert rejection("cotton", "विद्यापीठ परभणी ०२४५२ २२३ ००२ वर संपर्क साधा", "") == "referral_only"
