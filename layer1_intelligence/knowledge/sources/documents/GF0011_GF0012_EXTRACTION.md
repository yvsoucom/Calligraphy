# GF 0011/GF 0012 extraction and verification

Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE`.

## Purpose and non-negotiable boundary

The official Chinese standards are authoritative normative sources within their respective scope and edition. The repository PDF's byte identity, page rendering, OCR quality and every structured row transcription are separate integrity/processing questions.

This workflow creates **unreviewed OCR candidates only**. It does not write to SQLite, issue trusted claims, or classify characters/components. OCR confidence is a triage signal, not a correctness probability. Every accepted row must be checked against the rendered official standard page and receive a precise locator.

- GF 0011—2009: transcribe the 201 main radicals and 100 associated forms as distinct concepts, retaining the standard's numbering/order and exact printed glyphs.
- GF 0012—2009: transcribe the character-to-radical assignments as individual rows, retaining the exact character, assigned radical, source ordering and any printed notes. Do not substitute a Unicode radical decomposition or infer assignments from character shape.
- Never merge GF 0011 radical identities with GF 0012 character assignments.
- Do not infer independent/compound character status from GF 0012.
- Do not infer Layer-2 calligraphic component segmentation from either standard without a separately scoped claim.

## Reproducible OCR candidate generation

Requirements: Python 3.10+, Poppler utilities (`pdfinfo`, `pdftoppm`) and Tesseract with Simplified Chinese language data (`chi_sim`). On Debian/Ubuntu:

```bash
sudo apt-get install poppler-utils tesseract-ocr tesseract-ocr-chi-sim
```

From the repository root, generate one standard at a time:

```bash
python -m layer1_intelligence.knowledge.extract_gf_standard_ocr --standard gf0011
python -m layer1_intelligence.knowledge.extract_gf_standard_ocr --standard gf0012
```

The default output files are under ignored/generated `build/gf_standard_ocr/`. Each JSON records the PDF SHA-256, page count, page range, DPI, OCR engine/language, timestamp, page-level text, and word-level bounding boxes/confidence. The default is 300 DPI. To isolate a page range while debugging:

```bash
python -m layer1_intelligence.knowledge.extract_gf_standard_ocr --standard gf0012 --first-page 1 --last-page 8
```

Do not commit OCR candidate dumps by default: they are reproducible intermediates, can be large, and are not reviewed source data. Preserve the source PDF SHA-256 in any review record so candidates can be tied to the exact local artifact.

## Human transcription and validation

For each table row, record at least:

- standard ID and edition;
- source PDF SHA-256;
- printed page number **and** PDF physical page index (they can differ);
- section/table/appendix and row number or radical number;
- exact glyph(s) as printed, preserving associated-form distinctions;
- normalized Unicode code point(s) in a separate field, never replacing the transcription;
- transcriber, reviewer, review timestamp and review status;
- discrepancy notes and a source-page image/crop reference if available.

A second reviewer must compare the candidate against the page image. Resolve ambiguous glyphs by inspecting the page at higher resolution; do not silently normalize visually similar forms. Retain rejected OCR alternatives and the reason for correction where useful.

### Proposed row-level review package

Use a versioned JSON package with top-level `schema_version`, `standard_id`, `edition`, `source_pdf_sha256`, `transcription_method`, `transcriber`, `reviewer`, and `records`.

GF 0011 records should distinguish `main_radical` from `associated_form`, and include `radical_number`, `printed_form`, `unicode_codepoints`, `printed_page`, `pdf_page`, and `table_locator`.

GF 0012 records should include `character`, `assigned_radical_number`, `assigned_radical_form` (when explicitly printed), `unicode_codepoints`, `printed_page`, `pdf_page`, and `table_locator`.

Each record must also carry `transcription_status` (candidate / reviewed / corrected / rejected), `review_notes`, and evidence of independent review. This is a proposed staging format, not yet a trusted-import schema. The trusted importer must be extended and tested separately before these rows can enter SQLite.

## Validation gates before SQLite

1. Verify the source PDF SHA-256 and page count; record both.
2. Confirm every expected row is accounted for, including continuation pages and footnotes.
3. Check uniqueness and sequence constraints without deleting legitimate repeated glyph forms.
4. Compare exact glyphs and assignments against the source page; OCR confidence alone never passes this gate.
5. Have a second reviewer sign off on all rows and unresolved discrepancies.
6. Validate row counts against the standard's declared structure and investigate every mismatch.
7. Only then create a source-backed import package with page/table/row locators. Imported claims still remain unreviewed until claim-level review; source authority does not auto-approve claims.

## Known source-copy caveat

The repository contains a GF 0012 PDF of 22,284,732 bytes. A separately indexed external copy has a different byte size. Do not transfer page numbers, hashes or verification status between copies. This pipeline records the hash and page count of the exact local PDF used.

## Tests

```bash
python -m unittest layer1_intelligence.notation_authoring.tests.test_gf_standard_ocr -v
```
