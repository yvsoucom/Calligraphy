# Self-Describing Taxonomy Semantics and Ontology Audit

**Date:** 2026-12-30  
**Branch audited:** `research/three-layer-agi`  
**Baseline:** `64b2f5b527a95bc3820ac54b33e042b206876450`  
**Scope:** Canonical modular CWSR taxonomy records and their shared schema; related character/component schemas were inspected to keep taxonomy concepts distinct from character and score instances.

## 1. Audit result

The modular CWSR taxonomy contains 248 concept records:

| Domain | Records | Has `definition` | Has `semantic_definition` | Has `ontology` |
|---|---:|---:|---:|---:|
| WORK | 179 | 179 | 0 | 0 |
| RHYTHM | 37 | 37 | 0 | 0 |
| PERFORMANCE | 32 | 32 | 0 | 0 |
| **Total** | **248** | **248** | **0** | **0** |

WORK was checked across all ten manifest-declared concept partitions. RHYTHM and PERFORMANCE were checked across their complete concept files. All 248 records have a `definition` object, generally with English and Chinese strings. None has a dedicated `semantic_definition` field or structured `ontology` field.

The PERFORMANCE manifest declares 32 concepts. The taxonomy README currently reports 31; that documentation count is inconsistent and should be corrected when the taxonomy documentation is next revised.

## 2. Schema findings

The shared schema is `layer2_notation/notation_system/schemas/cwsr-domain-taxonomy.schema.json`.

- Its concept definition requires `id`, `domain`, `family`, `name`, `definition`, `scope`, `status`, `evidence`, and `relations`.
- It does not require or define a structured `ontology` property.
- It does not require a field explicitly named `semantic_definition`.
- `additionalProperties: true` on a concept currently allows unknown fields, but does not validate or enforce their semantics.

The existing `definition` is already intended as human-readable meaning, but its quality is uneven. For example, some WORK entries use generic phrases such as “Spatial/layout relation,” while other entries have more precise, bounded definitions. Several Chinese strings defer meaning to context rather than independently explaining the concept. Therefore field presence alone does not establish portable semantic clarity.

The character and component schemas serve different purposes:

- `cwsr-character.schema.json` models character identity and related profiles/forms/relationships.
- `cwsr-component-entity.schema.json` models component identity and forms.
- CWSR score schemas model occurrences and annotations.

These are not interchangeable with canonical taxonomy concept records. The reusable semantic contract should be applied to taxonomy concepts and other ontology entities where appropriate, not indiscriminately imposed on every score occurrence or identity record.

## 3. Design requirement

Every canonical taxonomy concept must be understandable without access to the originating project's ID registry. Keep stable local IDs for references and graph integrity, but never treat an ID as semantic content.

A reusable concept contract should contain:

1. **Local identifier** — stable domain-qualified ID for references inside this taxonomy.
2. **Semantic definition** — explicit, standalone, human-readable meaning. It should identify what the concept denotes, distinguish it from nearby concepts, and state important scope/limitations. Use language-tagged strings so additional languages can be added without changing the meaning model.
3. **Structured ontology** — machine-readable semantic representation, validated by a reusable schema. At minimum it should express the concept kind/type, domain or subject area, applicable scope, defining attributes, constraints, and typed semantic relations where relevant.
4. **Evidence and provenance** — sources, evidence status, and review state supporting the definition and ontology claims. Do not invent semantics to fill required fields; unresolved claims must be marked explicitly.
5. **Portable relation targets** — local IDs may be included for local graph resolution, but cross-system relations should also carry a stable semantic predicate and a portable target descriptor (for example, a canonical URI where one exists, plus language-tagged labels/definition). A consumer must not need the source repository's local ID to understand the relation.

The ontology representation should be a reusable, extensible contract rather than a calligraphy-only list of hard-coded properties. Domain-specific attributes may be added through typed extensions while retaining the common semantic core.

## 4. Migration recommendation

The current `definition` field already overlaps with the requested human-readable semantic definition. Avoid maintaining two independent fields that can drift.

For the next versioned taxonomy-schema migration, make `semantic_definition` the canonical field and migrate the current `definition` content into it after review. Given the project's forward-only migration preference, update all affected consumers and records together rather than indefinitely accepting two competing definitions. Introduce the required structured `ontology` field in the same reusable concept contract.

Before populating ontology fields, review concept meanings and evidence domain by domain. Generic or ambiguous definitions must be clarified from sources or remain explicitly provisional/unresolved; no illustrative definition should be copied into production as if verified.

## 5. Scope and status

This audit and design recommendation do **not** modify schemas, canonical taxonomy records, score instances, generated corpus data, or runtime behavior. No schema migration or corpus rewrite has been performed, and no tests were run for this documentation-only audit. Implementation should proceed as a separately reviewed change after the reusable ontology contract and migration mapping are agreed.

The audit preserves the existing three-domain modular taxonomy architecture and the distinction between Layer-1 evidence/provenance work and Layer-2 canonical semantic contracts.
