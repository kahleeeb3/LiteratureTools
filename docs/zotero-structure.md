# Zotero structure for paper knowledge

One Zotero item per paper. The **citation key** (e.g. `ai_2020_ddlslam`) is the ID used everywhere.

```
Paper item                  metadata, citationKey field, DOI, collections
├─ Tags                     coded labels: Dynamic, Semantic-Geometric, …
├─ Note: Summary            short prose, first line = heading
├─ Note: Coding             rationale and evidence for the tags (quotes with page numbers)
└─ Note: Context            how the paper fits the bigger picture
```
Zotero holds no files. The full text and the PDF of each paper are local files named by citation key
([below](#full-text-local)).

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

## Where things live
| What | Where | Why |
|---|---|---|
| Metadata, citation key, DOI | the item's fields (`citationKey` is a native field) | synced; the one source of truth |
| Coded labels | tags | cheap to filter (`zot list --tag`) |
| Summary, Coding, Context | child notes | short, human-edited, visible in Zotero |
| Full text | `cache/fulltext/<citekey>.md`, local | long, machine-made; Claude searches all papers at once and reads pages |
| PDFs | a local folder, one `<citekey>.pdf` per paper | pdf2md's input, and the original for figures and exact equations |
| Docling JSON | `cache/fulltext/_docling/` | lets `pdf2md render` rebuild the markdown without the GPU |

## Full text (local)
Made by `pdf2md convert` into `cache/fulltext/` (git-ignored). Read with grep and Claude's file tools, or
`zot text KEY --pages 3-5`, which finds the file by the item's citation key and checks that its DOI matches.

- **Name.** `<citekey>.md`, the same stem as the PDF.
- **Front matter.** YAML whose values are all JSON (so a ten-line parser reads it), written by pdf2md:
  ```
  ---
  citekey: "duives_2013_state"
  doi: "10.1016/j.trc.2013.02.005"
  title: "State-of-the-art crowd motion simulation models"
  pages: 17
  source_pdf: "duives_2013_state.pdf"
  source_sha256: "…"
  converter: "pdf2md 0.1.0 / docling 2.158.0 (formulas=on, ocr=regions)"
  converted: "2026-12-11"
  warnings: []
  ---
  ```
  `source_sha256` shows whether the text matches a given PDF. `warnings` lists what to double-check
  ([tools/pdf2md/README.md](../tools/pdf2md/README.md#warnings)).
- **Body.** `# Title`, then a `<!-- page N -->` line before each PDF page (N counts the file's pages, not the printed
  page numbers). Headings at their real depth (`2.1` → `###`), tables as markdown tables, display equations as
  `$$ LaTeX $$`, figure captions without the images, and the reference list. No line is longer than ~1500 characters.
- **Why not in Zotero.** Claude works faster and better on local files: one grep searches every paper and returns the
  matching lines with their page markers, and a quote can be checked against the PDF page. Through Zotero each paper is
  a separate download, and its full-text search only says which papers match.
- **Other computers.** The folder isn't in git. Copy or sync it together with the PDFs, or rebuild it there with
  pdf2md (`pdf2md render` needs only the `_docling/` folder, no GPU).
- **Size.** About 100 KB per paper: 4 MB for the 39 Pedestrian papers.

## Rules
- **Labels go in tags**, not prose. Use one fixed vocabulary.
- **Coded labels are manual tags; publisher keywords are automatic tags** (Zotero tag type 1). Then the two never mix,
  and Zotero's tag selector can hide the keywords.
- **Short, human-edited text goes in notes.** The first line is a heading naming the note type, which also becomes its
  title in Zotero. A Coding note gives the evidence for each tag: a short quote and its page (`p. 7`, the page marker).
- **Files stay local.** No PDFs or full text in Zotero storage; both live in folders named by citation key.

## Adding papers
1. Put the PDFs in a folder, each named `<citekey>.pdf` after the item's `citationKey`.
2. On a computer with a GPU: `pdf2md convert <folder>` → `cache/fulltext/`. Look at the warnings it prints.
3. Check one: `zot text KEY --pages 1` prints the file's first page if its name matches the item's citation key and
   its DOI agrees with the item's.

## How Claude uses it
1. Tags and search narrow down the papers (cheap): `zot list --tag …`, `zot search "…"`.
2. Read the Summary and Coding notes (small).
3. For the paper's own words, use the local full text: `grep -n "…" cache/fulltext/*.md` across papers, then
   `zot text KEY --pages 3-5` (or read the file) for detail. Quote with the citation key and page; check the PDF page
   when exact wording, an equation or a figure matters.
4. Write results back to Zotero: summaries and evidence as notes (`zot add-notes`), labels as tags (`zot tag`), with
   a dry run first for bulk changes.

## Not migrated yet
These existing data don't follow the rules above. Both are bulk changes: dry-run first, apply only after confirmation.
- The 255 one-sentence summary notes in Localization SLR have no `Summary` heading line.
- The Pedestrian keyword tags are manual tags with mixed casing (`Crowd simulation` / `crowd simulation`).

## Caveats
- No edit history like git: the export doubles as a snapshot.
- Changes made with `zot` go through zotero.org and reach Zotero desktop on its next sync.
- Use a group library to share with co-authors.
