# zotkit

`zot`, a command that lets Claude Code read and write a Zotero library through the **zotero.org Web API**. Zotero desktop doesn't need to be running. Changes appear in the desktop app on its next sync.

## Setup (once per computer)

zotkit installs into the virtual environment at the repo root (`.venv/`), never into the global Python. From the repo root:

```
git clone https://github.com/kahleeeb3/LiteratureTools.git && cd LiteratureTools
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -e "tools/zotkit[dev]"
cp .env.example .env
```
With [uv](https://docs.astral.sh/uv/) instead: `uv venv .venv` and `uv pip install --python .venv -e "tools/zotkit[dev]"`.

`zot` only exists inside the venv. Either activate it first, or call it by its full path, e.g. `C:\path\to\LiteratureTools\.venv\Scripts\zot.exe` (macOS/Linux: `.venv/bin/zot`). You can also add `.venv\Scripts` to your PATH.

1. Create an API key at https://www.zotero.org/settings/keys/new and tick **Allow library access**, **Allow notes access** and **Allow write access**.
2. Put it in `.env` at the repo root as `ZOTERO_API_KEY=...`.
3. Run `zot status` to check it. It shows your user ID, what the key can do, and the item count.

`.venv\Scripts\python -m zotkit ...` works the same as `zot ...`.

## Commands

| Read | |
|---|---|
| `zot status` | check the key and the library |
| `zot search "query" [--tag T] [--collection KEY] [--fulltext] [--limit N]` | find papers |
| `zot list [--tag T] [--collection KEY] [--untagged] [--limit N \| --all]` | list papers |
| `zot show KEY...` | metadata, abstract, tags, notes and attachments |
| `zot text KEY [--pages 3-5] [--max-chars N]` | full text: the paper's local `cache/fulltext/<citekey>.md`, else the PDF text Zotero indexed |
| `zot collections` / `zot tags` | collection tree / tags with counts |

| Write (all take `--dry-run`) | |
|---|---|
| `zot tag KEY... --add T... --remove T...` | tag papers |
| `zot rename-tag OLD NEW` / `zot delete-tag T` | change tags library-wide |
| `zot add-to-collection COLL KEY...` / `zot remove-from-collection COLL KEY...` | file papers |
| `zot create-collection NAME [--parent KEY]` | new collection |
| `zot add-notes KEY --text "..."` or `--file notes.json` | attach notes; the JSON is a list of `{"parent": KEY, "text": "..."}` |
| `zot trash KEY... [--any-type]` | move to Zotero's Trash (recoverable); notes only, unless `--any-type` |

Add `--group ID` to any command to work in a group library. Most read commands take `--json`.

## Conventions

How to store knowledge about a paper when you do keep it in Zotero:

- **One item per paper**, with its citation key in the native `citationKey` field ([docs/paper-ids.md](../../docs/paper-ids.md)) and its DOI.
- **Labels go in tags**, from one fixed vocabulary. Coded labels are manual tags; publisher keywords are automatic tags (Zotero tag type 1), so the two never mix and Zotero's tag selector can hide the keywords.
- **Short, human-edited text goes in child notes**, whose first line is a heading naming the note type (`Summary`, `Coding`, `Context`); it becomes the note's title in Zotero. A Coding note gives the evidence for each tag: a short quote and its page (`p. 7`, the full text's page marker).
- **Files stay local.** No PDFs or full text in Zotero storage.
- Zotero has no edit history like git, and changes reach Zotero desktop on its next sync. Use a group library to share with co-authors.

## Using it from another project

Add this to that project's `CLAUDE.md`:

```
Papers, summaries and coding for this project live in Zotero collection <KEY>.
Read and update them with C:\path\to\LiteratureTools\.venv\Scripts\zot.exe (see LiteratureTools' CLAUDE.md for rules).
```

## Code

```
zotkit/            the package
  cli.py           command-line wiring
  config.py        settings (.env / environment); finds the repo root from its own path
  client.py        Web API client and the guarded fetch/edit/save cycle
  format.py        output formatting
  fulltext.py      the full-text markdown file: front matter, page slicing
  commands/        read.py, write.py
tests/             pytest: .venv/bin/python -m pytest tools/zotkit/tests
```
`tests/test_pdf2md_contract.py` checks that `fulltext.py` reads the front matter that [pdf2md](../pdf2md/README.md) writes.
