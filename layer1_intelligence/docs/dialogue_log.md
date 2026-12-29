<!-- Copyright (c) 2025-2026 Lican Huang. SPDX-License-Identifier: MIT. See the repository-root LICENSE file. -->

## 2026-12-30 — Repository-wide schema audit: entity and ontology coverage

The user asked to audit **all schemas**, not only the existing WORK/RHYTHM/PERFORMANCE concept taxonomy, and to determine which entity-bearing structures need canonical taxonomic/ontological meaning. Examples explicitly raised include names, each character, each stroke type, line, page and whole work. The user requested that this discussion be saved.

### Audit question and governing principle

Every reusable entity or semantic concept must be interpretable by an independent agent without relying on an opaque project-local ID, an undocumented name, or an assumed shared registry. Where a field denotes a semantic concept, type, category, role, action, relation, or reusable entity class, its meaning must be explicitly defined and machine-readable. A local ID remains a reference key, not a definition.

This does **not** mean every JSON object, every property, every event occurrence, or every implementation parameter must become a taxonomy entry. The audit must distinguish at least:

1. **Reusable semantic concepts / types** — normally need a canonical taxonomy or ontology definition. Examples: stroke types, component kinds/roles, structural relation types, rhythm concepts, performance/action concepts, material classes where used semantically, and reusable scope/structural concepts such as character, line, page and whole-work levels.
2. **Entity identity records** — need a self-describing entity schema and explicit identity semantics; they may be stored in an ontology/corpus rather than duplicated as ordinary taxonomy concepts. A character record describes the identity of a particular encoded/written character; it is not the same thing as a WORK concept called “character,” a glyph form, or a character occurrence in a score.
3. **Entity classes and structural levels** — need reusable definitions and typed relationships. Character, line, page and whole work are structural/scope classes or levels; they should be modeled once in a reusable structure/scope ontology or schema and referenced consistently, not re-created as independent domain taxonomies.
4. **Representations / forms / names** — names, labels, aliases, transliterations, Unicode values, glyphs, symbols and notation tokens are identifiers or representations. They require explicit field semantics, language/script/region tags where applicable, and links to the concept/entity they denote. A name string by itself is not a semantic definition and should not be promoted to an independent taxonomy concept unless it denotes a reusable concept.
5. **Occurrences / instances** — a particular character in a particular score, a particular stroke event, line on a page, page in a work, or whole-work score instance is instance data. It should reference canonical entity/concept definitions and provide occurrence-specific context; it should not duplicate the canonical ontology definition.
6. **Implementation and measurement data** — geometry, trajectories, renderer commands, calibrated force/pressure, physical measurements, backend operation names and runtime states remain implementation or observation data where appropriate. They must not be conflated with qualitative notation semantics.

### Existing architectural boundaries to preserve

- Layer 1 owns source discovery, evidence/provenance capture, extraction, validation, reconciliation, review and import orchestration.
- Layer 2 owns canonical notation semantics, entity/character ontology records, notation systems and authored notation instances.
- Layer 3 owns interpreters, realization, geometry, trajectories, rendering/simulation, implementation profiles and calibrated physical parameters.
- CWSR semantic domains remain exactly WORK, RHYTHM and PERFORMANCE. Character/line/page/whole-work are shared structural scopes, not additional CWSR domains.
- Character identity, glyph form, component identity, decomposition analysis, language-specific usage and score occurrence remain separate.
- Stroke type is a WORK-side visible/structural concept; brush action is PERFORMANCE; temporal organization is RHYTHM. A visible trace does not prove a unique physical cause.
- Reuse existing schemas/taxonomies where they correctly cover a concept; extend when mostly suitable; add only for a genuine gap; revise only for a fundamental defect.
- Semantic definitions and ontology must be evidence-grounded. Do not infer meaning from IDs, names, labels, symbols or family names. Mark unknown or contested content as unresolved/provisional.

### Required repository-wide audit deliverable

Inspect every schema file across Layer 1, Layer 2 and Layer 3, including reusable definitions, registries, profiles, event/instance schemas, source/evidence schemas and schemas referenced transitively. For each schema and each entity-bearing or semantically meaningful field, record:

- path, schema ID/version and references/dependencies;
- what the object/field represents and its owning layer;
- whether it denotes a reusable concept/type, entity identity, representation/name, structural scope, occurrence, evidence, or implementation value;
- whether the meaning is explicit in human-readable form;
- whether a structured, validated ontology/type/relationship representation exists;
- whether the field uses free strings or opaque local IDs where a typed reference is required;
- canonical taxonomy/ontology owner and cross-schema references;
- overlap, duplicate definitions, missing definitions, ambiguous boundaries and migration risks;
- recommended reuse/extension/addition, with no edits during the audit.

The audit must explicitly answer whether character, stroke type, component, line, page and whole work have appropriate canonical semantic descriptions, and must examine names/labels as representations rather than assuming every name needs a separate taxonomy entry.

### Scope and authorization

This request authorizes the **read-only repository-wide schema audit and saving this decision record**. It does not yet authorize schema redesign, taxonomy additions, record migration, runtime refactoring, deletion, or changes to generated data. First deliver the inventory, findings, entity/concept classification, reuse map, and path-by-path recommendations. Then obtain explicit approval for implementation scope. Keep all work on `research/three-layer-agi`; do not modify or merge `master`.
