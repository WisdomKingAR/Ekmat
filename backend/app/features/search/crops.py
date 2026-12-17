"""Plain keyword rule, no model: when a question names a crop, answers about other crops are left out."""

import re

_B = r"(?<![ऀ-ॿ])"  # start of a Devanagari word
_E = r"(?![ऀ-ॿ])"   # end of a Devanagari word

# (words a farmer may type, start of the crop names used in the data)
_CROPS = [
    (rf"cotton|{_B}(?:कापूस|कापस|कपास)", ("cotton",)),
    (rf"soy[a]? ?bean|{_B}सोयाबीन", ("soybean",)),
    (rf"onion|{_B}(?:कांदा|कांद्य|प्याज)", ("onion",)),
    (rf"tomato|{_B}(?:टोमॅटो|टोमाटो|टमाटर)", ("tomato",)),
    (rf"chill?i|{_B}(?:मिरच|मिर्च)", ("chilli",)),
    (rf"sugar ?cane|{_B}(?:ऊस{_E}|ऊसा|उसा|गन्ना|गन्ने)", ("sugarcane",)),
    (rf"chick ?pea|bengal ?gram|{_B}(?:हरभ|चना{_E}|चने{_E})", ("bengal gram", "bengalgram")),
    (rf"pigeon ?pea|red ?gram|\btur\b|arhar|{_B}(?:तूर|तुरी|अरहर)", ("pigeon pea",)),
    (rf"wheat|{_B}(?:गहू|गव्हा|गेहू)", ("wheat",)),
    (rf"maize|\bcorn\b|{_B}(?:मका{_E}|मक्या|मक्का|मक्के)", ("maize",)),
    (rf"mango|{_B}(?:आंबा|आंब्या|आम{_E})", ("mango",)),
    (rf"ground ?nut|peanut|{_B}(?:भुईमू|भुईमु|मूंगफली)", ("groundnut",)),
    (rf"brinjal|eggplant|{_B}(?:वांग|बैंगन)", ("brinjal",)),
    (rf"turmeric|{_B}(?:हळद|हल्दी)", ("turmeric",)),
    (rf"sorghum|jowar|{_B}ज्वार", ("sorghum",)),
    (rf"okra|bhindi|{_B}(?:भेंडी|भिंडी)", ("bhindi",)),
    (rf"pomegranate|{_B}(?:डाळिंब|अनार)", ("pomegranate",)),
    (rf"green ?gram|moong|{_B}(?:मूग|मूंग{_E})", ("green gram",)),
    (rf"black ?gram|urad|{_B}(?:उडीद|उड़द)", ("black gram",)),
    (rf"paddy|\brice\b|{_B}(?:भात{_E}|धान{_E})", ("paddy",)),
    (rf"banana|{_B}केळ", ("banana",)),
    (rf"orange|{_B}(?:संत्र|संतर)", ("orange",)),
    (rf"mosambi|sweet lime|{_B}मोसंब", ("mosambi",)),
    (rf"papaya|{_B}(?:पपई|पपीता)", ("papaya",)),
    (rf"water ?melon|{_B}(?:कलिंगड|टरबूज|तरबूज)", ("watermelon",)),
]
_PATTERNS = [(re.compile(words, re.IGNORECASE), names) for words, names in _CROPS]


def named_crops(query: str) -> tuple[str, ...]:
    """Data crop name prefixes for every crop the question names. Empty if none."""
    return tuple(name for pattern, names in _PATTERNS if pattern.search(query) for name in names)


def crop_word(query: str) -> str | None:
    """The word in the question that named the first crop found, as the farmer typed it."""
    for pattern, _ in _PATTERNS:
        found = pattern.search(query)
        if found:
            start = query.rfind(" ", 0, found.start()) + 1
            end = query.find(" ", found.end())
            return query[start: end if end >= 0 else len(query)]
    return None
