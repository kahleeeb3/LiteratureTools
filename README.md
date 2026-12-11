# LiteratureTools

Literature reviews done with Claude Code, with a Zotero library as the place where the knowledge about each paper lives.

## Why

Reviewing literature with Claude Code usually means the same steps every time:

1. Convert each PDF to text, so agents can read it cheaply.
2. Have Claude summarize each paper.
3. Sometimes code (label) the papers by topic.
4. Ask questions across the whole set.

These steps usually end up as markdown files in a separate git repo for each project. Here they're stored in **Zotero**
instead. Zotero already organizes papers across all your research topics, syncs between computers, and keeps the
metadata. Any Claude Code session, in any project and on any computer, can then read and write that knowledge with one
command: `zot`. How it is stored is described in [docs/zotero-structure.md](docs/zotero-structure.md).

## Tools

Two helpers in `tools/` do the mechanical work:

- **[zotkit](tools/zotkit/README.md)** provides `zot`, which reads and writes the Zotero library through the zotero.org
  Web API (search, show, full text, tags, collections, notes). It installs into the repo's `.venv/` and needs a Zotero
  API key in `.env`.
- **[pdf2md](tools/pdf2md/README.md)** turns PDFs into markdown that Claude reads well (step 1 above). It runs Docling
  on an NVIDIA GPU, has its own virtual environment because of PyTorch, and needs no Zotero credentials.

```
pdf2md convert pdfs/                  # -> cache/fulltext/<citekey>.md
zot text KEY --pages 3-5              # read pages of a paper's local markdown
```

The markdown and the PDFs stay local; Zotero holds the metadata, notes and tags
([docs/zotero-structure.md](docs/zotero-structure.md#full-text-local)).

## Layout

```
tools/
  zotkit/          the `zot` command (own pyproject; installed into .venv/)
  pdf2md/          PDF -> markdown converter (own pyproject and venv)
docs/              design notes (zotero-structure.md: how paper knowledge is stored)
pdfs/              the papers, one <citekey>.pdf each (git-ignored)
cache/fulltext/    pdf2md's markdown, one <citekey>.md each (git-ignored)
.env               Zotero credentials (git-ignored; copy .env.example)
```

## Roadmap

- Storage conventions from [docs/zotero-structure.md](docs/zotero-structure.md): labelled Summary/Coding/Context notes,
  and migrating the existing notes and keyword tags to them.
- Look papers up by citation key, not only by Zotero item key.
- Export a collection's notes and tags to local markdown files, next to the full text, for fast cross-paper searching.
