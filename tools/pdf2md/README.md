# pdf2md

Converts paper PDFs into markdown that Claude Code reads well: correct reading order across columns, real section
headings, tables as markdown tables, equations as LaTeX, figure captions, the reference list, and a
`<!-- page N -->` marker before every page. It uses [Docling](https://github.com/docling-project/docling) (MIT license)
on an NVIDIA GPU, or on the CPU.

pdf2md only reads PDFs and writes local files. It needs no Zotero credentials.
Its output stays local; `zot text KEY --pages 3-5` reads it by the paper's Zotero item
(see [docs/zotero-structure.md](../../docs/zotero-structure.md#full-text-local)).

## Setup (once per computer)

pdf2md has its own virtual environment, `tools/pdf2md/.venv`, because PyTorch and the models take several GB and zotkit
shouldn't carry them. It uses [uv](https://docs.astral.sh/uv/), which also fetches Python 3.12 (ML packages support
it well) and the PyTorch build that matches your NVIDIA driver.

Linux / WSL (e.g. the GTX 1660 Ti machine):
```
curl -LsSf https://astral.sh/uv/install.sh | sh
cd LiteratureTools
uv venv tools/pdf2md/.venv --python 3.12
export PATH="$PATH:/usr/lib/wsl/lib"     # WSL only: lets uv find nvidia-smi and pick the CUDA build
uv pip install --python tools/pdf2md/.venv -e "tools/pdf2md[dev]" --torch-backend=auto
tools/pdf2md/.venv/bin/pdf2md doctor
```
If `doctor` reports a `+cpu` torch, uv didn't see the GPU. Reinstall with
`--torch-backend=auto --reinstall-package torch --reinstall-package torchvision` once `nvidia-smi` runs.

Windows (e.g. the RTX 3060 machine), in PowerShell:
```
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
cd LiteratureTools
uv venv tools\pdf2md\.venv --python 3.12
uv pip install --python tools\pdf2md\.venv -e "tools\pdf2md[dev]" --torch-backend=auto
tools\pdf2md\.venv\Scripts\pdf2md doctor
```

`doctor` should show `CUDA available` and your GPU. Under WSL the Windows NVIDIA driver provides CUDA; don't install a
Linux driver. The first `convert` downloads Docling's models (a few hundred MB) into the Hugging Face cache.

## Use

Name each PDF by its citation key (`duives_2013_state.pdf`), because that becomes the file name and the key
`zot text` looks it up by. Run from the repo root (the default paths are relative to it); `pdf2md` below means
`tools/pdf2md/.venv/bin/pdf2md` unless the venv is activated:

```
pdf2md convert pdfs/                       # every PDF in the folder -> cache/fulltext/
pdf2md convert pdfs/duives_2013_state.pdf --force
pdf2md render                              # rebuild the .md files from saved Docling JSON (no GPU)
pdf2md doctor                              # check Python, PyTorch, CUDA and the GPU
```

`convert` skips PDFs that are unchanged since the last run with the same settings, so you can rerun it on a growing
folder. A PDF that fails is recorded, and the run continues. It prints one line per PDF with its pages, time, peak GPU
memory and warnings.

| Option | |
|---|---|
| `--out DIR` | output folder (default `cache/fulltext`, git-ignored) |
| `--device auto\|cuda\|cpu` | default: the GPU if PyTorch sees one |
| `--ocr auto\|always\|never` | auto: use the PDF's text layer, OCR the regions that have none (e.g. tables embedded as images) and pages whose fonts give garbled text; OCR scanned PDFs fully. `always`: OCR every page. `never`: text layer only (fastest) |
| `--no-formulas` | leave equations as `<!-- formula-not-decoded -->` (faster) |
| `--batch-size N` | pages per model batch. The default comes from GPU memory: 4 on 6 GB, 16 on 12 GB |
| `--force` | convert again even if unchanged |

## Output

```
cache/fulltext/
  duives_2013_state.md          the paper
  _docling/duives_2013_state.json   lossless Docling document (`pdf2md render` reads it)
  _manifest.jsonl               one record per PDF: sha256, settings, pages, seconds, peak VRAM, warnings
```

Each `.md` starts with front matter. Every value is JSON, so it's also valid YAML:
```
---
citekey: "duives_2013_state"
doi: "10.1016/j.trc.2013.02.005"
title: "State-of-the-art crowd motion simulation models"
pages: 25
source_pdf: "duives_2013_state.pdf"
source_sha256: "…"
converter: "pdf2md 0.1.0 / docling 2.158.0 (formulas=on, ocr=regions)"
converted: "2026-12-11"
warnings: []
---
# State-of-the-art crowd motion simulation models

<!-- page 1 -->

…
```
Page numbers are PDF pages (1 = first page of the file), not the journal's printed page numbers. No line is longer
than ~1500 characters; longer paragraphs are split at sentence ends, because Claude Code's Read tool cuts lines at 2000.

### Warnings
| Warning | Meaning / what to do |
|---|---|
| `no-doi` | no DOI found in the PDF. Fine if the paper has none; `zot text` then can't cross-check the file against the item's DOI |
| `low-text-pages:3,7` | pages with almost no text: usually full-page figures. If they're text pages, rerun with `--ocr always` |
| `glyph-artifacts:N` | N characters the PDF's fonts don't map to text. If the text reads garbled, rerun with `--ocr always` |
| `formulas-not-decoded:N` | N equations without LaTeX (always the case with `--no-formulas`). Together with `model-errors`, rerun the file with `--force` |
| `no-references-heading` | no References section was recognised |
| `long-lines:N` | lines over 2000 characters (usually a very wide table) |
| (in the text) `Table text (structure not recognised):` | a table Docling couldn't split into cells (e.g. a large landscape table) or took for a picture: its text from the PDF, row by row where the PDF allows. Look at the PDF for the layout |
| `ocr-full` | the PDF had little or no text layer (a scan), so every page was OCRed: check the text |
| `partial-conversion` | Docling hit an error or the time limit on some pages |
| `model-errors:N` | a model batch failed twice (usually GPU out of memory); its output, e.g. some equations' LaTeX, is missing. pdf2md already retried once |
| `line-numbers-removed:N` | the PDF is a manuscript with numbered lines; N margin line numbers were taken out of the text |

## Speed and GPU memory

Measured on the GTX 1660 Ti (6 GB):

| | |
|---|---|
| typical paper | 0.2–1.5 s per page, 1.5–3 GB GPU memory |
| equation-heavy paper | ~6 s per page: each equation is decoded to LaTeX by a small vision-language model |
| peak GPU memory with formulas | ~5.6 GB, so 6 GB is the minimum. On a smaller GPU use `--no-formulas` |

The first run in a session also loads the models (~15 s). An RTX 3060 (12 GB) gets larger batches automatically.

## Troubleshooting

- `doctor` shows `+cpu` or `CUDA NOT available`: see the setup notes above (on WSL, `nvidia-smi` must be on PATH when installing).
- `Error processing code/formula batch: CUDA … out of memory`: the formula model needs ~5.6 GB and the Windows desktop
  also uses the GPU's memory. pdf2md retries the PDF once. If it fails again, close GPU-heavy programs and rerun
  that file with `--force`, or use `--no-formulas`.
- `Failed to find C compiler` from Triton: transformers tried to use kernels from the Hugging Face Hub. pdf2md turns
  them off (`USE_HUB_KERNELS=NO`); if you call Docling yourself, set that variable too.
- A table comes out as `Table text (structure not recognised): …` or with cells in the wrong columns: the table is too
  large, printed sideways, or embedded as an image. The text is there; check the PDF page for the layout.
- A table is missing except for its caption: Docling took it for a picture and the PDF has no text for it (a picture
  of a table). Read it from the PDF page.

## Code

In `src/pdf2md/`: `cli.py` (argparse) → `convert.py` (Docling settings, OCR decision, manifest) → `render.py` (markdown, page markers,
cleanup; paragraphs that Docling merged across a page break are split back at the break) with `meta.py` (DOI, title, front matter) and `quality.py` (warnings). `render.py`, `meta.py` and
`quality.py` load no models; their tests run in seconds: `tools/pdf2md/.venv/bin/python -m pytest tools/pdf2md/tests`.
The front-matter format is shared with `tools/zotkit/zotkit/fulltext.py`; `tools/zotkit/tests/test_pdf2md_contract.py`
checks they agree.
