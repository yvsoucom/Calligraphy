# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
"""Text-first/OCR-fallback extraction of the GF 0023—2020 8,105-row table.

The official PDF is already checked into the repository. This tool only creates
an external review package and diagnostics; it never writes Layer 2.
"""
from __future__ import annotations
import argparse, hashlib, json, re, subprocess, tempfile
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

def extract(pdf: Path, mode="hybrid", dpi=300, diagnostics: Path|None=None):
    if not pdf.is_file(): raise FileNotFoundError(pdf)
    digest=hashlib.sha256(pdf.read_bytes()).hexdigest()
    info=subprocess.run(["pdfinfo",str(pdf)],check=True,capture_output=True,text=True).stdout
    match=re.search(r"^Pages:\s+(\d+)",info,re.M)
    if not match: raise ValueError("pdfinfo did not report page count")
    pages=int(match.group(1)); text_rows=[]; page_counts={}; errors={}
    if mode in ("text","hybrid"):
        raw=subprocess.run(["pdftotext","-layout","-enc","UTF-8",str(pdf),"-"],check=True,capture_output=True,text=True,encoding="utf-8").stdout
        for n,content in enumerate(raw.split("\f"),1):
            try:
                got=parse_page(content,n,"pdftotext"); text_rows.extend(got); page_counts[str(n)]=len(got)
            except ValueError as exc: errors[str(n)]=str(exc)
    ocr_rows=[]; ocr_pages=[]
    if mode=="ocr" or (mode=="hybrid" and len({r["unicode_codepoint"] for r in text_rows})<EXPECTED):
        with tempfile.TemporaryDirectory(prefix="gf0023-") as tmp:
            for n in range(1,pages+1):
                prefix=Path(tmp)/f"page-{n:04d}"
                try:
                    subprocess.run(["pdftoppm","-f",str(n),"-l",str(n),"-r",str(dpi),"-png","-singlefile",str(pdf),str(prefix)],check=True,capture_output=True)
                    out=subprocess.run(["tesseract",str(prefix.with_suffix(".png")),"stdout","-l","chi_sim+eng","--psm","6"],check=True,capture_output=True,text=True,encoding="utf-8").stdout
                    got=parse_page(out,n,"tesseract_ocr")
                    if got: ocr_rows.extend(got); ocr_pages.append(n)
                except (ValueError,subprocess.CalledProcessError) as exc: errors.setdefault(str(n),f"OCR: {exc}")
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
    p.add_argument("--output",type=Path,default=OUTPUT); p.add_argument("--mode",choices=("text","ocr","hybrid"),default="hybrid")
    p.add_argument("--ocr-dpi",type=int,default=300); p.add_argument("--diagnostics",type=Path)
    a=p.parse_args(); package=extract(a.pdf,a.mode,a.ocr_dpi,a.diagnostics)
    a.output.parent.mkdir(parents=True,exist_ok=True); a.output.write_text(json.dumps(package,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"records":len(package["records"]),"mode":a.mode,"output":str(a.output),
      "diagnostics":str(a.diagnostics) if a.diagnostics else None},ensure_ascii=False,indent=2))
    return 0
if __name__=="__main__": raise SystemExit(main())
