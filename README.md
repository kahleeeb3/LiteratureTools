# zotkit

Tools that let Claude Code use a Zotero library as the place where literature-review knowledge lives.

## Why

Reviewing literature with Claude Code usually means the same steps every time:

1. Convert each PDF to text, so agents can read it cheaply.
2. Have Claude summarize each paper.
3. Sometimes code (label) the papers by topic.
4. Ask questions across the whole set.

These steps usually end up as markdown files in a separate git repo for each project. zotkit stores them in **Zotero** instead. Zotero already organizes papers across all your research topics, syncs between computers, and keeps the metadata. Any Claude Code session, in any project and on any computer, can then read and write that knowledge with one command: `zot`.

zotkit talks to the **zotero.org Web API**, so Zotero desktop doesn't need to be running. Changes appear in the desktop app on its next sync.

## Setup (once per computer)

Everything installs into a virtual environment in the repo (`.venv/`), never into the global Python.

```
git clone https://github.com/kahleeeb3/LiteratureTools.git && cd LiteratureTools
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -e .
cp .env.example .env
```

`zot` only exists inside the venv. Either activate it first, or call it by its full path, e.g.
`C:\path\to\zotkit\.venv\Scripts\zot.exe` (macOS/Linux: `.venv/bin/zot`). You can also add `.venv\Scripts` to your PATH.

1. Create an API key at https://www.zotero.org/settings/keys/new and tick **Allow library access**, **Allow notes access** and **Allow write access**.
2. Put it in `.env` as `ZOTERO_API_KEY=...`.
3. Run `zot status` to check it. It shows your user ID, what the key can do, and the item count.

`.venv\Scripts\python -m zotkit ...` works the same as `zot ...`.

## Converting PDFs (pdf2md)

`pdf2md/` turns PDFs into markdown Claude reads well (step 1 above). It runs Docling on an NVIDIA GPU, has its own
virtual environment because of PyTorch, and needs no Zotero credentials. Setup and options: [pdf2md/README.md](pdf2md/README.md).

```
pdf2md convert pdfs/                  # -> cache/fulltext/<citekey>.md
zot text KEY --pages 3-5              # read pages of a paper's local markdown
```

The markdown and the PDFs stay local; Zotero holds the metadata, notes and tags
([docs/zotero-structure.md](docs/zotero-structure.md#full-text-local)).

## Commands

| Read | |
|---|---|
| `zot status` | check the key and the library |
| `zot search "query" [--tag T] [--collection KEY] [--fulltext]` | find papers |
| `zot list [--tag T] [--collection KEY] [--untagged] [--all]` | list papers |
| `zot show KEY...` | metadata, abstract, tags, notes and attachments |
| `zot text KEY [--pages 3-5]` | full text: the paper's local `cache/fulltext/<citekey>.md`, else the PDF text Zotero indexed |
| `zot collections` / `zot tags` | collection tree / tags with counts |

| Write (all take `--dry-run`) | |
|---|---|
| `zot tag KEY... --add T... --remove T...` | tag papers |
| `zot rename-tag OLD NEW` / `zot delete-tag T` | change tags library-wide |
| `zot add-to-collection COLL KEY...` / `zot remove-from-collection COLL KEY...` | file papers |
| `zot create-collection NAME [--parent KEY]` | new collection |
| `zot add-notes KEY --text "..."` or `--file notes.json` | attach notes |
| `zot trash KEY... [--any-type]` | move to Zotero's Trash (recoverable) |

Add `--group ID` to any command to work in a group library. Most read commands take `--json`.

## Using it from another project

Add this to that project's `CLAUDE.md`:

```
Papers, summaries and coding for this project live in Zotero collection <KEY>.
Read and update them with C:\path\to\zotkit\.venv\Scripts\zot.exe (see zotkit's CLAUDE.md for rules).
```

## Layout

```
zotkit/            the package
  cli.py           command-line wiring
  config.py        settings (.env / environment)
  client.py        Web API client and the guarded fetch/edit/save cycle
  format.py        output formatting
  fulltext.py      the full-text markdown file: front matter, page slicing
  commands/        read.py, write.py
pdf2md/            PDF -> markdown converter (own pyproject and venv; see pdf2md/README.md)
tests/             zotkit tests (pytest)
docs/              design notes (zotero-structure.md: how paper knowledge is stored)
```

## Roadmap

- Storage conventions from [docs/zotero-structure.md](docs/zotero-structure.md): labelled Summary/Coding/Context notes,
  and migrating the existing notes and keyword tags to them.
- Look papers up by citation key, not only by Zotero item key.
- Export a collection's notes and tags to local markdown files, next to the full text, for fast cross-paper searching.
