# Research Decision — Generic Hierarchical CWSR Score Compiler

**Date:** 2026-12-16  
**Branch:** `research/three-layer-agi`  
**Status:** Accepted direction; generic compiler implementation added, runtime CI validation pending.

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
