# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
"""Text-layer extraction of the GF 0023—2020 8,105-row table; OCR is explicit opt-in.

The official PDF is already checked into the repository. This tool only creates
an external review package and diagnostics; it never writes Layer 2.
"""
from __future__ import annotations
import argparse, hashlib, json, re, subprocess, tempfile, unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PDF = ROOT / "layer1_intelligence/knowledge/sources/documents/gf0023_2020/通用规范汉字笔顺规范_StrokeOrdersofTheCommonlyUsedStandardChineseCharacters(GF0023－2020).pdf"
OUTPUT = Path.home() / ".cache/calligraphy/gf0023_2020_full_extraction_review.json"
SOURCE_URL = "https://www.moe.gov.cn/jyb_sjzl/ziliao/A19/202103/W020210318300204215237.pdf"
EXPECTED = 8105
NAMES = {1:"横", 2:"竖", 3:"撇", 4:"点", 5:"折"}
EN = {1:"heng", 2:"shu", 3:"pie", 4:"dian", 5:"zhe"}
ROW = re.compile(r"(?P<glyph>[^\s（）()|])\s*[（(]?\s*(?P<count>\d+)\s*画[）)]?\s*(?P<seq>.*?)\s+(?P<serial>\d{4,5})\s+(?P<ucs>[0-9A-Fa-f]{5,6})(?=\s|$)")
CODE = re.compile(r"(?<!\d)([1-5])(?!\d)")


# The PDF has two independent tables on each page. Parse positioned words and
# split the page at its horizontal midpoint before assembling each table row.
_UCS_WORD = re.compile(r"^[0-9A-Fa-f]{5,6}$")
_SERIAL_WORD = re.compile(r"^\d{4,5}$")
def _is_glyph_cell_word(text):
    """Recognize CJK glyphs even when PDF ToUnicode maps them to a PUA codepoint."""
    if len(text) != 1:
        return False
    name = unicodedata.name(text, "")
    return (
        name.startswith(("CJK UNIFIED IDEOGRAPH-", "CJK COMPATIBILITY IDEOGRAPH-"))
        or unicodedata.category(text) == "Co"
    )


def _parse_positioned_words(words, page, method, page_width, row_errors=None):
    """Reconstruct table rows; isolate malformed rows without losing page siblings."""
    positioned = []
    for word in words:
        text, x0, y0, x1, y1 = word
        positioned.append({
            "text": text.strip(), "x_min": x0, "y_min": y0,
            "x_max": x1, "y_max": y1,
            "x_center": (x0 + x1) / 2, "y_center": (y0 + y1) / 2,
        })
    rows = []
    half_width = page_width / 2
    for side in (0, 1):
        start, end = side * half_width, (side + 1) * half_width
        half = [w for w in positioned if start <= w["x_center"] < end]
        anchors = []
        for ucs_word in (w for w in half if _UCS_WORD.fullmatch(w["text"])):
            serials = [
                w for w in half
                if _SERIAL_WORD.fullmatch(w["text"])
                and 20 <= ucs_word["x_center"] - w["x_center"] <= 110
                and abs(w["y_center"] - ucs_word["y_center"]) <= 2.5
            ]
            if serials:
                serial = min(serials, key=lambda w: ucs_word["x_center"] - w["x_center"])
                anchors.append((ucs_word["y_center"], ucs_word, serial))
        anchors.sort(key=lambda item: item[0])
        for i, (anchor_y, ucs_word, serial_word) in enumerate(anchors):
            if len(anchors) == 1:
                # A single-entry table cell can be much taller than an ordinary
                # row (the final GF0023 page contains a 36-stroke, multi-line
                # sequence). The glyph-to-serial x interval still isolates its
                # sequence column, so do not truncate it with an arbitrary y window.
                lower, upper = float("-inf"), float("inf")
            else:
                lower = ((anchors[i - 1][0] + anchor_y) / 2 if i else
                         anchor_y - (anchors[1][0] - anchor_y) / 2)
                upper = ((anchor_y + anchors[i + 1][0]) / 2 if i + 1 < len(anchors) else
                         anchor_y + (anchor_y - anchors[i - 1][0]) / 2)
            try:
                ucs = ucs_word["text"].upper().zfill(4)
                cp_value = int(ucs, 16)
                cp = "U+" + format(cp_value, "04X")
                candidates = [
                    w for w in half
                    if w["x_center"] < serial_word["x_center"] - 80
                    and lower <= w["y_center"] <= upper
                    and _is_glyph_cell_word(w["text"])
                ]
                exact = [w for w in candidates
                         if len(w["text"]) == 1 and ord(w["text"]) == cp_value]
                glyph_reconstructed_from_ucs = not bool(exact)
                if exact:
                    glyph_word = min(exact, key=lambda w: w["x_min"])
                elif candidates:
                    # PDF ToUnicode can map a glyph to an unrelated character
                    # or a private-use codepoint. The explicit UCS column is
                    # authoritative; this positioned glyph cell is only a
                    # geometry anchor for count and sequence extraction.
                    glyph_word = min(candidates, key=lambda w: w["x_min"])
                else:
                    raise ValueError(f"{cp}: missing glyph cell before UCS anchor on PDF page {page}")
                count_tokens = sorted([
                    w for w in half
                    if glyph_word["x_min"] - 8 <= w["x_center"] <= glyph_word["x_max"] + 8
                    and lower <= w["y_center"] <= upper
                    and (w["text"].isdigit() or w["text"] == "画"
                         or re.fullmatch(r"\d+画", w["text"]))
                ], key=lambda w: w["x_min"])
                count_match = re.search(r"(\d+)画", "".join(w["text"] for w in count_tokens))
                if not count_match:
                    raise ValueError(f"{cp}: missing stroke count on PDF page {page}")
                count = int(count_match.group(1))
                code_words = sorted([
                    w for w in half
                    if lower <= w["y_center"] <= upper
                    and w["x_center"] > glyph_word["x_max"] + 5
                    and w["x_center"] < serial_word["x_min"] - 5
                    and w["text"] in {"1", "2", "3", "4", "5"}
                ], key=lambda w: (w["y_center"], w["x_min"]))
                codes = [int(w["text"]) for w in code_words]
                if not codes:
                    raise ValueError(f"{cp}: missing stroke sequence on PDF page {page}")
                if len(codes) != count:
                    raise ValueError(
                        f"{cp}: count {count} != sequence length {len(codes)} on page {page}"
                    )
                rows.append({
                    "glyph": chr(cp_value), "unicode_codepoint": cp,
                    "glyph_reconstructed_from_ucs": glyph_reconstructed_from_ucs,
                    "stroke_count": count, "sequence_codes": codes,
                    "primary_feature_names_zh": [NAMES[x] for x in codes],
                    "primary_feature_sequence": [EN[x] for x in codes],
                    "standard_table_serial": serial_word["text"],
                    "pdf_page": page, "extraction_method": method,
                    "visual_review_required": method == "tesseract_ocr",
                    "source_locator": (
                        f"GF 0023—2020, PDF page {page}, UCS {ucs}, "
                        f"table serial {serial_word['text']}"
                    ),
                })
            except ValueError as exc:
                if row_errors is None:
                    raise
                row_errors.append(str(exc))
    return rows
def parse_bbox_page(page_xml, page_number, method="pdftotext", row_errors=None):
    node = ET.fromstring(page_xml) if isinstance(page_xml, (str, bytes)) else page_xml
    page = node if node.tag.split("}")[-1].lower() == "page" else next(
        (item for item in node.iter() if item.tag.split("}")[-1].lower() == "page"), None)
    if page is None:
        return []
    width = float(page.attrib["width"])
    words = [(w.text or "", float(w.attrib["xMin"]), float(w.attrib["yMin"]),
              float(w.attrib["xMax"]), float(w.attrib["yMax"]))
             for w in page.iter() if w.tag.split("}")[-1].lower() == "word"]
    return _parse_positioned_words(words, page_number, method, width, row_errors)

def parse_tesseract_tsv(tsv_text, page_number, method="tesseract_ocr", row_errors=None):
    words, page_width = [], None
    lines = tsv_text.splitlines()
    for line in lines[1:]:
        cols = line.split("\t", 11)
        if len(cols) != 12:
            continue
        if cols[0] == "1":
            page_width = float(cols[8])
        elif cols[0] == "5" and cols[11].strip():
            left, top, width, height = map(float, cols[6:10])
            words.append((cols[11].strip(), left, top, left + width, top + height))
    if not page_width:
        return []
    return _parse_positioned_words(words, page_number, method, page_width, row_errors)

def parse_page(text: str, page: int, method: str):
    rows=[]
    text=re.sub(r"\s+", " ", text.replace("|"," ")).strip()
    for m in ROW.finditer(text):
        glyph=m["glyph"]; count=int(m["count"]); ucs=m["ucs"].upper().zfill(4)
        cp=f"U+{int(ucs,16):04X}"; seq=[int(x) for x in CODE.findall(m["seq"])]
        if not seq: raise ValueError(f"{cp}: missing stroke sequence on PDF page {page}")
        if len(seq)!=count: raise ValueError(f"{cp}: count {count} != sequence length {len(seq)} on page {page}")
        if ord(glyph)!=int(ucs,16): raise ValueError(f"{cp}: glyph/UCS mismatch {glyph!r} on page {page}")
        rows.append({"glyph":glyph,"unicode_codepoint":cp,"stroke_count":count,
          "sequence_codes":seq,"primary_feature_names_zh":[NAMES[x] for x in seq],
          "primary_feature_sequence":[EN[x] for x in seq],"standard_table_serial":m["serial"],
          "pdf_page":page,"extraction_method":method,
          "visual_review_required":method=="tesseract_ocr",
          "source_locator":f"GF 0023—2020, PDF page {page}, UCS {ucs}, table serial {m['serial']}"})
    return rows


def export_page_diagnostics(pdf: Path, pages, output_dir: Path, dpi=150):
    """Export raw positioned PDF words and page previews for layout inspection."""
    if not pdf.is_file():
        raise FileNotFoundError(pdf)
    info = subprocess.run(["pdfinfo", str(pdf)], check=True, capture_output=True, text=True).stdout
    match = re.search(r"^Pages:\s+(\d+)", info, re.M)
    if not match:
        raise ValueError("pdfinfo did not report page count")
    page_count = int(match.group(1))
    selected = sorted(set(int(n) for n in pages))
    if not selected or any(n < 1 or n > page_count for n in selected):
        raise ValueError(f"diagnostic pages must be between 1 and {page_count}")
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = {"pdf_pages": page_count, "dpi": dpi, "pages": []}
    for number in selected:
        raw = subprocess.run(
            ["pdftotext", "-f", str(number), "-l", str(number), "-bbox-layout",
             "-enc", "UTF-8", str(pdf), "-"],
            check=True, capture_output=True, text=True, encoding="utf-8"
        ).stdout
        root = ET.fromstring(raw)
        page = next((node for node in root.iter()
                     if node.tag.split("}")[-1].lower() == "page"), None)
        if page is None:
            raise ValueError(f"pdftotext returned no page node for page {number}")
        words = []
        for word in page.iter():
            if word.tag.split("}")[-1].lower() != "word":
                continue
            item = {
                "text": word.text or "",
                "x_min": float(word.attrib["xMin"]),
                "y_min": float(word.attrib["yMin"]),
                "x_max": float(word.attrib["xMax"]),
                "y_max": float(word.attrib["yMax"]),
            }
            item["x_center"] = (item["x_min"] + item["x_max"]) / 2
            item["y_center"] = (item["y_min"] + item["y_max"]) / 2
            words.append(item)
        words.sort(key=lambda item: (item["y_center"], item["x_min"]))
        stem = f"page-{number:04d}"
        (output_dir / f"{stem}.bbox.html").write_text(raw, encoding="utf-8")
        subprocess.run(
            ["pdftoppm", "-f", str(number), "-l", str(number), "-r", str(dpi),
             "-png", "-singlefile", str(pdf), str(output_dir / stem)],
            check=True, capture_output=True
        )
        report = {
            "page": number, "width": float(page.attrib["width"]),
            "height": float(page.attrib["height"]), "word_count": len(words),
            "words": words, "bbox_xml": f"{stem}.bbox.html",
            "preview_image": f"{stem}.png",
        }
        (output_dir / f"{stem}.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        summary["pages"].append({
            "page": number, "word_count": len(words), "width": report["width"],
            "height": report["height"], "json": f"{stem}.json",
            "bbox_xml": f"{stem}.bbox.html", "preview_image": f"{stem}.png",
        })
    (output_dir / "diagnostic_index.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return summary

def extract_sample(pdf: Path, sample_pages, output: Path | None = None):
    """Run bounded Poppler extraction on representative pages only."""
    if not pdf.is_file():
        raise FileNotFoundError(pdf)
    info = subprocess.run(["pdfinfo", str(pdf)], check=True,
                          capture_output=True, text=True).stdout
    match = re.search(r"^Pages:\s+(\d+)", info, re.M)
    if not match:
        raise ValueError("pdfinfo did not report page count")
    page_count = int(match.group(1))
    selected = sorted(set(int(n) for n in sample_pages))
    if not selected or any(n < 1 or n > page_count for n in selected):
        raise ValueError(f"sample pages must be between 1 and {page_count}")
    page_results, all_rows = [], []
    for number in selected:
        raw = subprocess.run(
            ["pdftotext", "-f", str(number), "-l", str(number),
             "-bbox-layout", "-enc", "UTF-8", str(pdf), "-"],
            check=True, capture_output=True, text=True, encoding="utf-8",
        ).stdout
        got = parse_bbox_page(raw, number, "pdftotext")
        page_results.append({"page": number, "records": len(got)})
        all_rows.extend(got)
    codepoints = [row["unicode_codepoint"] for row in all_rows]
    duplicates = sorted({cp for cp in codepoints if codepoints.count(cp) > 1})
    if duplicates:
        raise ValueError(f"duplicate sample UCS identities: {duplicates[:20]}")
    if not all_rows:
        raise ValueError("sample extraction produced zero records")
    report = {
        "pdf_sha256": hashlib.sha256(pdf.read_bytes()).hexdigest(),
        "pdf_pages": page_count, "method": "pdftotext_bbox_layout",
        "sample_pages": selected, "page_results": page_results,
        "sample_records": len(all_rows), "unique_ucs": len(set(codepoints)),
        "validation_status": "sample_passed", "records": all_rows,
    }
    if output:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                          encoding="utf-8")
    return report


def expected_text_rows_for_page(page_number):
    """Expected table density for the three fixed PDF table-layout sections."""
    if 9 <= page_number <= 62:
        return 26
    if 63 <= page_number <= 445:
        return 14
    if 446 <= page_number <= 580:
        return 10
    return 0


def select_ocr_pages(page_counts, page_errors, page_count):
    """Select pages with any parse error or fewer rows than their layout permits."""
    selected = []
    for number in range(9, min(page_count, 580) + 1):
        expected = expected_text_rows_for_page(number)
        if number in page_errors or page_counts.get(str(number), 0) < expected:
            selected.append(number)
    if page_count > 580 and page_count in page_errors:
        selected.append(page_count)
    return selected

def extract(pdf: Path, mode="text", dpi=300, diagnostics: Path|None=None):
    if mode not in ("text", "ocr"):
        raise ValueError("mode must be 'text' or explicit opt-in 'ocr'")
    if not pdf.is_file(): raise FileNotFoundError(pdf)
    digest=hashlib.sha256(pdf.read_bytes()).hexdigest()
    info=subprocess.run(["pdfinfo",str(pdf)],check=True,capture_output=True,text=True).stdout
    match=re.search(r"^Pages:\s+(\d+)",info,re.M)
    if not match: raise ValueError("pdfinfo did not report page count")
    pages=int(match.group(1)); text_rows=[]; page_counts={}; errors={}
    if mode in ("text","hybrid"):
        raw=subprocess.run(["pdftotext","-bbox-layout","-enc","UTF-8",str(pdf),"-"],check=True,capture_output=True,text=True,encoding="utf-8").stdout
        root=ET.fromstring(raw)
        page_nodes=[node for node in root.iter() if node.tag.split("}")[-1].lower()=="page"]
        for n,page_node in enumerate(page_nodes,1):
            row_errors=[]
            got=parse_bbox_page(page_node,n,"pdftotext",row_errors=row_errors)
            text_rows.extend(got)
            page_counts[str(n)]=len(got)
            if row_errors:
                errors[str(n)]="; ".join(row_errors)
    ocr_rows=[]; ocr_pages=[]
    # OCR is never an automatic fallback. It runs only when explicitly
    # requested and the text layer is short of the expected unique identities.
    if mode=="ocr" and len({r["unicode_codepoint"] for r in text_rows})<EXPECTED:
        ocr_targets = select_ocr_pages(
            page_counts, {int(number): message for number, message in errors.items()}, pages
        )
        with tempfile.TemporaryDirectory(prefix="gf0023-") as tmp:
            for n in ocr_targets:
                prefix=Path(tmp)/f"page-{n:04d}"
                try:
                    subprocess.run(["pdftoppm","-f",str(n),"-l",str(n),"-r",str(dpi),"-png","-singlefile",str(pdf),str(prefix)],check=True,capture_output=True)
                    out=subprocess.run(["tesseract",str(prefix.with_suffix(".png")),"stdout","-l","chi_sim+eng","--psm","6","tsv"],check=True,capture_output=True,text=True,encoding="utf-8").stdout
                    ocr_row_errors=[]
                    got=parse_tesseract_tsv(out,n,"tesseract_ocr",row_errors=ocr_row_errors)
                    if got:
                        ocr_rows.extend(got)
                        ocr_pages.append(n)
                    if ocr_row_errors:
                        errors[str(n)] = (errors.get(str(n), "") + "; OCR row errors: " +
                                          "; ".join(ocr_row_errors)).strip("; ")
                except (ValueError,subprocess.CalledProcessError) as exc:
                    errors[str(n)] = (errors.get(str(n), "") + f"; OCR: {exc}").strip("; ")
    by_ucs={}; conflicts=[]; duplicate_text=[]
    for row in text_rows:
        cp=row["unicode_codepoint"]
        if cp in by_ucs: duplicate_text.append(cp)
        by_ucs[cp]=row
    for row in ocr_rows:
        cp=row["unicode_codepoint"]
        if cp in by_ucs:
            old=by_ucs[cp]
            if (old["glyph"],old["stroke_count"],old["sequence_codes"])!=(row["glyph"],row["stroke_count"],row["sequence_codes"]):
                conflicts.append({"unicode_codepoint":cp,"text":old,"ocr":row})
        else: by_ucs[cp]=row
    rows=sorted(by_ucs.values(),key=lambda x:int(x["unicode_codepoint"][2:],16))
    missing=EXPECTED-len(rows)
    problems=[]
    if len(rows)!=EXPECTED: problems.append(f"Expected {EXPECTED} unique rows; got {len(rows)}; missing {missing}")
    if duplicate_text: problems.append(f"Duplicate text-layer UCS values: {sorted(set(duplicate_text))[:30]}")
    if conflicts: problems.append(f"{len(conflicts)} text/OCR conflicts require manual review")
    report={"pdf_sha256":digest,"pdf_pages":pages,"mode":mode,"expected_records":EXPECTED,
      "text_records":len(text_rows),"ocr_records":len(ocr_rows),"unique_records":len(rows),
      "missing_records":missing,"ocr_pages":ocr_pages,"ocr_page_count":len(ocr_pages),
      "text_page_row_counts":page_counts,"page_errors":errors,"duplicate_text_ucs":sorted(set(duplicate_text)),
      "conflict_count":len(conflicts),"conflicts":conflicts[:100],"errors":problems,
      "status":"passed" if not problems else "failed_review_required"}
    if diagnostics:
        diagnostics.parent.mkdir(parents=True,exist_ok=True); diagnostics.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    if problems: raise ValueError("; ".join(problems))
    return {"schema_version":"1.1.0","record_type":"gf0023_2020_full_extraction_review",
      "source":{"source_id":"moe_gf0023_2020","standard":"GF 0023—2020","url":SOURCE_URL,
        "pdf_sha256":digest,"source_license":None,"redistribution_permission":"not_verified",
        "scope":{"jurisdiction":"Mainland China","character_count":EXPECTED,"script":"楷书","character_form":"standardized simplified Chinese"}},
      "representation":{"sequence_kind":"five_primary_stroke_feature_codes","code_map":{str(k):v for k,v in NAMES.items()},
        "limitations":["Codes 1–5 are primary feature classes, not detailed stroke subtypes.","No brush pressure, speed, angle or trajectory is inferred."]},
      "extraction":{"method":mode,"expected_records":EXPECTED,"extracted_records":len(rows),
        "validation_status":"structurally_validated_pending_source_visual_review","diagnostics":report},
      "records":rows,"rights_notice":"Public PDF access does not establish permission to redistribute the complete source-derived table."}

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--pdf",type=Path,default=PDF)
    p.add_argument("--output",type=Path,default=OUTPUT); p.add_argument("--mode",choices=("text","ocr"),default="text")
    p.add_argument("--ocr-dpi",type=int,default=300); p.add_argument("--diagnostics",type=Path)
    p.add_argument("--diagnostic-only",action="store_true")
    p.add_argument("--sample-only",action="store_true")
    p.add_argument("--sample-pages",default="9,10,11,100,300,580")
    p.add_argument("--sample-output",type=Path,default=Path("build/gf0023_2020/sample_extraction.json"))
    p.add_argument("--diagnostic-pages",default="9,10,11,100,300,580")
    p.add_argument("--diagnostic-dir",type=Path,default=Path("build/gf0023_2020/page_diagnostics"))
    a=p.parse_args()
    if a.diagnostic_only:
        pages=[int(value.strip()) for value in a.diagnostic_pages.split(",") if value.strip()]
        report=export_page_diagnostics(a.pdf,pages,a.diagnostic_dir,150)
        print(json.dumps(report,ensure_ascii=False,indent=2))
        return 0
    if a.sample_only:
        pages=[int(value.strip()) for value in a.sample_pages.split(",") if value.strip()]
        report=extract_sample(a.pdf,pages,a.sample_output)
        print(json.dumps({k:v for k,v in report.items() if k != "records"},ensure_ascii=False,indent=2))
        return 0
    package=extract(a.pdf,a.mode,a.ocr_dpi,a.diagnostics)
    a.output.parent.mkdir(parents=True,exist_ok=True); a.output.write_text(json.dumps(package,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"records":len(package["records"]),"mode":a.mode,"output":str(a.output),
      "diagnostics":str(a.diagnostics) if a.diagnostics else None},ensure_ascii=False,indent=2))
    return 0
if __name__=="__main__": raise SystemExit(main())
