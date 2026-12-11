"""Paper identity and provenance: DOI, title, sha256, and the front-matter block.

The front matter is YAML whose values are all JSON (strings quoted), so zotkit can parse it without a YAML library.
Keep this format in step with tools/zotkit/zotkit/fulltext.py.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path

FENCE = "---"

# A DOI is only trusted where it is labelled as the paper's own: never from link annotations (those point at cited works).
_DOI = r"10\.\d{4,9}/[^\s\"'<>\]]+"
# printed on the first page: "DOI: 10.…", "https://doi.org/10.…", IEEE's "Digital Object Identifier 10.…"
_MARKED_DOI = re.compile(r"(?:\bdoi\b\s*:?\s*|doi\.org/|digital object identifier\s*:?\s*)(" + _DOI + ")", re.I)
# XMP metadata fields (the PDF's own packet, but embedded images can carry other articles' packets)
_XMP_DOI = re.compile(rb"(?:<prism:doi>|prism:doi=\"|<pdfx:doi>|<crossmark:DOI>|<rdf:li>doi:|<dc:identifier>doi:)\s*"
                      rb"(10\.\d{4,9}/[^\s\"'<>)\]]+)", re.I)
_INFO_DOI = re.compile(rb"/doi\s*\((10\.\d{4,9}/[^\s\"'<>)]+)\)", re.I)  # Elsevier puts /doi in the Info dict


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def normalize_doi(doi: str | None) -> str:
    """Lowercase, no https://doi.org/ or doi: prefix, no trailing punctuation (docs/zotero-structure.md)."""
    doi = (doi or "").strip().lower()
    doi = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", doi)
    doi = doi.rstrip(".,;:")
    # drop a closing bracket that isn't part of the DOI, e.g. "(doi:10.1/x)"; keep balanced ones like 16(4)6
    while doi and doi[-1] in ")]" and doi.count(doi[-1]) > doi.count("(" if doi[-1] == ")" else "["):
        doi = doi[:-1].rstrip(".,;:")
    return doi


def doi_from_pdf_bytes(data: bytes) -> str:
    """DOI from XMP metadata fields or the Info dictionary, if they name exactly one (uncompressed metadata only)."""
    found = [m.group(1) for m in _XMP_DOI.finditer(data)] + [m.group(1) for m in _INFO_DOI.finditer(data)]
    dois = {normalize_doi(d.decode("latin-1")) for d in found} - {""}
    return dois.pop() if len(dois) == 1 else ""


def doi_from_text(text: str) -> str:
    """The DOI labelled as such in some text (use the first page). If several, the most frequent, then the first."""
    dois = [normalize_doi(m.group(1)) for m in _MARKED_DOI.finditer(text)]
    dois = [d for d in dois if d]
    return Counter(dois).most_common(1)[0][0] if dois else ""


def front_matter(meta: dict) -> str:
    lines = [FENCE, *(f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in meta.items()), FENCE]
    return "\n".join(lines) + "\n"


_BAD_TITLE = re.compile(r"(^microsoft word|\.(docx?|pdf|tex|dvi)$|^untitled$|^doi:|^\s*$)", re.I)


def usable_pdf_title(title: str | None) -> str:
    """The PDF's Info Title, unless it's a file name or placeholder."""
    title = (title or "").strip()
    return "" if _BAD_TITLE.search(title) or len(title) < 8 else title
