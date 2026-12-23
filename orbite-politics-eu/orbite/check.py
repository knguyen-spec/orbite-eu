"""Test a promise: does the sentence answer the five questions? Plain rules in English and French, no AI.

It reads the wording only. It cannot tell whether a promise is good, affordable or sincere.
"""
from __future__ import annotations

import re
import unicodedata

MONTHS = ("january|february|march|april|may|june|july|august|september|october|november|december|"
          "janvier|fevrier|mars|avril|mai|juin|juillet|aout|septembre|octobre|novembre|decembre")
FULL_DATE = rf"\b\d{{1,2}}(?:er|st|nd|rd|th)?\s+(?:{MONTHS})\b"
# Patterns run on lower-case text without accents, so the same ones work in Python and in the browser demo.
RULES = {
    "measure": r"\d",
    "date": rf"\b20[2-4]\d\b|{FULL_DATE}|\b(?:within|in|under|d'ici|sous|dans les|en)\s+(?:\w+\s+)?\d+\s*(?:first\s+|premiers\s+)?(?:days?|months?|years?|jours|mois|ans)\b|\b(?:first|premiers)\s+\d+\s*(?:days|jours)\b|\bcent\s+premiers\s+jours\b",
    "route": r"\b(?:law|bill|decree|referendum|ordinance|constitution\w*|treaty|loi|decret|ordonnances?|plfss|plf|traite|legislation)\b",
    "money": r"€|\b(?:euros?|billion|million|milliards?|millions?|bn|md|funded|financed|paid for|finance\w*|cout\w*|cost\w*|tax\w*|savings|economies)\b",
    "step": r"\b(?:first|start(?:ing)? (?:with|by)|begin\w*|from day one|d'abord|en premier|commencer\w*|des (?:le|la|les|mon|notre|\d))\b",
}
ASK = {
    "measure": "What number or rule will show that it is done?",
    "date": "By what date?",
    "route": "Does it need a law, a decree or a referendum?",
    "money": "What does it cost, and who pays?",
    "step": "What happens first, and who does it?",
}


def plain(text: str) -> str:
    s = unicodedata.normalize("NFKD", text.lower().replace("\u2019", "'"))
    return "".join(c for c in s if not unicodedata.combining(c))


def check(text: str) -> dict[str, str | None]:
    """For each question, the words that answer it, or None. A date alone does not count as a measure."""
    s = plain(text)
    out = {}
    for q, rx in RULES.items():
        m = re.search(rx, re.sub(rf"\b20[2-4]\d\b|{FULL_DATE}", " ", s) if q == "measure" else s)
        out[q] = m.group(0).strip() if m else None
    return out


def missing(text: str) -> list[str]:
    return [ASK[q] for q, found in check(text).items() if not found]
