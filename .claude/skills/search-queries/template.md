---
status: draft
version: 1
---
# Search queries: <review-name>

Built from `scope.md` version <N>. The query version is `version` above.

## Concept blocks
A record is found when its title, abstract or keywords match at least one term of every block in a line. Blocks in
the same line (A1, A2, ...) are joined with AND, terms in a block with OR, and lines (A, B, ...) with OR. `*` marks
truncation; a term in quotes is a phrase.

| Block | Terms | From scope |
|---|---|---|
| A1 <name> | `<term>`; `<term*>`; `"<two-word phrase>"` | <the RQs or scope items this block covers> |
| A2 <name> | `<term>` | <...> |

## How the databases differ
- <truncation, phrase search, automatic plurals and spellings, proximity, which fields are searched>

## <Database name, exactly as in scope.md>
Export prefix: `<prefix>`

```text
<the query, ready to paste>
```

- Where to paste: <the search form to use>
- Limits in the query: <years, document types, language>
- Set in the interface: <filters to choose after running the query, or "none">
- Left to screening: <limit> (why: <the database can't express it>), or "none"
- Term differences: none
- Example-paper check: <how to check the example papers are found, or "no example papers">

## Exporting
Save every file in `reviews/<review-name>/search/` and never edit it. A result set larger than one export allows is
split into `<prefix>_1.bib`, `<prefix>_2.bib`, ...

- **<Database>** (`<prefix>.bib`): <steps: format BibTeX, with abstracts and keywords; records per export>

## Run log
Every run of every version, filled in by the user or by Claude when told the counts.

| Database | Date run | Hits | Query version | Notes |
|---|---|---|---|---|
