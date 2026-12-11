import pytest

from pdf2md import quality
from pdf2md.render import (LINE_LIMIT, choose_title, clean, export_page, heading_level, move_abstract,
                           split_at_page_breaks, split_long, strip_line_numbers, tidy_first_page, unspace)


@pytest.mark.parametrize("text, want", [
    ("1 Introduction", 2), ("2. Methods", 2), ("2.1 Data", 3), ("2.1. Data", 3), ("3.2.1 Speed", 4),
    ("I. INTRODUCTION", 2), ("IV. RESULTS", 2), ("A. Related work", 3),
    ("1) ENVIRONMENTAL FACTORS", 4), ("B.1 Modeling at the microscopic scale", 3), ("C.2.1 Detail", 4), ("Abstract", 2), ("3D crowd models", 5), ("1990s research", 5),
    ("References", 5), ("Keywords", 2),
])
def test_heading_level(text, want):
    assert heading_level(text, 5) == want


def test_clean_fixes_headings_characters_and_glyphs():
    md = ("# Paper title\n\n## 2.1 Social force\n\nThe \ufb01rst \ufb02ow of pedes\u00adtrians\u00a0is GLYPH<c=3,font=/X>high."
          "\n\n<!-- image -->\n\n\n\nEnd.")
    out, glyphs = clean(md)
    assert glyphs == 1
    assert out == "## Paper title\n\n### 2.1 Social force\n\nThe first flow of pedestrians is high.\n\nEnd."


def test_split_long_keeps_short_lines_and_tables():
    assert split_long("short line.") == ["short line."]
    row = "| " + "x" * 3000 + " |"
    assert split_long(row) == [row]


def test_split_long_splits_at_sentences():
    sentence = "Pedestrians move toward the exit at a speed that depends on local density. "
    para = (sentence * 40).strip()
    lines = split_long(para)
    assert len(lines) > 1
    assert all(len(l) <= LINE_LIMIT for l in lines)
    assert " ".join(lines) == para
    assert all(l.endswith(".") for l in lines)


def test_split_long_hard_cuts_one_huge_sentence():
    para = ("word " * 900).strip()
    lines = split_long(para)
    assert all(len(l) <= LINE_LIMIT for l in lines)
    assert " ".join(lines) == para


def test_quality_check():
    pages = {1: "# Title\n\nPlenty of words on this page, more than thirty letters.", 2: "Fig. 1"}
    body = "\n\n".join(pages.values()) + "\n\n<!-- formula-not-decoded -->"
    w = quality.check(pages, body, glyphs=2, has_doi=False)
    assert w == ["no-doi", "low-text-pages:2", "glyph-artifacts:2", "formulas-not-decoded:1",
                 "no-references-heading"]
    ok = quality.check({1: "x" * 50}, "x" * 50 + "\n## 7. References\n", glyphs=0, has_doi=True)
    assert ok == []
    assert quality.check({1: "", 2: "  "}, "", glyphs=0, has_doi=True) == ["empty"]


def test_unspace():
    assert unspace("a b s t r a c t") == "Abstract"
    assert unspace("a r t i c l e i n f o") == "Article info"
    assert unspace("A B C") == "A B C"  # too short to be letter-spaced
    assert unspace("Social force") == "Social force"


PAGE1 = """Contents lists available at SciVerse ScienceDirect

## Transportation Research Part C

## State-of-the-art crowd motion simulation models

Dorine C. Duives, Winnie Daamen

## Article info

Keywords: Pedestrian

## 1. Introduction

Intro text.

Footnote.

## Abstract

Abstract text.

© 2013 Elsevier Ltd."""


def test_choose_title_prefers_pdf_title_then_longest():
    assert choose_title(PAGE1) == "State-of-the-art crowd motion simulation models"
    assert choose_title(PAGE1, "Transportation Research Part C") == "Transportation Research Part C"
    assert choose_title("## 1. Introduction\n\ntext", "From the PDF") == "From the PDF"
    assert choose_title("no headings") == ""


def test_tidy_first_page():
    out = tidy_first_page(PAGE1, "State-of-the-art crowd motion simulation models")
    assert out.split("\n\n") == [
        "Contents lists available at SciVerse ScienceDirect",
        "Transportation Research Part C",          # masthead heading -> plain text
        "Dorine C. Duives, Winnie Daamen",         # title heading dropped (the file starts with it)
        "## Article info", "Keywords: Pedestrian",
        "## Abstract", "Abstract text.", "© 2013 Elsevier Ltd.",   # moved before section 1
        "## 1. Introduction", "Intro text.", "Footnote.",
    ]


def test_move_abstract_leaves_correct_order_alone():
    md = "## Abstract\n\nText.\n\n## 1. Introduction\n\nMore."
    assert move_abstract(md) == md
    assert move_abstract("## 1. Introduction\n\nNo abstract here.") == "## 1. Introduction\n\nNo abstract here."


def test_one_cell_table_becomes_paragraph():
    cell = " ".join(["Motion  base  cases  X  ?"] * 400)
    out, _ = clean(f"Table 1 Results.\n\n| {cell} |\n| - |\n\nAfter.")
    lines = out.split("\n")
    assert lines[2].startswith("Table text (structure not recognised): Motion base cases X ?")
    assert not any(l.startswith("|") for l in lines)
    assert all(len(l) <= LINE_LIMIT for l in lines)
    assert lines[-1] == "After."


def test_strip_line_numbers_removes_margin_numbering_only():
    # a manuscript: every 5th line number lands in the text; real numbers (89, 22, Table 4) stay
    para = " ".join(f"line text {n} more text" for n in range(5, 125, 5))
    pages = {1: "Where 89 people were observed in Table 4.", 2: para, 3: "We classify 22 evacuation models."}
    out, n = strip_line_numbers(pages)
    assert n == 24
    assert out[1] == pages[1] and out[3] == pages[3]
    assert out[2].startswith("line text more text line text more text")


def test_strip_line_numbers_leaves_normal_papers_alone():
    pages = {1: "Speeds of 10 to 20 people per 5 m and 30 s gaps in 2015 and 2020.", 2: "Figure 2 shows 40 cases."}
    assert strip_line_numbers(pages) == (pages, 0)


def test_split_at_page_breaks_moves_continuation_to_its_page():
    from docling_core.types.doc import BoundingBox, DocItemLabel, DoclingDocument, ProvenanceItem, Size

    def prov(page, span):
        return ProvenanceItem(page_no=page, bbox=BoundingBox(l=0, t=10, r=100, b=0), charspan=span)

    doc = DoclingDocument(name="t")
    for p in (1, 2, 3):
        doc.add_page(page_no=p, size=Size(width=600, height=800))
    text = "Start of a paragraph that goes on to the next page and ends there."
    item = doc.add_text(label=DocItemLabel.TEXT, text=text, prov=prov(1, (0, 27)))
    item.prov.append(prov(2, (29, len(text) + 2)))  # spans can be a couple of characters off
    doc.add_text(label=DocItemLabel.TEXT, text="Next paragraph.", prov=prov(2, (0, 15)))
    assert export_page(doc, 2) == "Next paragraph."

    assert split_at_page_breaks(doc) == 1
    assert export_page(doc, 1) == "Start of a paragraph that goes"
    assert export_page(doc, 2) == "on to the next page and ends there.\n\nNext paragraph."
    assert export_page(doc, 3) == ""
