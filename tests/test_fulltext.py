import pytest

from zotkit import fulltext

DOC = """---
citekey: "duives_2013_state"
title: "State-of-the-art: crowd \\"motion\\""
pages: 3
warnings: ["no-doi"]
---
# State-of-the-art

<!-- page 1 -->

Intro text.

<!-- page 2 -->

## 2. Models

Body of page two.

<!-- page 3 -->

## References
"""


def test_parse_and_dump_round_trip():
    meta, body = fulltext.parse(DOC)
    assert meta == {"citekey": "duives_2013_state", "title": 'State-of-the-art: crowd "motion"',
                    "pages": 3, "warnings": ["no-doi"]}
    assert body.startswith("# State-of-the-art")
    assert fulltext.dump(meta, body) == DOC


def test_parse_without_front_matter():
    assert fulltext.parse("# Just text\n") == ({}, "# Just text\n")
    assert fulltext.parse("---\nno closing fence\n") == ({}, "---\nno closing fence\n")


def test_parse_handles_crlf_and_plain_values():
    meta, body = fulltext.parse("---\r\nyear: 2013\r\nnote: plain text\r\n---\r\nbody\r\n")
    assert meta == {"year": 2013, "note": "plain text"}
    assert body == "body\n"


def test_slice_pages():
    one = fulltext.slice_pages(DOC, "2")
    assert one.startswith("---\ncitekey:")
    assert "Body of page two." in one and "Intro text." not in one and "References" not in one
    two = fulltext.slice_pages(DOC, "2-3")
    assert "Body of page two." in two and "## References" in two
    with pytest.raises(ValueError, match="pages 1-3"):
        fulltext.slice_pages(DOC, "7")
    with pytest.raises(ValueError):
        fulltext.slice_pages(DOC, "3-1")


@pytest.mark.parametrize("raw, want", [
    ("https://doi.org/10.1016/J.TRC.2013.02.005", "10.1016/j.trc.2013.02.005"),
    ("doi: 10.2507/IJSIMM16(4)6.399.", "10.2507/ijsimm16(4)6.399"),
    ("", ""), (None, ""),
])
def test_normalize_doi(raw, want):
    assert fulltext.normalize_doi(raw) == want
