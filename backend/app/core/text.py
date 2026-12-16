"""Plain rule based text helpers. No model. Never applied to the stored answer text."""

import re
import unicodedata

_ZERO_WIDTH = dict.fromkeys((0x200B, 0xFEFF))  # joiners stay: they change Marathi spelling
_DEVANAGARI = re.compile(r"[ऀ-ॿ]")
_MARATHI_HINTS = ("आहे", "आणि", "करावे", "करावी", "साठी", "पाहिजे", "मध्ये", "झाड", "पिकावर", "ळ")
_HINDI_HINTS = ("है", "हैं", "और", "करें", "के लिए", "में", "क्या", "कैसे", "फसल")


def clean(text: str) -> str:
    """Copy used for embedding, matching and duplicate checks only."""
    text = unicodedata.normalize("NFC", text).translate(_ZERO_WIDTH)
    return " ".join(text.split())


def slug(name: str) -> str:
    """'Water Management' -> 'WATER_MANAGEMENT'. Keeps Indic letters and their marks."""
    chars = [c if unicodedata.category(c)[0] in "LMN" else " " for c in clean(name)]
    return "_".join("".join(chars).split()).upper()


def detect_lang(text: str) -> str:
    """Rough: Latin script is 'en' (so romanised Hindi is mislabelled); Devanagari is 'mr' or 'hi'."""
    if len(_DEVANAGARI.findall(text)) < max(1, sum(c.isalpha() for c in text) // 3):
        return "en"
    marathi = sum(text.count(w) for w in _MARATHI_HINTS)
    hindi = sum(text.count(w) for w in _HINDI_HINTS)
    return "hi" if hindi > marathi else "mr"


_UNITS = {  # spellings of the same unit map to one token
    "ml": ("ml", "milliliter", "millilitre", "मिली", "मि.ली"),
    "l": ("l", "lit", "liter", "litre", "litres", "liters", "लिटर", "लीटर"),
    "g": ("g", "gm", "gms", "gram", "grams", "ग्रॅम", "ग्राम"),
    "kg": ("kg", "kgs", "kilo", "किलो"),
    "%": ("%",),
}
_UNIT_OF = {word: unit for unit, words in _UNITS.items() for word in words}
_UNIT_PATTERN = "|".join(re.escape(w) for w in sorted(_UNIT_OF, key=len, reverse=True))
_QUANTITY = re.compile(rf"(\d*\.?\d+)\s*(?:({_UNIT_PATTERN})(?![a-z]))?")


def numbers(text: str) -> tuple[str, ...]:
    """Quantities in order of appearance, as "number unit". Used to keep different doses apart.

    Order matters on purpose: "2 ml every 15 days" must not merge with "15 ml every 2 days".
    Doses written as words ("half a kilo") are not detected.
    """
    parts = []
    for c in text:
        if c.isdigit():
            parts.append(str(unicodedata.digit(c)))
        elif unicodedata.category(c) == "No":  # ½ ¼ ¾
            parts.append(f" {unicodedata.numeric(c)} ")
        else:
            parts.append(c)
    found = _QUANTITY.findall("".join(parts).lower())
    return tuple(f"{float(n):g} {_UNIT_OF.get(u, '')}".strip() for n, u in found)
