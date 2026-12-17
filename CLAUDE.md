# LiteratureTools

Systematic literature reviews (SLRs) with Claude Code, run by the skills in `.claude/skills/` and built one at a time from [SLR_SKILLS_SPEC.md](SLR_SKILLS_SPEC.md). Each review lives in `reviews/<name>/`, tracked in git (including its `.bib` and `.csv` files). The helper tools in `tools/` support the skills: pdf2md (`tools/pdf2md/`) converts PDFs to markdown, and zotkit (`tools/zotkit/`, the `zot` command) is an optional Zotero editor the skills don't use.

## Papers and files
- Papers are referenced by citation key `<firstauthor>_<year>_<titleword>`, with the DOI as the secondary ID. A paper has one key in every review. See [docs/paper-ids.md](docs/paper-ids.md) for the edge cases.
- PDFs (`pdfs/<citekey>.pdf`, downloads in `pdfs/inbox/`) and full text (`cache/fulltext/<citekey>.md`) stay local and git-ignored, shared by all reviews.
- Quotes and evidence come from the full text: cite the citation key and the page marker (`p. 7`, from `<!-- page 7 -->`, which counts PDF pages).
- Never set `status: approved` in a review file (`scope.md`, `queries.md`, `rulebook.md`). Only the user does.
- Install Python packages only into the root `.venv` (`.venv/bin/python -m pip install ...`; Windows `.venv/Scripts/python`), never into the global Python.

## Writing markdown
- Never hard-wrap text in markdown files (skills, templates, review files, docs). Write each paragraph, list item and table row on one line, however long: editors and GitHub wrap it on screen. Start a new line only where markdown needs one: between paragraphs, list items, headings and table rows, and inside code blocks.

## pdf2md (PDF → markdown)
`tools/pdf2md/` is a separate tool with its own venv (`tools/pdf2md/.venv`, Python 3.12, PyTorch + Docling). Never install its dependencies into the root `.venv`. Setup and options: [tools/pdf2md/README.md](tools/pdf2md/README.md). Run it from the repo root (its paths are relative to the working directory).
```
tools/pdf2md/.venv/bin/pdf2md convert pdfs/   # -> cache/fulltext/<stem>.md (Windows: tools\pdf2md\.venv\Scripts\pdf2md)
tools/pdf2md/.venv/bin/pdf2md render          # rebuild .md from saved Docling JSON, no GPU
tools/pdf2md/.venv/bin/pdf2md doctor          # GPU / CUDA check
```
Read full text with grep across `cache/fulltext/*.md` and Claude's file tools.

## zotkit (`zot`): optional Zotero editing
For when the user wants to change what is stored in their Zotero library. All Zotero access goes through `zot`, which uses the zotero.org Web API via pyzotero. Never edit `zotero.sqlite` directly.

- zotkit is installed (editable, from `tools/zotkit`) in the root `.venv`. Run it as `.venv/bin/zot ...` (Windows `.venv/Scripts/zot`, or `python -m zotkit ...`). The commands below write `zot` for short. When you add a zotkit dependency, put it in `tools/zotkit/pyproject.toml`.
- Credentials: `ZOTERO_API_KEY` (plus optional `ZOTERO_USER_ID` and `ZOTERO_GROUP_ID`) from the environment or the repo's `.env`. Never print the contents of `.env`.
- Changes go to zotero.org. Zotero desktop shows them after its next sync.
- Conventions for what goes where in Zotero: [tools/zotkit/README.md](tools/zotkit/README.md#conventions).

```
zot status
zot search "query" [--tag T] [--collection KEY] [--fulltext] [--limit N] [--json]
zot list [--tag T] [--collection KEY] [--untagged] [--limit N | --all] [--json]
zot show KEY [KEY...] [--json]        # metadata, abstract, tags, children
zot text KEY [--pages A-B] [--max-chars N]   # the item's local full text (else indexed PDF text)
zot collections [--json]
zot tags [--json]                      # tags with item counts
zot tag KEY... --add T... --remove T... [--dry-run]
zot rename-tag OLD NEW [--dry-run]
zot delete-tag T [--dry-run]
zot add-to-collection COLLKEY KEY... [--dry-run]
zot remove-from-collection COLLKEY KEY... [--dry-run]
zot create-collection NAME [--parent KEY] [--dry-run]
zot add-notes KEY --text "..." | --file notes.json [--dry-run]   # JSON: [{"parent": KEY, "text": "..."}]
zot trash KEY... [--any-type] [--dry-run]   # move to Zotero Trash (notes only by default)
```
Global flag `--group ID` targets a group library.

Rules for `zot`:
- Bulk changes (>10 items), tag renames/deletes, and collection removals: run with `--dry-run` first, show the user the result, and apply only after they confirm.
- When tagging by topic, base decisions on `show` (abstract) or the full text, not titles alone. Check `tags` first and reuse the user's existing tag vocabulary/casing instead of inventing near-duplicates.
- Write commands only touch the exact item keys given: `fresh_items` in `tools/zotkit/zotkit/client.py` aborts if the server returns anything else. Keep that guard in place.
- `zot text` refuses a local file whose DOI disagrees with the item's: fix the cause, don't work around it.
- Never upload full text or PDFs to Zotero.

## Code layout
zotkit's package is `tools/zotkit/zotkit/`: `cli.py` (argparse) → `commands/{read,write}.py`. These use `client.py` (`client`, `fresh_items`, `apply_edits`), `config.py` (settings; finds the repo root, `.env` and `cache/fulltext/` from its own path), `format.py` and `fulltext.py` (front matter and page markers of the full-text file, shared with `tools/pdf2md/src/pdf2md/meta.py`). To add a command, write a `cmd_*` function in the right commands module and register it in `cli.build_parser()`.

Tests, from the repo root:
```
.venv/bin/python -m pytest tools/zotkit/tests                 # zotkit, incl. the pdf2md front-matter contract
tools/pdf2md/.venv/bin/python -m pytest tools/pdf2md/tests    # pdf2md (no models loaded)
```
