"""Chat follow ups. A short question that names no crop borrows context from the one before it.

Plain rules only: the two pieces of text are joined and Param 2 embeds the result.
"""

import re

from app.features.search.crops import crop_word, named_crops

MAX_WORDS = 7
# Words that point back to the earlier answer: the whole earlier question is then needed.
_REFERS = re.compile(
    r"\bdose\b|how much|how many|how often|\bwhen\b|\bit\b|\bthis\b|\bthat\b|another|other|"
    r"कितन|किती|मात्रा|प्रमाण|डोस|कधी|\bकब\b|कब |यासाठी|त्यासाठी|इसके|उसके|इसमें|आणखी|अजून|दुसर|दूसर|और कोई",
    re.IGNORECASE)


def with_context(query: str, previous: str | None) -> str:
    """The text to search for. Returns the query itself when no context applies."""
    # A bare crop name answers "which crop?": it joins the question that did not name one.
    if previous and len(query.split()) <= 2 and named_crops(query) and not named_crops(previous):
        return f"{query} {previous}"
    if not previous or named_crops(query) or len(query.split()) > MAX_WORDS:
        return query
    if _REFERS.search(query):
        return f"{previous} {query}"
    word = crop_word(previous)
    return f"{word} {query}" if word else query
