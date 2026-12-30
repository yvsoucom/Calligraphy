<!-- Copyright (c) 2025-2026 Lican Huang. SPDX-License-Identifier: MIT. See the repository-root LICENSE file. -->

## 2026-12-30 — User approval: implement reusable ontology contracts and repository-wide schema alignment

The user explicitly approved the recommended implementation direction and requested that this approval/discussion be saved.

### Approved implementation scope

Proceed on `research/three-layer-agi` with the following coordinated work:

1. Implement reusable, composable contracts for:
   - semantic concepts and structured ontology;
   - entity identity;
   - shared structural scope;
   - multilingual names/representations;
   - occurrences and typed references;
   - typed semantic relations;
   - Layer-2-to-Layer-3 semantic implementation bindings.
2. Integrate the contracts into the active schemas across Layers 1–3, preserving layer ownership and reusing/extending existing schemas wherever sound.
3. Reconcile Layer-1 character knowledge/evidence with Layer-2 canonical character identity records; preserve the distinction between claims/evidence and reviewed canonical entities.
4. Define the shared structural classes/scopes stroke, character, line, page and whole_work once and reference them consistently.
5. Ensure reusable stroke types and other CWSR concepts have portable semantic definitions and ontology; migrate the existing 248 WORK/RHYTHM/PERFORMANCE concepts using the record-level migration map and evidence review.
6. Normalize entity names/aliases/titles as language/script-aware representations, not taxonomies of proper names.
7. Type and define controlled vocabularies, relation predicates and cross-schema references, including CRS implementation-level vocabularies, without moving Layer-3 implementation semantics into Layer 2.
8. Update loaders, validators, consumers, tests and documentation as required; use a coordinated forward-only migration for active data. Preserve frozen and legacy schema versions and provide explicit crosswalks where needed.

### Semantic integrity requirements

- Never infer meaning from IDs, labels, names, glyphs, symbols or family names alone.
- Every semantic definition and ontology assertion must be supported by evidence or explicitly marked unresolved/provisional. No invented external URIs.
- Preserve WORK (observable written form/spatial organization), RHYTHM (temporal organization), PERFORMANCE (embodied action/intention/expressive performance) as the only CWSR semantic domains.
- Character identity, glyph form, decomposition/component entity, language-specific usage/reading and score occurrence remain distinct.
- A visible stroke form does not prove a unique physical brush action; qualitative performance descriptions do not imply calibrated physical measurements.
- Structural scopes are shared classes, not a fourth CWSR domain. Occurrences reference canonical entities/concepts rather than duplicate their definitions.
- Reuse existing schemas where sound, extend when mostly suitable, add only for genuine gaps, and revise only for fundamental defects.
- Do not silently mutate frozen historical schema versions. Use active-version migration and versioned crosswalks.
- Do not claim tests/CI passed unless actually executed and verified.

### Execution and review controls

The user approval authorizes implementation of the above scope. Work should be staged into reviewable commits on `research/three-layer-agi`, with each stage reporting exact files changed, migration counts, validation results, unresolved semantic records and risks. First implement and validate shared reusable contracts and structural scope definitions, then integrate active schemas and perform the evidence-grounded concept/entity migrations, then update consumers/tests. Stop and report if a concept cannot be responsibly defined from available evidence rather than fabricate content.

Keep `master` untouched. Do not merge branches or create a pull request targeting master without separate explicit approval.

### Starting state

The read-only schema audit is documented in `layer1_intelligence/docs/research_decisions/2026-12-30-repository-wide-schema-entity-ontology-audit.md`. The reusable semantic ontology design and 248-record migration map are already committed. This approval supersedes the earlier statement that implementation still required separate approval.


## 2026-12-30 — Implementation progress: reusable semantic core and first taxonomy migration phase

Following the user's explicit approval, Phase 1 was implemented on `research/three-layer-agi`.

### Files/contracts added or updated

- Added `layer2_notation/notation_system/schemas/cwsr-semantic-core.schema.json`: shared reusable schema definitions for localized text, semantic concept/ontology, ontology attributes and constraints, portable typed semantic relations, entity identity, multilingual name/representation, structural scope, occurrence reference and Layer-2-to-Layer-3 implementation binding.
- Added `layer2_notation/notation_system/schemas/cwsr-shared-structural-scopes.schema.json`.
- Updated `layer2_notation/notation_system/taxonomy/shared/scopes.json` to v1.1.0. The five shared scopes (stroke, character, line, page, whole_work) now have multilingual labels, standalone definitions, parent-scope links, applicability to all three CWSR domains, provisional review status and a transparent repository-model evidence note.
- Updated `layer2_notation/notation_system/schemas/cwsr-domain-taxonomy.schema.json` to require `semantic_definition`, `ontology` and `semantic_review`; reference the reusable semantic core and structural scope schemas; and validate relations with typed portable relation structures. The old `definition` field is optional and explicitly deprecated while consumers are migrated.
- Migrated all 248 records in the 12 existing WORK/RHYTHM/PERFORMANCE taxonomy files. Existing IDs, domain/family/scope, evidence, status and symbols were retained. The record-level migration map now records per-concept results.

### Migration counts and epistemic status

- Total structurally migrated: 248.
- Existing definitions retained as candidates only: 147.
- Generic/short/placeholder definitions not promoted and explicitly marked unresolved: 101.
- Ontology kind still unresolved pending evidence/domain review: 248.
- Expert-reviewed/approved concepts: 0.
- Every record remains review-required. No concept meaning or ontology kind was guessed from its ID, name, family or symbol. The structural migration does not constitute semantic completion.

### Validation status

All affected JSON documents were fetched from the branch and parsed as JSON; all 248 records were checked for presence of `semantic_definition`, `ontology` and `semantic_review`. A full JSON Schema validation pass, external-reference resolution test, loader/consumer integration, Python tests and CI have not yet been completed. The deprecated legacy `definition` remains temporarily to avoid breaking consumers before they are updated. No tests/CI pass is claimed.

### Remaining approved work

Continue by composing entity/name/occurrence contracts into active character, component, calligrapher, work and resource schemas; type score concept references; integrate the CRS implementation binding; migrate consumers/loaders/validators; perform evidence-based semantic review and ontology authoring for all 248 concepts; add conformance/reference-integrity tests; and run full CI. Frozen and legacy schemas remain unchanged. Keep changes on `research/three-layer-agi`; do not merge to `master`.


## 2026-12-30 — CWSR schema directory reorganization: level-first, domain-specific schemas

The user specified and approved a level-first CWSR schema directory architecture. The five structural levels are whole, page, line, character and stroke. Each level must own its own three domain schemas: WORK, RHYTHM and PERFORMANCE. These are not one shared set of domain schemas applied indiscriminately to every level.

### Target directory structure

```text
schemas/
└── cwsr/
    ├── shared/
    │   ├── semantic-core.schema.json
    │   ├── structural-scope.schema.json
    │   ├── entity-identity.schema.json
    │   ├── name-representation.schema.json
    │   ├── typed-relation.schema.json
    │   ├── occurrence-reference.schema.json
    │   └── evidence-provenance.schema.json
    ├── whole/{work,rhythm,performance}/
    ├── page/{work,rhythm,performance}/
    ├── line/{work,rhythm,performance}/
    ├── character/{work,rhythm,performance}/
    └── stroke/{work,rhythm,performance}/
```

Each domain subdirectory contains its level-specific schema(s). Filenames are illustrative and must be finalized after auditing existing schema IDs and consumers.

### Normative architectural rules

1. Level first: every CWSR domain schema belongs to exactly one structural level and one domain.
2. Three domain subdirectories per level: whole, page, line, character and stroke each contain WORK, RHYTHM and PERFORMANCE directories.
3. No generic domain schema in shared: shared contains genuinely cross-level primitives/contracts only. It must not contain generic WORK, RHYTHM or PERFORMANCE schemas that obscure level-specific semantics.
4. Meaning is level-specific: WORK at whole-work level describes whole-work written organization; WORK at page level describes page-level written organization, and likewise for line, character and stroke. Apply this independently to RHYTHM and PERFORMANCE. Similar concepts may reuse invariant primitives, but each level/domain schema must state its own meaning and constraints.
5. Shared means genuinely invariant: semantic ontology primitives, localized text/name representation, identity, typed relation, evidence/provenance, common identifiers and reference mechanics may be shared. Shared definitions must not erase level, domain, scope, event granularity or constraints.
6. Hierarchy is explicit: whole → page → line → character → stroke. Parent/child containment and ordering are typed relations. Stroke detail remains optional within a character when source/score granularity does not provide it; the stroke-level schema still exists.
7. WORK, RHYTHM and PERFORMANCE remain the only CWSR domains. The five levels are structural scopes, not extra domains.
8. Schema vs data: schema directories contain contracts. Canonical taxonomy concepts, character/component entities and score occurrences remain in their respective data/ontology locations.
9. Versioning and migration: inventory every schema, $id, $ref, loader, validator, Composer, renderer, test and CI reference before moving files. Update references atomically; preserve frozen/legacy schemas and historical validation; provide explicit crosswalks for renamed/replaced active schemas.
10. Validation: validate all 15 level/domain schemas, shared reference closure, level/domain compatibility, data conformance, loader dispatch and historical validation. Do not claim success until tests and CI are run.

### Intended outcome

CWSR is a 5 × 3 schema matrix: five structural levels, each with three independent domain-specific schema families. The shared directory provides reusable technical and semantic primitives only. This makes each domain's meaning explicit at each level and prevents a generic cross-level schema from flattening important differences.

The user requested that this architecture discussion be saved and that schema directories be reorganized accordingly. Implementation remains on research/three-layer-agi; master must remain untouched. This record does not claim that any directory move or schema mutation has already occurred.
