import pytest

from app.features.search.crops import named_crops


@pytest.mark.parametrize("query, expected", [
    ("कांद्यावरील थ्रिप्स साठी काय फवारावे", ("onion",)),
    ("How can I control thrips on onion?", ("onion",)),
    ("कापूस पाते गळ", ("cotton",)),
    ("सोयाबीन में पत्ते पीले पड़ रहे हैं", ("soybean", "soyabean")),
    ("ऊस पिकाला खत", ("sugarcane",)),
    ("भुईमूग वरील मावा", ("groundnut",)),
    ("अद्रक पिकाची पाने पिवळी पडत आहेत", ("ginger",)),
    ("आले पिकावरील करपा", ("ginger",)),
    ("तीळ पिकातील तण नियंत्रण", ("sesame",)),
    ("काकडीवरील भुरी", ("cucumber",)),
    ("कोथिंबीरीतील तण", ("coriander",)),
    ("बाजरा में खाद", ("pearl millet", "bajra")),
    ("झेंडूवरील अळी", ("marigold",)),
    ("पेरू बागेतील फळमाशी", ("guava",)),
    ("सीताफळावरील पिठ्या ढेकूण", ("custard apple",)),
    ("लहसुन में खरपतवार", ("garlic",)),
    ("How to control blight in potato?", ("potato",)),
])
def test_named(query, expected):
    assert named_crops(query) == expected


@pytest.mark.parametrize("query", ["पाऊस कधी पडेल", "फवारणी केली आहे, काय करावे", "रचना कशी असावी", "how to control aphids",
                                   "रोग आले आहे काय करावे", "पानावर अळ्या आल्या आहेत", "गुलाबी बोंड अळी",
                                   "पेरून एक महिना झाला", "गाजर गवत कसे काढावे", "धन्यवाद", "until the harvest"])
def test_no_crop_in_ordinary_words(query):
    assert named_crops(query) == ()


@pytest.mark.parametrize("query, expected", [
    ("kapsavar mava aala aahe", ("cotton",)),
    ("thrip on onian wat to spry", ("onion",)),
    ("soyabin pivle padle", ("soybean", "soyabean")),
])
def test_typed_in_english_letters(query, expected):
    assert named_crops(query) == expected


def test_bare_crop_reply_joins_the_question():
    from app.features.search.followup import with_context
    assert with_context("कापूस", "पाने पिवळी पडत आहेत") == "कापूस पाने पिवळी पडत आहेत"
    assert with_context("कापूस", "सोयाबीन पिवळे पडले") == "कापूस"
