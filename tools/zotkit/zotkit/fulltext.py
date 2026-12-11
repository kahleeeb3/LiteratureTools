"""The full-text markdown file of a paper: written by pdf2md, kept locally, read by `zot text`.

The file starts with a front-matter block whose values are JSON, so it is valid YAML and also easy to parse here:

    ---
    citekey: "duives_2013_state"
    pages: 25
    warnings: []
    ---

Pages are marked with `<!-- page N -->` lines, where N is the PDF page (1-based).
"""
from __future__ import annotations

import json
import re

FENCE = "---"
PAGE_RE = re.compile(r"^<!-- page (\d+) -->$", re.M)


def parse(text: str) -> tuple[dict, str]:
    """Split a file into (front matter, body). Files without front matter give ({}, text)."""
    text = text.replace("\r\n", "\n")
    lines = text.split("\n")
    if not lines or lines[0] != FENCE or FENCE not in lines[1:]:
        return {}, text
    end = lines.index(FENCE, 1)
    meta = {}
    for line in lines[1:end]:
        k, sep, v = line.partition(":")
        if not sep or not k.strip() or k.lstrip().startswith("#"):
            continue
        v = v.strip()
        try:
            meta[k.strip()] = json.loads(v)
        except json.JSONDecodeError:
            meta[k.strip()] = v
    return meta, "\n".join(lines[end + 1:])


def dump(meta: dict, body: str) -> str:
    head = [FENCE, *(f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in meta.items()), FENCE]
    return "\n".join(head) + "\n" + body


def normalize_doi(doi) -> str:
    """Lowercase, without the https://doi.org/ or doi: prefix (docs/zotero-structure.md#secondary-doi)."""
    doi = (doi or "").strip().lower()
    doi = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", doi)
    doi = doi.rstrip(".,;:")
    # drop a closing bracket that isn't part of the DOI; keep balanced ones like 16(4)6 (same as pdf2md's meta.py)
    while doi and doi[-1] in ")]" and doi.count(doi[-1]) > doi.count("(" if doi[-1] == ")" else "["):
        doi = doi[:-1].rstrip(".,;:")
    return doi


def parse_pages(spec: str) -> tuple[int, int]:
    m = re.fullmatch(r"\s*(\d+)\s*(?:-\s*(\d+)\s*)?", spec or "")
    if not m:
        raise ValueError(f"bad page range {spec!r}; use e.g. 3 or 3-5")
    a = int(m.group(1))
    b = int(m.group(2) or a)
    if b < a:
        raise ValueError(f"bad page range {spec!r}: end before start")
    return a, b


def slice_pages(text: str, spec: str) -> str:
    """Keep the front matter and pages A..B (by `<!-- page N -->` markers)."""
    a, b = parse_pages(spec)
    meta, body = parse(text)
    marks = [(int(m.group(1)), m.start()) for m in PAGE_RE.finditer(body)]
    if not marks:
        raise ValueError("this file has no page markers")
    starts = [pos for n, pos in marks if a <= n <= b]
    if not starts:
        raise ValueError(f"no pages {a}-{b}; the file has pages {marks[0][0]}-{marks[-1][0]}")
    after = [pos for n, pos in marks if n > b]
    part = body[starts[0]: after[0] if after else len(body)].rstrip() + "\n"
    return dump(meta, part) if meta else part
