from app.features.search.followup import with_context

COTTON = "कापसावर गुलाबी बोंड अळी"


def test_referring_follow_up_keeps_the_whole_question():
    assert with_context("किती प्रमाण घ्यावे?", COTTON) == f"{COTTON} किती प्रमाण घ्यावे?"


def test_new_problem_keeps_only_the_crop():
    assert with_context("तण नियंत्रण", COTTON) == "कापसावर तण नियंत्रण"


def test_new_crop_or_long_question_or_no_history_stands_alone():
    assert with_context("कांदा थ्रिप्स", COTTON) == "कांदा थ्रिप्स"
    long = "one two three four five six seven eight"
    assert with_context(long, COTTON) == long
    assert with_context("dose?", None) == "dose?"
