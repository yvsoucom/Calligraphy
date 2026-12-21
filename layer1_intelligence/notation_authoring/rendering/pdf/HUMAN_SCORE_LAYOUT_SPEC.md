# CWSR Human Score PDF Layout Specification

**Copyright (c) 2025-2026 Lican Huang**  
**License:** MIT  
**Status:** Implemented and CI-validated (2026-12-21)  
**Branch:** `research/three-layer-agi`

## 1. Purpose

Define the human-readable presentation of a Layer-2 CWSR notation instance. The PDF is a compiled view of the canonical machine-readable JSON score. It is never an independently authored source of notation.

The PDF must support both spatial understanding of calligraphy and sequential reading of its rhythm/performance. It therefore combines a page-oriented overview with score-like line and character detail views.

## 2. Canonical semantic hierarchy

The universal hierarchy is:

`work → pages[] → lines[] → characters[]`

- A work has one or more pages.
- Every page contains one or more lines.
- Every line contains ordered character occurrences.
- A one-page work is represented by one page; a one-line work is represented by one line on that page.
- Traditional vertical writing may specify top-to-bottom character order and right-to-left line order. Direction is explicit score/layout metadata, not an assumption baked into the renderer.
- Inter-character, inter-line, and inter-page gaps are events/relations, not character elements.
- Stroke descriptions are optional Layer-2 annotations. Layer 3 may resolve a character into strokes from named knowledge resources and realize geometry, trajectory, brush action, pressure, angle, ink and rendering.

Legacy `systems[]` and root `lines[]` may be accepted by a compatibility adapter, but new canonical instances should use `pages[].lines[].characters[]`.

## 3. Cross-cutting dimensions

The following dimensions may occur at every applicable hierarchy level:

- `rhythm`: intended timing, duration, pacing, continuity, pauses, accents and cadence.
- `performance`: intended expressive quality, gesture, emphasis, dynamics and execution character.

Their scope changes by level:

| Level | Rhythm scope | Performance scope |
|---|---|---|
| Work | Overall pacing and temporal arc | Overall expressive/execution intention |
| Page | Distribution and flow across the page | Page-wide visual/gestural character |
| Line | Line pacing, continuity and cadence | Line gesture and expressive direction |
| Character | Character duration, emphasis and pauses | Character-specific expression and gesture |
| Stroke (optional notation; detailed realization in Layer 3) | Stroke timing and relative pace | Brush movement and execution intention |

Lower levels may inherit applicable parent constraints and refine them. An explicit lower-level value may override a parent value only according to documented inheritance/override semantics. Missing values remain unspecified; the compiler must not invent them.

## 4. PDF views

The PDF compiler should emit the following views, all derived from the same JSON instance.

### View A — Page overview

Purpose: preserve calligraphic Zhangfa and spatial relationships.

- One overview per source page.
- Display the page's line arrangement using its declared writing direction and line order.
- Show character positions/order and available spacing/layout annotations.
- Display page-level Zhangfa/composition, rhythm and performance annotations.
- For a traditional vertical page, render each line top-to-bottom and arrange lines right-to-left when those directions are declared.
- Do not fabricate calligraphic glyph artwork when the score contains only semantic character text. A neutral character placeholder is acceptable.

### View B — Multi-character line score

Purpose: read the work as a continuous performance, analogous in sequence organization (not in visual staff notation) to a music score.

- Show multiple characters in each line in their declared order.
- Keep line identity, direction and line-level rhythm/performance visible.
- Show character-level rhythm/performance where specified.
- Represent inter-character gaps/rests explicitly between character occurrences.
- Preserve cadence and continuity events.
- Do not force calligraphy into a five-line musical staff. Use a CWSR-specific sequence/table/flow layout.

### View C — Character-detail score (default detailed view)

Purpose: teaching, inspection and notation validation.

- **One character occurrence per row.**
- Each row displays at least: page/line/character position, character glyph, character identity/structure information, rhythm, performance and evidence/verification status.
- Include component/structure hints and stroke count/order only when present in the JSON.
- Optional stroke inventory may appear as a nested sub-row or expandable/detail block, but it must not replace the one-character-per-row primary organization.
- Repeated occurrences of the same glyph remain separate rows because their position, rhythm or performance may differ.

### Optional appendix — stroke/realization detail

A stroke-by-stroke appendix may be included when the score explicitly provides stroke annotations or when a Layer-3 realization report is attached. It is supplementary and must not define the primary Layer-2 human score layout. Layer-3 geometry and trajectories must remain clearly identified as realization output, not Layer-2 semantic notation.

## 5. JSON/PDF consistency

- Machine JSON is authoritative.
- All PDF views are compiled from the same JSON source.
- No view may add unsupported stroke counts, stroke order, timing, historical attribution or performance facts.
- Distinguish explicit score data, source-backed knowledge, inference, editorial choices, generated realization and unknown/unspecified data.
- Preserve provenance and verification status wherever available.
- The PDF metadata should identify score ID/version, schema version and renderer version.
- Page, line and character ordering in every PDF view must agree with the JSON.

## 6. Implementation and validation criteria

The renderer refactor is complete when:

1. A canonical `pages[].lines[].characters[]` score renders without legacy `systems[]`.
2. A one-page/one-line score renders through the same hierarchy.
3. Page overview reflects declared Zhangfa and direction metadata.
4. Line score displays multiple characters and inter-character rhythm/gap events.
5. Character-detail view has exactly one character occurrence per primary row.
6. Work/page/line/character rhythm and performance are displayed at their own scope when present.
7. Missing values are shown as unspecified rather than inferred.
8. Repeated glyph occurrences remain distinct.
9. Existing legacy Shu Dao and current Li Bai score inputs remain readable through compatibility handling until migrated.
10. Tests verify ordering, scope, gaps, missing values, and JSON-to-PDF consistency.

## 7. Migration note

The existing Shu Dao reference stores `Zhangfa` inside each line. In the normalized hierarchy, Zhangfa belongs to the page. A migration must move page-wide composition/layout information to the page object and retain genuinely line-specific direction, gesture, cadence or rhythm under the line. Do not mechanically copy identical page-level Zhangfa into every line.

The existing PDF renderer currently produces a hierarchical event/stroke-row table. That output may be retained as a technical appendix during migration, but it is not the agreed primary human-score organization described here.


## 8. Implementation status (2026-12-21)

The three-view renderer is implemented in `cwsr_score_renderer.py`:

- Page/Zhangfa overview.
- Multi-character line score with rhythm/performance and gap/rest events.
- Character-detail table with one character occurrence per row.

Compatibility adapters support the current Li Bai `systems[]` score and legacy Shu Dao `lines[].sequence[]` score. Tests cover canonical hierarchy normalization, legacy Shu Dao normalization/PDF generation, explicit gaps and repeated character occurrences.

GitHub Actions run `50788358252` passed: both example PDFs compiled, uploaded and committed, and the complete unittest suite passed.

Generated examples:
- `layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_human_score_v0.8.0.pdf`
- `layer2_notation/notation_instance/shu_dao_score/shu_dao_score1/shu_dao_score_human_score_v1.0.pdf`

The source score JSON files remain in their existing formats for now; canonical schema migration is a separate task. Legacy Shu Dao line-level Zhangfa is preserved and surfaced rather than destructively migrated.
