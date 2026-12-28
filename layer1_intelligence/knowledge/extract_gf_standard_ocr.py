"""Create auditable OCR candidates for GF 0011/0012 PDFs.

OCR is a discovery aid only. This tool never writes to SQLite or creates trusted
claims. Human-reviewed transcriptions must be stored separately with page/table
locators and checked against the rendered source page.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SOURCES = {
    "gf0011": ROOT / "layer1_intelligence/knowledge/sources/documents/gf0011_2009/gf0011-2009.pdf",
    "gf0012": ROOT / "layer1_intelligence/knowledge/sources/documents/gf0012_2009/gf0012-2009.pdf",
}


def run(command: list[str]) -> str:
    proc = subprocess.run(command, check=True, capture_output=True, text=True)
    return proc.stdout


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def page_count(pdf: Path) -> int:
    info = run(["pdfinfo", str(pdf)])
    match = re.search(r"^Pages:\s+(\d+)\s*$", info, re.MULTILINE)
    if not match:
        raise RuntimeError(f"Could not determine page count for {pdf}")
    return int(match.group(1))


def parse_tesseract_tsv(tsv: str) -> list[dict]:
    """Parse word-level TSV and retain coordinates and OCR confidence."""
    words = []
    for line in tsv.splitlines()[1:]:
        cells = line.split("\\t", 11)
        if len(cells) != 12 or not cells[11].strip():
            continue
        try:
            confidence = float(cells[10])
        except ValueError:
            confidence = -1.0
        words.append({
            "level": int(cells[0]), "left": int(cells[6]),
            "top": int(cells[7]), "width": int(cells[8]),
            "height": int(cells[9]), "confidence": confidence,
            "text": cells[11],
        })
    return words


def ocr_page(pdf: Path, page: int, dpi: int, language: str) -> dict:
    # pdftoppm uses one-based page selectors and writes a temporary PNG.
    import tempfile
    with tempfile.TemporaryDirectory(prefix="gf-ocr-") as tmp:
        prefix = str(Path(tmp) / "page")
        run(["pdftoppm", "-f", str(page), "-l", str(page), "-r", str(dpi),
             "-png", "-singlefile", str(pdf), prefix])
        image = prefix + ".png"
        tsv = run(["tesseract", image, "stdout", "-l", language, "tsv"])
    words = parse_tesseract_tsv(tsv)
    return {"page": page, "ocr_text": " ".join(w["text"] for w in words),
            "words": words}
def process(standard: str, pdf: Path, output: Path, dpi: int, language: str,
            first_page: int, last_page: int | None) -> dict:
    pdf = pdf.resolve()
    if not pdf.is_file():
        raise FileNotFoundError(pdf)
    pages = page_count(pdf)
    end = last_page or pages
    if first_page < 1 or end > pages or first_page > end:
        raise ValueError(f"Invalid page range {first_page}-{end}; PDF has {pages} pages")
    record = {
        "schema_version": "1.0.0",
        "record_type": "unreviewed_ocr_candidate",
        "standard": standard,
        "source_file": str(pdf.relative_to(ROOT)) if pdf.is_relative_to(ROOT) else pdf.name,
        "source_sha256": sha256(pdf),
        "pdf_page_count": pages,
        "page_range": [first_page, end],
        "render_dpi": dpi,
        "ocr_engine": "Tesseract",
        "ocr_language": language,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "warning": "OCR output is not a transcription, normative data, or approved evidence. Verify every field against the rendered official standard page.",
        "pages": [],
    }
    for page in range(first_page, end + 1):
        print(f"{standard}: OCR page {page}/{end}", file=sys.stderr)
        record["pages"].append(ocr_page(pdf, page, dpi, language))
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"standard": standard, "pages": len(record["pages"]),
            "source_sha256": record["source_sha256"], "output": str(output)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--standard", choices=sorted(DEFAULT_SOURCES), required=True)
    parser.add_argument("--pdf", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--dpi", type=int, default=300)
    parser.add_argument("--language", default="chi_sim")
    parser.add_argument("--first-page", type=int, default=1)
    parser.add_argument("--last-page", type=int)
    args = parser.parse_args()
    if not shutil.which("pdfinfo") or not shutil.which("pdftoppm") or not shutil.which("tesseract"):
        parser.error("Requires Poppler (pdfinfo, pdftoppm) and Tesseract on PATH")
    if args.dpi < 150 or args.dpi > 600:
        parser.error("--dpi must be between 150 and 600")
    pdf = args.pdf or DEFAULT_SOURCES[args.standard]
    output = args.output or ROOT / "build/gf_standard_ocr" / f"{args.standard}_ocr_candidates.json"
    summary = process(args.standard, pdf, output, args.dpi, args.language,
                      args.first_page, args.last_page)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
