#!/usr/bin/env python3
"""Convert the four GF standard PDFs to page-addressable UTF-8 TXT and HTML.

Text-layer extraction is preferred. Pages without a usable text layer are OCRed.
The original PDFs are read-only inputs; their SHA-256 hashes are checked before
and after conversion. Generated files are written beside each source PDF.
"""
from __future__ import annotations
import hashlib, html, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCES = [
    ("GF 0011-2009", ROOT / "layer1_intelligence/knowledge/sources/documents/gf0011_2009/gf0011-2009.pdf"),
    ("GF 0012-2009", ROOT / "layer1_intelligence/knowledge/sources/documents/gf0012_2009/gf0012-2009.pdf"),
    ("GF 0013-2009", ROOT / "layer1_intelligence/knowledge/sources/documents/gf0013_2009/gf0013-2009.pdf"),
    ("GF 0014-2009", ROOT / "layer1_intelligence/knowledge/sources/documents/gf0014_2009/现代常用字部件及部件名称规范.pdf"),
]

def run(args):
    p = subprocess.run(args, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.stdout.decode("utf-8", errors="replace")

def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def page_count(pdf):
    info = run(["pdfinfo", str(pdf)])
    m = re.search(r"^Pages:\s+(\d+)", info, re.M)
    if not m:
        raise RuntimeError(f"Could not determine page count: {pdf}")
    return int(m.group(1))

def meaningful_text(text):
    """Return text after removing known PDF boilerplate/footer material."""
    value = text.replace("\\x0c", "\\n")
    value = re.sub(
        r"更多资源请访问\\s*[:：]?\\s*中国语言文字网\\s*https?://www?\\.china-language\\.gov\\.cn",
        " ", value, flags=re.IGNORECASE,
    )
    value = re.sub(r"https?://www?\\.china-language\\.gov\\.cn", " ", value, flags=re.IGNORECASE)
    return re.sub(r"\\s+", "", value)


def has_usable_text(text):
    """Reject footer-only pages even when the PDF text layer is non-empty."""
    content = meaningful_text(text)
    return len(content) >= 40 and bool(re.search(r"[\\u3400-\\u9fffA-Za-z0-9]", content))


def extract_page(pdf, page, temp_prefix):
    text = run(["pdftotext", "-f", str(page), "-l", str(page), "-layout", "-enc", "UTF-8", str(pdf), "-"])
    if has_usable_text(text):
        return text.strip(), "pdftotext"
    prefix = temp_prefix.with_name(temp_prefix.name + f"-{page:04d}")
    subprocess.run(["pdftoppm", "-f", str(page), "-l", str(page), "-r", "300", "-png", "-singlefile", str(pdf), str(prefix)], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    image_path = Path(str(prefix) + ".png")
    try:
        ocr = run(["tesseract", str(image_path), "stdout", "-l", "chi_sim+eng", "--psm", "6"])
    finally:
        image_path.unlink(missing_ok=True)
    return ocr.strip(), "tesseract-ocr"

def convert(title, pdf):
    if not pdf.is_file():
        raise FileNotFoundError(pdf)
    original_hash = sha256(pdf)
    pages = page_count(pdf)
    records = []
    for n in range(1, pages + 1):
        text, method = extract_page(pdf, n, pdf.with_suffix(".page"))
        records.append((n, text, method))
    txt_path, html_path = pdf.with_suffix(".txt"), pdf.with_suffix(".html")
    header = f"{title}\nSource PDF: {pdf.name}\nSource SHA-256: {original_hash}\nPages: {pages}\nNOTE: OCR text, where used, is an unverified transcription candidate.\n"
    txt_path.write_text(header + "".join(f"\n\n===== PDF PAGE {n} | method={method} =====\n\n{text}\n" for n, text, method in records), encoding="utf-8")
    sections = "".join(f'<section class="page" id="page-{n}"><h2>PDF page {n}</h2><p class="method">Extraction: {html.escape(method)}</p><pre>{html.escape(text)}</pre></section>' for n, text, method in records)
    document = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} — text conversion</title>
<style>
body{{font-family:system-ui,-apple-system,"Noto Sans CJK SC",sans-serif;line-height:1.55;margin:2rem auto;padding:0 1rem;max-width:1100px;color:#222}}
header{{border-bottom:1px solid #bbb;margin-bottom:1.5rem;padding-bottom:1rem}}
.page{{border-bottom:1px solid #ddd;padding:1rem 0;scroll-margin-top:1rem}}
.page h2{{font-size:1.1rem}} .method{{color:#666;font-size:.85rem}}
pre{{white-space:pre-wrap;overflow-wrap:anywhere;font-family:"Noto Sans Mono CJK SC",monospace;font-size:.92rem}}
.notice{{background:#fff8df;padding:.75rem;border-left:4px solid #d6a500}}
</style></head><body><header><h1>{html.escape(title)}</h1>
<p>Source PDF: {html.escape(pdf.name)}<br>SHA-256: <code>{original_hash}</code><br>Pages: {pages}</p>
<p class="notice">OCR pages are unverified transcription candidates. Check every character, table, and page against the unchanged source PDF before treating the text as authoritative.</p>
</header>{sections}</body></html>"""
    html_path.write_text(document, encoding="utf-8")
    if sha256(pdf) != original_hash:
        raise RuntimeError(f"Source PDF changed during conversion: {pdf}")
    print({"pdf": str(pdf.relative_to(ROOT)), "pages": pages, "sha256": original_hash,
           "txt": str(txt_path.relative_to(ROOT)), "html": str(html_path.relative_to(ROOT)),
           "pdftotext_pages": sum(m == "pdftotext" for _, _, m in records),
           "ocr_pages": sum(m == "tesseract-ocr" for _, _, m in records), "source_unchanged": True})

if __name__ == "__main__":
    for title, pdf in SOURCES:
        convert(title, pdf)
