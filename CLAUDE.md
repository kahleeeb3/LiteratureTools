# LiteratureTools

Literature reviews with Claude Code, run by the skills in `.claude/skills/`. [SKILLS.md](SKILLS.md) describes the skills, the review files and the rules they share: read it before changing a skill, and update it when a skill changes. [research_areas.md](research_areas.md) lists the user's planned reviews: when a review listed there is started, use its entry as the starting description and treat the other areas as related reviews.

## Reviews and papers
- One folder per review, `reviews/<name>/`: `scope.md`, `criteria.md`, `queries.md`, and `bib/` (database exports, git-ignored except `sources.bib` and `included.bib`).
- Never set `status: approved` in a review file. Only the user does.
- A paper is referenced by its citation key `<firstauthor>_<year>_<titleword>`, with the DOI as the secondary ID, and has one key in every review. Edge cases: [docs/paper-ids.md](docs/paper-ids.md).
- PDFs (`pdfs/<key>.pdf`, downloads in `pdfs/inbox/`) and full text (`cache/fulltext/<key>.md`) stay local and git-ignored, shared by all reviews. Quotes and evidence come from the full text: cite the key and the page marker (`p. 7`, from `<!-- page 7 -->`, which counts PDF pages).

## Conventions
- Never hard-wrap text in markdown files (skills, templates, review files, docs). Write each paragraph, list item and table row on one line, however long: editors and GitHub wrap it on screen. Start a new line only where markdown needs one: between paragraphs, list items, headings and table rows, and inside code blocks.
- Install Python packages only into the root `.venv` (`.venv/bin/python -m pip install ...`; Windows `.venv/Scripts/python`), never into the global Python. pdf2md has its own venv; never install its dependencies into the root one.
- Skill scripts live in `.claude/skills/<skill>/scripts/`; shared helpers and the tests of all skill scripts in `.claude/skills/_shared/`.

Tests, from the repo root:
```
.venv/bin/python -m pytest .claude/skills tools/zotkit/tests   # skill scripts; zotkit, incl. the pdf2md front-matter contract
tools/pdf2md/.venv/bin/python -m pytest tools/pdf2md/tests     # pdf2md (no models loaded)
```

## pdf2md (PDF → markdown)
`tools/pdf2md/` has its own venv (`tools/pdf2md/.venv`, Python 3.12, PyTorch + Docling). Setup and options: [tools/pdf2md/README.md](tools/pdf2md/README.md). Run it from the repo root (its paths are relative to the working directory):
```
tools/pdf2md/.venv/bin/pdf2md convert pdfs/   # -> cache/fulltext/<stem>.md (Windows: tools\pdf2md\.venv\Scripts\pdf2md)
tools/pdf2md/.venv/bin/pdf2md render          # rebuild .md from saved Docling JSON, no GPU
tools/pdf2md/.venv/bin/pdf2md doctor          # GPU / CUDA check
```
Read full text with grep across `cache/fulltext/*.md` and Claude's file tools.

## zotkit (`zot`): optional Zotero editing
For when the user wants to change their Zotero library; the skills don't use it. It is installed (editable) in the root `.venv`: run `.venv/bin/zot ...` (Windows `.venv/Scripts/zot`). Commands: [tools/zotkit/README.md](tools/zotkit/README.md#commands) or `zot --help`; what goes where in Zotero: [Conventions](tools/zotkit/README.md#conventions).
- All Zotero access goes through `zot` (the zotero.org Web API). Never edit `zotero.sqlite`. Changes reach Zotero desktop on its next sync.
- Credentials: `ZOTERO_API_KEY` (optional `ZOTERO_USER_ID`, `ZOTERO_GROUP_ID`) from the environment or `.env`. Never print `.env`.
- Bulk changes (more than 10 items), tag renames and deletes, and collection removals: run with `--dry-run` first, show the user the result, and apply only after they confirm.
- Tag by topic from the abstract (`zot show`) or the full text, not titles alone. Check `zot tags` first and reuse the user's tags and casing.
- Write commands touch only the item keys given: `fresh_items` in `tools/zotkit/zotkit/client.py` aborts otherwise. Keep that guard. `zot text` refuses a local file whose DOI disagrees with the item's: fix the cause, don't work around it.
- Never upload full text or PDFs to Zotero.
- To add a command, write a `cmd_*` function in `tools/zotkit/zotkit/commands/{read,write}.py` and register it in `cli.build_parser()`; dependencies go in `tools/zotkit/pyproject.toml`.
