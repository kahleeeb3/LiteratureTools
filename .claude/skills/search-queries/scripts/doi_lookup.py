"""Look up DOIs at doi.org and print what the registry says about each paper, as JSON.

    .venv/bin/python .claude/skills/search-queries/scripts/doi_lookup.py DOI [DOI ...]

Prints a JSON array with one record per input, in input order:
    input, doi (normalized), status (ok | not-found | error), first_author (surname), authors, year, title,
    container, type, error
Uses doi.org content negotiation (CSL JSON), which serves Crossref and DataCite DOIs alike. Standard library only.
Exits 0 even when some lookups fail: the status field carries the result.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_shared"))
from common import normalize_doi  # noqa: E402

USER_AGENT = "LiteratureTools-slr/0.1"
ACCEPT = "application/vnd.citationstyles.csl+json"
TIMEOUT = 15
MAX_AUTHORS = 10

FIELDS = ("input", "doi", "status", "first_author", "authors", "year", "title", "container", "type", "error")


def clean_text(value) -> str:
    """A CSL string (or list of strings) as plain text: no markup, entities decoded, whitespace collapsed."""
    if isinstance(value, list):
        value = value[0] if value else ""
    text = html.unescape(re.sub(r"<[^>]+>", "", str(value or "")))
    return re.sub(r"\s+", " ", text).strip()


def _year(csl: dict) -> int | None:
    for field in ("issued", "published-print", "published-online", "created"):
        parts = (csl.get(field) or {}).get("date-parts") or [[]]
        year = parts[0][0] if parts and parts[0] else None
        try:
            if year is not None:
                return int(year)
        except (TypeError, ValueError):
            continue
    return None


def _name(author: dict) -> str:
    return clean_text(author.get("family") or author.get("literal") or author.get("name") or "")


def parse_csl(csl: dict) -> dict:
    """The fields we report, from a CSL JSON record. Pure function: no network."""
    authors = [n for n in (_name(a) for a in csl.get("author") or [] if isinstance(a, dict)) if n]
    return {
        "first_author": authors[0] if authors else "",
        "authors": authors[:MAX_AUTHORS] + (["et al."] if len(authors) > MAX_AUTHORS else []),
        "year": _year(csl),
        "title": clean_text(csl.get("title")),
        "container": clean_text(csl.get("container-title")),
        "type": clean_text(csl.get("type")),
    }


def fetch_csl(doi: str) -> dict:
    url = "https://doi.org/" + urllib.parse.quote(doi, safe="/()-._;:<>[]")
    req = urllib.request.Request(url, headers={"Accept": ACCEPT, "User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        body = resp.read()
    try:
        data = json.loads(body)
    except ValueError:
        raise ValueError("doi.org returned no CSL metadata for this DOI") from None
    if not isinstance(data, dict):
        raise ValueError("doi.org returned unexpected metadata")
    return data


def lookup(raw: str) -> dict:
    record = dict.fromkeys(FIELDS, "")
    record.update(input=raw, doi=normalize_doi(raw), authors=[], year=None)
    if not record["doi"].startswith("10."):
        record.update(status="error", error="not a DOI (must start with 10.)")
        return record
    try:
        record.update(parse_csl(fetch_csl(record["doi"])), status="ok")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            record.update(status="not-found", error="doi.org: DOI not found")
        else:
            record.update(status="error", error=f"doi.org: HTTP {e.code}")
    except (OSError, ValueError) as e:  # URLError and timeouts are OSErrors
        record.update(status="error", error=str(getattr(e, "reason", e)))
    return record


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Look up DOIs at doi.org (CSL JSON).")
    parser.add_argument("dois", nargs="+", help="DOIs, with or without the https://doi.org/ prefix")
    args = parser.parse_args(argv)
    print(json.dumps([lookup(d) for d in args.dois], indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
