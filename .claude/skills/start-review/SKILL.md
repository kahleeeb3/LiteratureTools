---
name: start-review
description: Start or revise a literature review. Interview the user briefly about what they want to look into, turn the answers into research questions, and write reviews/<name>/scope.md (subject and research questions) and reviews/<name>/criteria.md (what is in and out). Use when the user wants to start or plan a literature review, define or refine its research questions, or change what a review includes.
argument-hint: <review-name> [topic description]
---

# start-review: subject, research questions and criteria

Arguments: `$ARGUMENTS` (the review name, then the user's description of the topic, if given).

Goal: two short files the user approves before any searching, so the collection isn't shaped by what the searches turn up:
- `reviews/<name>/scope.md`: what the review is about and its research questions ([scope-template.md](scope-template.md)).
- `reviews/<name>/criteria.md`: what is in and out, as numbered criteria that screening will apply ([criteria-template.md](criteria-template.md)).

## Rules

- **Never set `status: approved`.** Only the user does, by editing the file. If they say "approve it" in chat, tell them to change the line themselves. Never touch `status` except to set `draft` (see Changes).
- **Short interview.** At most three rounds for a new review, one `AskUserQuestion` call each: up to 4 questions per call, 2 to 4 options each, drafted from what the user said, recommended option first. Short labels; full wording (a whole research question or criterion) goes in the option's description. The automatic "Other" answer covers free text. Skip any question the description already answers, and say what you took from it so the user can correct it.
- **Ask only what changes the result:** the subject, the research questions, or what counts as in or out. Never ask about a reporting methodology, languages, document types, or the user's reasons. Languages and document types take the template's defaults; the user edits them in the file.
- **Neutral.** The aim is an unbiased collection of the sources on a topic.
  - Research questions ask what exists or how something is done ("What methods are used to...", "How is X measured..."), never leading ones ("Does X outperform Y?"). If the user's wording leads, offer a neutral version.
  - Criteria describe what a source is about, never its results, conclusions or quality.
  - Drafted options lean inclusive; the user narrows them.
- **Never invent.** No made-up papers, statistics or claims about the literature. The background states only what the user said.
- **Short files.** One line per item: a title of at most 10 words, a background of at most 4 sentences, 3 to 5 research questions, at most about 8 inclusion and 8 exclusion criteria. Each exclusion carries a reason of a few words taken from the conversation, or "covered by `<review>`". No interview history in either file: git keeps the history.
- **Point to files, don't paste them.** Tell the user which file to read and list only the points that need them.
- **Writing style.** Concise. No em dashes, in chat or in the files.
- Dates are today's date, `YYYY-MM-DD`.

## Related reviews

Before the interview, read the title and research questions of every other `reviews/*/scope.md`, and any overview of planned reviews the user points to (for example a list of research areas). When this review touches a topic another review covers, make it an exclusion with the reason `covered by <review>`. Point out a research question that overlaps another review's.

## 1. Start

1. Get the review name from the arguments: lowercase kebab-case (`[a-z0-9]+(-[a-z0-9]+)*`). If it's missing or invalid, ask for it and suggest a valid one.
2. Create `reviews/<name>/` if it doesn't exist.
3. Check the files:
   - **No `scope.md`:** interview (section 2). The description comes from the arguments or a file the user points to; if neither has one, ask for a few sentences in plain text.
   - **Either file `status: draft`:** resume. Say in one line what's done and what's `TBD`, then ask only about that and anything the user wants changed.
   - **Both `status: approved`:** say there is nothing to do and ask whether they want to change something. If yes, follow Changes.

## 2. Interview

After each round, write both files from the templates: fill what's answered, `TBD` elsewhere, `status: draft`.

1. **Understand.** Restate the topic in two or three sentences. Ask only what's still unclear, for example what the sources are for, which aspects matter most (a `multiSelect` of drafted sub-topics), or the setting or population.
2. **Research questions.** Propose 3 to 5 neutral questions built from round 1, as a `multiSelect`. If the user brought their own, keep their order and offer a neutral rewording only where one leads. Merge this round with round 1 when the description already holds the questions. IDs `RQ1`, `RQ2`, ... are permanent: a question dropped after approval stays listed as `(retired <date>: <reason>)` and its ID is never reused.
3. **Boundaries.** Draft the criteria from the answers. Inclusion criteria are conditions every included source meets, with alternatives inside one criterion joined by "or". Exclusion criteria name topics that are out. Ask only about the genuinely unclear cases (a neighbouring field, a related method, a setting that is simulated, mixed or unnamed), plus the start year ("No limit" first unless the topic suggests a start). If the scope looks broad to screen (many questions spanning separate fields, no year limit), add one `multiSelect` of ways to narrow it, each with a topic reason, "None" included. Never suggest narrowing by results. Criterion IDs (`I1`, `E1`, ...) are permanent like RQ IDs.

## 3. Hand over

1. Tell the user to read `reviews/<name>/scope.md` and `reviews/<name>/criteria.md`. List only the open points: anything `TBD`, wording that may not be neutral, and the defaults they may want to change (language, document types).
2. Revise until they are satisfied. Until a file has been approved once, edits don't change its `version`.
3. When nothing is `TBD`: "To approve, set `status: approved` in both files."

## Changes

Any change to an approved file, however small, in this order:
1. Set `status: draft` and add 1 to `version` in that file.
2. Add a line under its `## Changes` section (create the section at the end if it's missing): `- v<N> (<date>): <what changed, why>`.
3. Make the change, show the diff, and ask the user to approve the file again.

If `reviews/<name>/queries.md` exists, say it was built from the earlier version and may need revising.
