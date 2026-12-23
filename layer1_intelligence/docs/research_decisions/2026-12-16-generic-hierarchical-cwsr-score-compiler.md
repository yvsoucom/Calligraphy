Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Research Decision — Generic Hierarchical CWSR Score Compiler

**Date:** 2026-12-16  
**Branch:** `research/three-layer-agi`  
**Status:** Accepted direction; generic compiler and first explicit hierarchical machine-score update implemented. New JSON hierarchy tests added; CI validation pending.

## User decision

The PDF generator must be a general-purpose CWSR score compiler, not a poem-specific `render_jingyesi_symbolic_score.py`. It must accept arbitrary text/work and any of the five supported scripts when represented by a valid CWSR score instance.

The human-readable score must express the complete nested performance hierarchy and not merely display character glyphs in a page layout.

## Canonical event sequence

```text
WHOLE_WORK_BEGIN
  PAGE_BEGIN
    LINE_BEGIN
      CHARACTER_BEGIN
        STROKE 1
        STROKE 2
        ...
        STROKE n
      CHARACTER_END
      CHARACTER_GAP
      CHARACTER_BEGIN
        ...
      CHARACTER_END
    LINE_END
    LINE_GAP
    LINE_BEGIN
      ...
    LINE_END
  PAGE_END
  PAGE_BEGIN
    ...
  PAGE_END
WHOLE_WORK_END
```

- Whole artwork (全篇章法) establishes the overall artistic arc, global rhythm, materials and performance intention.
- Page (章法) establishes page composition, layout, white space, page-level rhythm and performance.
- Line (行气) establishes line structure, flow, phrase rhythm, inter-character spacing and performance.
- Character (字法) establishes character structure, internal rhythm and performance.
- Stroke (笔画) is the lowest event level. Every declared stroke gets its own distinct row in the PDF, in the declared stroke order.

## Gap events

Inter-character gaps and inter-line gaps are first-class events, not empty formatting space. They may encode structural spacing/white-space relationships, temporal duration or pause, continuity, brush release/reorientation, breathing/preparation, performance and evidence. If the score has not specified a value, it must be rendered as unspecified. The compiler must not invent timing, spacing or gestures.

## Cross-level dimensions

Structure, rhythm and performance apply at every hierarchy level. Parent-level context frames child-level events; child-level details may refine but must not silently contradict parent intentions. Evidence classes (standard teaching knowledge, source observation, editorial choice, simulation inference and unknown) remain visible.

## Implementation

- Generic compiler: `tools/render_cwsr_score.py`.
- Focused tests: `tests/test_cwsr_score_renderer.py`.
- Documentation: `layer2_notation/notation_instance/README_cwsr_score_renderer.md`.
- Canonical event-sequence specification: `layer2_notation/notation_system/notation.json`, field `hierarchical_performance_sequence`.
- CI invokes the generic compiler to render the Li Bai `《静夜思》` score as the first example; the poem is a test fixture/example, not a renderer dependency.
- The former poem-specific renderer, test and README were removed after replacement by the generic implementation.

## Supported score input shapes

The first implementation accepts current CWSR `systems[]` score instances, generic `lines[]`, and multi-page `pages[].lines[]`. Each line contains `characters[]`; each character may contain `stroke_plan.stroke_events[]` or `stroke_events[]`. When only a provisional expected stroke count exists, placeholder stroke rows are marked untranscribed.

## Open validation

- CI must execute the full test suite and render the existing Li Bai JSON through the generic compiler.
- Inspect generated PDF pagination, Chinese glyphs, event order, row readability, long metadata wrapping and gap rows.
- Add a second non-poem / non-Kaishu score fixture to ensure generality across work types and scripts.
- Extend score-instance validation so gap events and all hierarchy-level rhythm/performance fields can be authored explicitly rather than relying only on renderer fallback placeholders.

## Follow-up decision — machine JSON is authoritative

The user explicitly confirmed that the machine-readable JSON must be updated alongside the PDF. The PDF alone is not a complete deliverable.

The Li Bai score instance was updated to schema/score version **0.6.0** (existing filename retained for compatibility). It now includes a `performance_hierarchy` contract and explicit page, line, character, stroke and gap performance data:

- Whole-work structure/rhythm/performance point to the existing `art_whole` and `whole_work_performance` descriptions.
- Page composition is linked to the existing qualitative layout. Independent page rhythm and performance are present but explicitly `unspecified`.
- Each of the four lines has explicit rhythm and performance objects based on its existing meter, tempo, cadence and editorial phase intention.
- Character-level structure/rhythm/performance annotations are retained.
- Each of the 153 stroke placeholders has explicit rhythm and performance objects marked unknown; all remain untranscribed/unverified.
- 16 inter-character gaps are now explicit, each with rhythm, performance and spacing marked unspecified.
- 3 inter-line gaps are explicit. Existing phrase-release/cadence information is retained where already authored; visual spacing remains unspecified.

The generic compiler already consumes page/line/character/stroke/gap fields and derives the ordered event stream. The score still uses its existing `systems[]` input representation for compatibility; each system is treated as a line. The PDF remains generated from this same JSON.

The notation specification now contains a `score_instance_contract` declaring JSON as authoritative and requiring explicit hierarchy, dimensions, gaps, evidence and inheritance semantics. Tests now check the score version, hierarchy coverage, all-level fields, explicit gap counts and preservation of unknown values.

### Remaining work

- Run CI after these machine-score and test updates; do not treat the earlier 74-test run as validation of this update.
- Verify the PDF generated from score version 0.6.0 and visually inspect its hierarchy, page-level unspecified fields, gap events and wrapped rows.
- Add a second non-poem / non-Kaishu fixture.
- Consider introducing a formal JSON Schema for the hierarchical score contract and a validator that rejects missing hierarchy/gap states or contradictions.
- Keep all untranscribed stroke placeholders unverified until source-backed transcription is completed.

## Follow-up decision — symbol-first human score

The user clarified that the human PDF should express the meaning of the score primarily through symbols, like a music score, rather than explanatory prose. This is now the accepted rendering principle.

- The PDF is arranged into separate **Structure**, **Rhythm**, and **Performance** lanes.
- Scope delimiters encode the nested whole-work/page/line/character hierarchy; each stroke has an individual event marker.
- Rhythm includes symbolic marks plus authored numeric musical parameters such as meter, quarter-note tempo, beat duration and beat position.
- Performance includes standard dynamic marks and registered brush/ink actions as these are authored.
- `—`, `?`, and `※` separately mean unspecified, unknown, and unverified.
- A compact legend explains stable glyphs. Text is retained for title/source identity, the character or event being scored, evidence and annotations for meanings that do not yet have a validated glyph. The score body is not a prose report.
- Stable symbol IDs are stored in machine JSON and resolved through the canonical registry; the PDF must not infer symbols by guessing from prose.

The canonical symbol registry has advanced to 0.3.3. New symbols cover line and character scope, stroke events, epistemic states, character structural classes, tempo, beat count and standard dynamics. The Li Bai score carries `notation_symbols` at whole-work, page, line, character, stroke and gap levels. Its 153 stroke placeholders are marked with both `stroke_event` and `unverified`.

A Draft 2020-12 JSON Schema was added at `layer2_notation/notation_system/schemas/cwsr-score.schema.json`; CI installs `jsonschema` and validates the canonical score against it. The renderer now compiles symbol IDs into distinct structure/rhythm/performance lanes and adds a symbol-key page. Numeric meter/tempo/duration and dynamic marks are displayed in the appropriate lanes.

### Remaining validation

- Run the workflow for the latest renderer and score-lane changes and resolve any failures.
- Inspect the generated PDF visually for glyph coverage, alignment, page breaks and legibility; CI PDF generation alone is not a visual review.
- Add a second non-poem / non-Kaishu score fixture.
- Expand the symbol vocabulary only with defined semantics and evidence; do not replace every natural-language note with an ambiguous glyph.


## Second notation-instance fixture — non-poem, non-Kaishu

Added `practice_tiandixuanhuang_lishu_symbolic_score_v0.1.json`, a short Lishu (隶书) practice-text score for `天地玄黄`. It is explicitly an unattributed practice exercise, not a historical manuscript or poem. It has two lines, four characters, explicit inter-character and inter-line gap events, and 26 individual untranscribed stroke placeholders. Every placeholder remains unverified; expected standard-form stroke counts are provisional and require source/teaching-reference checking. This fixture tests that the generic compiler is not tied to the Li Bai poem or Kaishu.
