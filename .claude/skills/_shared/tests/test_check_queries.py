"""check_queries.py (search-queries skill): parsing queries.md and the mechanical checks."""
import json

import check_queries as cq

SCOPE = """---
status: approved
version: 2
---
# A review

## Databases
- Scopus
- Web of Science Core Collection
- IEEE Xplore (why: robotics conferences)

## Methods
None.
"""

QUERIES = """---
status: draft
version: 1
---
# Search queries: test-review

Built from `scope.md` version 2. The query version is `version` above.

## Concept blocks
| Block | Terms | From scope |
|---|---|---|
| A1 people | `pedestrian*`; `"foot traffic"`; `crowd*` | RQ1 |
| A2 space | `indoor`; `building*` | Population |

## How the databases differ
- Scopus loose phrases include plurals.

## Scopus
Export prefix: `scopus`

```text
TITLE-ABS-KEY((pedestrian* OR "foot traffic" OR crowd*) AND (indoor OR building*)) AND PUBYEAR > 2009
```

- Term differences: none

## Web of Science Core Collection
Export prefix: `wos`

```text
TS=((pedestrian* OR "foot traffic" OR crowd*) AND (indoor OR building*)) AND PY=(2010-2026)
```

- Term differences: none

## IEEE Xplore
Export prefix: `ieee`

```text
("Document Title":pedestrian* OR "Abstract":pedestrian* OR "Index Terms":"foot traffic" OR "Abstract":crowd*) AND ("Abstract":indoor OR "Abstract":building*)
```

- Term differences: none

## Exporting
- Scopus: BibTeX.

## Run log
| Database | Date run | Hits | Query version | Notes |
|---|---|---|---|---|
"""


def run(queries=QUERIES, scope=SCOPE):
    return cq.check(queries, scope)


def test_valid_file_passes():
    r = run()
    assert r["errors"] == []
    assert r["warnings"] == []
    assert r["blocks"] == {"A1 people": 3, "A2 space": 2}
    assert [d["prefix"] for d in r["databases"]] == ["scopus", "wos", "ieee"]


def test_frontmatter_and_scope_version():
    q = cq.parse_queries(QUERIES)
    assert q.frontmatter == {"status": "draft", "version": "1"}
    assert q.scope_version == "2"
    r = run(QUERIES.replace("status: draft", "status: done").replace("version: 1", "version: one"))
    assert any("status" in e for e in r["errors"])
    assert any("version must be" in e for e in r["errors"])


def test_scope_version_changed_warns():
    r = run(scope=SCOPE.replace("version: 2", "version: 3"))
    assert any("scope.md is now version 3" in w for w in r["warnings"])


def test_scope_databases_strip_reason():
    names, version = cq.scope_databases(SCOPE)
    assert names == ["Scopus", "Web of Science Core Collection", "IEEE Xplore"]
    assert version == "2"


def test_unbalanced_parentheses_and_quotes():
    bad = QUERIES.replace("AND PUBYEAR > 2009", "AND (PUBYEAR > 2009").replace('OR "foot traffic" OR crowd*) AND (indoor OR building*)) AND PY', 'OR "foot traffic OR crowd*) AND (indoor OR building*)) AND PY')
    r = run(bad)
    assert any(e.startswith("Scopus: unbalanced ()") for e in r["errors"])
    assert any(e.startswith("Web of Science Core Collection: odd number of double quotes") for e in r["errors"])


def test_quoted_parentheses_ignored():
    assert cq.balance_problems('TITLE-ABS-KEY("a (b" OR c)') == []


def test_missing_term_is_an_error():
    r = run(QUERIES.replace("TS=((pedestrian* OR ", "TS=(("))
    assert any("Web of Science Core Collection: block A1 people term `pedestrian*` is missing" in e
               for e in r["errors"])


def test_term_matching_respects_word_and_truncation_boundaries():
    assert cq.term_in_query("crowd*", "TS=(crowd* OR x)")
    assert not cq.term_in_query("crowd", "TS=(crowd* OR x)")
    assert not cq.term_in_query("indoor", "TS=(indoors)")
    assert cq.term_in_query('"foot traffic"', '"Abstract":"Foot  Traffic"')


def test_term_difference_omitted_and_replaced():
    text = QUERIES.replace("TS=((pedestrian* OR ", "TS=((").replace('"foot traffic" OR crowd*) AND (indoor OR building*)) AND PY', 'foot NEAR/2 traffic OR crowd*) AND (indoor OR building*)) AND PY')
    text = text.replace("PY=(2010-2026)\n```\n\n- Term differences: none",
                        "PY=(2010-2026)\n```\n\n- Term differences:\n"
                        "  - `pedestrian*` -> omitted (why: test)\n"
                        "  - `\"foot traffic\"` -> `foot NEAR/2 traffic` (why: word order varies)")
    assert run(text)["errors"] == []
    broken = text.replace("foot NEAR/2 traffic OR", "foot OR")
    assert any("`foot NEAR/2 traffic` is not in the query" in e for e in run(broken)["errors"])


def test_missing_database_section_and_extra_section():
    start = QUERIES.index("## IEEE Xplore")
    end = QUERIES.index("## Exporting")
    r = run(QUERIES[:start] + QUERIES[end:])
    assert any("`IEEE Xplore` from scope.md has no section" in e for e in r["errors"])
    r = run(QUERIES.replace("## IEEE Xplore", "## ACM Digital Library"))
    assert any("ACM Digital Library` is not a database listed" in w for w in r["warnings"])


def test_prefix_errors():
    r = run(QUERIES.replace("Export prefix: `wos`", "Export prefix: `scopus`"))
    assert any("`scopus` is also used by Scopus" in e for e in r["errors"])
    r = run(QUERIES.replace("Export prefix: `wos`", "Export prefix: `merged`"))
    assert any("export prefix `merged`" in e for e in r["errors"])
    r = run(QUERIES.replace("Export prefix: `wos`\n", ""))
    assert any("Web of Science Core Collection: no 'Export prefix" in e for e in r["errors"])


def test_missing_query():
    text = QUERIES.replace("```text\nTS=((pedestrian* OR \"foot traffic\" OR crowd*) AND (indoor OR building*)) "
                           "AND PY=(2010-2026)\n```\n", "")
    assert any("Web of Science Core Collection: no query" in e for e in run(text)["errors"])


def test_not_warnings_and_document_type_error():
    r = run(QUERIES.replace("AND PUBYEAR > 2009", "AND PUBYEAR > 2009 AND NOT evacuation"))
    assert any("Scopus: uses NOT" in w for w in r["warnings"])
    assert r["errors"] == []
    r = run(QUERIES.replace("AND PY=(2010-2026)", "AND PY=(2010-2026) NOT DT=(Book Chapter)"))
    assert any("NOT on a document type" in e for e in r["errors"])
    r = run(QUERIES.replace("AND PUBYEAR > 2009", "AND PUBYEAR > 2009 AND NOT DOCTYPE(ch)"))
    assert any("NOT on a document type" in e for e in r["errors"])


def test_field_tag_warnings():
    r = run(QUERIES.replace("TITLE-ABS-KEY((", "ALL((").replace("TS=((", "ALL=(("))
    assert any("Scopus: no TITLE-ABS-KEY" in w for w in r["warnings"])
    assert any("ALL= searches more" in w for w in r["warnings"])
    r = run(QUERIES.replace('"Abstract":building*', '"All Metadata":building*'))
    assert any('field "all metadata" is outside' in w for w in r["warnings"])


def test_short_stem_warning():
    text = QUERIES.replace("OR crowd*)", "OR cr*)").replace("`crowd*`", "`cr*`")
    r = run(text)
    assert any("`cr*` has fewer than 3 characters" in w for w in r["warnings"])


def test_ieee_limits():
    many = " OR ".join(f'"Abstract":term{i}*' for i in range(9))
    text = QUERIES.replace('("Abstract":indoor OR', f'({many} OR "Abstract":indoor OR')
    r = run(text)
    assert any("wildcards, over IEEE Xplore's limit of 8" in w for w in r["warnings"])
    long_phrase = '"' + " ".join(f"w{i}" for i in range(26)) + '"'
    text = QUERIES.replace('("Abstract":indoor OR', f'("Abstract":{long_phrase} OR "Abstract":indoor OR')
    r = run(text)
    assert any("a clause has 26 terms" in w for w in r["warnings"])


def test_several_searches_in_one_section():
    extra = ("```text\nTITLE-ABS-KEY((pedestrian* OR \"foot traffic\" OR crowd*) AND (indoor OR building*)) "
             "AND DOCTYPE(re)\n```\n\n- Term differences: none\n\n## Web of Science")
    text = QUERIES.replace("- Term differences: none\n\n## Web of Science", "- Term differences: none\n\n" + extra, 1)
    r = run(text)
    assert r["errors"] == []
    assert r["databases"][0]["queries"] == 2


def test_cli(tmp_path, capsys):
    review = tmp_path / "test-review"
    (review / "search").mkdir(parents=True)
    (review / "scope.md").write_text(SCOPE, encoding="utf-8")
    (review / "search" / "queries.md").write_text(QUERIES, encoding="utf-8")
    assert cq.main([str(review), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["errors"] == []
    (review / "search" / "queries.md").write_text(QUERIES.replace("Export prefix: `wos`\n", ""), encoding="utf-8")
    assert cq.main([str(review)]) == 1
    assert "ERROR:" in capsys.readouterr().out
    assert cq.main([str(tmp_path / "missing")]) == 2
