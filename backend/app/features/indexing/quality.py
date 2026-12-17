"""Plain rules for what enters the index. No model. Every dropped row is counted in the report.

PRD section 9 puts market prices, schemes and loans out of scope. Old weather
forecasts are dropped because they are wrong by the time anyone reads them.
"""

import re

from app.core.text import clean

BLANK_VALUES = {"", "na", "na (not applicable)", "other", "others", "--"}
_PLACEHOLDERS = ("incomplete call", "irrelevant call", "other state call", "test call", "blank call", "wrong call")
_OFF_TOPIC_TYPES = {"weather", "weather problems", "market information", "government schemes", "crop insurance",
                    "credit", "loan"}
# Matched against the question only. In answers these words also occur inside real advice
# (हवामान = weather conditions, हप्ता = split fertiliser dose).
_OFF_TOPIC_QUESTION = re.compile(
    r"weather|rain forecast|हवामान अंदाज|market rate|market price|bajar ?bhav|बाजार ?भाव|pm[ -]?kisan|p\.m\.? ?kisan|"
    r"किसान सन्मान|yoj[a]?na|(?<!नि)योजन|scheme|subsidy|अनुदान|insurance|विमा|\bloan\b|कर्ज|installment|credit card")
# Unmistakably about a scheme wherever they appear. (?<!नि) keeps नियोजन (planning).
_OFF_TOPIC_ANSWER = re.compile(r"pm[ -]?kisan|p\.m\.? ?kisan|पी\.? ?एम\.? ?किसान|किसान सन्मान|(?<!नि)योजन|पिक विमा|क्रेडिट कार्ड")
_REFERRAL = re.compile(r"टोल ?फ्री|संपर्क|कार्यालय|toll ?free|contact|०२४|०२०|0\d{2,4}[- ]?\d{5,}|1800")
_DOSE = re.compile(r"मिली|मि\.ली|ग्रॅम|ग्राम|किलो|लिटर|\bml\b|\bkg\b|\bgm?\b|%")
MAX_ANSWER_CHARS = 2000  # longer ones are pasted articles, and risk the model's input limit

def blank_to_empty(value: str) -> str:
    value = value.strip()
    return "" if value.casefold() in BLANK_VALUES else value


def rejection(question: str, answer: str, query_type: str) -> str | None:
    """'no_answer', 'off_topic', 'referral_only', 'too_long' or None to keep the row."""
    q, a = clean(question).casefold(), clean(answer).casefold()
    if len(a) < 4 or a in BLANK_VALUES or any(a.startswith(p) for p in _PLACEHOLDERS) or q.startswith(_PLACEHOLDERS):
        return "no_answer"
    if query_type.strip().casefold() in _OFF_TOPIC_TYPES or _OFF_TOPIC_QUESTION.search(q) or _OFF_TOPIC_ANSWER.search(a):
        return "off_topic"
    if len(a) < 250 and _REFERRAL.search(a) and not _DOSE.search(a):
        return "referral_only"
    if len(a) > MAX_ANSWER_CHARS:
        return "too_long"
    return None
