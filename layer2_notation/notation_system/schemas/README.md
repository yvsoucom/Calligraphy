Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# CWSR schemas

- `cwsr-score-v1.2.1.schema.json` is the sole active canonical score schema.
- Domain taxonomy and character-notation schemas remain shared contracts used by the CWSR system.
- Retired score schemas are preserved under `legacy/` for historical inspection only. In particular, v1.2.0 is no longer an active authoring, validation, or rendering target.

The v1.2.1 schema permits explicit WORK spatial relations between sibling characters or sibling lines, and explicit RHYTHM temporal relations between the same kinds of sibling occurrences. Semantic endpoint, scope, concept, uniqueness, unit, and provenance checks are enforced by the Layer-2 semantic validator.

Do not infer relations from sibling adjacency, layout metrics, font rendering, or visual whitespace. Unknown or absent relations are not zero-distance measurements or zero-duration pauses.

## JSON-native character and component contracts

All schemas use JSON Schema Draft 2020-12. They define portable contracts; they do not certify the truth of records that validate against them.

- `cwsr-character-identity.schema.json` — the primary character knowledge record and retrieval entry point. It contains stable graphemic identity, optional embedded glyph forms, language-specific profiles/readings, aliases, relationships, and references to related records.
- `cwsr-component-entity.schema.json` — the primary reusable component record, including its optional embedded glyph forms. Equal glyph strings do not establish equal component identity.
- `cwsr-character-decomposition.schema.json` — an independent recursive, ordered, source-, script- and analysis-model-scoped decomposition record. Preserve alternatives as separate records and reference them from the character record.
- `cwsr-character-structure-assessment.schema.json` — a separately scoped independent/compound assessment with evidence and review state.
- `cwsr-character-notation-record.schema.json` — calligraphic notation, including optional spatial relations and whole-character stroke-event sequence; it is not a general character identity record.
- `cwsr-source-reference.schema.json` and `cwsr-evidence-reference.schema.json` — portable pointers to Layer-1 source/document/evidence records.

Character and component glyph forms are nested structures in their owning primary records, not separate top-level record types or schemas. Script and language tags are open strings so the model is not limited to the five Chinese calligraphy scripts or to Han characters. Unicode code points support lookup; identity may also represent variation sequences, unencoded units, private-use characters and source-preserved tokens.

## Character retrieval model

A derived plain-text Unicode index maps a code point to the file containing the character instance. The character record is the authoritative entry point: it embeds its forms and language profiles and references reusable component records, independent decomposition records, structure assessments and calligraphic notation records. Resolve those references to retrieve the full associated knowledge. The index is a locator, not a second knowledge store.

## Ownership rules

Taxonomy concepts describe reusable semantics; instances describe individual characters, components and decompositions. The WORK analysis-model and decomposition-node-type vocabularies are in the manifest-declared WORK taxonomy partitions. Epistemic status, source trust, rights, review decisions and import provenance are governance data, not additional CWSR domains or character taxonomies.

Layer 1 owns source acquisition, documents, claims, evidence payloads, research activity, trust/rights assessments, review decisions and audit history. Layer 2 owns notation schemas, taxonomies and promoted notation instances. Layer 3 owns executable interpretation, geometry, trajectories and rendering.

The table-by-table mapping from SQLite schema-v6 is in `../ontology/sqlite-v6-to-json-contract-map.json`. SQLite remains transitional; no data migration is implied by these contracts. JSON Schema validation does not replace semantic validation, cross-record referential checks, source review or expert approval.
