Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# CWSR schemas

- `cwsr-score-v1.2.1.schema.json` is the sole active canonical score schema.
- Domain taxonomy and character-record schemas remain shared contracts used by the CWSR system.
- Retired score schemas are preserved under `legacy/` for historical inspection only. In particular, v1.2.0 is no longer an active authoring, validation, or rendering target.

The v1.2.1 schema permits explicit WORK spatial relations between sibling characters or sibling lines, and explicit RHYTHM temporal relations between the same kinds of sibling occurrences. Semantic endpoint, scope, concept, uniqueness, unit, and provenance checks are enforced by the Layer-2 semantic validator.

Do not infer relations from sibling adjacency, layout metrics, font rendering, or visual whitespace. Unknown or absent relations are not zero-distance measurements or zero-duration pauses.

## JSON-native character and component contracts

All schemas use JSON Schema Draft 2020-12. They define portable contracts; they do not certify the truth of records that validate against them.

- `cwsr-character-identity.schema.json` — stable glyph/graphemic identity; glyph strings may contain multiple code points or source-preserved tokens.
- `cwsr-character-form.schema.json` — script- and witness-scoped form linked to a character identity.
- `cwsr-character-structure-assessment.schema.json` — scoped independent/compound assessment with evidence and review state.
- `cwsr-component-entity.schema.json` — reusable component identity, distinct from any glyph form.
- `cwsr-component-form.schema.json` — script/source-specific glyph form belonging to one component entity.
- `cwsr-character-decomposition.schema.json` — recursive ordered tree with component/operator/unknown nodes, raw expression, analysis model, script scope and evidence references.
- `cwsr-source-reference.schema.json` and `cwsr-evidence-reference.schema.json` — portable pointers to Layer-1 source/document/evidence records.

## Ownership rules

Taxonomy concepts describe reusable semantics; instances describe individual characters, forms, components and decompositions. The WORK analysis-model and decomposition-node-type vocabularies are in the manifest-declared WORK taxonomy partitions. Epistemic status, source trust, rights, review decisions and import provenance are governance data, not additional CWSR domains or character taxonomies.

Layer 1 owns source acquisition, documents, claims, evidence payloads, research activity, trust/rights assessments, review decisions and audit history. Layer 2 owns notation schemas, taxonomies and promoted notation instances. Layer 3 owns executable interpretation, geometry, trajectories and rendering.

The table-by-table mapping from SQLite schema-v6 is in `../ontology/sqlite-v6-to-json-contract-map.json`. SQLite remains transitional; no data migration is implied by adding these contracts. JSON Schema validation does not replace semantic validation, cross-record referential checks, source review or expert approval.
