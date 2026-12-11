"""Run Docling over PDFs: device and batch size, the OCR decision, and the incremental manifest."""
from __future__ import annotations

import datetime
import hashlib
import json
import logging
import os
import re
import time
from importlib.metadata import version
from pathlib import Path

from pdf2md import __version__
from pdf2md import meta as M
from pdf2md.render import write_markdown

log = logging.getLogger("pdf2md")

# transformers otherwise swaps in Triton kernels from the Hugging Face Hub (e.g. Liger RMSNorm) for the formula
# model, and Triton needs a C compiler at run time. The plain PyTorch layers work everywhere, Windows included.
# With gcc installed (GTX 1660 Ti, 2026-12) the kernels were ~5% faster on the most formula-heavy paper, within
# run-to-run noise, and changed no text, so they stay off. Set USE_HUB_KERNELS=YES to try them.
os.environ.setdefault("USE_HUB_KERNELS", "NO")

MANIFEST = "_manifest.jsonl"
DOCLING_DIR = "_docling"
TEXT_MIN = 20  # alphanumeric characters for a page to count as having a text layer
_ALNUM = re.compile(r"[A-Za-z0-9]")


# --------------------------------------------------------------------------- inputs and manifest

def collect_pdfs(inputs: list[Path]) -> list[Path]:
    pdfs = []
    for p in inputs:
        if p.is_dir():
            pdfs += sorted(f for f in p.iterdir() if f.suffix.lower() == ".pdf")
        elif p.is_file() and p.suffix.lower() == ".pdf":
            pdfs.append(p)
        else:
            raise SystemExit(f"error: not a PDF or folder: {p}")
    stems: dict[str, Path] = {}
    for p in pdfs:
        if p.stem in stems and stems[p.stem].resolve() != p.resolve():
            raise SystemExit(f"error: two PDFs would both become {p.stem}.md: {stems[p.stem]} and {p}")
        stems[p.stem] = p
    return list(stems.values())


def load_manifest(out: Path) -> dict[str, dict]:
    path = out / MANIFEST
    recs = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                recs[rec["stem"]] = rec
    return recs


def save_manifest(out: Path, recs: dict[str, dict]):
    tmp = out / (MANIFEST + ".tmp")
    tmp.write_text("".join(json.dumps(recs[k], ensure_ascii=False) + "\n" for k in sorted(recs)), encoding="utf-8")
    tmp.replace(out / MANIFEST)


# --------------------------------------------------------------------------- hardware

def pick_device(want: str) -> str:
    import torch

    if want == "cpu":
        return "cpu"
    if torch.cuda.is_available():
        return "cuda"
    if want == "cuda":
        raise SystemExit("error: --device cuda, but PyTorch sees no CUDA GPU (run `pdf2md doctor`)")
    if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def auto_batch_size(device: str) -> int:
    """Pages per model batch. 6 GB (GTX 1660 Ti) → 4, 12 GB (RTX 3060) → 16."""
    if device != "cuda":
        return 4
    import torch

    gb = torch.cuda.get_device_properties(0).total_memory / 2**30
    return 4 if gb <= 8 else 8 if gb < 10 else 16


# --------------------------------------------------------------------------- OCR decision

def text_layer(path: Path) -> tuple[list[str], str]:
    """Text of each page from the PDF's own text layer, and the Info-dictionary title."""
    import pypdfium2 as pdfium

    pdf = pdfium.PdfDocument(str(path))
    try:
        texts = []
        for i in range(len(pdf)):
            page = pdf[i]
            tp = page.get_textpage()
            texts.append(tp.get_text_range())
            tp.close()
            page.close()
        title = (pdf.get_metadata_dict() or {}).get("Title", "")
        return texts, title
    finally:
        pdf.close()


_TABLE_CAPTION = re.compile(r"^\s*(table|tab\.)\s*[\dIVXLA-Z]", re.I)


def table_pictures(doc) -> list:
    """Pictures that are really tables: the picture's own caption is a table caption, or its page has a table
    caption but Docling found no table there. Docling exports no text for pictures."""
    captions: dict[int, list[str]] = {}
    for t in doc.texts:
        if t.label.value == "caption" and t.prov:
            captions.setdefault(t.prov[0].page_no, []).append(t.text)
    table_boxes: dict[int, list] = {}
    for t in doc.tables:
        for prov in t.prov:
            table_boxes.setdefault(prov.page_no, []).append(prov.bbox)
    found = []
    for pic in doc.pictures:
        if not pic.prov:
            continue
        page, box = pic.prov[0].page_no, pic.prov[0].bbox
        if any(box.intersection_over_self(t) > 0.5 for t in table_boxes.get(page, [])):
            continue  # Docling also found it as a table: its text is already there
        own = any(_TABLE_CAPTION.match(c.resolve(doc).text) for c in pic.captions)
        orphan = page not in table_boxes and any(_TABLE_CAPTION.match(c) for c in captions.get(page, []))
        if own or orphan:
            found.append(pic)
    return found


def text_lines(tp, left: float, bottom: float, right: float, top: float) -> list[str]:
    """Text-layer lines inside a box (PDF coordinates), in the PDF's own text order (right for rotated tables too)."""
    out = []
    for i in range(tp.count_chars()):
        ch = tp.get_text_range(i, 1)
        if ch in "\r\n":
            out.append("\n")
            continue
        l, b, r, t = tp.get_charbox(i)
        x, y = (l + r) / 2, (b + t) / 2
        out.append(ch if left <= x <= right and bottom <= y <= top else "\n")
    lines = (" ".join(line.split()) for line in "".join(out).split("\n"))
    return [line for line in lines if re.search(r"\w\w", line)]


def recover_table_pictures(doc, path: Path) -> int:
    """Add the text-layer text of tables that Docling took for pictures, as a text item after each picture.
    Returns how many were recovered."""
    import pypdfium2 as pdfium
    from docling_core.types.doc import DocItemLabel

    from pdf2md.render import UNSTRUCTURED_TABLE

    pics = table_pictures(doc)
    if not pics:
        return 0
    pdf = pdfium.PdfDocument(str(path))
    n = 0
    try:
        for pic in pics:
            prov = pic.prov[0]
            page = pdf[prov.page_no - 1]
            bb = prov.bbox.to_bottom_left_origin(page.get_height())
            tp = page.get_textpage()
            lines = text_lines(tp, bb.l, bb.b, bb.r, bb.t)
            tp.close()
            page.close()
            if len(lines) < 2:
                continue
            body = "\n".join([UNSTRUCTURED_TABLE, *lines])
            doc.insert_text(sibling=pic, label=DocItemLabel.TEXT, text=body,
                            prov=prov.model_copy(update={"charspan": (0, len(body))}))
            n += 1
    finally:
        pdf.close()
    return n


def ocr_plan(mode: str, page_texts: list[str]) -> str:
    """How to OCR one PDF.

    off      the PDF's text layer only.
    regions  the text layer, plus OCR of regions that have none (tables or pages embedded as images) and of
             pages whose text layer is broken (fonts without a Unicode map). Text in figures stays out of the
             markdown. This is the default for PDFs with a text layer.
    full     OCR every page: scans (most pages have no text layer), or --ocr always.
    """
    if mode == "never":
        return "off"
    if mode == "always":
        return "full"
    has_text = [len(_ALNUM.findall(t)) >= TEXT_MIN for t in page_texts]
    return "full" if not has_text or sum(has_text) < 0.5 * len(has_text) else "regions"


# --------------------------------------------------------------------------- Docling

class Converters:
    """One Docling DocumentConverter per OCR setting, built on first use (building one loads the models)."""

    def __init__(self, device: str, formulas: bool, batch_size: int, timeout: float):
        self.device, self.formulas, self.batch_size, self.timeout = device, formulas, batch_size, timeout
        self._built = {}

    def get(self, ocr: str):
        if ocr not in self._built:
            self._built[ocr] = self._build(ocr)
        return self._built[ocr]

    def _build(self, ocr: str):
        from docling.datamodel.base_models import InputFormat
        from docling.datamodel.pipeline_options import OcrMode, PdfPipelineOptions, TableFormerMode
        from docling.document_converter import DocumentConverter, PdfFormatOption
        try:
            from docling.datamodel.accelerator_options import AcceleratorDevice, AcceleratorOptions
        except ImportError:  # older Docling
            from docling.datamodel.pipeline_options import AcceleratorDevice, AcceleratorOptions

        opts = PdfPipelineOptions()
        opts.do_ocr = ocr != "off"
        if opts.do_ocr:  # engine: Docling's auto choice (here RapidOCR on PyTorch)
            opts.ocr_options.mode = OcrMode.FULL_PAGE if ocr == "full" else OcrMode.DEFAULT
            opts.ocr_options.replace_broken_text_layer = True
        # heading levels from PDF bookmarks, section numbers and font styles (render.py also uses numbering)
        opts.heading_hierarchy_options.enabled = True
        opts.do_table_structure = True
        opts.table_structure_options.mode = TableFormerMode.ACCURATE
        opts.table_structure_options.do_cell_matching = True
        opts.do_formula_enrichment = self.formulas
        for off in ("do_code_enrichment", "do_picture_classification", "do_picture_description",
                    "generate_page_images", "generate_picture_images"):
            if hasattr(opts, off):
                setattr(opts, off, False)
        opts.document_timeout = self.timeout
        opts.accelerator_options = AcceleratorOptions(device=AcceleratorDevice(self.device),
                                                      num_threads=min(8, os.cpu_count() or 4))
        for name in ("layout_batch_size", "table_batch_size", "ocr_batch_size"):
            if hasattr(opts, name):
                setattr(opts, name, self.batch_size)
        try:
            from docling.datamodel.settings import settings
            settings.perf.page_batch_size = max(settings.perf.page_batch_size, self.batch_size)
        except (ImportError, AttributeError):
            pass
        return DocumentConverter(format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=opts)})


def page_one_text(doc) -> str:
    """All text Docling found on page 1, page headers and footers included (that's where DOIs often are)."""
    return "\n".join(t.text for t in doc.texts if t.prov and t.prov[0].page_no == 1)


def settings_key(formulas: bool, ocr: str) -> str:
    """What decides whether an existing conversion can be reused (with the PDF's sha256)."""
    return f"docling {version('docling')}; formulas={'on' if formulas else 'off'}; ocr={ocr}"


class _ErrorCounter(logging.Handler):
    """Counts ERROR records from Docling's models, which log a failed batch and carry on without its output."""

    def __init__(self):
        super().__init__(logging.ERROR)
        self.count = 0

    def emit(self, record):
        self.count += 1


def _run(conv: Converters, ocr: str, pdf: Path):
    """Convert once; returns the result and how many model batches failed (e.g. GPU out of memory)."""
    counter = _ErrorCounter()
    docling_log = logging.getLogger("docling")
    docling_log.addHandler(counter)
    try:
        res = conv.get(ocr).convert(str(pdf), raises_on_error=False)
    finally:
        docling_log.removeHandler(counter)
    return res, counter.count


def convert_one(pdf: Path, out: Path, conv: Converters, ocr_mode: str) -> dict:
    data = pdf.read_bytes()
    page_texts, info_title = text_layer(pdf)
    ocr = ocr_plan(ocr_mode, page_texts)

    peak = None
    if conv.device == "cuda":
        import torch
        torch.cuda.reset_peak_memory_stats()
    t0 = time.perf_counter()
    res, model_errors = _run(conv, ocr, pdf)
    if model_errors and conv.device == "cuda":
        # usually a GPU out-of-memory spike on a 6 GB card: free the cache and try the whole PDF once more
        import torch
        torch.cuda.empty_cache()
        log.warning("%s: %d model batch(es) failed, converting again", pdf.name, model_errors)
        res, model_errors = _run(conv, ocr, pdf)
    seconds = time.perf_counter() - t0
    if conv.device == "cuda":
        import torch
        peak = round(torch.cuda.max_memory_allocated() / 2**20)

    status = res.status.name.lower()
    if status not in ("success", "partial_success"):
        errs = "; ".join(str(getattr(e, "error_message", e)) for e in (res.errors or []))
        raise RuntimeError(f"Docling status {status}" + (f": {errs}" if errs else ""))
    doc = res.document
    recover_table_pictures(doc, pdf)
    (out / DOCLING_DIR).mkdir(parents=True, exist_ok=True)
    doc.save_as_json(out / DOCLING_DIR / f"{pdf.stem}.json")

    doi = (M.doi_from_text(page_texts[0] if page_texts else "")  # printed on page 1: the most reliable
           or M.doi_from_pdf_bytes(data)
           or M.doi_from_text(page_one_text(doc)))  # scans: from the OCR text
    conversion_warnings = []
    if ocr == "full" and ocr_mode == "auto":
        conversion_warnings.append("ocr-full")
    if status == "partial_success":
        conversion_warnings.append("partial-conversion")
    if model_errors:
        conversion_warnings.append(f"model-errors:{model_errors}")
    rec = {
        "stem": pdf.stem,
        "source": str(pdf),
        "sha256": hashlib.sha256(data).hexdigest(),
        "settings": settings_key(conv.formulas, ocr_mode),
        "pages": len(page_texts),
        "seconds": round(seconds, 1),
        "device": conv.device,
        "peak_vram_mb": peak,
        "ocr": ocr,
        "formulas": "on" if conv.formulas else "off",
        "status": status,
        "doi": doi,
        "pdf_title": M.usable_pdf_title(info_title),
        "converter": f"pdf2md {__version__} / docling {version('docling')}",
        "converted": datetime.date.today().isoformat(),
        "conversion_warnings": conversion_warnings,
    }
    rec["warnings"] = write_markdown(doc, rec, out)
    return rec


def convert_all(inputs: list[Path], out: Path, *, device: str, ocr: str, formulas: bool, force: bool,
                batch_size: int | None, timeout: float) -> int:
    """Convert every PDF that is new or changed. Returns the number of failures."""
    pdfs = collect_pdfs(inputs)
    out.mkdir(parents=True, exist_ok=True)
    manifest = load_manifest(out)
    dev = pick_device(device)
    bs = batch_size or auto_batch_size(dev)
    conv = Converters(dev, formulas, bs, timeout)
    key = settings_key(formulas, ocr)
    print(f"{len(pdfs)} PDFs -> {out}  (device {dev}, batch {bs}, formulas {'on' if formulas else 'off'}, ocr {ocr})")

    failed = done = skipped = 0
    t_all = time.perf_counter()
    for i, pdf in enumerate(pdfs, 1):
        tag = f"[{i}/{len(pdfs)}] {pdf.stem}"
        prev = manifest.get(pdf.stem)
        if (not force and prev and prev.get("status") != "failed" and prev.get("settings") == key
                and (out / f"{pdf.stem}.md").exists() and prev.get("sha256") == M.sha256(pdf)):
            skipped += 1
            print(f"{tag}  unchanged, skipped")
            continue
        try:
            rec = convert_one(pdf, out, conv, ocr)
            done += 1
            vram = f", peak {rec['peak_vram_mb']} MB" if rec["peak_vram_mb"] is not None else ""
            print(f"{tag}  {rec['pages']} pages  {rec['seconds']} s  "
                  f"({rec['seconds'] / max(rec['pages'], 1):.1f} s/page{vram})"
                  + (f"  warnings: {', '.join(rec['warnings'])}" if rec["warnings"] else ""))
        except Exception as e:  # record it and go on with the next PDF
            failed += 1
            rec = {"stem": pdf.stem, "source": str(pdf), "status": "failed", "error": f"{type(e).__name__}: {e}",
                   "converted": datetime.date.today().isoformat()}
            print(f"{tag}  FAILED: {rec['error']}")
        manifest[pdf.stem] = rec
        save_manifest(out, manifest)
    print(f"done in {time.perf_counter() - t_all:.0f} s: {done} converted, {skipped} skipped, {failed} failed")
    return failed


def render_all(out: Path) -> int:
    """Rebuild every .md from its saved Docling JSON (no models, no GPU). Returns the number of failures."""
    from docling_core.types.doc import DoclingDocument

    manifest = load_manifest(out)
    failed = 0
    for stem, rec in sorted(manifest.items()):
        path = out / DOCLING_DIR / f"{stem}.json"
        if rec.get("status") == "failed" or not path.exists():
            continue
        try:
            rec["warnings"] = write_markdown(DoclingDocument.load_from_json(path), rec, out)
            print(f"{stem}" + (f"  warnings: {', '.join(rec['warnings'])}" if rec["warnings"] else ""))
        except Exception as e:
            failed += 1
            print(f"{stem}  FAILED: {type(e).__name__}: {e}")
    save_manifest(out, manifest)
    return failed
