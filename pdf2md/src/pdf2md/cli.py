"""pdf2md - convert paper PDFs to markdown that Claude Code reads well (Docling on GPU or CPU).

Output, per PDF <stem>.pdf (name PDFs by citation key):
  <out>/<stem>.md                 front matter + markdown with <!-- page N --> markers
  <out>/_docling/<stem>.json      lossless Docling document (for `pdf2md render`)
  <out>/_manifest.jsonl           one record per PDF: sha256, settings, timing, warnings
"""
from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path


def cmd_convert(args) -> int:
    from pdf2md.convert import convert_all

    return convert_all(args.inputs, args.out, device=args.device, ocr=args.ocr, formulas=not args.no_formulas,
                       force=args.force, batch_size=args.batch_size, timeout=args.timeout)


def cmd_render(args) -> int:
    from pdf2md.convert import render_all

    return render_all(args.out)


def cmd_doctor(args) -> int:
    import platform
    from importlib.metadata import PackageNotFoundError, version

    print(f"python   {sys.version.split()[0]} ({platform.system()} {platform.release()})")
    for pkg in ("docling", "docling-core", "torch", "transformers"):
        try:
            print(f"{pkg:8} {version(pkg)}")
        except PackageNotFoundError:
            print(f"{pkg:8} not installed")
    import torch

    print(f"CUDA     {'available' if torch.cuda.is_available() else 'NOT available'}"
          f" (torch built for CUDA {torch.version.cuda})")
    if torch.cuda.is_available():
        p = torch.cuda.get_device_properties(0)
        free, total = torch.cuda.mem_get_info()
        try:
            bf16 = torch.cuda.is_bf16_supported(including_emulation=False)
        except TypeError:
            bf16 = torch.cuda.is_bf16_supported()
        print(f"GPU      {p.name}, compute {p.major}.{p.minor}, {total / 2**30:.1f} GB ({free / 2**30:.1f} GB free), "
              f"native bf16: {'yes' if bf16 else 'no'}")
        x = torch.randn(512, 512, device="cuda")
        for dt in (torch.float32, torch.float16):
            y = (x.to(dt) @ x.to(dt)).float()
            print(f"  {str(dt).split('.')[-1]:8} matmul {'ok' if torch.isfinite(y).all() else 'NOT FINITE'}")
        from pdf2md.convert import auto_batch_size
        print(f"batch    {auto_batch_size('cuda')} pages (auto)")
    try:
        from huggingface_hub import constants
        cache = Path(constants.HF_HUB_CACHE)
        models = sorted(d.name.removeprefix("models--") for d in cache.glob("models--*"))
        print(f"models   {cache}: {', '.join(models) or 'none yet (downloaded on first convert)'}")
    except ImportError:
        pass
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="pdf2md", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("-v", "--verbose", action="store_true", help="show Docling's log")
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("convert", help="convert PDFs (skips ones already converted with the same settings)")
    c.set_defaults(fn=cmd_convert)
    c.add_argument("inputs", nargs="+", type=Path, help="PDF files or folders of PDFs")
    c.add_argument("--out", type=Path, default=Path("cache/fulltext"), help="output folder (default: %(default)s)")
    c.add_argument("--device", choices=["auto", "cuda", "cpu"], default="auto")
    c.add_argument("--ocr", choices=["auto", "always", "never"], default="auto",
                   help="auto: use the text layer, OCR regions without one (tables embedded as images) and pages "
                        "with broken fonts, and OCR scans fully; always: OCR every page; never: text layer only")
    c.add_argument("--no-formulas", action="store_true", help="skip formula -> LaTeX (faster)")
    c.add_argument("--force", action="store_true", help="convert again even if unchanged")
    c.add_argument("--batch-size", type=int, help="pages per model batch (default: from GPU memory)")
    c.add_argument("--timeout", type=float, default=900, help="seconds per PDF (default: %(default)s)")

    r = sub.add_parser("render", help="rebuild the .md files from saved Docling JSON (no GPU needed)")
    r.set_defaults(fn=cmd_render)
    r.add_argument("out", type=Path, nargs="?", default=Path("cache/fulltext"))

    d = sub.add_parser("doctor", help="show Python, PyTorch, CUDA/GPU and Docling setup")
    d.set_defaults(fn=cmd_doctor)
    return p


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    args = build_parser().parse_args()
    logging.basicConfig(level=logging.INFO if args.verbose else logging.WARNING,
                        format="%(levelname)s %(name)s: %(message)s")
    sys.exit(1 if args.fn(args) else 0)


if __name__ == "__main__":
    main()
