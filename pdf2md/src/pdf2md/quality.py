"""Checks that flag a converted paper for a human (or Claude) to look at. Each warning is a short string."""
from __future__ import annotations

import re

LOW_TEXT = 30           # alphanumeric characters below which a page counts as (nearly) empty
MAX_LINE = 2000         # longer lines get truncated by Claude Code's Read tool
FORMULA_MISSING = "<!-- formula-not-decoded -->"

_ALNUM = re.compile(r"[A-Za-z0-9]")
_REFERENCES = re.compile(
    r"^#{1,6}\s*(?:[\dIVX]+\.?\s*)?(references|bibliography|literature cited|works cited|reference list)\b",
    re.I | re.M)


def check(pages: dict[int, str], body: str, *, glyphs: int, has_doi: bool) -> list[str]:
    warnings = []
    if not any(_ALNUM.search(t) for t in pages.values()):
        return ["empty"]
    if not has_doi:
        warnings.append("no-doi")
    low = [p for p, text in pages.items() if len(_ALNUM.findall(text)) < LOW_TEXT]
    if low:
        warnings.append(f"low-text-pages:{','.join(map(str, low))}")
    if glyphs:
        warnings.append(f"glyph-artifacts:{glyphs}")
    if n := body.count(FORMULA_MISSING):
        warnings.append(f"formulas-not-decoded:{n}")
    if not _REFERENCES.search(body):
        warnings.append("no-references-heading")
    if n := sum(len(line) > MAX_LINE for line in body.split("\n")):
        warnings.append(f"long-lines:{n}")
    return warnings
