# Paper IDs and files

One **citation key** (e.g. `ai_2020_ddlslam`) identifies a paper everywhere: in every review's `merged.bib` and
`screening.csv`, in file names, notes and prose. A paper has the same key in every review.

## Citation key
Format: `<firstauthor>_<year>_<titleword>`, all lowercase, joined by `_` (e.g. `ai_2020_ddlslam`).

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
1. The paper that already has the key, in any review's `merged.bib`, keeps it. Keys never change after they're
   assigned.
2. The new paper adds the next non-skip title word: `zhang_2024_realtime` → `zhang_2024_realtimevisual`.
   Keep adding words until the key is unique.
3. If the titles are word-for-word identical (e.g. a conference version and a journal version), add
   `b`, `c`, … to the end instead.
4. Missing data: use `anon` when there's no author and `nd` when there's no year. Fix the key once, when the
   data is filled in, and before anything refers to it.

## DOI (secondary ID)
Store it lowercase and without the `https://doi.org/` prefix (e.g. `10.1109/access.2020.2991441`).
Use it to match papers across sources and catch duplicates, because a DOI never collides.
If a paper's key looks wrong or ambiguous, the DOI decides which paper it is.

## PDFs
One `pdfs/<citekey>.pdf` per paper, shared by all reviews and git-ignored. Downloaded PDFs land in `pdfs/inbox/`
under any file name until they are matched to a key and renamed. The PDF is pdf2md's input, and the original for
figures and exact equations.

## Full text
Made by `pdf2md convert pdfs/` into `cache/fulltext/` (git-ignored, shared by all reviews). Read it with grep and
Claude's file tools.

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
  `doi` and `title` come from the PDF itself, so they show whether the PDF is the paper its key says.
  `source_sha256` shows whether the text matches a given PDF. `warnings` lists what to double-check
  ([tools/pdf2md/README.md](../tools/pdf2md/README.md#warnings)).
- **Body.** `# Title`, then a `<!-- page N -->` line before each PDF page (N counts the file's pages, not the printed
  page numbers). Headings at their real depth (`2.1` → `###`), tables as markdown tables, display equations as
  `$$ LaTeX $$`, figure captions without the images, and the reference list. No line is longer than ~1500 characters.
- **Citing.** Quote with the citation key and the page marker: `duives_2013_state, p. 7`. Check the PDF page when
  exact wording, an equation or a figure matters.
- **Docling JSON.** `cache/fulltext/_docling/` lets `pdf2md render` rebuild the markdown without the GPU.
- **Other computers.** The folder isn't in git. Copy or sync it together with the PDFs, or rebuild it there with
  pdf2md (`pdf2md render` needs only the `_docling/` folder, no GPU).
- **Size.** About 100 KB per paper.
