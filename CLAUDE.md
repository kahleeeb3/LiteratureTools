# zotkit

All Zotero access goes through the `zot` command. It uses the zotero.org Web API via pyzotero.
Never edit `zotero.sqlite` directly.

- zotkit is installed in the repo's virtual environment. Run it as `.venv/Scripts/zot ...` (or `.venv/Scripts/python -m zotkit ...`).
  The commands below write `zot` for short.
- Install Python packages only into `.venv` (`.venv/Scripts/python -m pip install ...`), never into the global Python.
  When you add a dependency, put it in `pyproject.toml`.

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
zot text KEY [--max-chars N]           # indexed PDF full text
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

## Rules
- Bulk changes (>10 items), tag renames/deletes, and collection removals: run with `--dry-run` first,
  show the user the result, and apply only after they confirm.
- When tagging by topic, base decisions on `show` (abstract) or `text` (full text), not titles alone.
  Check `tags` first and reuse the user's existing tag vocabulary/casing instead of inventing near-duplicates.
- Write commands only touch the exact item keys given: `fresh_items` in `zotkit/client.py` aborts if the
  server returns anything else. Keep that guard in place.
- Papers are referenced by citation key `<firstauthor>_<year>_<titleword>`, with the DOI as the secondary ID.
  See [docs/zotero-structure.md](docs/zotero-structure.md#paper-ids) for the edge cases.

## Code layout
`zotkit/cli.py` (argparse) → `zotkit/commands/{read,write}.py`. These use `zotkit/client.py`
(`client`, `fresh_items`, `apply_edits`), `zotkit/config.py` (settings) and `zotkit/format.py`.
To add a command, write a `cmd_*` function in the right commands module and register it in `cli.build_parser()`.
