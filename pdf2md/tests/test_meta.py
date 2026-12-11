import pytest

from pdf2md import meta
from pdf2md.convert import ocr_plan


@pytest.mark.parametrize("raw, want", [
    ("https://doi.org/10.1016/J.TRC.2013.02.005.", "10.1016/j.trc.2013.02.005"),
    ("doi:10.3141/2604-14", "10.3141/2604-14"),
    ("10.2507/IJSIMM16(4)6.399", "10.2507/ijsimm16(4)6.399"),
    ("10.1007/BF03322586)", "10.1007/bf03322586"),
    ("", ""), (None, ""),
])
def test_normalize_doi(raw, want):
    assert meta.normalize_doi(raw) == want


def test_doi_from_pdf_bytes_xmp_and_info():
    xmp = (b"<x:xmpmeta><dc:identifier><rdf:Bag><rdf:li>doi:10.1080/01441647.2017.1396265</rdf:li>"
           b"</rdf:Bag></dc:identifier><prism:doi>10.1080/01441647.2017.1396265</prism:doi>")
    assert meta.doi_from_pdf_bytes(b"%PDF-1.5 ... " + xmp) == "10.1080/01441647.2017.1396265"
    assert meta.doi_from_pdf_bytes(b"<< /Title (x) /doi (10.1016/j.ssci.2012.03.015) >>") == \
        "10.1016/j.ssci.2012.03.015"
    assert meta.doi_from_pdf_bytes(b"%PDF-1.4 nothing here") == ""


def test_doi_from_pdf_bytes_ignores_links_and_conflicts():
    links = b"/A << /S /URI /URI (https://doi.org/10.1016/j.trc.2017.10.024) >> /URI (http://dx.doi.org/10.1/x)"
    assert meta.doi_from_pdf_bytes(links) == ""
    two = b"<prism:doi>10.1080/23311916.2018.1423743</prism:doi> <pdfx:doi>10.1080/23311983.2016.1275090</pdfx:doi>"
    assert meta.doi_from_pdf_bytes(two) == ""  # embedded images carrying other articles' XMP


def test_doi_from_text_only_labelled_dois():
    text = ("Funded by grant 10.5555/fake-bare-number. Transportation Research Part C 31 (2013)\n"
            "http://dx.doi.org/10.1016/j.trc.2013.02.005")
    assert meta.doi_from_text(text) == "10.1016/j.trc.2013.02.005"
    assert meta.doi_from_text("Digital Object Identifier 10.1109/ACCESS.2025.3602471\nModeling") == \
        "10.1109/access.2025.3602471"
    assert meta.doi_from_text("DOI: 10.1080/23311916.2018.1506304 To link to this article: "
                              "https://doi.org/10.1080/23311916.2018.1506304") == "10.1080/23311916.2018.1506304"
    assert meta.doi_from_text("IEEE Access, 10.1109/ACCESS.2025.3602471") == ""  # unlabelled: could be a citation
    assert meta.doi_from_text("no identifier") == ""


def test_front_matter_values_are_json():
    fm = meta.front_matter({"citekey": "a_2020_b", "pages": 3, "title": 'Say "hi": now', "warnings": []})
    assert fm == '---\ncitekey: "a_2020_b"\npages: 3\ntitle: "Say \\"hi\\": now"\nwarnings: []\n---\n'


@pytest.mark.parametrize("title, want", [
    ("Microsoft Word - paper.docx", ""), ("main.pdf", ""), ("untitled", ""), ("", ""), (None, ""),
    ("State-of-the-art crowd motion simulation models", "State-of-the-art crowd motion simulation models"),
])
def test_usable_pdf_title(title, want):
    assert meta.usable_pdf_title(title) == want


def test_ocr_plan():
    text, empty = "word " * 20, ""
    assert ocr_plan("auto", [text, text]) == "regions"
    assert ocr_plan("auto", [text, text, text, empty]) == "regions"
    assert ocr_plan("auto", [empty, empty, text]) == "full"
    assert ocr_plan("auto", []) == "full"
    assert ocr_plan("never", [empty]) == "off"
    assert ocr_plan("always", [text]) == "full"
