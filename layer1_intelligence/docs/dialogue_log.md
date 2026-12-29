<!-- Copyright (c) 2025-2026 Lican Huang. SPDX-License-Identifier: MIT. See the repository-root LICENSE file. -->

## 2026-12-30 — Repository-wide schema/entity/ontology audit findings

The user requested a repository-wide audit of all schemas, including whether named entities and structures (characters, stroke types, line, page, whole work, names, etc.) need taxonomic/ontological descriptions, and asked that the discussion be saved.

The read-only branch-tree inventory found **45 JSON Schema files** across Layers 1–3, including retained legacy schemas: Layer 1 (9), Layer 2 (32), Layer 3 (4). The tree contained 728 entries and the recursive tree response was not truncated. The full schema-by-schema findings and recommendations are recorded in:

`layer1_intelligence/docs/research_decisions/2026-12-30-repository-wide-schema-entity-ontology-audit.md`

### Governing conclusion

Every reusable meaning-bearing concept, entity type, relation, role, action, classification and controlled value needs an explicit portable semantic description and a machine-readable type/relationship contract. Individual records must identify the entity/concept class they instantiate and preserve their own identity, names, language, evidence and provenance. A local ID or display name alone is never a definition.

This does **not** mean every occurrence or string becomes a taxonomy entry:

- Each CJK character needs a canonical entity/identity record with language-specific readings/usages, glyph forms, structural analyses, relationships and provenance. Do not create one CWSR WORK/RHYTHM/PERFORMANCE concept per Unicode character. Keep graphemic identity, glyph form, lexical meaning/reading, decomposition and score occurrence separate.
- Each reusable stroke type needs a canonical WORK semantic concept with standalone definition, structured ontology, scope, criteria and evidence. Each score stroke occurrence references it. Brush action belongs to PERFORMANCE; temporal organization belongs to RHYTHM.
- Component identities need reusable entity records and typed links to relevant WORK concepts. Component glyph forms, decomposition nodes and component occurrences remain distinct.
- Character, stroke, line, page and whole_work are shared structural classes/scopes. Define them once and reuse across CWSR domains. The particular line/page/work in a score is an occurrence, not a new taxonomy concept.
- Names, aliases, labels, transliterations and glyph strings are representations, not taxonomies. Give them typed, language/script/region-aware representation fields; do not create a taxonomy entry for every person name or work title.
- Layer-3 implementation commands, geometric relations and physical parameters need implementation-level definitions and typed contracts, not duplicate CWSR semantic concepts.

### Principal audit findings

1. The active `cwsr-domain-taxonomy.schema.json` still requires legacy `definition` and does not define/require `semantic_definition` or structured `ontology`. Generic `relations` objects are not yet a portable typed relation contract. This is the primary gap addressed by the prior reusable semantic ontology proposal and 248-concept migration map.
2. `taxonomy/shared/scopes.json` already lists stroke, character, line, page and whole_work, with Chinese names and broad scope lists, but remains draft-level and lacks standalone definitions, structured ontology, typed parent/child relations and evidence/review metadata.
3. `cwsr-character.schema.json` already separates character identity, glyph forms, language profiles, aliases, decompositions, component references and notation-record references. It is the right starting point; identity/class semantics and relation predicates need stronger portable definitions. Layer-1 Character Knowledge should be reconciled with this Layer-2 canonical entity contract.
4. `cwsr-component-entity.schema.json` correctly separates component identity and forms, but `canonical_label` is not a semantic definition. Component type, identity scope, role and `taxonomy_concept_id` need typed semantics/reference validation.
5. CWSR WORK/RHYTHM/PERFORMANCE annotations and stroke-type concept references are mostly string-shaped in reusable score definitions. Semantic validation must verify domain, version, existence, scope and portable meaning.
6. Line/page/whole-work/stroke v1.2.2 schemas are occurrence wrappers over reusable score definitions. They do not replace a shared semantic definition of each structural class.
7. Layer-1 calligrapher/work schemas use bare strings for names, titles, creator references and script/object categories. Names/titles are representations, while calligrapher and work/source-witness are entity classes; normalize their schemas rather than create name taxonomies.
8. Multiple enums across Layer 1–3 have no value-level semantic descriptions (exercise stages, identity/status values, rhythm events, resource/action types, source roles, CRS relation/operand/frame kinds, etc.). Finite enums may remain enums, but their meanings and constraints need definitions.
9. Layer-1 knowledge/feedback schemas have open nested objects; retain intended extensibility but type the key identity, claim, observation, metric, finding and review structures.
10. Current Layer-3 CRS v0.4.0 already has a semanticBinding connecting Layer-2 taxonomy concepts to implementation mapping rules. This is the correct boundary; its own relation, operand, frame, unit and mapping vocabularies still need definitions. Legacy schemas must remain versioned and not be silently rewritten.

### Reusable infrastructure recommended

Use composable contracts rather than a monolithic taxonomy:
- semantic concept;
- entity identity;
- shared structural scope;
- name/representation;
- occurrence/reference;
- typed relation;
- Layer-2-to-Layer-3 implementation binding.

Reuse existing schemas when sound, extend when mostly suitable, add only for genuine gaps, and revise only for fundamental problems. Do not invent external vocabulary URIs or semantic content. Keep CWSR domains exactly WORK/RHYTHM/PERFORMANCE; structural scopes are shared, not a fourth domain.

### Audit and authorization status

This is a static schema/tree/content audit, not execution of JSON Schema validators, semantic validators, tests or CI. No schemas, taxonomy records, corpus records, score instances, runtime code, tests or generated artifacts were changed. No validation pass is claimed. `master` remains untouched.

The user authorized this read-only audit and saving the discussion only. Implementation of schema contracts, scope ontology, 248-concept migration, name normalization, typed references or runtime changes requires separate explicit approval after path-by-path diff, risk and validation plan.
