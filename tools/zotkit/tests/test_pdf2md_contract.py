"""pdf2md writes the front matter and zotkit reads it: check the two agree (tools/pdf2md/src/pdf2md/meta.py is stdlib-only)."""
import importlib.util
from pathlib import Path

from zotkit import fulltext

META = Path(__file__).resolve().parents[2] / "pdf2md" / "src" / "pdf2md" / "meta.py"  # tools/pdf2md/src/pdf2md/meta.py


def load_pdf2md_meta():
    spec = importlib.util.spec_from_file_location("pdf2md_meta", META)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_zotkit_parses_pdf2md_front_matter():
    pm = load_pdf2md_meta()
    data = {"citekey": "nicolas_2023_social", "doi": "10.1080/23249935.2021.1970651",
            "title": 'Social groups: a "review"', "pages": 31, "warnings": ["low-text-pages:4"]}
    text = pm.front_matter(data) + "# Title\n\n<!-- page 1 -->\n\nBody.\n"
    parsed, body = fulltext.parse(text)
    assert parsed == data
    assert body.startswith("# Title")


def test_same_doi_normalization():
    pm = load_pdf2md_meta()
    for raw in ["https://doi.org/10.1016/J.TRC.2013.02.005", "doi: 10.3141/2604-14", "10.2507/IJSIMM16(4)6.399",
                "(doi:10.1007/BF03322586)."]:
        assert pm.normalize_doi(raw) == fulltext.normalize_doi(raw)
