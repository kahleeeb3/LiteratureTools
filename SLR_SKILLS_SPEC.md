# Systematic Literature Review Skills: Development Spec

## Purpose

I'm building a set of Claude Code skills that run a systematic literature review (SLR) with me, one stage at a time.
The goal is an unbiased way of collecting the sources on a topic, usually aimed at a set of research questions. It is
not about proving a point or filling a particular research gap. Claude handles the drafting, deduplication, PDF
matching and screening work. I make the decisions at defined approval gates.

We will build and test these skills **one at a time**, on a real review of mine. The skills are standalone: they
never name or depend on the review used to test them, and neither does this spec. Do not build ahead. For each
skill: build it, run it on real data with me, fix what breaks, and only move on after I approve.

**This spec is a living document.** It changes often while the skills are being built, as testing shows what works.
Claude may edit it whenever we agree on a change, and should, so it never falls behind the skills. When it changes,
check whether skills already built still match it and point out any that don't. Read the current version before
starting each skill rather than relying on an earlier reading. It will be deleted once all the skills are done.

## Context

- I'm a PhD student in Building Construction. I run SLRs often, on different topics, so nothing in a skill may be
  specific to one review.
- I run the searches myself in the databases `scope.md` lists (Scopus and Web of Science by default, sometimes others
  such as IEEE Xplore) and supply the `.bib` exports. I download the full-text PDFs myself.
- The skills live in this repo, `LiteratureTools`. Its tools:
  - `tools/pdf2md/` converts PDFs to markdown with a `<!-- page N -->` marker before every page and the paper's DOI
    in the front matter. It has its own venv and is fast only on a GPU. See `tools/pdf2md/README.md`.
  - `tools/zotkit/` (`zot`) edits a Zotero library. The SLR skills do not use Zotero.
- Papers are identified by citation key, following `docs/paper-ids.md`.

## Workflow

| Step | Who | What happens | Approval gate |
|---|---|---|---|
| 1 | Claude + me | Define the topic, questions and scope | `scope.md` |
| 2 | Claude + me | Write the database search queries | `search/queries.md` |
| (between 2 and 3) | Me | Run the searches, save the `.bib` exports into `search/` | None |
| 3 | Claude + me | Merge, deduplicate and key the records; screen titles and abstracts; draft the rulebook | `rulebook.md` |
| (between 3 and 4) | Me | Download PDFs of papers marked `include` or `maybe` into `pdfs/inbox/` | None |
| 4 | Claude + me | Match PDFs to keys, rename, convert, check every paper has the right full text | None |
| 5 | Claude + me | Full-text screening, finalize the rulebook | `rulebook.md` (final) |

Downloading and skill 4 repeat until every `include` and `maybe` paper has its full text or is marked not retrievable.

Later stages (per-paper summaries, coding papers into categories, answering questions with cited sources)
are **out of scope for now**. Keep the layout compatible with adding them later.

## Folder layout

```
LiteratureTools/
├── reviews/                        # tracked in git
│   └── <name>/
│       ├── scope.md                # skill 1: the decisions (what later skills read)
│       ├── scope-log.md            # skill 1: interview answers and amendments
│       ├── search/
│       │   ├── queries.md          # skill 2: current queries (what later skills read)
│       │   ├── queries-log.md      # skill 2: term decisions and superseded query versions
│       │   ├── scopus*.bib         # me: raw exports, one or more files, never edited
│       │   ├── wos*.bib            # me: raw exports, one or more files, never edited
│       │   ├── ieee*.bib           # me: likewise for each other database (prefix from queries.md)
│       │   ├── merged.bib          # skill 3
│       │   └── dedup_log.csv       # skill 3
│       ├── rulebook.md             # skill 3 drafts, skill 5 finalizes
│       ├── screening.csv           # skills 3, 4 and 5
│       ├── fulltext_todo.md        # skill 4: papers still missing a PDF
│       ├── fulltext_log.csv        # skill 4: which downloaded file became which key
│       └── prisma.md               # skill 5: PRISMA 2020 flow counts
├── pdfs/                           # shared by all reviews, git-ignored
│   ├── inbox/                      # me: downloaded PDFs, any file name
│   └── <key>.pdf                   # skill 4
├── cache/fulltext/<key>.md         # pdf2md output, shared by all reviews, git-ignored
└── .claude/skills/
    ├── _shared/                    # shared scripts and their tests
    ├── start-review/
    ├── search-queries/
    ├── screen-abstracts/
    ├── collect-fulltext/
    └── screen-fulltext/
```

PDFs and full text are shared across reviews because a paper has one key everywhere.

## Code

- Each skill is a folder with a `SKILL.md`, plus a `scripts/` folder where it needs deterministic code. Shared code
  (BibTeX parsing, key generation, reading and writing `screening.csv`, PRISMA counts) goes in `.claude/skills/_shared/`.
  `_shared/common.py` has `repo_root()` and `normalize_doi` (loaded from pdf2md's `meta.py`).
- **Each skill is self-contained.** This spec will be deleted once the skills are done, so a skill never references
  it, and skills never reference each other by number or name: each is run on its own. The files in `reviews/<name>/`
  are the only interface between steps. Each `SKILL.md` restates the rules below that it needs.
- Scripts run with the repo's root venv: `.venv/bin/python` (Windows: `.venv\Scripts\python`). Prefer the standard
  library. If a package is needed (for example a BibTeX parser, or a PDF text reader for skill 4), install it into
  `.venv` only and list it in `.claude/skills/_shared/requirements.txt`. pdf2md's venv is only for running pdf2md.
- Reuse existing code rather than rewriting it:
  - `tools/pdf2md/src/pdf2md/meta.py`: `normalize_doi`, `doi_from_pdf_bytes`, `doi_from_text`, `usable_pdf_title`
    (standard library only).
  - `tools/zotkit/zotkit/fulltext.py` (installed in `.venv`): `parse` reads a full-text file's front matter,
    `slice_pages` cuts out pages.
- Scripts get pytest tests in `.claude/skills/_shared/tests/`, covering at least key generation (every edge case in
  `docs/paper-ids.md`), deduplication and `screening.csv` round trips. Run: `.venv/bin/python -m pytest .claude/skills`.
- Scripts are safe to re-run: the same inputs give the same outputs, and nothing already decided is lost.

## Rules for every skill

1. **Approval gates.** `scope.md`, `queries.md` and `rulebook.md` start with frontmatter containing
   `status: draft` or `status: approved`. Only I set `approved`. Never change it yourself. A skill must refuse to
   start (and say why) if the file from the previous step is not `approved`. Any change to an approved file sets it
   back to `draft` first.
2. **Ask, don't guess.** When something is ambiguous, ask me. Group questions into batches rather than asking
   one at a time, and use multiple-choice questions where possible. Record my answers in the relevant file so
   they are never asked twice.
3. **Scripts do mechanical work, Claude does judgment.** Parsing `.bib` files, deduplication, generating keys,
   matching and renaming PDFs, and reading or writing `screening.csv` happen in scripts. Do not hand-edit large CSV
   or `.bib` files. Screening decisions and rule writing are Claude's job.
4. **Resumable.** Screening runs in batches and saves after each batch. If a run stops, the next run continues
   from the first undecided paper.
5. **Traceable.** Every screening decision cites rule IDs from `rulebook.md`. Every full-text exclusion also cites
   the section and page of `cache/fulltext/<key>.md` that justifies it. A page is the file's `<!-- page N -->` marker,
   written `p. N`; it counts PDF pages, not printed page numbers.
6. **Never invent anything.** No made-up papers, keys, DOIs, quotes or page numbers.
7. **One key per paper, everywhere.** Papers are referenced by citation key (`docs/paper-ids.md`). A key never
   changes once assigned, and keys are unique across all reviews.
8. **Keep the conversation small.** A review can have thousands of records. Don't read all of `merged.bib` or
   `screening.csv` into the conversation; scripts hand out one batch at a time. Screening batches may go to
   subagents, each given the current rulebook.
9. **Writing style.** Concise. No em dashes.
10. **Read `scope.md`, not its log.** Later skills take the scope from `scope.md`. `scope-log.md` is history: open it
    only when the reason behind a scope item matters.
11. **Neutral.** Research questions ask what exists or how something is done, never leading ones. Eligibility and
    screening rules describe what a paper is about: none may depend on a paper's results, conclusions, quality or
    agreement with a hypothesis. Every exclusion and every limit records why. Options Claude drafts lean inclusive.

## Skill 1: `start-review`

**Goal:** a complete, approved `scope.md` for a new review.

- Input: the review name and my rough description of the topic.
- Creates `reviews/<name>/` if it doesn't exist.
- Interviews me in rounds about:
  - topic and purpose (what the sources are for), and whether to follow a reporting methodology such as PRISMA 2020
    (optional; `None` is fine)
  - research questions, worded neutrally, with permanent IDs `RQ1`, `RQ2`, ... (a dropped RQ is marked retired, its
    ID never reused)
  - scope: population/context, concepts, application domain; each Out item with its reason
  - date range, languages and document types; each limit with its reason
  - databases (default: Scopus, Web of Science)
  - example papers (optional): papers I expect the search to find, a sanity check, not a requirement. Claude never
    suggests them. `start-review/scripts/doi_lookup.py` checks each DOI at doi.org (CSL JSON) and fills in author, year
    and title.
- Drafts `scope.md`. Then a breadth check: if Claude judges the scope too broad to screen (many RQs, many distinct
  areas, neighbouring fields, no year limit), it says so briefly and suggests ways to narrow it (drop or merge RQs,
  move a neighbouring area out, narrow a context, a start year, document types), each with a topic reason, for me to
  pick from. No estimated hit counts.
- Tells me to read `scope.md`, revises until I approve.

`scope.md` frontmatter: `status`, `version`. Sections: Title, Background, Research questions, Scope (in / out),
Eligibility basics (years, languages, document types), Databases, Example papers, Methods. The skill fills it from
`start-review/template.md`. Interview answers and amendments go in `scope-log.md` (`start-review/log-template.md`), not in
`scope.md`. Changing an approved `scope.md` sets `status: draft`, bumps `version` and adds a dated line under
`scope-log.md` > Amendments.

**Done when:** `scope.md` exists with `status: approved`.

## Skill 2: `search-queries`

**Goal:** approved, ready-to-paste queries for each database.

- Requires an approved `scope.md`.
- Breaks the research questions into concept blocks (for example: pedestrian, model type, setting). Few blocks,
  because each one cuts recall; a concept papers often leave unnamed is left to screening. An In item the main
  blocks can't reach gets its own line of blocks, joined with OR.
- Proposes synonyms, spelling variants and truncation for each block (grouped, since a question has at most 4
  options), and asks me to confirm, add or drop terms. No result or quality words as terms.
- Syntax and export facts come from `search-queries/databases.md`, built from the vendors' help pages, each fact
  tagged by how well it is confirmed (`[read]`, `[summary]`, `[secondary]`, `[unverified]`). Unverified facts are
  pointed out for me to check in the database; what I confirm is written back with the date.
- Writes a query in each database's own syntax for every database `scope.md` lists:
  - Scopus `TITLE-ABS-KEY(...)`
  - Web of Science `TS=(...)`
  - IEEE Xplore command search, limited to title, abstract and index-term fields
  - any other database: only from its documented syntax; anything uncertain is said, never guessed
- Puts the limits from `scope.md` (years, languages, document types) into each query, including a limit that applies
  to some document types only (for example a start year for primary studies but not for reviews). Where a database
  can't express a limit, the query leaves it out, `queries.md` says so, and screening applies it.
- Document-type limits list the types to keep and never subtract types, so a record that a database gives two types
  (for example a conference paper also labelled a book chapter) stays in when either type is wanted. Screening
  decides the rest.
- Explains anything the databases handle differently (for example truncation, phrase search, proximity operators and
  which fields are searched).
- Tells me how to export from each database: BibTeX including abstracts and keywords, saved under that database's file
  prefix (`scopus`, `wos`, `ieee`, ...). An export larger than the database allows in one file is split into
  `scopus_1.bib`, `scopus_2.bib`, `wos_1.bib`, and so on.
- Out-of-scope items never become terms. A topic `NOT` is offered only when hits are too high, with its risk stated,
  and used only if I pick it.
- `search-queries/scripts/check_queries.py reviews/<name>` checks the file mechanically (brackets and quotes, every
  block term in every query or listed under the section's term differences, sections and prefixes against
  `scope.md`, field tags, `NOT`, wildcard stems, IEEE Xplore limits). Claude writes the queries; the script is re-run
  after every change.
- If I report hit counts that are too high or too low, offers diagnostic searches (one block left out, a broad term
  alone), revises the queries, and when the queries alone can't fix it, suggests a scope amendment (which sets
  `status: draft` until I approve again). Every version is kept.

`queries.md` format: frontmatter `status`, `version` (the query version; bumped when a query that has been run, or an
approved file, changes). `Built from scope.md version N`. A concept-block table (terms in backticks, `; `-separated).
How the databases differ. One section per database, headed as `scope.md` names it, with its export file prefix, the
query in a code block (or several, when a limit needs separate searches), limits in the query, filters to set in the
interface, limits left to screening, term differences, and an example-paper check. Export steps. A run log table
(database, date run, hit count, query version) that I fill in or ask you to fill in. `queries-log.md` holds my answers
(Decisions) and the full text of every superseded version (Versions).

**Done when:** `queries.md` has `status: approved`. I then run the searches and add the `.bib` files.

## Skill 3: `screen-abstracts`

**Goal:** a deduplicated, keyed candidate set, a checked title/abstract decision for every paper, and an approved
rulebook.

- Requires an approved `queries.md`.

**Part A: merge, deduplicate and key (script)**
- Parses every raw export in `search/` (every `*.bib` except `merged.bib`), in each database's BibTeX export format
  (Scopus, WoS and IEEE Xplore to start). The database comes from the file name prefix listed in `queries.md`. A
  file whose prefix or format it doesn't know is reported to me, not guessed at.
- Finds duplicates by DOI first (normalized as in `docs/paper-ids.md`), then by normalized title (lowercase,
  punctuation stripped) plus first-author surname, allowing the years to differ by one (databases disagree on
  online-first versus issue year). Near matches that pass neither test, such as the same title with a different
  subtitle, are listed for me to decide, not merged.
- When merging, keeps the most complete metadata, especially the abstract, and records which databases found the
  paper.
- Assigns each paper its citation key as defined in `docs/paper-ids.md` (for example `helbing_1995_social`) and uses
  it as the entry key in `merged.bib`. Before assigning, reads the keys in every other review's `merged.bib`: a paper
  already keyed there (same DOI) keeps that key, and new keys must not collide with any existing key.
- Re-running with an added export keeps every existing key and decision; new papers get new rows.
- Writes `merged.bib` and `dedup_log.csv` (source file, original entry ID, title, kept key, match reason).
- Reports counts per source, duplicates removed, records with no abstract, and which example papers from
  `scope.md` are in `merged.bib`. A missing example paper is flagged for me to judge (it may point at a gap in the
  queries); it does not block screening.

**Part B: screening**
- Drafts an initial `rulebook.md` from `scope.md` before screening starts, and tells me to read it.
- Before the full run, screens a calibration sample of about 20 papers (a mix of likely includes, excludes and
  borderline cases) for me to check. Uses my corrections to fix the rulebook first.
- Screens titles and abstracts in batches (about 25 to 50). Decisions: `include`, `exclude`, `maybe`.
  - Exclude only when the title and abstract clearly fail a rule. When in doubt, `maybe`.
  - `maybe` means the paper might be eligible but the abstract isn't enough to tell. It goes to full text.
  - Papers with no abstract default to `maybe`, flagged in the reasoning.
- After each batch: write decisions, collect borderline cases, and ask me about them. Turn my answers into new or
  clarified rules. When a rule changes, re-screen the papers it affects: those whose reasoning cites the rule, and,
  for a new or broadened rule, every paper whose decision it could flip. List them before re-screening, and record
  the count in the changelog.

**Part C: second pass on exclusions**
- When every paper has a decision, a separate subagent re-screens every `exclude` blind: it gets the title, abstract
  and current rulebook, but not the first decision or its reasoning.
- Where it agrees, `ta_check` is `agree`. Where it doesn't, the paper comes to me in batches, with both reasonings.
  I decide: `upheld` (stays excluded) or `overturned` (my decision and reason replace the first). Gaps I point out
  become rule changes, re-screened as in Part B.
- Reports the agreement rate (`agree` / all exclusions) for the methods section.
- Then summarizes the counts and presents `rulebook.md` for approval.

**Done when:** every paper in `merged.bib` has a `ta_decision`, every exclusion has a `ta_check`, and `rulebook.md`
has `status: approved` at `stage: title-abstract`.

## Skill 4: `collect-fulltext`

**Goal:** every `include` and `maybe` paper has the right PDF at `pdfs/<key>.pdf` and its markdown at
`cache/fulltext/<key>.md`, or is marked not retrievable.

- Requires skill 3 to be done (`rulebook.md` approved at `stage: title-abstract`). Can be run any number of times.
- Writes `fulltext_todo.md`: a checklist of `include` and `maybe` papers still missing a PDF, with key, first author,
  year, title and DOI link. I download them into `pdfs/inbox/` under any file name.
- **Match (script).** For each inbox PDF, reads the DOI from the PDF's metadata or first page and matches it to
  `merged.bib`; without a DOI, matches the title from the metadata or first page. A confident match is moved to
  `pdfs/<key>.pdf` and logged in `fulltext_log.csv` (original file name, key, match method, date). Everything else
  stays in the inbox and is listed for me with the likely candidates: no match, several candidates, a match to a
  paper not marked `include` or `maybe`, a key that already has a PDF, or a file that looks like supplementary
  material or a different version of the paper. Never overwrite an existing `pdfs/<key>.pdf`.
- **Convert.** If `tools/pdf2md/.venv` exists on this computer, runs `pdf2md convert pdfs/` (it skips PDFs already
  converted) and shows me its warnings. Otherwise prints the command for me to run on a computer that has it.
- **Verify (script).** For every `include` and `maybe` paper, checks that the PDF and the markdown exist, that the
  markdown's front-matter `citekey` is the paper's key, and that its `doi` matches `merged.bib` (with no DOI, that the
  title matches). A mismatch means the wrong PDF: report it and leave the paper out of screening until it's fixed.
- Records the result in `screening.csv`: `fulltext` is `ok` once verified. When I say a paper can't be obtained,
  `fulltext` and `ft_decision` are `not-retrieved`, and `ft_reasoning` holds my reason.
- Reports: matched this run, left in the inbox, still missing, wrong PDFs.

**Done when:** every `include` and `maybe` paper has `fulltext` set to `ok` or `not-retrieved`, and nothing in the
inbox is waiting on a decision.

## Skill 5: `screen-fulltext`

**Goal:** a final include/exclude decision for every paper with full text, PRISMA counts, and a final rulebook.

- Requires skill 4 to be done, and `rulebook.md` either approved at `stage: title-abstract` or already at
  `stage: full-text` (a run in progress). On the first rule change in this phase it sets `stage: full-text` and
  `status: draft`.
- Screens each paper with `fulltext` = `ok` against the rulebook using `cache/fulltext/<key>.md`. Final decisions:
  `include` or `exclude`. No `maybe` after this phase.
- Each exclusion cites the rule ID, section and page, for example `E3: evaluated in simulation only (Section 4, p. 6)`.
  Each inclusion cites its rule IDs and the page where the main criterion is met.
- When a paper exposes a gap or ambiguity in a rule, asks me, then updates the rulebook and re-checks the papers it
  affects, as in skill 3 Part B.
- Whether to run the skill 3 Part C second pass on full-text exclusions too: ask me when we get here.
- When finished, writes `prisma.md` with the PRISMA 2020 flow counts (records per database, duplicates removed,
  records screened, excluded at title/abstract, reports sought, not retrieved, assessed in full text, excluded with
  counts per primary reason, included) and the second-pass agreement rate, reports them, and presents the final
  `rulebook.md` for approval.

**Done when:** every paper with `fulltext` = `ok` has an `ft_decision`, and `rulebook.md` has `status: approved` at
`stage: full-text`.

## File formats

### `screening.csv`

One row per paper in `merged.bib`, in the same order. Columns fill in as the paper moves through the phases. A value
changes only through a re-screen or my decision.

| column | set by | values |
|---|---|---|
| `key` | skill 3 | citation key from `merged.bib` |
| `title` | skill 3 | from `merged.bib`, for reading only |
| `ta_decision` | skill 3 | `include`, `exclude`, `maybe` |
| `ta_reasoning` | skill 3 | rule IDs, then a short explanation, e.g. `I1;I2: field study of crowd flow on a site` |
| `ta_check` | skill 3, Part C | exclusions only: `agree`, `upheld`, `overturned` |
| `fulltext` | skill 4 | `include` and `maybe` papers only: `ok`, `not-retrieved` |
| `ft_decision` | skills 4, 5 | `include`, `exclude`, `not-retrieved` |
| `ft_reasoning` | skills 4, 5 | rule IDs, explanation and page, e.g. `E3: evaluated in simulation only (Section 4, p. 6)`; for `not-retrieved`, why |

In an exclusion, the first rule ID is the primary reason. PRISMA counts exclusions by it.

### `rulebook.md`

```markdown
---
status: draft
stage: title-abstract
version: 1
---
# Rulebook: <name>

## Inclusion
- **I1** <rule>. Examples: <included paper keys>. Borderline: <how to decide>.

## Exclusion
- **E1** <rule>. Examples: <excluded paper keys>.

## Clarifications from Caleb
- <date>: <question> -> <answer> (affects I1, E2)

## Changelog
- v2 (<date>): <what changed, why, how many papers re-screened>
```

Rule IDs are permanent. A removed rule is marked retired and its ID is never reused.

## How we'll develop this

1. Read this spec, `docs/paper-ids.md` and `tools/pdf2md/README.md`, and ask me anything unclear before writing code.
2. Build skill 1 only. Run it with me to create a real review's `scope.md`.
3. Fix issues, then wait for my go-ahead before skill 2. Repeat for each skill.
4. For skill 3, test Part A on my real exports and show me the dedup report before starting Part B.
5. For skill 4, test matching on a real batch of downloaded PDFs and show me the proposed matches before moving
   anything the first time.
6. Keep this spec current: update it (and CLAUDE.md if commands or layout changed) as soon as we agree on a change,
   not only after a skill works, so the spec always matches the skills.
