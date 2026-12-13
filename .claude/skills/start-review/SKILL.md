---
name: start-review
description: Start a new literature review (an unbiased collection of the sources on a topic, usually aimed at research questions), or revise one, by interviewing the user and writing reviews/<name>/scope.md (background, research questions, scope, eligibility, databases, example papers). Use when the user wants to start or plan a literature review, define its research questions or scope, narrow a review that is too broad, or change a review's scope.
argument-hint: <review-name> [rough topic description]
---

# start-review: define the review's topic, questions and scope

Arguments: `$ARGUMENTS` (the review name, then the user's rough description of the topic, if given).

Goal: a complete `reviews/<name>/scope.md` that the user approves. It fixes the topic, the research
questions and the boundaries before any searching, so the collection of sources is not shaped by what turns up or by
what anyone expects to find. Work that depends on the scope document should not start until it says `approved`.

Two files:
- `scope.md` holds the result only: what was decided. Later steps read it, so keep it lean.
- `scope-log.md` holds the history: every interview answer and amendment, so nothing is asked twice and
  every decision can be traced.

## Rules

- **Never set `status: approved`.** Only the user does, by editing the file. If they say "approve it" in chat, tell
  them to change the line themselves. Never touch `status` except to set `draft` (see Amendments below).
- **Stay neutral.** The aim is an unbiased collection of the sources on a topic.
  1. Research questions ask what exists or how something is done ("What methods are used to...", "How is X
     measured..."), never leading ones ("Does X outperform Y?", "Why is X better..."). If the user's wording leads,
     point it out and offer a neutral version.
  2. Scope and eligibility describe what a paper is about. No rule may depend on a paper's results,
     conclusions, quality, or agreement with a hypothesis.
  3. Every out-of-scope item and every year, language and document-type limit records why.
  4. Options you draft lean inclusive and cover the topic's variants, synonyms and neighbouring areas, not only the
     ones you know best. The user narrows them, during the interview or after the breadth check (3.2).
- **Never invent anything.** No made-up papers, DOIs, authors, years, statistics, hit counts or claims about the
  literature. Background states only what the user said or confirmed. Never suggest example papers: they come only
  from the user.
- **Ask in batches, multiple choice.** Use `AskUserQuestion`: up to 4 questions per call, 2 to 4 options each,
  drafted by you from the user's description, recommended option first. The automatic "Other" answer covers free
  text. Keep labels short; put full wording (a whole research question, a scope item) in the option's description.
  Use `multiSelect` for lists (RQs, scope items, document types, databases). Ask plain-text questions only for things
  options can't cover, such as pasting DOIs.
- **Record every answer in `scope-log.md`** under Decisions (`<date>: <question> -> <answer>`), so nothing is asked
  twice. Write both files after every round.
- **Don't paste files into the chat.** Tell the user to read the file and list only the points that need them.
- **Writing style.** Concise. No em dashes, in chat or in the files.
- Dates are today's date, `YYYY-MM-DD`.

## 1. Start

1. Get the review name from the arguments. It must be lowercase kebab-case (`[a-z0-9]+(-[a-z0-9]+)*`), like
   `my-review-topic`. If it's missing or invalid, ask for it (suggest a valid form).
2. Create `reviews/<name>/` if it doesn't exist.
3. Check `reviews/<name>/scope.md`:
   - **Missing:** start the interview (section 2). If the arguments had no description, first ask the user to
     describe the topic in a few sentences. Create `scope-log.md` from [log-template.md](log-template.md) and record
     that description as its first decision (`<date>: starting description -> "<their words>"`).
   - **`status: draft`:** resume. Read `scope.md` and `scope-log.md`, tell the user in one or two lines what's done and
     what's `TBD`, then ask only about the `TBD` parts and anything they want changed. Check its title is the topic
     they mean. If it still has a Notes > Decisions or Notes > Amendments section (older format), first move those
     lines to `scope-log.md`.
   - **`status: approved`:** say the scope document is approved and there is nothing to do. Ask whether they want an
     amendment (including narrowing a review that turned out too broad). If yes, follow Amendments below.

## 2. Interview

Rounds, one `AskUserQuestion` call each unless noted. Merge or skip a round when the description already answers it,
but show the user what you took from the description so they can correct it. After each round, write `scope.md` from
[template.md](template.md) (fill what's answered, leave `TBD` elsewhere, keep `status: draft`) and add the answers to
`scope-log.md`.

1. **Topic and purpose.** What the topic is, why the sources are being collected, and what they will be used for
   (thesis chapter, paper, background for a model, ...). Then one methodology question: "Follow a reporting
   methodology?" with options `PRISMA 2020`, `PRISMA-ScR (scoping reviews)` and `None`. A methodology is optional;
   record the answer under Methods.
2. **Research questions.** Propose 3 to 5 neutral candidate RQs as a `multiSelect`. Then confirm the final wording
   and order. RQs get IDs `RQ1`, `RQ2`, ...; IDs are permanent. A dropped RQ after approval stays listed, marked
   `(retired <date>: reason)`, and its ID is never reused.
3. **Scope.** For each of population/context, concepts and application domain: inclusive candidate in-scope items,
   then out-of-scope items (`multiSelect`), each Out item with its reason. Ask about the boundary cases that will
   matter when deciding whether a paper is on topic (for example, a neighbouring field, a related method, or a paper
   whose setting is unnamed, simulated or mixed). Check that each Out item's reason covers exactly what the item
   excludes.
4. **Eligibility and databases.** Start year, end (default: the search date), languages, document types in and out,
   and databases. "No limit" is always an option; every limit chosen gets a reason. When a document type is out, ask
   how a paper counts if a database gives it two types (for example a conference paper also labelled a book
   chapter). Default databases: Scopus and Web of Science Core Collection; offer others only as options.
5. **Example papers (optional).** Ask the user (plain text) whether there are papers they expect the search to find:
   DOIs, or author, year and title for any without a DOI. "None" is a fine answer. Example papers are a check that the
   search finds the right kind of work; they illustrate the topic and never define scope or eligibility. Run:

   ```
   .venv/bin/python .claude/skills/start-review/scripts/doi_lookup.py DOI [DOI ...]
   ```

   (Windows: `.venv\Scripts\python`.) It prints one JSON record per DOI: `status` (`ok`, `not-found`, `error`),
   `doi` (normalized), `first_author`, `year`, `title`, ... Show the results as a table and flag:
   - `not-found`: the DOI doesn't exist. Ask for the right one, or record the paper without a DOI.
   - `error`: the lookup failed (network). Record the paper as given, `Checked` = `not checked`, and retry on the next
     run.
   - `ok`, but the title, author or year differs from what the user said: ask which paper they mean. A year off by one
     is usually online-first versus issue year: use the registry's year and say so.

   Record each paper with the registry's first-author surname, year and title, the normalized DOI, and
   `Checked` = `doi.org <date>`; a paper without a DOI gets the user's data and `no DOI`. Add only papers the user
   gave.

## 3. Draft and revise

1. Write the complete scope document (format: [template.md](template.md); sections in this order: title, Background,
   Research questions, Scope, Eligibility basics, Databases, Example papers, Methods). Methods holds only the
   user's methodology answer and anything else they said about method. No interview history in `scope.md`: that goes
   in `scope-log.md`.
2. **Breadth check.** Judge whether the scope is likely too broad to screen: many RQs, many In items spanning distinct
   research areas, neighbouring fields included, no year limit. Don't estimate hit counts; judge from the scope
   itself. If it looks broad, say so in two or three lines, naming what makes it broad, and suggest concrete ways to
   narrow it as a `multiSelect` (none is an option), each with its topic reason, for example: drop or merge RQs that
   aren't central to the stated purpose, move a neighbouring area to Out, narrow a context (for example indoor only),
   a start year, or narrower document types. Every suggestion must be about what papers are on, never about which
   papers or results it would keep. Apply what the user picks, with its reason, and record the choice in
   `scope-log.md`. If the scope looks manageable, say so in one line.
3. Tell the user to read `reviews/<name>/scope.md` and ask for changes, in a batch. Point out anything still `TBD`,
   anything you were unsure about, and any wording that may not be neutral.
4. Revise until the user is satisfied, recording answers in `scope-log.md`. While the scope document has never been
   approved, edits don't change `version`.
5. When nothing is `TBD` and the user is happy, tell them: "To approve, set `status: approved` in
   `reviews/<name>/scope.md`." The scope document is done when the file says `approved`.

## Amendments (changing an approved scope document)

Any change to an approved scope document, however small, follows these steps, in this order:
1. Set `status: draft` and add 1 to `version`.
2. Add a line under `scope-log.md` > Amendments (replacing `None.`): `- v<N> (<date>): <what changed, why>`.
3. Make the change, show the diff, and ask the user to approve again.

If `reviews/<name>/` holds files other than `scope.md` and `scope-log.md`, they were made from the previous version.
List them and warn that they may need another look when the change touches RQs, scope, eligibility, databases or
example papers.
