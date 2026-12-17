---
name: search-queries
description: Write simple database search queries for a literature review from its approved reviews/<name>/scope.md and criteria.md, into reviews/<name>/queries.md (concept blocks, one ready-to-paste query per database, export steps, example papers, run log), or revise them after the user reports hit counts. Use when the user wants to build, check or change a review's search strings, or says a search finds too many or too few results.
argument-hint: <review-name>
---

# search-queries: simple database queries

Arguments: `$ARGUMENTS` (the review name).

Goal: `reviews/<name>/queries.md`, approved by the user: a few concept blocks and, for each database, a short query ready to paste ([queries-template.md](queries-template.md)). The user runs the searches and saves the exports in `reviews/<name>/bib/`. The queries should find the sources the review is about as evenly as possible, whatever those sources conclude.

Reference: [databases.md](databases.md) has each database's syntax, limits and export steps, with how well each fact is confirmed. Read it before writing or revising a query.

## Rules

- **Never set `status: approved`** in any review file. Only the user does, by editing the file. Never touch `status` except to set `draft`.
- **Start simple.** 2 or 3 concept blocks per search, about 5 to 10 terms per block, at most 3 searches (usually 1 or 2). A short query that finds most relevant sources beats a long one that tries to keep out every irrelevant one: screening removes the rest. No proximity operators and no `NOT` in a first draft; offer them only to fix a hit count the user reports.
- **Neutral terms.** Terms describe what a source is about, never results or quality ("effective", "improved", "novel"). Exclusion criteria never become terms.
- **Never invent.** No made-up hit counts, syntax, field names, limits or export steps: only what `databases.md` or the database's own documentation says. Say when a fact there is `[unverified]`, so the user checks it.
- **Short interview.** One round of at most 2 `AskUserQuestion` calls: up to 4 questions each, 2 to 4 options, recommended option first. The automatic "Other" answer covers free text.
- **Short file.** No notes per term and no general syntax explanations (those live in `databases.md`). `## Notes` lists only what the user must check or decide.
- **Point to files, don't paste them.** Tell the user to read the file and list only the open points.
- **Writing style.** Concise. No em dashes, in chat or in the files.
- Dates are today's date, `YYYY-MM-DD`.

## 1. Start

1. Get the review name from the arguments. If it's missing, list the folders in `reviews/` and ask.
2. Read `reviews/<name>/scope.md` and `reviews/<name>/criteria.md`. If either is missing or doesn't say `status: approved`, stop: the queries are built from both, so both must be approved first.
3. Check `reviews/<name>/queries.md`:
   - **Missing:** create it from the template and go to section 2.
   - **`status: draft`:** resume. Say in one line what's done and what's open.
   - **`status: approved`:** say there is nothing to do and ask whether they want to change the queries (for example after hit counts). If yes, follow Versions, then the matching section.
   - If its "Built from" line names older versions of `scope.md` or `criteria.md`, say which changes may touch the blocks, terms or limits. Updating the queries follows Versions.

## 2. Blocks, databases and example papers

Read the research questions and the inclusion criteria. Draft the blocks: each is one concept that a relevant source's title, abstract or keywords will almost always name (the thing studied, the phenomenon, the setting when papers name it). Blocks are joined with AND, terms in a block with OR. A concept papers often leave unnamed (a setting, an application field) is left to screening, not made a block. When the research questions need different concepts, write up to 3 searches, each its own AND of blocks, labelled with the questions it serves. Under the block table, one search is written `Search: <Block> AND <Block>`; several are one line each, `- **A** (RQ1, RQ3): <Block> AND <Block>`. Name blocks in plain words (`Heat pumps`, `Older adults`), never codes.

Terms: the core synonyms, common variants and abbreviations, truncation (`pump*`) and phrases (`"heat pump*"`). Check every truncation stem against `databases.md`, and that it doesn't pull in common unrelated words. If another review in `reviews/` has a block for the same concept, start from its terms, so shared concepts are searched the same way.

Ask in one round:
- one `multiSelect` question per block: its core terms (recommended) and up to three groups of extra terms, each group's description naming the noise it may bring;
- databases (`multiSelect`): Scopus and Web of Science Core Collection (recommended), plus a subject database when the topic's field has one (for example IEEE Xplore for engineering and robotics, PubMed for health);
- example papers: "None" (recommended), or "Other" to paste DOIs of papers the search should find. They are a check on the search, not a requirement, and come only from the user.

## 3. Write queries.md

One `##` section per chosen database, headed with its name, in the template's format:
- **Export prefix:** `scopus` for Scopus, `wos` for Web of Science, `ieee` for IEEE Xplore, a short lowercase name for any other database; never `sources` or `included`.
- **Query** in a ```` ```text ```` block, in the database's own syntax: Scopus `TITLE-ABS-KEY(...)`, Web of Science `TS=(...)`, IEEE Xplore command search on `"Document Title"`, `"Abstract"` and `"Index Terms"`, any other database only from its documentation. Bracket every OR group. Scopus and Web of Science join several searches with OR in one query, so each needs one export. IEEE Xplore needs the field name before every term (it can't apply a field to a bracketed group) and allows few wildcards per search: give it one query per search, and write a term's forms out (singular and plural) instead of a wildcard when the limit is reached.
- **Limits** from `criteria.md` > Limits: in the query where the syntax allows (`databases.md` has the snippets), else as a filter to set in the interface, else under `## Notes` as left to screening. Document types are listed as types to keep, never subtracted, so a record with two types stays in when either is wanted.
- One line each for where to paste the query, the filters to set, and the export: BibTeX with abstracts and keywords, saved as `bib/<prefix>.bib` (split as `<prefix>_1.bib`, `<prefix>_2.bib`, ... when one export can't hold every record; IEEE Xplore searches as `ieee_a.bib`, `ieee_b.bib`, ...).

Then:
- **Example papers:** if the user gave DOIs, run `.venv/bin/python .claude/skills/search-queries/scripts/doi_lookup.py DOI [DOI ...]` (Windows: `.venv\Scripts\python`). It prints one JSON record per DOI: `status` (`ok`, `not-found` or `error`), the normalized `doi`, `first_author`, `year`, `title`. Fill the table (first author, year, title, DOI, `doi.org <date>` or `not checked`) and ask about any `not-found` DOI or any paper that isn't the one the user meant. Under `## Notes`, say how to check that the queries find them before exporting (the DOI field in `databases.md`).
- Fill the "Built from" line with the versions of `scope.md` and `criteria.md`, and create `reviews/<name>/bib/`.

## 4. Check

Run `.venv/bin/python .claude/skills/search-queries/scripts/check_queries.py reviews/<name>`. It checks brackets and quotes, that every block term appears in each database's queries (IEEE Xplore may write a truncated term's forms out), the export prefixes, field tags, `NOT`, proximity operators, wildcard stems, block sizes and the IEEE Xplore limits. Fix every error. Fix each warning, or tell the user why it stays. Run it again after every change to the queries.

## 5. Hand over and tune

1. Tell the user to read `reviews/<name>/queries.md` and list the open points.
2. Ask them to run each query and report whether it runs and how many hits it gets. Record the counts in the run log (database, date, hits, query version).
3. When the user confirms or corrects a fact about a database (a query parsed, a filter exists, an export limit), update `databases.md`: tag it `[user-checked YYYY-MM-DD]` with what they saw.
4. The user decides whether a count is too high or too low; never estimate counts. To find what drives a count, offer ready-to-paste diagnostic searches: the query with one block left out, or a broad term alone. Then propose fixes as a `multiSelect`, each with its topic reason: drop or narrow a noisy term, add a missing synonym, a phrase instead of separate words, a proximity operator, or a topic `NOT` (it drops every source that mentions the term, relevant or not). Every fix concerns what sources are about, never what they report.
5. If the queries can't fix it, suggest a change to `criteria.md` (a start year, or a neighbouring area made an exclusion), each with its topic reason. If the user picks one: set `status: draft` and add 1 to `version` in `criteria.md`, add `- v<N> (<date>): <what changed, why>` under its `## Changes` (create the section at the end if it's missing), make the change, and stop. The queries wait until the user approves the criteria again.
6. When nothing is open: "To approve, set `status: approved` in `reviews/<name>/queries.md`."

## Versions

`version` in `queries.md` is the query version the run log names. Until a query has been run or the file approved, edits don't change it. After that, any change to a query follows these steps, in order:
1. If the file is approved, set `status: draft`.
2. If the current version has run log rows, copy its queries under `## Earlier versions` at the end of the file: a `### v<N> (<date>: <what changed, why>)` heading, then each database's name and its query in a ```` ```text ```` block. Versions never run aren't kept.
3. Add 1 to `version`, make the change, and run the check. Keep the run log rows: they name the version they ran.
4. Tell the user the changed queries need running again and approval. If `bib/` holds exports from an earlier version, say they need exporting again.
