# LiteratureTools

Literature reviews with Claude Code, with the knowledge about each paper kept in Zotero. The helper tools live in
`tools/`: zotkit (`tools/zotkit/`, the `zot` command) and pdf2md (`tools/pdf2md/`). They support the review work and
are not its focus.

## Zotero (zotkit)
All Zotero access goes through the `zot` command. It uses the zotero.org Web API via pyzotero.
Never edit `zotero.sqlite` directly.

- zotkit is installed (editable, from `tools/zotkit`) in the repo's root virtual environment. Run it as `.venv/Scripts/zot ...` (or `.venv/Scripts/python -m zotkit ...`;
  on Linux/macOS `.venv/bin/zot`). The commands below write `zot` for short.
- Install Python packages only into `.venv` (`.venv/Scripts/python -m pip install ...`), never into the global Python.
  When you add a zotkit dependency, put it in `tools/zotkit/pyproject.toml`.

- Credentials: `ZOTERO_API_KEY` (plus optional `ZOTERO_USER_ID` and `ZOTERO_GROUP_ID`) from the environment or the repo's `.env`.
  Never print the contents of `.env`.
- Changes go to zotero.org. Zotero desktop shows them after its next sync.
- See README.md for what the project is for, and docs/zotero-structure.md for how paper knowledge should be stored.

## Commands
```
zot status
zot search "query" [--tag T] [--collection KEY] [--fulltext] [--limit N] [--json]
zot list [--tag T] [--collection KEY] [--untagged] [--limit N | --all] [--json]
zot show KEY [KEY...] [--json]        # metadata, abstract, tags, children
zot text KEY [--pages A-B] [--max-chars N]   # full-text markdown (else indexed PDF text)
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

## pdf2md (PDF → markdown)
`tools/pdf2md/` is a separate tool with its own venv (`tools/pdf2md/.venv`, Python 3.12, PyTorch + Docling). Never
install its dependencies into the root `.venv`. Setup and options: [tools/pdf2md/README.md](tools/pdf2md/README.md).
Run it from the repo root (its paths are relative to the working directory).
```
tools/pdf2md/.venv/bin/pdf2md convert pdfs/   # -> cache/fulltext/<stem>.md (Windows: tools\pdf2md\.venv\Scripts\pdf2md)
tools/pdf2md/.venv/bin/pdf2md render          # rebuild .md from saved Docling JSON, no GPU
tools/pdf2md/.venv/bin/pdf2md doctor          # GPU / CUDA check
```
Full text stays local: `cache/fulltext/<citekey>.md` (grep it across papers; `zot text KEY --pages A-B` reads pages).
Zotero holds metadata, notes and coding tags only: never upload full text or PDFs to it.

## Rules
- Bulk changes (>10 items), tag renames/deletes, and collection removals: run with `--dry-run` first,
  show the user the result, and apply only after they confirm.
- When tagging by topic, base decisions on `show` (abstract) or `text` (full text), not titles alone.
  Check `tags` first and reuse the user's existing tag vocabulary/casing instead of inventing near-duplicates.
- Write commands only touch the exact item keys given: `fresh_items` in `tools/zotkit/zotkit/client.py` aborts if the
  server returns anything else. Keep that guard in place.
- Quotes and coding evidence come from the full text: cite the citation key and the page marker (`p. 7`).
  `zot text` refuses a local file whose DOI disagrees with the item's: fix the cause, don't work around it.
- Papers are referenced by citation key `<firstauthor>_<year>_<titleword>`, with the DOI as the secondary ID.
  See [docs/zotero-structure.md](docs/zotero-structure.md#paper-ids) for the edge cases.

## Code layout
zotkit's package is `tools/zotkit/zotkit/`: `cli.py` (argparse) → `commands/{read,write}.py`. These use `client.py`
(`client`, `fresh_items`, `apply_edits`), `config.py` (settings; finds the repo root, `.env` and `cache/fulltext/`
from its own path), `format.py` and `fulltext.py` (front matter and page markers of the full-text file, shared with
`tools/pdf2md/src/pdf2md/meta.py`).
To add a command, write a `cmd_*` function in the right commands module and register it in `cli.build_parser()`.

Tests, from the repo root:
```
.venv/bin/python -m pytest tools/zotkit/tests                 # zotkit, incl. the pdf2md front-matter contract
tools/pdf2md/.venv/bin/python -m pytest tools/pdf2md/tests    # pdf2md (no models loaded)
```
