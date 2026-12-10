# Zotero structure for paper knowledge

One Zotero item per paper. The **citation key** (e.g. `ai_2020_ddlslam`) is the ID used everywhere.

```
Paper item              metadata, citationKey, collections
├─ Tags                 coded labels: Dynamic, Semantic-Geometric, …
├─ Note: Summary        short prose, first line = label
├─ Note: Coding         rationale / evidence for the tags
├─ Note: Context        how the paper fits the bigger picture
└─ File: fulltext.md    PDF converted to text (stored attachment, no PDF)
```

## Rules
- **Labels go in tags**, not prose. Use one fixed vocabulary.
- **Short, human-edited text goes in notes.** The first line is a heading naming the note type, which also becomes its title in Zotero.
- **Long machine-generated text goes in files.** `fulltext.md` is too big for a note. As a file, Claude can read it in parts.
- **No PDFs in Zotero storage.** The text file replaces them (≈10 MB for 178 papers).

## How Claude uses it
1. Tags and search narrow down the papers (cheap).
2. Read the Summary and Coding notes (small).
3. Open `fulltext.md` only when detail is needed.
4. For cross-paper questions, export one `.md` per paper to a git-ignored folder and grep it. The export is a disposable cache, not the source of truth.

## Caveats
- No edit history like git: the export doubles as a snapshot.
- Changes made with `zot` go through zotero.org and reach Zotero desktop on its next sync.
- Use a group library to share with co-authors.
