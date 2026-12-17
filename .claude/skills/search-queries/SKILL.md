---
name: search-queries
description: Write the database search queries for a literature review from its approved reviews/<name>/scope.md, into reviews/<name>/search/queries.md (concept blocks, terms, a ready-to-paste query per database, limits, export steps, run log), or revise them after the user reports hit counts. Use when the user wants to build, check or change the search strings for a review, or says a search returns too many or too few results.
argument-hint: <review-name>
---

# search-queries: write the database search queries

Arguments: `$ARGUMENTS` (the review name).

Goal: `reviews/<name>/search/queries.md`, approved by the user, with a query for every database the scope lists, ready to paste. The user runs the searches and saves the BibTeX exports into `reviews/<name>/search/`. The queries should find the papers the scope is about as evenly as possible, whatever those papers conclude.

Two files:
- `search/queries.md` holds the current state: concept blocks, queries, limits, export steps, run log.
- `search/queries-log.md` holds the history: every answer about terms and limits, and the full text of every superseded query version with why it changed.

Reference: [databases.md](databases.md) has each database's syntax and export limits, with how well each fact is confirmed. Read it before writing or revising a query.

## Rules

- **Never set `status: approved`** in any review file. Only the user does, by editing the file. If they say "approve it" in chat, tell them to change the line themselves. Never touch `status` except to set `draft`.
- **Read `scope.md`, not `scope-log.md`.** Open the log only when the reason behind a scope item matters.
- **Stay neutral.** Terms describe what a paper is about: never words about results or quality ("effective", "accurate", "improved", "novel", "outperform"). Drafted term lists lean inclusive: synonyms, spelling variants and neighbouring wordings, not only the ones you know best. Out-of-scope items never become terms, and `NOT` is never used to remove a topic unless the user picks it (see Hit counts).
- **Never invent anything.** No made-up hit counts, syntax, field names, limits or export steps. Use only what `databases.md` or the database's documentation says. Say when a fact is `[unverified]` there, so the user checks it in the database. For a database not in `databases.md`, read its documentation; if that fails, write what you know as a draft, mark every uncertain part, and ask the user to check it.
- **Ask in batches, multiple choice.** Use `AskUserQuestion`: up to 4 questions per call, 2 to 4 options each, recommended option first. The automatic "Other" answer covers free text. Short labels; full wording in the option description. Plain-text questions only for what options can't cover.
- **Record every answer in `queries-log.md`** under Decisions (`<date>: <question> -> <answer>`), so nothing is asked twice. Write both files after every round.
- **Don't paste files into the chat.** Tell the user to read the file and list only the points that need them.
- **Writing style.** Concise. No em dashes, in chat or in the files.
- Dates are today's date, `YYYY-MM-DD`.

## 1. Start

1. Get the review name from the arguments (lowercase kebab-case). If missing, list the folders in `reviews/` and ask.
2. Read `reviews/<name>/scope.md`. If it is missing, or its frontmatter doesn't say `status: approved`, stop: say the scope document must be approved before queries are written, because the queries are built from it.
3. Check `reviews/<name>/search/queries.md`:
   - **Missing:** create `search/`, then `queries.md` from [template.md](template.md) and `queries-log.md` from [log-template.md](log-template.md). Go to section 2.
   - **`status: draft`:** resume. Read it and `queries-log.md`, tell the user in one or two lines what's done and what's open, and continue from there.
   - **`status: approved`:** say the queries are approved and there is nothing to do. Ask whether they want to change them (for example after hit counts). If yes, follow Versions below, then the matching section.
   - If `queries.md` says it was built from an older `scope.md` version than the current one, say so and list which scope changes may touch the blocks, terms or limits. Changing the queries to match follows Versions below.

## 2. Concept blocks

Read the research questions and the Scope section. Propose concept blocks: each block is one idea a relevant paper's title, abstract or keywords will almost always name (for example the people studied, the phenomenon, the kind of method). Blocks are joined with AND, terms in a block with OR.

- Each block cuts recall: a paper is found only if it matches every block. Use as few blocks as the topic needs, usually 2 or 3. A concept that papers often leave unnamed (a setting, an application field) is better left to screening than made a block; say so.
- Not every In item needs a block. An application domain open to any field needs none.
- When an In item can't be reached through the main blocks (a separate route into the topic), it gets its own set of blocks, joined to the main set with OR. Then put each set under its own `### <set name>` heading in Concept blocks, with its own table, and say in the intro sentence that the sets are joined with OR.
- Name every block by its concept in plain words (`Pedestrian traffic`, `Low-activity areas`), never with a code like `A1` or `B2`. Use those names in the file and when talking to the user.
- Research questions marked secondary (answered from the collected papers if they can be) get no blocks of their own unless the user asks.

Ask the user to confirm the blocks in one `AskUserQuestion` call (the proposed set as the recommended option, with a fewer-blocks and a more-blocks alternative where they make sense). Write the block table with names and "From scope" filled, terms still empty.

## 3. Terms

For each block, draft candidate terms: synonyms, related wordings used in the neighbouring fields the scope includes, US and UK spellings, abbreviations, singular and plural forms, truncation (`pedestrian*`) and phrases (`"foot traffic"`). Check every truncation against `databases.md` (minimum characters before a wildcard) and that it doesn't pull in common unrelated words.

Ask with one `multiSelect` question per block (up to 4 blocks per call). Because a question has at most 4 options, group the terms: for example `Core terms`, `Variants and spellings`, `Broader wordings`, `Ambiguous terms`, each option's description listing its terms. Put terms with common meanings outside the topic in the ambiguous group and say what noise they may bring. The user picks groups and uses "Other" to add or drop single terms. Record the answers, including dropped terms and why, in `queries-log.md`.

Write the confirmed terms into the block table: each term in backticks, separated by `; `, written as it appears in the queries (`term*`, `"two words"`). The checker reads this table.

## 4. Write the queries

One `##` section per database in `scope.md` > Databases, its heading exactly as the scope names it (format: [template.md](template.md)). For each:

- **Export prefix:** `scopus` for Scopus, `wos` for Web of Science, `ieee` for IEEE Xplore, a short lowercase name for any other database. Never `merged`.
- **Query** in a ```` ```text ```` block, built from the block table in the database's own syntax:
  - Scopus `TITLE-ABS-KEY(...)`.
  - Web of Science advanced search `TS=(...)`.
  - IEEE Xplore command search, limited to `"Document Title"`, `"Abstract"` and `"Index Terms"`. Watch the wildcard and terms-per-clause limits in `databases.md`.
  - Any other database: only its documented syntax, as in the Rules.
  - Bracket every OR group: databases differ in operator precedence.
  - Where a term must be written differently in one database (a proximity form, a spelling the database handles itself) or can't be used there, list it under that section's **Term differences**, one line each: `` - `term` -> `replacement` (why: ...) `` or `` - `term` -> omitted (why: ...) ``.
- **Limits** from `scope.md` > Eligibility basics (years, languages, document types):
  - Put each limit into the query where the database's syntax allows, including a limit for some document types only (for example a start year for primary studies but not for reviews: `AND ((PUBYEAR > 2009 AND (DOCTYPE(ar) OR DOCTYPE(cp))) OR DOCTYPE(re))`).
  - Document-type limits list the types to keep, never subtract types, so a record a database gives two types stays in when either type is wanted. Screening decides the rest.
  - When a database's type labels don't match the scope's types (for example survey articles labelled as articles, which a "reviews from any year" limit would miss), say so and ask how to handle it: widen the limit, add a second search for that group, or leave it to screening.
  - A limit the query can't express but the database's interface can goes under **Set in the interface** as a step. One neither can express goes under **Left to screening**, with why. When a type-dependent limit can only be set with filters, offer two searches (one per type group, each with its filters, each exported) or leaving it to screening.
- **Example-paper check:** if `scope.md` lists example papers with DOIs, tell the user how to see, before exporting, whether the query finds them (for example add the database's DOI field with the example DOIs to the query, if `databases.md` lists one). A missing example paper is a reason to look at the terms, not a requirement.

Then write **How the databases differ** (truncation, phrase search, automatic plurals and spellings, proximity, which fields are searched, anything that makes the same terms find different records) and **Exporting**: for each database, BibTeX including abstracts and keywords, the file name `<prefix>.bib`, the per-export record limit from `databases.md`, and how to split a larger result set into `<prefix>_1.bib`, `<prefix>_2.bib`, ...

Fill in `Built from scope.md version N` from the scope's frontmatter.

## 5. Check

Run:

```
.venv/bin/python .claude/skills/search-queries/scripts/check_queries.py reviews/<name>
```

(Windows: `.venv\Scripts\python`.) It checks brackets and quotes, that every block term is in every query (or listed under Term differences), the sections and export prefixes against `scope.md`, field tags, `NOT`, wildcard stems and the IEEE Xplore limits. Fix every error. For each warning, fix it or tell the user why it stays. Run it again after every change to the queries.

## 6. Hand over and revise

1. Tell the user to read `reviews/<name>/search/queries.md`. List only the open points: `[unverified]` syntax to check when pasting, limits set in the interface or left to screening, ambiguous terms, and anything you were unsure of.
2. Ask them to paste each query into its database and report whether it runs and how many hits it gets. Record the counts in the run log when told them (database, date run, hits, query version).
3. When the user confirms or corrects a fact about a database (a query parsed, a filter exists, an export limit), update `databases.md` as its header says.
4. Revise until the user is satisfied, recording answers in `queries-log.md`. When nothing is open, tell them: "To approve, set `status: approved` in `reviews/<name>/search/queries.md`."

## Hit counts

The user decides whether a count is too high or too low; Claude never estimates counts. If the user hasn't said, ask.

1. To find what drives a count, offer diagnostic searches for the user to run: the query with one block left out (which block cuts most), or single broad terms alone (which term brings most). Give them ready to paste.
2. Propose fixes as a `multiSelect`, each with its topic reason: drop or narrow broad or ambiguous terms, add missing variants, phrases instead of separate words, proximity instead of AND, a narrower field. Every fix must be about what papers are on, never about which results they report.
3. A topic `NOT` (for example `AND NOT evacuation`) is an option only when hits are too high, offered with its risk: it drops every paper that mentions the term, including relevant ones. Use it only if the user picks it, and record that.
4. If the queries can't fix it, suggest a scope amendment as options, each with its topic reason (move a neighbouring area to Out, narrow a context, a start year, narrower document types). If the user picks one, amend `scope.md`:
   1. Set `status: draft` and add 1 to `version` in `scope.md`.
   2. Add a line under `scope-log.md` > Amendments (replacing `None.`): `- v<N> (<date>): <what changed, why>`.
   3. Make the change, show the diff, and tell the user the scope needs their approval again. Stop there: queries are written only from an approved scope.

## Versions

`version` in `queries.md` is the query version the run log refers to. It starts at 1.

- Before the queries have been run (no run log rows) and while never approved, edits don't change `version`.
- Any change to a query that has been run, or to an approved `queries.md`, follows these steps, in this order:
  1. If approved, set `status: draft`.
  2. Copy every current query into `queries-log.md` > Versions (replacing `None superseded yet.`) under `### v<N> (superseded <date>: <what changed, why>)`, one ```` ```text ```` block per database with its heading.
  3. Add 1 to `version`, make the change, run the check, and keep the run log rows: they name the version they ran.
  4. Tell the user to read the file, and that the changed queries need running again and approval.

If `search/` already holds `.bib` exports, they came from an earlier version: say which version (from the run log) and that they need exporting again from the new queries.
