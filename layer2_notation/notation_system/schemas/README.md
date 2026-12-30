Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# CWSR schemas

- `cwsr-score-v1.2.2.schema.json` remains the active public score entry schema and canonical authoring/validation entry point. Its path and public `$id` are stable.
- `cwsr-score-v1.2.1.schema.json` remains frozen and supported for historical score validation.
- The v1.2.2 entry composes the five structural levels—whole work, page, line, character and stroke—with three distinct domains at each level: WORK, RHYTHM and PERFORMANCE.
- Active level/domain modules live under `{whole,page,line,character,stroke}/{work,rhythm,performance}/`. There are fifteen separate modules; each describes the semantics attached to its own structural scope.
- `shared/` contains only cross-level primitives and the structural hierarchy/composition contract. It contains no generic WORK, RHYTHM or PERFORMANCE collection schema.
- Superseded flat v1.2.2 wrappers and the former monolithic reusable definition library are preserved under `legacy/`. Their original schema `$id` values are retained and are loaded into the offline registry for compatibility; the active v1.2.2 entry schema no longer references them.

## Structural and semantic boundaries

The hierarchy is whole work → page → line → character → stroke. Structural identity and containment are composed in the shared structural schema. The three semantic domains remain distinct and are attached at each level through separate modules. A structural level is not an additional semantic domain.

The RHYTHM modules constrain event scopes to the boundary represented by their level: whole work permits stroke and character/line/page gap events; page permits stroke and character/line gaps; line permits stroke and character gaps; character and stroke permit stroke-unit events. WORK relations and annotations remain in the WORK modules. PERFORMANCE events, preparation and resources remain in PERFORMANCE modules.

Stroke detail is represented by the character's stroke plan and the stroke-level schemas. The existing v1.2.2 required-field contract is retained in this migration; this path reorganization does not silently relax historical validation requirements.

## Other JSON-native contracts

- `cwsr-character.schema.json` — primary CJK-wide character identity record, including glyph forms, language-specific profiles/readings, aliases, relationships and optional decomposition.
- `cwsr-component-entity.schema.json` — reusable component entity record.
- `cwsr-character-notation-record.schema.json` — calligraphic notation and whole-character stroke-event sequence, not a general character identity record.
- `cwsr-source-reference.schema.json` and `cwsr-evidence-reference.schema.json` — portable pointers to Layer-1 source/document/evidence records.
- `cwsr-semantic-core.schema.json` — portable semantic primitives for concepts, entity identity/references, names, relations and structural scopes.

All schemas use JSON Schema Draft 2020-12. They define portable contracts; they do not certify the truth of records that validate against them. Layer 1 owns source acquisition, evidence and review; Layer 2 owns notation schemas, taxonomies and promoted instances; Layer 3 owns executable interpretation, geometry, trajectories and rendering.

## Offline runtime and historical compatibility

`layer2_notation/notation_system/validation/cwsr_schema_loader.py` recursively discovers local schemas, including nested active modules and `legacy/`. It performs no network retrieval. Original schema IDs for the archived v1.2.2 modules are retained, so older references remain resolvable. The v1.2.1 entry schema and historical score validation remain supported. The composer emits v1.2.2; renderer dispatch remains version-specific.

The v1.2.1 schema permits explicit WORK spatial relations between sibling characters or sibling lines, and explicit RHYTHM temporal relations between the same kinds of sibling occurrences. Do not infer relations from sibling adjacency, layout metrics, font rendering or visual whitespace. Unknown or absent relations are not zero-distance measurements or zero-duration pauses.
