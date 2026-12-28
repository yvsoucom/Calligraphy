# CWSR v1.2.1 component topology and geometry extension

Date: 2026-12-28
Branch: `research/three-layer-agi`

## Decision

Extend the existing forward-only CWSR v1.2.1 schema without changing its version or existing score hierarchy. Character occurrences may now carry an optional recursive `component_tree` that represents exact-glyph external graphic structure using an IDS operator vocabulary. Existing flat `components` remain available for component records; the tree does not silently imply stroke ownership.

## Structural model

- `component_tree.notation` is `unicode_ids` and `analysis_kind` is `external_graphic_structure`.
- Every tree is bound to a `glyph_form_ref` and `script_profile`; source profile, source references and provenance may be recorded.
- Each node has a stable node ID and glyph. Internal nodes use an ordered IDS operator and two or three children; leaves have no operator/children.
- The supported operator registry includes left/right, above/below, ternary partitions, enclosure directions and overlay. Operator order is graphic operand order, not stroke/writing order.
- Exact glyph decomposition status remains `verified_exact_glyph`, `candidate`, or `unresolved`.

## Geometry model

- Existing qualitative relative geometry remains available.
- Optional component `bounding_box` values use character-normalized coordinates in [0,1], with x/y as top-left position and width/height as extents.
- A bounding box requires a `measurement_context`: exact glyph exemplar reference, script profile, top-left origin, and documented measurement method; optional uncertainty and source/provenance references are supported.
- Geometry is witness-specific. It must not be inferred from IDS topology and must not be generalized across script styles or exemplars without evidence.

## Taxonomy updates

- `components.json`: adds the recursive component-decomposition-tree concept.
- `character_structure.json`: adds IDS topological operator and operand-order concepts plus a human-readable operator registry.
- `spatial_geometry.json`: adds component bounding box, normalized coordinate frame, and geometry measurement provenance concepts.
- WORK manifest counts are recalculated from the edited partitions.

## Guardrails

1. Keep external graphic decomposition separate from etymology and semantic/phonetic roles.
2. Keep component topology separate from quantitative geometry.
3. Keep component topology/geometry separate from stroke ownership and stroke order.
4. Do not assign any stroke to a component unless the complete whole-character stroke partition is independently evidenced and validated.
5. Do not relax CRS fail-closed requirements.
6. Existing Li Bai v1.2.1 source score, candidate score, composer and Layer 3 are not changed by this patch.

## Validation scope and limitation

The JSON Schema and taxonomy JSON files are structurally parsed before write. The extension is optional, so existing v1.2.1 scores remain structurally compatible. This repository-level patch does not claim that semantic validator, composer, renderers, or CRS have been extended to author, interpret, or render the new tree/geometry fields; those integrations require separate tests and approval.

## References

- CNS11643, component decomposition guidance: https://www.cns11643.gov.tw/pageView.jsp?ID=104&la=0
- CNS11643, exact record for 地 (U+5730), IDS `⿰土也`: https://www.cns11643.gov.tw/wordView.jsp?ID=83810&la=0
- Unicode 16.0.0 Core Specification, Chapter 18.2: https://www.unicode.org/versions/Unicode16.0.0/core-spec/chapter-18/
