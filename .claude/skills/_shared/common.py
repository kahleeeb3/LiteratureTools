"""Helpers shared by the SLR skills' scripts. Standard library only."""
from __future__ import annotations

import importlib.util
from functools import cache
from pathlib import Path
from types import ModuleType


PDF2MD_META = Path("tools") / "pdf2md" / "src" / "pdf2md" / "meta.py"


def repo_root() -> Path:
    """The LiteratureTools folder. This file is <repo>/.claude/skills/_shared/common.py."""
    root = Path(__file__).resolve().parents[3]
    if not (root / PDF2MD_META).is_file():
        raise FileNotFoundError(f"{root} doesn't look like the LiteratureTools repo: no {PDF2MD_META}")
    return root


@cache
def pdf2md_meta() -> ModuleType:
    """pdf2md's meta.py (stdlib only), loaded from its file so the root .venv needn't install pdf2md.

    Gives normalize_doi, doi_from_text, doi_from_pdf_bytes and usable_pdf_title.
    """
    path = repo_root() / PDF2MD_META
    spec = importlib.util.spec_from_file_location("pdf2md_meta", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def normalize_doi(doi: str | None) -> str:
    """Lowercase, no https://doi.org/ or doi: prefix (docs/paper-ids.md). Same rule as pdf2md."""
    return pdf2md_meta().normalize_doi(doi)
