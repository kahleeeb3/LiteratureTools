---
name: start-review
description: Start a new literature review (an unbiased collection of the sources on a topic, usually aimed at research questions), or revise one, by interviewing the user and writing reviews/<name>/scope.md (background, research questions, scope, eligibility, databases, example papers). Use when the user wants to start or plan a literature review, define its research questions or scope, or change a review's scope.
argument-hint: <review-name> [rough topic description]
---

# start-review: define the review's topic, questions and scope

Arguments: `$ARGUMENTS` (the review name, then the user's rough description of the topic, if given).

Goal: a complete `reviews/<name>/scope.md` that the user approves. It fixes the topic, the research
questions and the boundaries before any searching, so the collection of sources is not shaped by what turns up or by
what anyone expects to find. Work that depends on the scope document should not start until it says `approved`.

## Rules

- **Never set `status: approved`.** Only the user does, by editing the file. If they say "approve it" in chat, tell
  them to change the line themselves. Never touch `status` except to set `draft` (see Amendments below).
- **Stay neutral.** The aim is an unbiased collection of the sources on a topic.
  1. Research questions ask what exists or how something is done ("What methods are used to...", "How is X
     measured..."), never leading ones ("Does X outperform Y?", "Why is X better..."). If the user's wording leads,
     point it out and offer a neutral version.
  2. Scope and eligibility describe what a paper is about. No rule may depend on a paper's results, conclusions,
     quality, or agreement with a hypothesis.
  3. Every out-of-scope item and every year, language and document-type limit records why.
  4. Options you draft lean inclusive and cover the topic's variants, synonyms and neighbouring areas, not only the
     ones you know best. The user narrows them.
- **Never invent anything.** No made-up papers, DOIs, authors, years, statistics or claims about the literature.
  Background states only what the user said or confirmed. Never suggest example papers: they come only from the user.
- **Ask in batches, multiple choice.** Use `AskUserQuestion`: up to 4 questions per call, 2 to 4 options each,
  drafted by you from the user's description, recommended option first. The automatic "Other" answer covers free
  text. Keep labels short; put full wording (a whole research question, a scope item) in the option's description.
  Use `multiSelect` for lists (RQs, scope items, document types, databases). Ask plain-text questions only for things
  options can't cover, such as pasting DOIs.
- **Record every answer in the file**, so nothing is asked twice. Write after every round.
- **Writing style.** Concise. No em dashes, in chat or in the file.
- Dates are today's date, `YYYY-MM-DD`.

## 1. Start

1. Get the review name from the arguments. It must be lowercase kebab-case (`[a-z0-9]+(-[a-z0-9]+)*`), like
   `pedestrian-modeling`. If it's missing or invalid, ask for it (suggest a valid form).
2. Create `reviews/<name>/` if it doesn't exist.
3. Check `reviews/<name>/scope.md`:
   - **Missing:** start the interview (section 2). If the arguments had no description, first ask the user to
     describe the topic in a few sentences. Record that description as the first line of Notes > Decisions
     (`<date>: starting description -> "<their words>"`).
   - **`status: draft`:** resume. Read it, tell the user in one or two lines what's done and what's `TBD`, then ask
     only about the `TBD` parts and anything they want changed. Check its title is the topic they mean.
   - **`status: approved`:** say the scope document is approved and there is nothing to do. Ask whether they want an
     amendment. If yes, follow Amendments below.

## 2. Interview

Rounds, one `AskUserQuestion` call each. Merge or skip a round when the description already answers it, but show the
user what you took from the description so they can correct it. After each round, write the file from
[template.md](template.md): fill what's answered, leave `TBD` elsewhere, keep `status: draft`.

1. **Topic and purpose.** What the topic is, why the sources are being collected, and what they will be used for
   (thesis chapter, paper, background for a model, ...). Then one methodology question: "Follow a reporting
   methodology?" with options `PRISMA 2020`, `PRISMA-ScR (scoping reviews)` and `None`. A methodology is optional;
   record the answer under Notes > Methods.
2. **Research questions.** Propose 3 to 5 neutral candidate RQs as a `multiSelect`. Then confirm the final wording
   and order. RQs get IDs `RQ1`, `RQ2`, ...; IDs are permanent. A dropped RQ after approval stays listed, marked
   `(retired <date>: reason)`, and its ID is never reused.
3. **Scope.** For each of population/context, concepts and application domain: inclusive candidate in-scope items,
   then out-of-scope items (`multiSelect`), each Out item with its reason. Ask about the boundary cases that will
   matter when deciding whether a paper is on topic (for example, a neighbouring field or a related method).
4. **Eligibility and databases.** Start year, end (default: the search date), languages, document types in and out,
   and databases. "No limit" is always an option; every limit chosen gets a reason. Default databases: Scopus and Web
   of Science Core Collection; offer others only as options.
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
   Research questions, Scope, Eligibility basics, Databases, Example papers, Notes). Notes > Methods holds only the
   user's methodology answer and anything else they said about method.
2. Show the whole file in the chat (it's short) and ask for changes, in a batch. Point out anything still `TBD`,
   anything you were unsure about, and any wording that may not be neutral.
3. Revise until the user is satisfied. Answers to clarifying questions go under Notes > Decisions
   (`<date>: <question> -> <answer>`). While the scope document has never been approved, edits don't change `version`.
4. When nothing is `TBD` and the user is happy, tell them: "To approve, set `status: approved` in
   `reviews/<name>/scope.md`." The scope document is done when the file says `approved`.

## Amendments (changing an approved scope document)

Any change to an approved scope document, however small, follows these steps, in this order:
1. Set `status: draft` and add 1 to `version`.
2. Add a line under Notes > Amendments (replacing `None.`): `- v<N> (<date>): <what changed, why>`.
3. Make the change, show the diff, and ask the user to approve again.

If `reviews/<name>/` holds files other than `scope.md`, they were made from the previous version. List them and
warn that they may need another look when the change touches RQs, scope, eligibility, databases or example papers.
