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

## Paper IDs

### Primary: citation key
Format: `<firstauthor>_<year>_<titleword>`, all lowercase, joined by `_` (e.g. `ai_2020_ddlslam`).
Use it everywhere a paper is referenced: notes, CSVs, file names, prose.

- **firstauthor**: the first author's full surname, letters only. Accents and LaTeX escapes are stripped, and
  particles and multi-part names are joined: `G\'omez` → `gomez`, `Ul Islam` → `ulislam`, `van Nam` → `vannam`,
  `García-López` → `garcialopez`.
- **year**: the 4-digit publication year. Never a day or month.
- **titleword**: the first title word that isn't a skip word (`a`, `an`, `the`, `towards`), with everything
  except letters and digits removed.
  - Hyphens join a word: `DDL-SLAM:` → `ddlslam`, `Real-Time` → `realtime`.
  - Spaces, colons and en/em dashes end it: `LVIO-Fusion:Tightly…` → `lviofusion`, `LiDAR–Inertial` → `lidar`.
  - Digits stay: `SLAM2:` → `slam2`, `3D …` → `3d`.

### When two keys would be the same
1. The paper that already has the key keeps it. Keys never change after they're assigned.
2. The new paper adds the next non-skip title word: `zhang_2024_realtime` → `zhang_2024_realtimevisual`.
   Keep adding words until the key is unique.
3. If the titles are word-for-word identical (e.g. a conference version and a journal version), add
   `b`, `c`, … to the end instead.
4. Missing data: use `anon` when there's no author and `nd` when there's no year. Fix the key once, when the
   data is filled in, and before anything refers to it.

### Secondary: DOI
Store it lowercase and without the `https://doi.org/` prefix (e.g. `10.1109/access.2020.2991441`).
Use it to match papers across sources and catch duplicates, because a DOI never collides.
If a paper's key looks wrong or ambiguous, the DOI decides which paper it is.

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
