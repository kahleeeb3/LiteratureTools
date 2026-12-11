"""DoclingDocument → the markdown file: front matter, `<!-- page N -->` markers, real heading levels, no artifacts.

Rendering needs no GPU, so `pdf2md render` can rebuild every file from the saved Docling JSON.
"""
from __future__ import annotations

import inspect
import re
from pathlib import Path

from pdf2md import quality
from pdf2md.meta import front_matter

LINE_LIMIT = 1500  # Claude Code's Read tool truncates lines longer than 2000 characters
CHUNK = 1000       # target length of the lines a long paragraph is split into

_LIGATURES = str.maketrans({"ﬀ": "ff", "ﬁ": "fi", "ﬂ": "fl", "ﬃ": "ffi", "ﬄ": "ffl", "ﬅ": "st", "ﬆ": "st"})
_INVISIBLE = dict.fromkeys(map(ord, "\u00ad\u200b\u200c\u200d\u2060\ufeff"), None)
_SPACES = dict.fromkeys(map(ord, "\u00a0\u2002\u2003\u2007\u2009\u202f"), " ")
GLYPH_RE = re.compile(r"GLYPH<[^>]*>")

_HEADING = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
_NUMBERED = re.compile(r"^(\d{1,2}(?:\.\d{1,2}){0,4})\.?\s+\S")      # 2 Methods / 2.1. Data / 2.1.3 …
_ROMAN = re.compile(r"^(?=[IVX])X{0,3}(?:IX|IV|V?I{0,3})\.\s+\S")    # IEEE: I. INTRODUCTION
_LETTER = re.compile(r"^[A-Z]\.\s+\S")                               # IEEE: A. Related work
_LETTER_NUM = re.compile(r"^[A-Z]((?:\.\d{1,2})+)\.?\s+\S")            # B.1 Microscopic models
_PAREN = re.compile(r"^\d{1,2}\)\s+\S")                               # IEEE: 1) Environmental factors
_SPACED = re.compile(r"^(?:[A-Za-z] ){3,}[A-Za-z]$")                 # Elsevier: a b s t r a c t
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[\"'(\[]?[A-Z0-9])")
# headings that open a paper's content: the title and masthead come before them
FRONT = {"abstract", "article info", "keywords", "key words", "highlights", "graphical abstract", "summary",
         "introduction", "background", "index terms"}


def norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def unspace(text: str) -> str:
    """`a b s t r a c t` → `Abstract`, `a r t i c l e i n f o` → `Article info`."""
    if not _SPACED.match(text):
        return text
    joined = text.replace(" ", "").lower()
    return {"articleinfo": "Article info"}.get(joined, joined.capitalize())


def is_numbered(text: str) -> bool:
    return bool(_NUMBERED.match(text) or _ROMAN.match(text))


def opens_content(text: str) -> bool:
    """True for a heading that starts the paper's content (numbered section, Abstract, Keywords, …)."""
    return is_numbered(text) or re.sub(r"[^a-z ]", "", text.lower()).strip() in FRONT


def heading_level(text: str, level: int) -> int:
    """Heading level from the section number, if there is one (`2.1` → 3); else keep `level`."""
    if m := _NUMBERED.match(text):
        return min(2 + m.group(1).count("."), 6)
    if _ROMAN.match(text):
        return 2
    if m := _LETTER_NUM.match(text):
        return min(2 + m.group(1).count("."), 6)
    if _LETTER.match(text):
        return 3
    if _PAREN.match(text):
        return 4
    if opens_content(text):
        return 2
    return level


def split_long(line: str) -> list[str]:
    """Split a paragraph longer than LINE_LIMIT into lines at sentence ends (same paragraph in markdown)."""
    if len(line) <= LINE_LIMIT or line.lstrip().startswith("|"):
        return [line]
    lines, cur = [], ""
    for sentence in _SENTENCE_END.split(line):
        if cur and len(cur) + 1 + len(sentence) > CHUNK:
            lines.append(cur)
            cur = sentence
        else:
            cur = f"{cur} {sentence}" if cur else sentence
    if cur:
        lines.append(cur)
    out = []
    for piece in lines:  # a single "sentence" can still be too long (e.g. a run-on list): cut at a space
        while len(piece) > LINE_LIMIT:
            cut = piece.rfind(" ", 0, CHUNK)
            cut = cut if cut > 0 else CHUNK
            out.append(piece[:cut])
            piece = piece[cut:].lstrip()
        out.append(piece)
    return out


UNSTRUCTURED_TABLE = "Table text (structure not recognised):"


def unwrap_one_cell_tables(lines: list[str]) -> list[str]:
    """A table Docling couldn't structure comes out as one huge cell: make it a paragraph (that can be split)."""
    out, skip_rule = [], False
    for line in lines:
        if skip_rule and re.fullmatch(r"\|\s*:?-+:?\s*\|", line.strip()):
            skip_rule = False
            continue
        skip_rule = False
        if line.startswith("|") and len(line) > LINE_LIMIT and line.strip().count("|") == 2:
            out.append(f"{UNSTRUCTURED_TABLE} " + " ".join(line.strip().strip("|").split()))
            skip_rule = True
            continue
        out.append(line)
    return out


def clean(md: str) -> tuple[str, int]:
    """Fix characters, heading levels and over-long lines in one page of markdown. Returns (text, glyphs removed)."""
    md, glyphs = GLYPH_RE.subn("", md)
    md = md.translate(_LIGATURES).translate(_INVISIBLE).translate(_SPACES)
    md = md.replace("<!-- image -->", "")
    out = []
    for line in unwrap_one_cell_tables([l.rstrip() for l in md.split("\n")]):
        if m := _HEADING.match(line):
            hashes, text = m.groups()
            text = unspace(text)
            out.append("#" * heading_level(text, max(len(hashes), 2)) + " " + text)  # one H1: the title
        else:
            out.extend(split_long(line))
    md = re.sub(r"\n{3,}", "\n\n", "\n".join(out))
    return md.strip(), glyphs


def export_page(doc, page_no: int) -> str:
    """Docling's markdown for one page, without image placeholders or escaped underscores."""
    from docling_core.types.doc import ImageRefMode

    want = {"page_no": page_no, "image_mode": ImageRefMode.PLACEHOLDER, "image_placeholder": "",
            "escape_underscores": False, "escape_html": False, "compact_tables": True}
    accepted = inspect.signature(doc.export_to_markdown).parameters
    return doc.export_to_markdown(**{k: v for k, v in want.items() if k in accepted})


def doc_title(doc) -> str:
    from docling_core.types.doc import DocItemLabel

    for item in doc.texts:
        if item.label == DocItemLabel.TITLE and item.text.strip():
            return " ".join(item.text.split())
    return ""


def choose_title(first_page: str, pdf_title: str = "") -> str:
    """The paper's title: a heading on page 1 before the content starts.

    Docling often labels the journal name ("Transportation Research Part C") as the title, so prefer the
    candidate that matches the PDF's own Title, else the longest one.
    """
    candidates = []
    for line in first_page.split("\n"):
        if m := _HEADING.match(line):
            if opens_content(m.group(2)):
                break
            candidates.append(m.group(2))
    if pdf_title:
        for c in candidates:
            if norm(c) == norm(pdf_title):
                return c
    return max(candidates, key=len) if candidates else pdf_title


def move_abstract(md: str) -> str:
    """Put an Abstract that Docling read after the first numbered section back before it."""
    lines = md.split("\n")
    heads = [(i, _HEADING.match(l).group(2)) for i, l in enumerate(lines) if _HEADING.match(l)]
    first_numbered = next((i for i, t in heads if is_numbered(t)), None)
    abstract = next((i for i, t in heads if t.lower() == "abstract"), None)
    if first_numbered is None or abstract is None or abstract < first_numbered:
        return md
    end = next((i for i, _ in heads if i > abstract), len(lines))
    block = lines[abstract:end]
    rest = lines[:abstract] + lines[end:]
    return "\n".join(rest[:first_numbered] + block + [""] + rest[first_numbered:])


def tidy_first_page(md: str, title: str) -> str:
    """Page 1: drop the title heading (the file starts with it), turn masthead headings (journal name, …)
    into plain text, and put the abstract before the first section."""
    out, front, dropped = [], True, False
    for line in md.split("\n"):
        m = _HEADING.match(line)
        if m and front:
            text = m.group(2)
            if opens_content(text):
                front = False
                out.append(line)
            elif not dropped and title and norm(text) == norm(title):
                dropped = True
            else:
                out.append(text)
            continue
        out.append(line)
    md = move_abstract("\n".join(out))
    return re.sub(r"\n{3,}", "\n\n", md).strip()


_LONE_NUMBER = re.compile(r"(?<!\S)(\d{1,4})(?!\S)")
# (allowed steps between consecutive line numbers, shortest run that counts): every 5th line, or every line
_NUMBERING = [(lambda v: v % 5 == 0, range(5, 26), 12), (lambda v: True, range(1, 4), 30)]


def find_line_numbers(pages: dict[int, str]) -> set[tuple[int, int, int, int]]:
    """Margin line numbers of a manuscript (135 … 140 … 145) that Docling put into the text.

    They form a long increasing run of lone numbers in reading order, which real quantities don't.
    Returns (page, line index, start, end) of each one.
    """
    found = set()
    for keep, steps, shortest in _NUMBERING:
        occ = []
        for p, md in pages.items():
            for i, line in enumerate(md.split("\n")):
                if line.startswith(("|", "$$", "<!--")):
                    continue
                for m in _LONE_NUMBER.finditer(line):
                    v = int(m.group(1))
                    if v and keep(v):
                        occ.append((p, i, m.start(1), m.end(1), v))
        best, prev = [1] * len(occ), [-1] * len(occ)
        for j in range(len(occ)):
            for i in range(max(0, j - 80), j):
                if occ[j][4] - occ[i][4] in steps and best[i] + 1 > best[j]:
                    best[j], prev[j] = best[i] + 1, i
        if not occ:
            continue
        k = max(range(len(occ)), key=best.__getitem__)
        if best[k] < shortest:
            continue
        while k != -1:
            found.add(occ[k][:4])
            k = prev[k]
    return found


def strip_line_numbers(pages: dict[int, str]) -> tuple[dict[int, str], int]:
    spans = find_line_numbers(pages)
    if not spans:
        return pages, 0
    out = {}
    for p, md in pages.items():
        lines = md.split("\n")
        for _, i, a, b in sorted((s for s in spans if s[0] == p), key=lambda s: (s[1], -s[2])):
            line = lines[i]
            lines[i] = (line[:a].rstrip() + " " + line[b:].lstrip()).strip()
        md = "\n".join(l for l in lines if l.strip() or not l)
        out[p] = re.sub(r"\n{3,}", "\n\n", md).strip()
    return out, len(spans)


def _word_break(text: str, i: int, reach: int = 20) -> int:
    """The space nearest to index i (Docling's character spans can be a few characters off)."""
    for d in range(reach + 1):
        for j in (i - d, i + d):
            if 0 < j < len(text) and text[j] == " ":
                return j
    return i


def split_at_page_breaks(doc) -> int:
    """Split paragraphs that run over a page break, so each page marker sits where the PDF's page starts.

    Docling merges such a paragraph into one item, which is exported on its first page; on a page that is one long
    continuation that moves the whole page to the page before. The item's provenance gives each page's character span.
    Returns the number of paragraphs split.
    """
    from docling_core.types.doc import DocItemLabel, TextItem

    split = 0
    for item in list(doc.texts):
        if type(item) is not TextItem or item.label != DocItemLabel.TEXT or len({p.page_no for p in item.prov}) < 2:
            continue
        parts: list[list] = []  # provenance entries grouped by page, in reading order
        for prov in item.prov:
            if parts and parts[-1][0].page_no == prov.page_no:
                parts[-1].append(prov)
            else:
                parts.append([prov])
        text, cuts = item.text, [0]
        for group in parts[1:]:
            cut = _word_break(item.text, group[0].charspan[0])
            if not cuts[-1] < cut < len(text):
                break
            cuts.append(cut)
        else:
            pieces = [text[a:b].strip() for a, b in zip(cuts, cuts[1:] + [len(text)])]
            if not all(pieces):
                continue
            item.text = item.orig = pieces[0]
            item.prov = parts[0]
            prev = item
            for group, piece in zip(parts[1:], pieces[1:]):
                prev = doc.insert_text(sibling=prev, label=DocItemLabel.TEXT, text=piece, prov=group[0],
                                       content_layer=item.content_layer, formatting=item.formatting,
                                       hyperlink=item.hyperlink)
                prev.prov = group
            split += 1
    return split


def render(doc, rec: dict) -> tuple[str, list[str]]:
    """The whole markdown file for one converted PDF, and its warnings. `rec` is its manifest record."""
    split_at_page_breaks(doc)
    pages, glyphs = {}, 0
    for p in range(1, rec["pages"] + 1):
        pages[p], n = clean(export_page(doc, p))
        glyphs += n
    pages, line_numbers = strip_line_numbers(pages)
    title = choose_title(pages.get(1, ""), rec.get("pdf_title", "")) or doc_title(doc)
    if 1 in pages:
        pages[1] = tidy_first_page(pages[1], title)
    body = "\n\n".join(f"<!-- page {p} -->" + (f"\n\n{md}" if md else "") for p, md in pages.items())
    if title:
        body = f"# {title}\n\n{body}"

    warnings = list(rec.get("conversion_warnings", [])) + quality.check(
        pages, body, glyphs=glyphs, has_doi=bool(rec.get("doi")))
    if line_numbers:
        warnings.append(f"line-numbers-removed:{line_numbers}")
    meta = {
        "citekey": rec["stem"],
        "doi": rec.get("doi"),
        "title": title,
        "pages": rec["pages"],
        "source_pdf": Path(rec["source"]).name,
        "source_sha256": rec["sha256"],
        "converter": f"{rec['converter']} (formulas={rec['formulas']}, ocr={rec['ocr']})",
        "converted": rec["converted"],
        "warnings": warnings,
    }
    meta = {k: v for k, v in meta.items() if v not in (None, "")}
    return front_matter(meta) + body + "\n", warnings


def write_markdown(doc, rec: dict, out_dir: Path) -> list[str]:
    text, warnings = render(doc, rec)
    (out_dir / f"{rec['stem']}.md").write_text(text, encoding="utf-8", newline="\n")
    return warnings
