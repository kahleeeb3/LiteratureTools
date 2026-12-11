# LiteratureTools

Systematic literature reviews (SLRs) with Claude Code. A set of Claude Code skills in `.claude/skills/` runs a review
with you one stage at a time: protocol, search queries, title/abstract screening, collecting the full texts, and
full-text screening. Claude drafts, deduplicates and screens; you decide at approval gates. Each review lives in its
own folder in `reviews/`, tracked in git.

The skills are being built one at a time from [SLR_SKILLS_SPEC.md](SLR_SKILLS_SPEC.md).

## Tools

Two helpers in `tools/` do mechanical work:

- **[pdf2md](tools/pdf2md/README.md)** turns paper PDFs into markdown that Claude reads well: reading order, headings,
  tables, LaTeX equations, and a `<!-- page N -->` marker before every page, so quotes can cite a page. It runs
  Docling on an NVIDIA GPU (or slowly on the CPU) and has its own virtual environment because of PyTorch.
- **[zotkit](tools/zotkit/README.md)** provides `zot`, which reads and edits a Zotero library through the zotero.org Web
  API (search, show, tags, collections, notes). It is optional: the review skills don't use it. It installs into the
  repo's `.venv/` and needs a Zotero API key in `.env`.

```
pdf2md convert pdfs/                  # pdfs/<citekey>.pdf -> cache/fulltext/<citekey>.md
zot search "crowd simulation"         # find papers in your Zotero library
```

## Layout

```
.claude/skills/    the SLR skills
reviews/<name>/    one review: protocol, queries, exports, merged.bib, rulebook, screening.csv (in git)
pdfs/              the papers, one <citekey>.pdf each, shared by all reviews (git-ignored)
pdfs/inbox/        downloaded PDFs waiting to be matched to a citation key
cache/fulltext/    pdf2md's markdown, one <citekey>.md each (git-ignored)
docs/paper-ids.md  citation keys, DOIs, and the PDF and full-text files
tools/             pdf2md and zotkit, each with its own pyproject
.env               Zotero credentials for zot (git-ignored; copy .env.example)
```

Papers are identified by citation key, `<firstauthor>_<year>_<titleword>` (e.g. `duives_2013_state`), with the DOI as
the secondary ID. See [docs/paper-ids.md](docs/paper-ids.md).
