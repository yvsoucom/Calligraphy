> Historical review of the pre-v1.2.1 design. Do not use the schema paths or migration state below as current implementation guidance. The active schema is `schemas/cwsr-score-v1.2.1.schema.json`.

# CWSR Unified Score Schema Review

**Status:** Historical architecture review; superseded by the implemented CWSR v1.2.1 contract. Retained for design history.  
**Target branch:** `research/three-layer-agi`

## Purpose

Converge the existing authoritative hierarchical calligraphy score contract and the newer 0.3.0-draft work/rhythm/performance scenario contract into one canonical CWSR score schema. Multiple scores should be instances of that same schema, not separate schema families for different performance scenarios.

## Repository interface review

The repository currently contains two different JSON contracts:

1. `layer2_notation/notation_system/schemas/cwsr-score.schema.json` is identified as the authoritative machine-readable hierarchical calligraphy score. The current Li Bai fixture uses `schema_id: cwsr.calligraphy_score`, schema version 0.7.0, `work`, `notation`, `performance_hierarchy`, and `systems[]`, with character-level stroke plans, sequence indices, rhythm and performance annotations.
2. `layer2_notation/notation_system/schemas/cwsr-performance-example-0.3.0.schema.json` defines a separate root contract with `notation_domains.work`, `notation_domains.rhythm`, and `notation_domains.performance`, including explicit time models, event records, provenance, relations and optional phases.

The Layer-1 renderer at `layer1_intelligence/notation_authoring/rendering/pdf/cwsr_score_renderer.py` currently normalizes `systems[]`, `pages[].lines[]`, or `lines[]`. It expands the existing hierarchical score into an ordered event stream, reads character stroke plans, gaps, and embedded rhythm/performance annotations, and renders structure/rhythm/performance/epistemic lanes. It does not directly consume the 0.3.0 scenario root shape.

Therefore, the two contracts are not currently renderer-interchangeable. Directly passing a 0.3.0 scenario instance to the existing renderer is not a supported integration path.

## Recommended unified contract

Use `cwsr-score.schema.json` as the sole canonical CWSR score schema and evolve it in a coordinated versioned migration. Do not create a third root schema or require the renderer to consume two competing document shapes.

Keep the current renderer-compatible hierarchical work representation as the canonical structural backbone:
- work metadata and text;
- page/line/system organization;
- character occurrences;
- stroke plans and ordinal stroke sequence;
- explicit character/line gaps and layout information.

Add or normalize coordinated top-level rhythm and performance sections within that same score document:
- **Work notation:** canonical work identity, text, layout, character/stroke structure and authored structural relationships.
- **Rhythm notation:** optional work-level and performance-level rhythm records, with sequence, grouping, relative duration/interval, accent, rest, suspension and tempo where applicable.
- **Performance notation:** optional session context, participants, events, relations and optional phases; preserve event scope, epistemic status, provenance, normative context and typed references.

These are three logically distinct domains in one JSON document. Their separation is semantic, not a requirement for three schemas or three files per score.

## Flexible temporal policy

Use sequence-first semantics:
- Ordinal sequence is sufficient for ordinary stroke and structural ordering.
- Rhythm is optional and can express qualitative or relative temporal relationships without absolute timestamps.
- Duration or elapsed time is optional and used only when meaningful.
- Absolute clock time and media synchronization are specialized optional modes.
- Missing time is not zero duration, simultaneity, or invalid notation.
- The declared clock model must not force every event to carry a timestamp.
- Keep work-level intended rhythm distinct from performance-level intended, observed, inferred or realized timing.

The four time bases from the 0.3.0 draft remain useful as optional timing modes: `sequence_only`, `elapsed`, `absolute`, and `media_synchronized`.

## Three Li Bai instances using one schema

Create three machine-readable instances of Li Bai's `《静夜思》`, all validating against the same unified CWSR score schema:

1. **Quiet studio instance:** same poem and canonical character/stroke hierarchy; sequence-first; rhythm may be sparse or unspecified; minimal private-session events; no assumed audience, music or ceremony.
2. **Rhythm-authored instance:** same poem and hierarchy; demonstrates work-level grouping, relative durations, phrase cadence, accents and rests as authored editorial notation; no absolute clock is required and editorial choices must not be presented as historical performance facts.
3. **Live/contextual performance instance:** same poem and hierarchy; demonstrates a richer performance event stream such as preparation, embodied movement, tool/material handling, writing, optional audience interaction and presentation. Context-specific actions remain attributed and optional; elapsed time is included only if deliberately specified.

These are three **score instances**, not three scenario schemas. They use the same poem so that differences isolate notation and performance choices rather than differences in work content. Their metadata must label authored/synthetic choices accurately and must not imply that they are records of Li Bai's own historical performance.

For an initial implementation, the three instances may repeat the poem's work metadata to remain self-contained and independently valid. A later document-reference mechanism can reduce duplication if cross-document reuse becomes necessary.

## Renderer integration decision

Do not integrate the 0.3.0 scenario JSON directly into the renderer. First:
1. Define the unified score schema and migration mapping from existing 0.7.0 score fields plus the 0.3.0 performance contract.
2. Preserve the renderer's current accepted hierarchical input shape or provide a tested normalization adapter within the renderer.
3. Add conformance tests proving that all three Li Bai instances validate against one schema.
4. Add renderer tests proving that sequence-only, rhythm-rich and performance-rich instances all compile without requiring absolute timestamps.
5. Verify that existing Li Bai score output remains stable or document intentional changes.
6. Only after these checks, consider the schema stable enough for renderer integration.

## Glyph registry boundary

Keep glyph-registry changes separate. The unified schema should use stable semantic identifiers and may refer to symbols already defined in the registry, but this review does not approve new glyphs or registry entries.

## Scope and status

This is an interface review and architecture recommendation, not a schema migration. No score JSON, schema, renderer code, generated PDF, tests or glyph registry were changed by this review. The 0.3.0 scenario schema remains a draft reference until its accepted semantics are migrated into the canonical score contract. All work is confined to `research/three-layer-agi`; `master` remains untouched.
