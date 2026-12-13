"""Check a review's search/queries.md mechanically. Writing the queries is judgment; this catches slips.

    .venv/bin/python .claude/skills/search-queries/scripts/check_queries.py reviews/<name> [--json]

Reads reviews/<name>/search/queries.md and reviews/<name>/scope.md. Prints errors and warnings; exits 1 if there
is any error. Standard library only.

Errors: frontmatter missing or invalid; no concept blocks, or a block with no terms; a database listed in scope.md
without a section, a query or an export prefix; a bad or repeated prefix; unbalanced brackets or quotes; a block
term missing from a query and not listed under that section's term differences; NOT applied to a document type.
Warnings: scope.md version differs from the one queries.md was built from; a section for a database not in
scope.md; a missing or unexpected field tag; NOT anywhere else; a wildcard after fewer than 3 characters; IEEE
Xplore over its wildcard or terms-per-clause limits. The limits come from the skill's databases.md.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

# From databases.md (checked 2026-12-13). IEEE help says 10 wildcards per search, a library tip sheet says 8:
# the stricter value is used. 25 terms per clause; 3 characters before a wildcard (IEEE and WoS).
IEEE_MAX_WILDCARDS = 8
IEEE_MAX_TERMS_PER_CLAUSE = 25
MIN_STEM = 3
IEEE_FIELDS = {"document title", "abstract", "index terms"}

NON_DATABASE_SECTIONS = {"concept blocks", "how the databases differ", "exporting", "run log"}
RESERVED_PREFIXES = {"merged"}


@dataclass
class Section:
    heading: str
    prefix: str | None = None
    queries: list[str] = field(default_factory=list)
    term_differences: dict[str, str | None] = field(default_factory=dict)  # term -> replacement, None = omitted


@dataclass
class Queries:
    frontmatter: dict[str, str]
    scope_version: str | None
    blocks: dict[str, list[str]]
    sections: list[Section]


# ---------------------------------------------------------------- parsing

def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    m = re.match(r"---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not m:
        return {}, text
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip()
    return fm, text[m.end():]


def split_sections(body: str) -> list[tuple[str, str]]:
    """(heading, content) for every '## ' heading, ignoring headings inside code fences."""
    sections, heading, lines, in_fence = [], None, [], False
    for line in body.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
        if not in_fence and line.startswith("## "):
            if heading is not None:
                sections.append((heading, "\n".join(lines)))
            heading, lines = line[3:].strip(), []
        elif heading is not None:
            lines.append(line)
    if heading is not None:
        sections.append((heading, "\n".join(lines)))
    return sections


def parse_blocks(content: str) -> dict[str, list[str]]:
    blocks = {}
    for line in content.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2 or not line.strip().startswith("|"):
            continue
        name, terms = cells[0], cells[1]
        if name.lower() == "block" or set(name) <= set("-: "):
            continue
        blocks[name] = re.findall(r"`([^`]+)`", terms)
    return blocks


def parse_database_section(heading: str, content: str) -> Section:
    sec = Section(heading)
    m = re.search(r"^Export prefix:\s*`([^`]*)`", content, re.M)
    if m:
        sec.prefix = m.group(1).strip()
    sec.queries = [q.strip() for q in re.findall(r"^```[^\n]*\n(.*?)^```", content, re.S | re.M)]
    for m in re.finditer(r"^\s*-\s*`([^`]+)`\s*->\s*(`([^`]+)`|\S+)", content, re.M):
        sec.term_differences[m.group(1)] = m.group(3)  # None when the term is omitted
    return sec


def parse_queries(text: str) -> Queries:
    fm, body = parse_frontmatter(text)
    m = re.search(r"Built from `scope\.md` version (\S+?)\.?(\s|$)", body)
    blocks, sections = {}, []
    for heading, content in split_sections(body):
        if heading.lower() == "concept blocks":
            blocks = parse_blocks(content)
        elif heading.lower() not in NON_DATABASE_SECTIONS:
            sections.append(parse_database_section(heading, content))
    return Queries(fm, m.group(1) if m else None, blocks, sections)


def scope_databases(scope_text: str) -> tuple[list[str], str | None]:
    """Database names from scope.md > Databases (text before any '(why' note), and scope.md's version."""
    fm, body = parse_frontmatter(scope_text)
    names = []
    for heading, content in split_sections(body):
        if heading.lower() == "databases":
            for line in content.splitlines():
                if line.strip().startswith("- "):
                    names.append(re.split(r"\s*\(", line.strip()[2:], maxsplit=1)[0].strip())
    return names, fm.get("version")


# ---------------------------------------------------------------- query checks

def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace('"', " ").replace("{", " ").replace("}", " ").lower()).strip()


def term_in_query(term: str, query: str) -> bool:
    t = norm(term)
    return bool(re.search(r"(?<![\w*$?])" + re.escape(t) + r"(?![\w*$?])", norm(query)))


def balance_problems(query: str) -> list[str]:
    problems = []
    if query.count('"') % 2:
        problems.append("odd number of double quotes")
    unquoted = re.sub(r'"[^"]*"', "", query)
    for open_, close in ("()", "{}", "[]"):
        depth = 0
        for ch in unquoted:
            depth += (ch == open_) - (ch == close)
            if depth < 0:
                break
        if depth:
            problems.append(f"unbalanced {open_}{close}")
    return problems


def kind(sec: Section) -> str:
    h, p = sec.heading.lower(), (sec.prefix or "").lower()
    if "scopus" in h or p == "scopus":
        return "scopus"
    if "web of science" in h or p == "wos":
        return "wos"
    if "ieee" in h or p == "ieee":
        return "ieee"
    return "other"


TYPE_FIELD = r"(DOCTYPE\s*\(|DT\s*=|SRCTYPE\s*\(|\"Content Type\"|\"Document Type\")"


def check_query(sec: Section, query: str, blocks: dict[str, list[str]], label: str) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    errors += [f"{label}: {p}" for p in balance_problems(query)]

    for block, terms in blocks.items():
        for term in terms:
            if term in sec.term_differences:
                repl = sec.term_differences[term]
                if repl is not None and not term_in_query(repl, query):
                    errors.append(f"{label}: term difference `{term}` -> `{repl}`, but `{repl}` is not in the query")
            elif not term_in_query(term, query):
                errors.append(f"{label}: block {block} term `{term}` is missing (add it or list it under Term "
                              f"differences with why)")

    for m in re.finditer(r"\bNOT\b", query):
        if re.match(r"NOT\s*\(?\s*" + TYPE_FIELD, query[m.start():], re.I):
            errors.append(f"{label}: NOT on a document type; list the types to keep instead")
        else:
            warnings.append(f"{label}: uses NOT; keep it only if the user chose it (recorded in queries-log.md)")

    for m in re.finditer(r"[\w-]*[*$?][\w*$?-]*", re.sub(r'"[^"]*":', " ", query)):
        token = m.group(0)
        stem = re.split(r"[*$?]", token, maxsplit=1)[0]
        if token.startswith(("*", "$", "?")):
            continue  # left truncation: checked by eye, rules differ per database
        if len(stem) < MIN_STEM:
            warnings.append(f"{label}: `{token}` has fewer than {MIN_STEM} characters before the wildcard")

    k = kind(sec)
    if k == "scopus":
        if not re.search(r"TITLE-ABS-KEY\s*\(", query):
            warnings.append(f"{label}: no TITLE-ABS-KEY(...) field")
        if re.search(r"\bALL\s*\(|TITLE-ABS-KEY-AUTH", query):
            warnings.append(f"{label}: searches more than title, abstract and keywords")
    elif k == "wos":
        if not re.search(r"\bTS\s*=", query):
            warnings.append(f"{label}: no TS=(...) field")
        if re.search(r"\bALL\s*=", query):
            warnings.append(f"{label}: ALL= searches more than the topic fields")
    elif k == "ieee":
        fields = {f.lower() for f in re.findall(r'"([^"]+)"\s*:', query)}
        if not fields:
            warnings.append(f'{label}: no field names; use "Document Title", "Abstract" and "Index Terms"')
        for f in sorted(fields - IEEE_FIELDS - {"doi"}):
            warnings.append(f'{label}: field "{f}" is outside title, abstract and index terms')
        n_wild = len(re.findall(r"[*$]", re.sub(r'"[^"]*":', " ", query)))
        if n_wild > IEEE_MAX_WILDCARDS:
            warnings.append(f"{label}: {n_wild} wildcards, over IEEE Xplore's limit of {IEEE_MAX_WILDCARDS}")
        unfielded = re.sub(r'"[^"]*"\s*:', " ", query).replace('"', " ")
        for clause in re.split(r"\b(?:AND|OR|NOT)\b|[()]", unfielded):
            words = re.findall(r"[^\s]+", clause)
            words = [w for w in words if not re.fullmatch(r"(NEAR|ONEAR)(/\d+)?", w)]
            if len(words) > IEEE_MAX_TERMS_PER_CLAUSE:
                warnings.append(f"{label}: a clause has {len(words)} terms, over IEEE Xplore's limit of "
                                f"{IEEE_MAX_TERMS_PER_CLAUSE}")
    return errors, warnings


# ---------------------------------------------------------------- whole file

def check(queries_text: str, scope_text: str | None) -> dict:
    errors, warnings = [], []
    q = parse_queries(queries_text)

    if q.frontmatter.get("status") not in {"draft", "approved"}:
        errors.append("frontmatter: status must be draft or approved")
    if not re.fullmatch(r"\d+", q.frontmatter.get("version", "")):
        errors.append("frontmatter: version must be a whole number")

    if not q.blocks:
        errors.append("no concept blocks found (table under '## Concept blocks', terms in backticks)")
    for block, terms in q.blocks.items():
        if not terms:
            errors.append(f"block {block} has no terms")

    if scope_text is not None:
        wanted, scope_version = scope_databases(scope_text)
        if scope_version and q.scope_version and scope_version != q.scope_version:
            warnings.append(f"queries.md was built from scope.md version {q.scope_version}; scope.md is now "
                            f"version {scope_version}: check the queries against the changed scope")
        if q.scope_version is None:
            warnings.append("no 'Built from `scope.md` version N' line")
        headings = {s.heading.lower(): s for s in q.sections}
        for name in wanted:
            if name.lower() not in headings:
                errors.append(f"database `{name}` from scope.md has no section (heading must match scope.md)")
        for s in q.sections:
            if s.heading.lower() not in {n.lower() for n in wanted}:
                warnings.append(f"section `{s.heading}` is not a database listed in scope.md")

    seen = {}
    for s in q.sections:
        if not s.prefix:
            errors.append(f"{s.heading}: no 'Export prefix: `name`' line")
        elif not re.fullmatch(r"[a-z][a-z0-9]*", s.prefix) or s.prefix in RESERVED_PREFIXES:
            errors.append(f"{s.heading}: export prefix `{s.prefix}` must be lowercase letters and digits, not "
                          f"{', '.join(sorted(RESERVED_PREFIXES))}")
        elif s.prefix in seen:
            errors.append(f"{s.heading}: export prefix `{s.prefix}` is also used by {seen[s.prefix]}")
        else:
            seen[s.prefix] = s.heading
        if not s.queries or not any(s.queries):
            errors.append(f"{s.heading}: no query in a code block")
        for i, query in enumerate(s.queries, 1):
            label = s.heading if len(s.queries) == 1 else f"{s.heading} (search {i})"
            e, w = check_query(s, query, q.blocks, label)
            errors += e
            warnings += w
    return {"errors": errors, "warnings": warnings,
            "databases": [{"heading": s.heading, "prefix": s.prefix, "queries": len(s.queries)} for s in q.sections],
            "blocks": {b: len(t) for b, t in q.blocks.items()}}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("review", type=Path, help="the review folder, reviews/<name>")
    ap.add_argument("--json", action="store_true", help="print the report as JSON")
    args = ap.parse_args(argv)

    queries_path = args.review / "search" / "queries.md"
    if not queries_path.is_file():
        print(f"no {queries_path}", file=sys.stderr)
        return 2
    scope_path = args.review / "scope.md"
    scope_text = scope_path.read_text(encoding="utf-8") if scope_path.is_file() else None
    report = check(queries_path.read_text(encoding="utf-8"), scope_text)
    if scope_text is None:
        report["warnings"].insert(0, f"no {scope_path}: databases not checked against the scope")

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        blocks = ", ".join(f"{b} ({n} terms)" for b, n in report["blocks"].items()) or "none"
        print(f"Blocks: {blocks}")
        for d in report["databases"]:
            print(f"Database: {d['heading']} (prefix {d['prefix']}, {d['queries']} quer{'y' if d['queries'] == 1 else 'ies'})")
        for kind_, items in (("ERROR", report["errors"]), ("WARNING", report["warnings"])):
            for item in items:
                print(f"{kind_}: {item}")
        print(f"{len(report['errors'])} errors, {len(report['warnings'])} warnings")
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
