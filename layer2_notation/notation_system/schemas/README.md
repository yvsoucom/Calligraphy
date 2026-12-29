Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# CWSR schemas

- `cwsr-score-v1.2.2.schema.json` is the active canonical authoring schema. `cwsr-score-v1.2.1.schema.json` remains frozen and supported for historical score validation.
- Domain taxonomy and character-notation schemas remain shared contracts used by the CWSR system.
- Retired score schemas are preserved under `legacy/` for historical inspection only. In particular, v1.2.0 is no longer an active authoring, validation, or rendering target.

The v1.2.1 schema permits explicit WORK spatial relations between sibling characters or sibling lines, and explicit RHYTHM temporal relations between the same kinds of sibling occurrences. Semantic endpoint, scope, concept, uniqueness, unit, and provenance checks are enforced by the Layer-2 semantic validator.

Do not infer relations from sibling adjacency, layout metrics, font rendering, or visual whitespace. Unknown or absent relations are not zero-distance measurements or zero-duration pauses.

## JSON-native character and component contracts

All schemas use JSON Schema Draft 2020-12. They define portable contracts; they do not certify the truth of records that validate against them.

- `cwsr-character.schema.json` — the primary character knowledge record and retrieval entry point. It contains stable graphemic identity, optional embedded glyph forms, language-specific profiles/readings, aliases, relationships, and references to related records.
- `cwsr-component-entity.schema.json` — the primary reusable component record, including its optional embedded glyph forms. Equal glyph strings do not establish equal component identity.
- the nested `$defs/decomposition` in `cwsr-character.schema.json` — an optional recursive, ordered, source- and analysis-model-scoped decomposition attached to its exact glyph form. Alternative interpretations are stored as separate entries within that form.
- `cwsr-character-notation-record.schema.json` — calligraphic notation, including optional spatial relations and whole-character stroke-event sequence; it is not a general character identity record.
- `cwsr-source-reference.schema.json` and `cwsr-evidence-reference.schema.json` — portable pointers to Layer-1 source/document/evidence records.

Character and component glyph forms are nested structures in their owning primary records, not separate top-level record types or schemas. Script and language tags are open strings so the model is not limited to the five Chinese calligraphy scripts or to Han characters. Unicode code points support lookup; identity may also represent variation sequences, unencoded units, private-use characters and source-preserved tokens.

## Character retrieval model

A derived plain-text Unicode index maps a code point to the file containing the character instance. The character record is the authoritative entry point: it embeds its forms and language profiles, keeps optional structure classification and recursive decomposition inside each exact glyph form, and references reusable component records and calligraphic notation records. The index is a locator, not a second knowledge store.

## Ownership rules

Taxonomy concepts describe reusable semantics; character and component records describe individual entities, while decomposition analyses are nested within the relevant character glyph form. The WORK analysis-model vocabulary remains in the manifest-declared WORK taxonomy. Decomposition node types and IDS operator arity are defined directly in the Character schema. Epistemic status, source trust, rights, review decisions and import provenance are governance data, not additional CWSR domains or character taxonomies.

Layer 1 owns source acquisition, documents, claims, evidence payloads, research activity, trust/rights assessments, review decisions and audit history. Layer 2 owns notation schemas, taxonomies and promoted notation instances. Layer 3 owns executable interpretation, geometry, trajectories and rendering. JSON Schema validation does not replace semantic validation, cross-record referential checks, source review or expert approval.

## CWSR v1.2.2 compositional schema modules

- `cwsr-score-v1.2.2.schema.json` is the active compositional score contract. It composes reusable whole-work, RHYTHM and PERFORMANCE schemas and shared reusable definitions for the five-level hierarchy. Its `schema_version` accepts both `1.2.1` and `1.2.2` so an unchanged v1.2.1 score can be validated by the v1.2.2 contract; new composer output continues to declare `1.2.2`.
- `cwsr-score-reusable-v1.2.2.schema.json` is the canonical reusable definition library. Character occurrence composes named character-structure, structure-classification, character-form-evidence and stroke-sequence definitions. Stroke occurrence composes reusable WORK, RHYTHM, PERFORMANCE, geometry, component-membership and compound-stroke-structure definitions. Standalone v1.2.2 schema files expose whole work, page, line, character occurrence, stroke, WORK, RHYTHM, PERFORMANCE, character structure/classification, decomposition, stroke sequence, brush, ink and paper/support schemas.
- The five levels—whole work, page, line, character and stroke—each support WORK, RHYTHM and PERFORMANCE. Their detail is level-specific and optional where not applicable.
- Multiple observations are represented as separate entries. Claims can retain identifiers, evidence, source/provenance references and review status independently.
- CWSR v1.2.2 is the active composer target. The frozen v1.2.1 schema and version-specific PDF renderer remain available for historical scores. The v1.2.2 root also accepts unmodified v1.2.1 instances; this is validation compatibility, not a rewrite of their declared version.


## Runtime integration (v1.2.2)

The active composer and hierarchical analysis pipeline use
`cwsr-score-v1.2.2.schema.json`. External references are resolved by
`layer2_notation/notation_system/validation/cwsr_schema_loader.py` from
local schema resources, including shared non-versioned character, source and
evidence contracts; validation does not retrieve schemas over the network. The semantic validator accepts both v1.2.1 and v1.2.2 so
historical scores remain checkable. The v1.2.1 PDF renderer remains available,
and the dispatcher routes v1.2.2 scores to
`cwsr_score_renderer_v1_2_2.py`.

Schema activation does not imply that all downstream applications or stored
score instances have been migrated. Any future runtime consumer must select
the validator and renderer matching the score's declared `schema_version`.


The Layer-3 CRS v0.4.0 compiler accepts both CWSR v1.2.1 and v1.2.2 source
scores. This preserves downstream consumption of the shared five-level score
hierarchy without implying that CRS infers geometry or trajectories.
