"""Plain keyword rule, no model: an answer must be about the same kind of problem as the question.

A named pest or disease must appear in the stored question or answer. Otherwise a disease question
is not given an insect or weed answer, and so on.
"""

import re

_NAMED = {
    "thrips": r"thrip|थ्रिप्स|फुलकिड",
    "aphid": r"aphid|मावा|माहू",
    "whitefly": r"white ?fl|पांढरी माशी|सफेद मक्खी",
    "jassid": r"jassid|leaf ?hopper|तुडतुड|फुदका",
    "bollworm": r"boll ?worm|बोंड ?अळी|बोंडअळी|सुंडी",
    "borer": r"borer|खोड ?(?:अळी|कीड)|पोखरणार|तना छेदक|फल छेदक",
    "fruitfly": r"fruit ?fl|फळमाशी|फल मक्खी",
    "grub": r"white ?grub|हुमणी",
    "armyworm": r"army ?worm|लष्करी अळी",
    "wilt": r"wilt|मर रोग|उकठा|उबळ",
    "blight": r"blight|करपा|झुलसा",
    "mildew": r"mildew|भुरी",
    "redrot": r"red ?rot|लाल ?(?:सड|कूज)",
    "leafspot": r"leaf ?spot|पानावरील ठिपके|पत्ती धब्बा",
    "rust": r"\brust\b|तांबेरा|गेरुआ",
}
_KINDS = {
    "disease": r"fung|disease|रोग|बुरशी|फफूंद|wilt|blight|mildew|\brot\b|leaf ?spot|\brust\b|करपा|भुरी|तांबेरा|उकठा|झुलसा",
    "insect": r"insect|pest|कीड|किड|कीट|अळी|इल्ली|सुंडी|thrip|थ्रिप्स|aphid|मावा|white ?fl|पांढरी माशी|सफेद मक्खी|"
              r"jassid|तुडतुड|borer|worm|caterpillar|fruit ?fl|फळमाशी|हुमणी",
    "weed": r"weed|herbicide|तण|खरपतवार",
}
_NAMED_RX = {k: re.compile(v, re.IGNORECASE) for k, v in _NAMED.items()}
_KIND_RX = {k: re.compile(v, re.IGNORECASE) for k, v in _KINDS.items()}


def matching(query: str, texts: list[str]) -> list[int] | None:
    """Indexes of the texts (stored question plus answer) that fit the query's problem.

    None means the query names no problem, so nothing should be filtered.
    """
    named = [rx for rx in _NAMED_RX.values() if rx.search(query)]
    if named:
        return [i for i, t in enumerate(texts) if any(rx.search(t) for rx in named)]
    kinds = {k for k, rx in _KIND_RX.items() if rx.search(query)}
    if len(kinds) != 1:
        return None
    wanted = _KIND_RX[kinds.pop()]
    others = [rx for rx in _KIND_RX.values() if rx is not wanted]
    return [i for i, t in enumerate(texts) if wanted.search(t) or not any(rx.search(t) for rx in others)]
