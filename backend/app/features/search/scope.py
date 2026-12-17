"""Plain keyword rule for questions Ekmat does not answer. No model.

PRD section 9 puts market prices and selling, schemes, subsidies, loans, insurance and land
records out of scope. Their scores overlap with farming questions, so similarity alone cannot
refuse them. The rule runs after the Param 2 call, beside it, never instead of it.
"""

import re

from app.core.text import clean

_OUT_OF_SCOPE = re.compile(
    r"\b(?:prices?|mandi|msp|minimum support|e-?nam|market (?:rate|price)|sell(?:ing)? (?:my|the|our)|"
    r"producer company|insurance|insurer|schemes?|subsid(?:y|ies)|yojana|pm[- ]?kisan|pm[- ]?kusum|"
    r"loans?|interest rate|credit card|7/12|satbara|e-?peek|land record)\b|"
    r"बाजार ?भाव|मंडी|हमीभाव|भाव काय|[चक]ा भाव|किंमत|कीमत|विमा|विम्य|बीमा|बीमे|(?<!नि)योजन|अनुदान|सब्सिडी|कर्ज|ऋण|लोन|"
    r"क्रेडिट कार्ड|पी\.? ?एम\.? ?किसान|किसान सन्मान|किसान सम्मान|सातबारा|७/१२|ई[- ]?पीक"
)


def out_of_scope(query: str) -> bool:
    return bool(_OUT_OF_SCOPE.search(clean(query).casefold()))
