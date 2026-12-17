"""check_queries.py (search-queries skill): parsing queries.md and the mechanical checks."""
import json

import check_queries as cq

SCOPE = "---\nstatus: approved\nversion: 2\n---\n# A review\n"
CRITERIA = "---\nstatus: approved\nversion: 3\n---\n# Criteria: test-review\n"

QUERIES = """---
status: draft
version: 1
---
# Search queries: test-review

Built from `scope.md` v2 and `criteria.md` v3.

## Concept blocks
A record is found when its title, abstract or keywords match a term from every block of a search.

| Block | Terms |
|---|---|
| People | `pedestrian*`; `"foot traffic"`; `crowd*` |
| Space | `indoor`; `building*` |

Search: People AND Space

## Scopus
Export prefix: `scopus`

```text
TITLE-ABS-KEY((pedestrian* OR "foot traffic" OR crowd*) AND (indoor OR building*)) AND PUBYEAR > 2009
```

- Paste into: Advanced search

## Web of Science Core Collection
Export prefix: `wos`

```text
TS=((pedestrian* OR "foot traffic" OR crowd*) AND (indoor OR building*)) AND PY=(2010-2026)
```

## IEEE Xplore
Export prefix: `ieee`

```text
("Document Title":pedestrian* OR "Abstract":pedestrian* OR "Index Terms":"foot traffic" OR "Abstract":crowd*) AND ("Abstract":indoor OR "Abstract":building*)
```

## Example papers
None.

## Notes
None.

## Run log
| Database | Date | Hits | Version | Notes |
|---|---|---|---|---|
"""

IEEE_QUERY = ('("Document Title":pedestrian* OR "Abstract":pedestrian* OR "Index Terms":"foot traffic" OR '
              '"Abstract":crowd*) AND ("Abstract":indoor OR "Abstract":building*)')


def run(queries=QUERIES, scope=SCOPE, criteria=CRITERIA):
    return cq.check(queries, scope, criteria)


def test_valid_file_passes():
    r = run()
    assert r["errors"] == []
    assert r["warnings"] == []
    assert r["blocks"] == {"People": 3, "Space": 2}
    assert [d["prefix"] for d in r["databases"]] == ["scopus", "wos", "ieee"]


def test_frontmatter_and_built_from():
    q = cq.parse_queries(QUERIES)
    assert q.frontmatter == {"status": "draft", "version": "1"}
    assert q.built_from == {"scope.md": "2", "criteria.md": "3"}
    r = run(QUERIES.replace("status: draft", "status: done").replace("version: 1", "version: one"))
    assert any("status" in e for e in r["errors"])
    assert any("version must be" in e for e in r["errors"])


def test_changed_or_missing_versions_warn():
    r = run(scope=SCOPE.replace("version: 2", "version: 3"), criteria=CRITERIA.replace("version: 3", "version: 4"))
    assert any("scope.md is now v3" in w for w in r["warnings"])
    assert any("criteria.md is now v4" in w for w in r["warnings"])
    r = run(QUERIES.replace(" and `criteria.md` v3", ""))
    assert any("no version of criteria.md" in w for w in r["warnings"])


def test_unbalanced_parentheses_and_quotes():
    bad = QUERIES.replace("AND PUBYEAR > 2009", "AND (PUBYEAR > 2009").replace(
        'TS=((pedestrian* OR "foot traffic" OR', 'TS=((pedestrian* OR "foot traffic OR')
    r = run(bad)
    assert any(e.startswith("Scopus: unbalanced ()") for e in r["errors"])
    assert any(e.startswith("Web of Science Core Collection: odd number of double quotes") for e in r["errors"])


def test_quoted_parentheses_ignored():
    assert cq.balance_problems('TITLE-ABS-KEY("a (b" OR c)') == []


def test_missing_term_is_an_error():
    r = run(QUERIES.replace("TS=((pedestrian* OR ", "TS=(("))
    assert any("Web of Science Core Collection: block People term `pedestrian*` is missing" in e for e in r["errors"])


def test_term_matching_respects_word_and_truncation_boundaries():
    assert cq.term_in_query("crowd*", "TS=(crowd* OR x)")
    assert not cq.term_in_query("crowd", "TS=(crowd* OR x)")
    assert not cq.term_in_query("crowd*", "TS=(crowd OR x)")
    assert not cq.term_in_query("indoor", "TS=(indoors)")
    assert cq.term_in_query('"foot traffic"', '"Abstract":"Foot  Traffic"')


def test_written_out_forms_count_for_a_truncated_term():
    assert cq.term_in_query("robot*", '"Abstract":robotic', written_out=True)
    assert cq.term_in_query("robot*", '"Abstract":robot*', written_out=True)
    assert cq.term_in_query('"construction site*"', '"Abstract":"construction sites"', written_out=True)
    assert not cq.term_in_query('"construction site*"', '"Abstract":"construction"', written_out=True)
    assert not cq.term_in_query("robot*", '"Abstract":microrobot', written_out=True)


def test_ieee_may_write_forms_out_but_scopus_may_not():
    ieee_out = IEEE_QUERY.replace('"Abstract":pedestrian*', '"Abstract":pedestrians').replace(
        '"Document Title":pedestrian*', '"Document Title":pedestrian').replace(
        '"Abstract":crowd*', '"Abstract":crowds').replace('"Abstract":building*', '"Abstract":buildings')
    assert run(QUERIES.replace(IEEE_QUERY, ieee_out))["errors"] == []
    r = run(QUERIES.replace("TITLE-ABS-KEY((pedestrian* OR", "TITLE-ABS-KEY((pedestrian OR"))
    assert any("Scopus: block People term `pedestrian*` is missing" in e for e in r["errors"])


def test_terms_are_checked_across_a_databases_queries():
    two = ('("Abstract":pedestrian* OR "Index Terms":"foot traffic" OR "Abstract":crowd*) AND "Abstract":indoor'
           '\n```\n\n```text\n'
           '("Abstract":pedestrian* OR "Abstract":crowd*) AND "Abstract":building*')
    text = QUERIES.replace(IEEE_QUERY, two)
    r = run(text)
    assert r["errors"] == []
    assert r["databases"][2]["queries"] == 2
    r = run(text.replace('"Abstract":indoor', '"Abstract":outdoor'))
    assert any("IEEE Xplore: block Space term `indoor` is missing" in e for e in r["errors"])


def test_term_difference_omitted_and_replaced():
    text = QUERIES.replace("TS=((pedestrian* OR ", "TS=((").replace(
        '"foot traffic" OR crowd*) AND (indoor OR building*)) AND PY', 'foot NEAR/2 traffic OR crowd*) AND (indoor OR building*)) AND PY')
    text = text.replace("PY=(2010-2026)\n```\n",
                        "PY=(2010-2026)\n```\n\n- Term differences:\n"
                        "  - `pedestrian*` -> omitted (why: test)\n"
                        "  - `\"foot traffic\"` -> `foot NEAR/2 traffic` (why: word order varies)\n")
    assert run(text)["errors"] == []
    broken = text.replace("foot NEAR/2 traffic OR", "foot OR")
    assert any("`foot NEAR/2 traffic` is not in the query" in e for e in run(broken)["errors"])


def test_database_sections_prefixes_and_queries():
    start, end = QUERIES.index("## Scopus"), QUERIES.index("## Example papers")
    assert any("no database section" in e for e in run(QUERIES[:start] + QUERIES[end:])["errors"])
    r = run(QUERIES.replace("Export prefix: `wos`", "Export prefix: `scopus`"))
    assert any("`scopus` is also used by Scopus" in e for e in r["errors"])
    for reserved in ("sources", "included"):
        r = run(QUERIES.replace("Export prefix: `wos`", f"Export prefix: `{reserved}`"))
        assert any(f"export prefix `{reserved}`" in e for e in r["errors"])
    r = run(QUERIES.replace("Export prefix: `wos`\n", ""))
    assert any("Web of Science Core Collection: no 'Export prefix" in e for e in r["errors"])
    text = QUERIES.replace("```text\nTS=((pedestrian* OR \"foot traffic\" OR crowd*) AND (indoor OR building*)) "
                           "AND PY=(2010-2026)\n```\n", "")
    assert any("Web of Science Core Collection: no query" in e for e in run(text)["errors"])


def test_other_sections_are_not_databases():
    text = QUERIES + ("\n## Earlier versions\n### v1 (2026-01-01: test)\nScopus:\n\n```text\nTITLE-ABS-KEY(x)\n```\n"
                      "\n## Changes\n- v2 (2026-01-01): test\n")
    r = run(text)
    assert r["errors"] == []
    assert [d["prefix"] for d in r["databases"]] == ["scopus", "wos", "ieee"]


def test_not_warnings_and_document_type_error():
    r = run(QUERIES.replace("AND PUBYEAR > 2009", "AND PUBYEAR > 2009 AND NOT evacuation"))
    assert any("Scopus: uses NOT" in w for w in r["warnings"])
    assert r["errors"] == []
    r = run(QUERIES.replace("AND PY=(2010-2026)", "AND PY=(2010-2026) NOT DT=(Book Chapter)"))
    assert any("NOT on a document type" in e for e in r["errors"])
    r = run(QUERIES.replace("AND PUBYEAR > 2009", "AND PUBYEAR > 2009 AND NOT DOCTYPE(ch)"))
    assert any("NOT on a document type" in e for e in r["errors"])


def test_proximity_warning():
    r = run(QUERIES.replace('OR "foot traffic" OR crowd*) AND (indoor OR building*)) AND PUBYEAR',
                            'OR "foot traffic" OR (crowd* W/3 flow)) AND (indoor OR building*)) AND PUBYEAR'))
    assert any("Scopus: uses a proximity operator" in w for w in r["warnings"])
    r = run(QUERIES.replace("TS=((pedestrian* OR", "TS=((pedestrian* OR (crowd* NEAR/3 flow) OR"))
    assert any("Web of Science Core Collection: uses a proximity operator" in w for w in r["warnings"])
    assert not cq.PROXIMITY.search('TS=("near miss*" OR nearby)')


def test_size_warnings():
    many = "; ".join(f"`term{i}`" for i in range(13))
    r = run(QUERIES.replace("| Space | `indoor`; `building*` |", f"| Space | `indoor`; `building*` |\n| Big | {many} |"))
    assert any("block Big has 13 terms" in w for w in r["warnings"])
    extra = "".join(f"| Extra{i} | `x{i}` |\n" for i in range(5))
    r = run(QUERIES.replace("| Space | `indoor`; `building*` |\n", "| Space | `indoor`; `building*` |\n" + extra))
    assert any("7 blocks" in w for w in r["warnings"])
    four = "\n```\n\n```text\n".join([IEEE_QUERY] * 4)
    r = run(QUERIES.replace(IEEE_QUERY, four))
    assert any("IEEE Xplore: 4 queries" in w for w in r["warnings"])


def test_field_tag_warnings():
    r = run(QUERIES.replace("TITLE-ABS-KEY((", "ALL((").replace("TS=((", "ALL=(("))
    assert any("Scopus: no TITLE-ABS-KEY" in w for w in r["warnings"])
    assert any("ALL= searches more" in w for w in r["warnings"])
    r = run(QUERIES.replace('"Abstract":building*', '"All Metadata":building*'))
    assert any('field "all metadata" is outside' in w for w in r["warnings"])


def test_short_stem_warning():
    text = QUERIES.replace("OR crowd*)", "OR cr*)").replace("`crowd*`", "`cr*`").replace('"Abstract":crowd*', '"Abstract":cr*')
    r = run(text)
    assert any("`cr*` has fewer than 3 characters" in w for w in r["warnings"])


def test_ieee_limits():
    many = " OR ".join(f'"Abstract":term{i}*' for i in range(9))
    r = run(QUERIES.replace('("Abstract":indoor OR', f'({many} OR "Abstract":indoor OR'))
    assert any("wildcards, over IEEE Xplore's limit of 8" in w for w in r["warnings"])
    long_phrase = '"' + " ".join(f"w{i}" for i in range(26)) + '"'
    r = run(QUERIES.replace('("Abstract":indoor OR', f'("Abstract":{long_phrase} OR "Abstract":indoor OR'))
    assert any("a clause has 26 terms" in w for w in r["warnings"])


def test_cli(tmp_path, capsys):
    review = tmp_path / "test-review"
    review.mkdir()
    (review / "scope.md").write_text(SCOPE, encoding="utf-8")
    (review / "criteria.md").write_text(CRITERIA, encoding="utf-8")
    (review / "queries.md").write_text(QUERIES, encoding="utf-8")
    assert cq.main([str(review), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["errors"] == []
    (review / "queries.md").write_text(QUERIES.replace("Export prefix: `wos`\n", ""), encoding="utf-8")
    assert cq.main([str(review)]) == 1
    assert "ERROR:" in capsys.readouterr().out
    (review / "criteria.md").unlink()
    (review / "queries.md").write_text(QUERIES, encoding="utf-8")
    assert cq.main([str(review), "--json"]) == 0
    assert any("criteria.md: its version is not checked" in w for w in json.loads(capsys.readouterr().out)["warnings"])
    assert cq.main([str(tmp_path / "missing")]) == 2
