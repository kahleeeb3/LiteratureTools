# LiteratureTools

Literature reviews with Claude Code. Skills turn a rough topic into research questions, inclusion criteria and simple database search queries, and (planned) screen what the searches find. Claude drafts and does the mechanical work; you make the decisions. [SKILLS.md](SKILLS.md) describes the skills, and [research_areas.md](research_areas.md) lists the topics under review.

## Use

1. `/start-review <name> <a few sentences on the topic>` writes `reviews/<name>/scope.md` (the subject and research questions) and `criteria.md` (what is in and out). Read them, edit them, and set `status: approved` in both.
2. `/search-queries <name>` writes `reviews/<name>/queries.md`. Run each query in its database, report the hit counts, and save the BibTeX exports in `reviews/<name>/bib/`.
3. Screening skills come next (planned).

## Layout

```
.claude/skills/     the skills
reviews/<name>/     one review: scope.md, criteria.md, queries.md, bib/
research_areas.md   the topics under review and how they connect
docs/paper-ids.md   citation keys, DOIs, PDF and full-text files
pdfs/, cache/       PDFs and their full text, shared by all reviews (git-ignored)
tools/              pdf2md and zotkit
```

## Tools

- **[pdf2md](tools/pdf2md/README.md)** converts paper PDFs to markdown with a `<!-- page N -->` marker before every page, so quotes can cite a page. It runs Docling on an NVIDIA GPU (slowly on the CPU) and has its own virtual environment.
- **[zotkit](tools/zotkit/README.md)** provides `zot`, which reads and edits a Zotero library through the zotero.org Web API. Optional: the skills don't use it.

The skills' scripts run with the repo's root `.venv`; set it up as in [tools/zotkit/README.md](tools/zotkit/README.md#setup-once-per-computer).
