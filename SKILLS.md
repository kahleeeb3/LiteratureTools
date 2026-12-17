# Literature review skills

The skills in `.claude/skills/` run a literature review with the user, one step at a time. This file describes what each skill does, the files they share and the rules they follow. Update it whenever a skill changes. Skills never refer to this file: each `SKILL.md` restates the rules it needs, so it runs on its own.

## Purpose

- Collect the sources on a topic without bias, usually aimed at a few research questions: not to prove a point or fill a particular gap.
- Any topic. Nothing in a skill is specific to one review; [research_areas.md](research_areas.md) shows the kind of topics.
- Short interviews, short files, simple queries. Claude drafts and does the mechanical work; the user decides at approval gates.

## Workflow

| Step | Skill | Writes | Then the user |
|---|---|---|---|
| 1 | `start-review` | `scope.md`, `criteria.md` | approves both |
| 2 | `search-queries` | `queries.md` | approves it, runs the searches, saves the exports in `bib/` |
| 3 | `screen-abstracts` (planned) | `bib/sources.bib`, `screening.csv`, clarifications in `criteria.md` | approves `criteria.md`, downloads the PDFs of `include` and `maybe` records into `pdfs/inbox/` |
| 4 | `collect-fulltext` (planned) | `pdfs/<key>.pdf`, `cache/fulltext/<key>.md` | downloads what's still missing and runs it again |
| 5 | `screen-fulltext` (planned) | `bib/included.bib`, final `criteria.md` | approves `criteria.md` |

Skills are built one at a time: test each on a real review, fix what breaks, and move on only after the user approves.

## Review folder

```
reviews/<name>/
├── scope.md          the subject: background and research questions
├── criteria.md       what is in and out: inclusion and exclusion criteria (I1, E1, ...) and limits
├── queries.md        concept blocks, one query per database, export steps, example papers, run log
├── screening.csv     (planned) one row per record: decisions and reasons
└── bib/
    ├── scopus.bib, wos.bib, ...   raw exports, named by the database's prefix (git-ignored)
    ├── sources.bib                every record found, deduplicated and keyed (tracked)
    └── included.bib               the final set (tracked)
```

PDFs (`pdfs/<key>.pdf`) and full text (`cache/fulltext/<key>.md`) are shared by all reviews and git-ignored: a paper has one citation key everywhere ([docs/paper-ids.md](docs/paper-ids.md)).

## Rules for every skill

1. **Approval gates.** `scope.md`, `criteria.md` and `queries.md` carry `status: draft` or `status: approved`, and a `version`. Only the user sets `approved`. A skill refuses to start until the files it reads are approved. Changing an approved file sets it back to `draft` and adds 1 to `version`. `scope.md` and `criteria.md` also get a dated line under `## Changes`; `queries.md` keeps every version that was run under `## Earlier versions`, with the date and the reason.
2. **Short interviews.** `AskUserQuestion`: up to 4 multiple-choice questions per call, recommended option first, at most 3 rounds for a new file. Ask only what changes the result; defaults cover the rest (language, document types) and the user edits them in the file. Never ask about methodology or for reasons.
3. **Short files.** One line per item, no interview history (git keeps it). Point the user to a file instead of pasting it, and list only the open points.
4. **Neutral.** Research questions ask what exists or how something is done, never leading ones. Criteria and search terms describe what a source is about, never its results, conclusions or quality. Drafts lean inclusive; the user narrows them.
5. **Never invent.** No made-up papers, keys, DOIs, quotes, page numbers, hit counts or database syntax.
6. **Related reviews.** Skills read the other reviews in `reviews/`. A topic another review covers is excluded as "covered by `<review>`"; a concept another review already searches starts from its terms.
7. **Scripts do mechanical work, Claude does judgment.** Parsing, deduplication, keys, PDF matching and CSV updates happen in scripts; no hand-editing of large `.bib` or `.csv` files. Re-running a script never loses a decision.
8. **Keep the conversation small.** Scripts hand out records in batches; never read all of `sources.bib` or `screening.csv` into the conversation. Screening batches may go to subagents, each given the current criteria.
9. **Traceable.** Every screening decision cites criteria IDs. A full-text exclusion also cites the page (`p. N`, from the full text's `<!-- page N -->` marker, which counts PDF pages).
10. **Style.** Concise. No em dashes.

## start-review

Turns a rough topic into `scope.md` (a title, a background of at most 4 sentences, 3 to 5 research questions) and `criteria.md` (inclusion and exclusion criteria, and limits on years, language and document types). Research question and criterion IDs are permanent: a dropped one is marked retired, never reused.

- Interview of at most 3 rounds: understand the topic (restate it, ask what's unclear); propose and refine neutral research questions; settle the unclear boundaries and the start year, with one narrowing question if the scope looks broad.
- Never asks about methodology, languages, document types or reasons. Defaults: English; journal articles, conference papers and reviews.
- Exclusions carry a few-word reason from the conversation, or "covered by `<review>`".

## search-queries

Turns the approved scope and criteria into `queries.md`: concept blocks and a paste-ready query per database.

- Starts simple: 2 or 3 blocks per search, about 5 to 10 terms per block, at most 3 searches. No proximity operators or `NOT` until a hit count calls for one and the user picks it.
- One question round: terms per block, databases (Scopus and Web of Science by default, plus a subject database where the field has one), example papers (DOIs checked at doi.org by `doi_lookup.py`).
- Syntax and export facts come from `search-queries/databases.md`, each tagged by how well it is confirmed. Limits from `criteria.md` go into the query where possible, else into an interface filter, else to screening. Document types are listed as types to keep, never subtracted.
- `check_queries.py` checks the file mechanically after every change.
- When the user reports hit counts, it offers diagnostic searches and fixes with topic reasons, or a change to the criteria. Superseded queries that were run stay at the end of the file.

## screen-abstracts (planned)

- Merge every export in `bib/` into `sources.bib` (script). Duplicates: same DOI, or same normalized title and first author with years at most one apart; near matches go to the user. Keep the most complete metadata and which databases found each record. Assign keys by [docs/paper-ids.md](docs/paper-ids.md), reusing the key another review's `sources.bib` gave the same DOI. Re-runs keep every key and decision.
- Report counts per database, duplicates, records without an abstract, and which example papers were found.
- Screen titles and abstracts against `criteria.md`: a calibration sample of about 20 for the user first, then batches of 25 to 50. Decisions `include`, `exclude`, `maybe`; exclude only when a criterion clearly fails; no abstract means `maybe`.
- Borderline cases go to the user. Answers become clarifications in `criteria.md`, and the records they affect are re-screened.
- A blind second pass re-screens every exclusion; disagreements go to the user. Report the agreement rate.

## collect-fulltext (planned)

- List the `include` and `maybe` records without a PDF; the user downloads them into `pdfs/inbox/`.
- A script matches each PDF by DOI (else title), moves it to `pdfs/<key>.pdf` without overwriting, and lists what it can't match. pdf2md converts the PDFs; a script checks that each full text's `citekey` and `doi` match its record.

## screen-fulltext (planned)

- Final `include` or `exclude` for each record with full text, read from `cache/fulltext/<key>.md`. Every exclusion cites a criterion and a page.
- Gaps in the criteria go to the user; `criteria.md` is refined and the affected records are re-checked.
- Writes `included.bib` and the counts for a flow diagram: records per database, duplicates, exclusions at each stage by reason, included.

## Code

- A skill is a folder with `SKILL.md`, its templates, and a `scripts/` folder where it needs deterministic code. Shared code goes in `.claude/skills/_shared/` (`common.py`: `repo_root()`, `normalize_doi`).
- Reuse `tools/pdf2md/src/pdf2md/meta.py` (`normalize_doi`, `doi_from_pdf_bytes`, `doi_from_text`, `usable_pdf_title`) and `tools/zotkit/zotkit/fulltext.py` (`parse`, `slice_pages`).
- Scripts run with the root `.venv`, standard library where possible; a needed package goes into `.venv` and `.claude/skills/_shared/requirements.txt`. The same inputs give the same outputs.
- Tests live in `.claude/skills/_shared/tests/`: `.venv/bin/python -m pytest .claude/skills`.
