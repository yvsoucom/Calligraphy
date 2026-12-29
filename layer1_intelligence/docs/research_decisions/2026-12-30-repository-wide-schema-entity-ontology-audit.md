<!-- Copyright (c) 2025-2026 Lican Huang. SPDX-License-Identifier: MIT. See the repository-root LICENSE file. -->

# Repository-wide schema audit: entities, names, concepts and ontology coverage

**Date:** 2026-12-30  
**Repository:** `yvsoucom/Calligraphy`  
**Branch:** `research/three-layer-agi`  
**Audited head:** `a74c7e9d97abded99f618208243fce8b8673ed10`  
**Scope:** Read-only inventory and semantic/ontology assessment of all JSON Schema files in the branch tree, plus the directly associated CWSR scope and taxonomy resources.

## 1. Executive conclusion

The user's question is broader than the earlier audit of 248 WORK/RHYTHM/PERFORMANCE taxonomy concepts. The repository has **45 JSON Schema files** across Layers 1–3 (including retained legacy schemas). They model several different kinds of things: reusable concepts, individual entities, glyph/component forms, score occurrences, source/evidence records, learning records and Layer-3 implementation plans.

The correct rule is:

> Every reusable meaning-bearing concept, entity type, relation, role, action, classification and controlled value must have an explicit, portable semantic description and a machine-readable type/relationship contract. Individual records must identify which entity/concept they instantiate and preserve their own identity, language, evidence and provenance. A local ID or display name alone is never a definition.

This does **not** mean every occurrence or every string becomes a taxonomy entry. In particular:
- Each CJK character needs a canonical entity/identity record with language-specific readings/usages, glyph forms, structural analyses, relationships and provenance. It is not necessary or correct to create a separate CWSR WORK/RHYTHM/PERFORMANCE concept for every Unicode character.
- Each reusable stroke type needs a canonical semantic concept record (WORK for visible/form classification), with a standalone definition, ontology/type, scope and evidence. Every stroke occurrence references that concept; the occurrence itself is not another stroke-type taxonomy entry.
- Component identities need reusable entity records and typed links to relevant WORK concepts; component glyph forms, decomposition nodes and component occurrences remain distinct.
- Character, stroke, line, page and whole-work are structural classes/scopes. Define these once in a shared structural ontology/schema and reuse them. A particular line/page/whole-work in a score is an occurrence, not a new taxonomy concept.
- Names, aliases, labels, transliterations and glyph strings are representations of entities/concepts. Give name fields clear type and language/script metadata; do not create a taxonomy entry for every proper name or title.
- Layer-3 implementation commands, geometric relations and physical parameters need explicit implementation-level definitions and typed contracts, but they do not become CWSR notation concepts merely because they have names.

The audit confirms substantial reusable schema coverage already exists. The main gaps are semantic contracts and cross-schema typed references, not a need to replace the architecture wholesale.

## 2. Architecture and semantic classification

Use these distinct classes when auditing and evolving schemas:

| Class | What it represents | Required treatment |
|---|---|---|
| Reusable concept/type | A repeatable semantic category such as a stroke type, rhythm concept, action, component role or relation predicate | Canonical taxonomy/ontology entry with human-readable definition, structured ontology, scope/domain, typed relations, evidence and review status |
| Entity identity | A particular character, component, calligrapher, source object or work | Entity record with explicit identity criteria, typed class, names/aliases, relations, evidence and provenance; do not confuse with a taxonomy concept |
| Entity class / structural scope | Character, stroke, line, page, whole work; calligrapher; source witness | Reusable schema and semantic definition; typed references from instances |
| Representation | Name, alias, transliteration, glyph, symbol, Unicode key, label | Typed representation with language/script/region and role where relevant; points to its entity/concept |
| Occurrence / instance | This character in this score, this stroke event, this line on this page | Occurrence schema; reference canonical entity/concept and retain occurrence-local context |
| Evidence / assertion | Source claim, observation, inference, review | Claim-level evidence/provenance schema, with epistemic and review status |
| Implementation / measurement | Geometry, trajectory, calibrated force, renderer operation, runtime state | Layer-3 contract and implementation vocabulary; map semantic source concepts rather than redefining them |

### Layer ownership retained

- **Layer 1:** source discovery, identity reconciliation, claim/evidence capture, acquisition, extraction, review and import orchestration.
- **Layer 2:** canonical CJK character/component entities, CWSR notation concepts, shared structural ontology, notation schemas and score instances.
- **Layer 3:** realization plans, geometry, trajectories, execution, simulation, renderer/backend operations and calibrated physical parameters.

CWSR continues to have exactly three semantic domains: WORK, RHYTHM and PERFORMANCE. The five structural scopes are shared across those domains, not additional domains.

## 3. Audit inventory: 45 JSON Schema files

### Layer 1 — 9 schemas

| Schema | Primary responsibility | Semantic/ontology finding |
|---|---|---|
| `knowledge/schemas/brush-ink-knowledge.schema.json` | Evidence-aware brush/ink knowledge | Good epistemic separation in its description, but subject and observation objects are broad; semantic entity/type references need typed definitions and evidence-grounded terminology. |
| `knowledge/schemas/character-knowledge-v1.0.0.schema.json` | Character knowledge, claims, readings, structure, script forms | Correctly separates identity, semantics, readings and forms. `additionalProperties: true` and open nested objects mean field-level semantic constraints are weak. Reconcile with Layer-2 Character entity schema without duplicating ownership. |
| `knowledge/schemas/exemplar-style-knowledge.schema.json` | Script, calligrapher, work and performance knowledge claims | Scope enum is explicit but values lack standalone definitions; subject/claims require typed entity and concept references. |
| `knowledge/sources/calligraphy/schemas/calligrapher-catalogue.schema.json` | Catalogue of calligrapher records | Catalogue wrapper only; relies on the calligrapher schema. |
| `knowledge/sources/calligraphy/schemas/calligrapher.schema.json` | Calligrapher entity | `name_zh` and `name_latin` are bare strings, `works` is an array of strings, and identity status is an enum without per-value definitions. Names are labels/representations, not taxonomies. Calligrapher is an entity class; each artist is an entity record. |
| `knowledge/sources/calligraphy/schemas/work.schema.json` | Work/source-witness entity | Titles and creator reference are strings; `script`, `object_type`, authenticity and rights/status fields are largely free strings. Distinguish abstract work, physical/source witness, title representation and script/profile concepts. |
| `learning/curricula/schemas/calligraphy-exercise.schema.json` | Exercise/curriculum task | Stage enum mixes structural scopes and learning-task types (e.g. stroke, character, phrase/line, page, original creation); define each value and type targets as entity/scope/concept references. |
| `learning/curricula/schemas/curriculum-progress.schema.json` | Progress and reviewed exercise references | Exercise IDs and weakness signals are strings; progress is not a taxonomy, but weakness-signal vocabulary should resolve to defined concepts or documented local categories. |
| `learning/feedback/rsl_feedback.schema.json` | Layer-3-to-Layer-1 feedback | Good review-state boundary; findings/metrics are open objects. Metric names, units, interpretation and finding types need explicit typed contracts; do not promote measurements into notation semantics. |

### Layer 2 — 32 schemas

| Schema group | Files / responsibility | Semantic/ontology finding |
|---|---|---|
| Character corpus and identity | `cwsr-character.schema.json`, `cwsr-character-index.schema.json`, `cwsr-character-shard.schema.json`, `cwsr-character-decomposition-v1.2.2.schema.json` | Strong separation of graphemic identity, glyph forms, language profiles, decompositions, source references and corpus indexing. Unicode is correctly treated as a lookup key, not the essence of identity. The character entity schema still needs its identity/class semantics and relationship predicates to be fully portable and validated. The index's `unicode` and `file` are locator fields, not ontology concepts. |
| Component entity | `cwsr-component-entity.schema.json` | Correctly separates component identity from glyph forms and source-specific identity. However, `canonical_label` is not a semantic definition; `component_type`, `identity_scope`, `role`, and `taxonomy_concept_id` need typed semantics and a resolvable link to the canonical WORK concept where applicable. |
| Character notation | `cwsr-character-notation-record.schema.json`, `cwsr-character-occurrence-v1.2.2.schema.json`, `cwsr-character-structure-v1.2.2.schema.json` | Distinguish character identity from calligraphic character notation and score occurrence. Ensure identity and component references point to canonical entity records; structural relations and classification terms must be typed and defined. |
| Domain taxonomy | `cwsr-domain-taxonomy.schema.json` | Current concept requires `id`, `domain`, `family`, `name`, `definition`, `scope`, `status`, `evidence`, `relations`; it does not define or require `semantic_definition` or structured `ontology`. This is the primary schema gap already covered by the reusable ontology-contract proposal. The `name` and `definition` objects need explicit language-tagged shape; `relations` currently accepts generic objects rather than a portable typed relation contract. |
| Evidence and source | `cwsr-evidence-reference.schema.json`, `cwsr-source-reference.schema.json` | Good Layer-1 ownership boundary and typed evidence relation/status enums. Relation values and source roles should have normative descriptions; IDs are local pointers and need stable cross-system resolution/provenance rules. |
| CWSR dimensions | `cwsr-work-dimension-v1.2.2.schema.json`, `cwsr-rhythm-dimension-v1.2.2.schema.json`, `cwsr-performance-dimension-v1.2.2.schema.json` | Correctly separate WORK/RHYTHM/PERFORMANCE. Annotation/event `concept_id` fields are strings in reusable definitions; ensure schema/semantic validator checks domain, concept existence, version, scope and portable meaning. |
| Structural occurrence | `cwsr-whole-work-v1.2.2.schema.json`, `cwsr-page-v1.2.2.schema.json`, `cwsr-line-v1.2.2.schema.json`, `cwsr-stroke-v1.2.2.schema.json` | These are occurrence schemas composed from shared definitions, not taxonomies of each individual page/line/stroke. Their class meanings belong in a shared structural ontology/scope contract. |
| Stroke sequence | `cwsr-stroke-sequence-v1.2.2.schema.json` | Correctly models ordered stroke occurrences. Each stroke requires `stroke_type_concept_id`; it must resolve to a canonical WORK stroke-type concept with portable definition/ontology. |
| Material resources | `cwsr-brush-resource-v1.2.2.schema.json`, `cwsr-ink-resource-v1.2.2.schema.json`, `cwsr-paper-support-resource-v1.2.2.schema.json` | Reusable resource schemas exist. Distinguish resource entity/type, material property, preparation action and physical measurement. Resource-type terms should be defined, but individual brush/ink/paper items are entities, not taxonomy concepts. |
| Score composition | `cwsr-score-reusable-v1.2.2.schema.json`, `cwsr-score-v1.2.1.schema.json`, `cwsr-score-v1.2.2.schema.json` | The reusable schema correctly centralizes five-level structure and dimensions. Several semantic fields remain free strings or untyped concept IDs; semantic validator is relied upon for some cross-references. The frozen v1.2.1 schema contains large script-specific component ID/glyph enumerations, creating a maintenance/canonicality concern to compare against current component entities and taxonomy IDs. Do not rewrite the frozen contract casually; assess the active v1.2.2 path and migration strategy. |
| Structure classification | `cwsr-structure-classification-v1.2.2.schema.json` | Reusable classification schema exists; classification terms and evidence conventions need explicit definition. Do not infer form classification from character identity or stroke count. |

### Layer 2 — retained legacy schemas (6)

- `schemas/legacy/cwsr-performance-example-0.2.0.schema.json`
- `schemas/legacy/cwsr-performance-example-0.3.0.schema.json`
- `schemas/legacy/cwsr-score-v1.0.0.schema.json`
- `schemas/legacy/cwsr-score-v1.1.0.schema.json`
- `schemas/legacy/cwsr-score-v1.2.0.schema.json`
- `schemas/legacy/cwsr-score.schema.json`

These are historical contracts, not current authoritative taxonomies. Preserve them for historical validation and provenance. The v1.0/v1.1/v1.2.0 schemas embed earlier structures and vocabularies; do not apply the new contract by mutating old versions. Any legacy concept mapping belongs in a versioned migration/crosswalk, not silent rewrite.

### Layer 3 — 4 schemas

- `crs/schemas/crs-core-v0.4.0.schema.json`: current typed Character Realization Plan. It explicitly declares Layer 2 as semantic source and contains a `semanticBinding` with taxonomy domain, concept ID/version and mapping rule. This is the correct semantic-to-implementation boundary. However, relation kinds (e.g. inside, contains, overlaps, near, spacing, proportion, negative_space), operand kinds, frame kinds, units and mapping-rule vocabulary need standalone definitions. Concept references must be resolvable to Layer-2 portable concept definitions.
- `crs/legacy/v0.3.0/schemas/crs-core.schema.json`: legacy realization contract; includes a `taxonomyConceptReference` definition. Preserve as legacy; compare only for migration history.
- `crs/legacy/v0.3.0/schemas/profiles/calligraphy-realization.schema.json`: legacy calligraphy realization profile; gesture/action and material/profile vocabularies require implementation-level definitions and explicit semantic bindings where retained.
- `rsl/legacy/schemas/implementation-instance.schema.json`: legacy implementation-instance contract. Preserve as historical implementation data; any free-string stroke-family/action fields must map to Layer-2 concepts rather than become a second semantic taxonomy.

## 4. Direct answers for the named entities

### Character — yes, every character needs a canonical entity record, not a CWSR taxonomy entry

The existing `cwsr-character.schema.json` is the right starting point. It separates:
- stable graphemic identity;
- glyph forms and their witnesses;
- language-specific readings and usage;
- aliases and relationships;
- source-scoped alternative decompositions;
- component entity references;
- calligraphic notation-record references;
- epistemic status and provenance.

Do not collapse identity, glyph form, decomposition, lexical sense, calligraphic style or score occurrence. Character meanings/readings are language- and context-dependent; they belong in language-specific semantic/reading structures, not one universal gloss. The Layer-1 Character Knowledge schema should be reconciled with this Layer-2 canonical entity contract, with Layer 1 retaining claims/evidence and Layer 2 storing reviewed canonical entity data.

### Stroke type — yes, every reusable stroke type needs a canonical ontology concept

Stroke-type concepts belong to WORK because they describe visible/formal stroke categories. Each concept must carry a standalone definition and structured ontology, including applicable script/scope, classification criteria, related/broader concepts and evidence. A score stroke occurrence uses a typed reference to this concept. Brush entry, turning, lifting, pressing and other physical/embodied actions remain PERFORMANCE; temporal sequence/pace belongs to RHYTHM. Do not infer one from another.

The current taxonomy already includes a Kaishu-specific stroke-type partition and other WORK stroke concepts, but all canonical concepts still need the semantic-definition/ontology migration already mapped in the 248-record inventory. The schema contract alone does not prove that every script's stroke inventory is complete; inventory and coverage require a separate concept-level audit.

### Component — canonical entity and typed concept relationship

A component is not merely a glyph string. Reuse the component-entity schema to represent stable/source-scoped component identity and its forms. Its type, role, identity scope and relationships must be explicitly defined. Link to a canonical WORK concept where the concept describes a reusable component category or structural role. Do not force every source-specific component entity into the CWSR concept taxonomy; preserve candidate/review state and evidence.

### Stroke, character, line, page and whole work — define shared structural classes once

These are reusable structural scopes/classes in the CWSR hierarchy. The existing `taxonomy/shared/scopes.json` lists five levels (stroke, character, line, page, whole_work) and gives Chinese names plus broad scope bullet lists. This is useful seed content, but it is draft-level: it lacks standalone semantic definitions, structured ontology, typed parent/child relations, and evidence/review fields. The schema wrappers for line/page/whole-work/stroke point to reusable occurrence definitions; those are not a substitute for a shared definition of what each structural class means.

Define the shared structural classes once and reference them across WORK/RHYTHM/PERFORMANCE and occurrence schemas. Do not create a separate CWSR semantic domain or an independent taxonomy for every scope. A line occurrence in a score is not a new “line” taxonomy concept.

### Names and labels — typed representations, not standalone taxonomies

Calligrapher names, work titles, character aliases, component labels and concept names are names/representations of an entity or concept. Each field needs clear semantics and, where applicable, language/script/region, preferred-name vs alias status, transliteration scheme and source. The name itself should not be treated as the entity's identity or as its semantic definition. A name can have multiple forms; a named entity can have multiple aliases.

## 5. Highest-priority gaps and risks

1. **Shared ontology contract absent from active taxonomy schema.** The CWSR domain concept schema still requires legacy `definition` but does not require structured `ontology` or standalone `semantic_definition`. Reuse the already proposed generic contract and compose it into the CWSR taxonomy schema.
2. **Shared scope resource under-specified.** `taxonomy/shared/scopes.json` has labels and broad scope lists, but no standalone definitions, ontology types, typed structural relations or evidence/review. Extend/reuse it as the shared structural-class vocabulary.
3. **Character and component identity schemas need portable semantics.** Character identity is conceptually well separated, but identity/class semantics and relation predicates need stronger definitions. Component `canonical_label` and `component_type` do not replace semantic definition/ontology; `taxonomy_concept_id` is an unconstrained string.
4. **Score concept references are string-shaped.** WORK/RHYTHM/PERFORMANCE annotation concept IDs and stroke-type IDs are mostly plain strings in reusable definitions. The semantic validator must check domain, version, existence, scope and portability; consider reusable typed reference schemas.
5. **Names and script fields are inconsistently modeled.** Some schemas use multilingual name objects; others use bare `name_zh`, `name_latin`, `title_zh`, `title_en` or open strings. Standardize a reusable language-tagged name/label representation without creating name taxonomies.
6. **Enum values often lack value-level semantic descriptions.** This affects taxonomy status, calligrapher identity status, exercise stage, source role, rhythm event type/scope/derivation, resource type, preparation action, structure classification, CRS relation/operand/frame kinds and feedback status. Keep enums where finite and appropriate, but define their meanings and constraints.
7. **Open nested objects reduce semantic validation.** Layer-1 knowledge and feedback schemas intentionally retain extensibility but need typed sub-schemas for identity, claims, observations, metrics, findings and review objects.
8. **Potential duplicate or stale vocabularies.** Earlier Layer-2/Layer-3 audit identified duplicated Kaishu component/stroke registries and Layer-3 free-string action/stroke-family values. Reconcile these with the current canonical entity/concept contracts rather than introducing another vocabulary.
9. **Frozen/legacy contracts must remain versioned.** Do not rewrite v1.2.1 or legacy schemas in place. Add new reusable contracts in the active version and supply explicit crosswalks where needed.

## 6. Recommended reusable semantic infrastructure

Do not build a monolithic “everything is a taxonomy” system. Reuse a small set of composable contracts:

1. **Semantic concept contract:** local ID, language-tagged standalone semantic definition, structured ontology, domain/family/scope, typed relations with portable target semantics, evidence/provenance and review status. This is the existing reusable ontology-contract proposal for WORK/RHYTHM/PERFORMANCE and other reusable concept vocabularies.
2. **Entity identity contract:** entity class/type, stable identity criteria, canonical identity fields, names/aliases as language-tagged representations, typed relations, source evidence and review status. Reuse for character, component, calligrapher, work/source witness and material resources where appropriate.
3. **Structural scope contract:** one shared definition for stroke, character, line, page and whole_work; typed containment/order/adjacency relations and domain applicability. Scope is shared across CWSR domains.
4. **Representation/name contract:** value, language/script/region, representation kind (preferred name, alias, transliteration, glyph form, symbol, external identifier), scheme/source and target entity/concept.
5. **Occurrence/reference contract:** occurrence identity, class reference, target entity/concept reference, scope, sequence/relations and evidence; no duplicated concept definition.
6. **Typed relation contract:** predicate identifier plus portable predicate definition, source/target class constraints and optional inverse/qualifiers. Relation targets should include enough human-readable meaning to remain interpretable outside the originating ID registry.
7. **Implementation binding contract:** Layer-3 mapping from Layer-2 semantic concept to implementation operation/parameter, with mapping-rule identity/version and provenance. Do not move implementation parameters into Layer 2.

Keep the core domain-neutral and extensible; allow domain-specific typed attributes without creating duplicated schema definitions. Do not require OWL/SKOS runtime dependency. External vocabulary URIs may be used only when verified; never invent URIs.

## 7. Recommended implementation sequence (not authorized by this audit)

1. Approve the semantic/entity/scope/name contract boundaries.
2. Complete the field-by-field audit of all 45 schemas, including transitive `$ref` closure and validation code/consumers; this document is a schema-level static audit, not a runtime validator execution.
3. Reconcile Layer-1 Character Knowledge with the Layer-2 Character entity schema and define ownership of claims vs canonical records.
4. Implement shared semantic concept, entity identity, structural scope, name/representation and typed relation contracts.
5. Integrate the semantic concept contract into the active CWSR taxonomy schema; migrate 248 concepts using the existing record-level map, evidence review and forward-only versioning.
6. Extend shared scope records for stroke/character/line/page/whole_work.
7. Type component, stroke-type, WORK/RHYTHM/PERFORMANCE and other concept references across active score schemas and semantic validator.
8. Define Layer-1 calligrapher/work/source-witness and curriculum vocabularies; normalize names and identifiers without turning individual people/titles into taxonomies.
9. Audit CRS enums and typed semantic bindings; preserve Layer-3 implementation ownership.
10. Add schema conformance, reference-integrity, ontology-portability and regression tests; run full CI before claiming validation.

## 8. Audit limitations and authorization

- The tree inventory found 45 files matching `*.schema.json`, including active and retained legacy schemas. The current branch tree contained 728 entries and was not truncated.
- The schemas and directly related shared-scope/taxonomy resources were inspected on the branch. This is a static schema/content review, not a run of JSON Schema validators, Python tests, semantic validators or CI.
- The score schemas and shared reusable definitions are interdependent; a follow-up pass should mechanically verify the complete transitive reference graph and compare every schema consumer/validator before implementation.
- The earlier 248-concept inventory and migration map remain the authoritative record-level triage for canonical WORK/RHYTHM/PERFORMANCE taxonomy entries.
- This audit is read-only. No schemas, taxonomy records, corpus records, score instances, runtime code, tests or generated artifacts were changed. No test or CI pass is claimed. `master` remains untouched.
- Implementation requires separate explicit approval after a path-by-path diff, risks and validation plan are presented.
