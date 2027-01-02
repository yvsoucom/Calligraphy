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


## 2026-12-30 — Entity ontology integration and CI validation

Implementation continued under the user's approval. The current reusable semantic core now requires ontology for entity identities, entity references and shared structural classes; ontology kinds include `individual` as distinct from `class`.

### Entity and scope integration completed

- Shared scopes v1.2.0 now give stroke, character, line, page and whole_work multilingual definitions, a class ontology, explicit applicability across WORK/RHYTHM/PERFORMANCE, and typed parent-scope relations. The five-level chain is explicit: stroke → character → line → page → whole_work.
- Canonical CJK character schema now requires an ontology-backed `entity_semantics` record. The Layer-1 Unihan importer emits a per-character identity, glyph representation, individual ontology, Unicode-codepoint attribute, source evidence and an explicit boundary between graphemic identity and language-specific reading/meaning/glyph variants.
- Component entity schema now requires ontology-backed entity semantics; its test fixture was updated accordingly.
- All six calligrapher entity records now contain entity identity, names, ontology, provisional status and catalogue-record evidence. Calligrapher catalogue names use typed multilingual representations.
- All nine calligraphy work/source-witness records now contain ontology-backed entity identity, title representations, a typed creator reference with ontology and labels, and an explicit catalogue-attribution relation. The relation does not claim independent proof of authenticity or authorship.
- The Layer-1 calligrapher and work schemas require their entity semantics; the work schema correctly permits a null `existing_asset` where no local asset is available.
- Portable entity references now require ontology as well as identity definition and labels. Portable concept references carry semantic review status and review-required state.

### Score and CRS integration

- CWSR score schemas accept portable concept references for WORK/RHYTHM/PERFORMANCE annotations and stroke-type concepts, plus shared structural-scope references and canonical character/component entity references.
- The general composer attaches portable concept references and shared structural-scope definitions to newly authored v1.2.2 scores. Historical v1.2.1 scores are not enriched with v1.2.2-only fields.
- The semantic validator checks portable concept-reference consistency and structural-scope references against canonical taxonomy data.
- CRS has a dedicated implementation vocabulary schema with value-level descriptions for frame kinds, geometric relation kinds, operand kinds, coordinate conventions, plan statuses and epistemic statuses. CRS validation now resolves this vocabulary locally/offline; tests compare Python enums to the vocabulary schema.
- Layer-1 names/titles are typed representations rather than name taxonomies. The calligrapher catalogue and all current calligrapher/work records were migrated.

### Validation result

GitHub Actions run **52645609082** completed successfully on the branch:
- CWSR schema and semantic conformance tests: 28 passed.
- Layer-1 notation-authoring tests: 107 passed.
- Full unittest suite: 285 passed, 2 skipped.
- Overall workflow conclusion: success.

Run: https://github.com/yvsoucom/Calligraphy/actions/runs/52645609082

### Remaining semantic work and architecture alignment

- All 248 WORK/RHYTHM/PERFORMANCE concepts have the required structured fields, but this is not semantic completion: 147 legacy definitions remain candidates only; 101 generic/short definitions are explicitly unresolved; all 248 ontology kinds remain `unresolved`; zero are expert-reviewed. Continue evidence-based domain review and author actual ontology content; do not infer from names/IDs/families/symbols.
- The user's separately approved **level-first 5 × 3 CWSR schema architecture** is now part of the target: whole/page/line/character/stroke each own separate WORK/RHYTHM/PERFORMANCE schema families; shared contains only genuinely cross-level primitives. The current `cwsr-semantic-core.schema.json` is an interim aggregation and must be split into dedicated shared contracts (semantic core, structural scope, entity identity, name representation, typed relation, occurrence reference, evidence/provenance) during the directory migration.
- Before moving schema files, complete the path-by-path audit of every current schema ID, transitive `$ref`, loader, validator, Composer, renderer, consumer, test and CI reference; then move/update atomically and provide crosswalks. Preserve frozen/legacy schemas.
- The full repository-wide schema integration is not yet complete. Other Layer-1 learning/feedback/source vocabularies and all 15 level/domain schema families remain to be migrated/validated.
- All changes remain on `research/three-layer-agi`; `master` remains untouched. No merge or pull request to master was made.


## 2026-12-30 — CWSR v1.2.2 remains the top-level entry schema; relocate references and archive unused schemas

The user refined and approved the directory reorganization with the following binding requirements:

1. **Keep the CWSR v1.2.2 schema at the CWSR top level** as the stable top-level score/entry contract and public validation entry point. Do not move it into one of the five level/domain directories or replace it with a newly invented wrapper.
2. Its internal references must be updated to the new level-first schema locations. The top-level v1.2.2 schema composes the five structural levels (whole, page, line, character, stroke) and each level's WORK, RHYTHM and PERFORMANCE schemas as appropriate.
3. Reorganize the active supporting schemas under the approved 5 × 3 layout:
   - whole/{work,rhythm,performance}
   - page/{work,rhythm,performance}
   - line/{work,rhythm,performance}
   - character/{work,rhythm,performance}
   - stroke/{work,rhythm,performance}
4. Keep only genuinely cross-level/domain contracts in the top-level CWSR shared directory. Do not put generic domain schemas there.
5. **Move unused schemas to a clearly named legacy directory** rather than leaving obsolete active schemas alongside the new architecture or deleting historical contracts. Determine "unused" through repository-wide evidence: schema references, $id/$ref dependency closure, loaders, validators, Composer, renderer, score data, tests, documentation and CI workflows. A schema is not unused merely because no other schema directly references it; it may be a public entry point or be loaded dynamically.
6. Preserve historical schema versions and historical validation. Legacy relocation must retain schema IDs or provide explicit versioned crosswalks/compatibility resolution so old scores and tests remain valid.
7. Keep the v1.2.2 external-reference resolution offline/local where currently required. Update resolver mappings and tests when paths change.
8. Perform moves and reference updates atomically; ensure no dangling references, duplicate authoritative schemas, or accidental change to v1.2.2 semantics.
9. Run schema validation, full transitive reference checks, loader/Composer/renderer tests, legacy fixture validation and CI. Report exact moved/archived files and proof of usage analysis. Do not claim success until verified.

This refines the previously approved level-first schema layout; it does not supersede the 5 × 3 structure. The top-level v1.2.2 CWSR schema remains in place as the entry contract. Implementation is authorized on research/three-layer-agi only; master remains untouched. This record saves the requirement and does not itself claim that moves or ref updates have been performed.


## 2026-12-30 — CWSR 5×3 schema migration: live-branch audit checkpoint

The user asked to continue the approved CWSR schema reorganization and save this discussion. The audit was performed against the live `research/three-layer-agi` branch at baseline commit `3b02fc43739fe9302c1b3d3cae9cc67c60b64dcb`. The repository default branch is `master`; no changes were made to it.

### Confirmed current state

- The v1.2.2 public entry schema is currently `layer2_notation/notation_system/schemas/cwsr-score-v1.2.2.schema.json`; it must remain at the CWSR schema top level.
- The current v1.2.2 entry schema directly references the flat-file support modules `cwsr-score-reusable-v1.2.2.schema.json`, `cwsr-whole-work-v1.2.2.schema.json`, `cwsr-rhythm-dimension-v1.2.2.schema.json` and `cwsr-performance-dimension-v1.2.2.schema.json`.
- The five flat-file level wrappers (whole-work, page, line, character-occurrence, stroke) currently delegate to named definitions in the reusable schema library. They do not yet form five independently composed WORK/RHYTHM/PERFORMANCE schema families.
- The three flat-file domain wrappers (WORK, RHYTHM, PERFORMANCE) likewise delegate to generic domain definitions in the reusable library. This is the legacy organization to be decomposed; simply copying these wrappers into 15 directories would not meet the approved level-specific semantics requirement.
- The reusable v1.2.2 library currently combines shared primitives, all five structural occurrence definitions, and generic WORK/RHYTHM/PERFORMANCE structures. It therefore cannot simply be relabeled as a shared-only contract.
- The current offline loader at `layer2_notation/notation_system/validation/cwsr_schema_loader.py` loads v1.2.2 support schemas using `SCHEMA_DIR.glob("*.schema.json")`. It will need recursive discovery or an explicit schema manifest once active support modules move into nested level/domain directories. Its historical v1.2.1 loading path must remain supported.
- The existing CWSR schema README documents the flat compositional modules and must be updated after the migration.
- Existing historical schemas already reside under `schemas/legacy/`; those and the still-supported v1.2.1 entry schema must not be treated as unused merely because they are not the current authoring target.

### Migration implications and safety boundary

The next implementation unit is to split the existing monolithic reusable definitions into (a) genuinely cross-level shared primitives/contracts and (b) fifteen level-specific domain modules: whole/work, whole/rhythm, whole/performance; page/work, page/rhythm, page/performance; line/work, line/rhythm, line/performance; character/work, character/rhythm, character/performance; stroke/work, stroke/rhythm, stroke/performance. Each module must express that level's own domain meaning and constraints. Shared structural identity and common primitive contracts may be referenced across modules, but no generic domain schema may remain as an active shared authority.

Before moving or retiring any flat support schema, trace all schema IDs and transitive references plus loader/validator, Composer, renderer, stored score, test, documentation and CI consumers. Preserve stable public schema IDs where possible; where a canonical path changes, provide explicit local resolver mappings/crosswalks so the historical identifiers continue to resolve offline. Keep the v1.2.2 top-level schema in place and change only its references/composition as required by the new modules. Move a file to `legacy/` only after this usage and compatibility analysis demonstrates that it is no longer an active authority.

No production schema files, loader, Composer, renderer, data instances or tests were changed in this audit checkpoint. This is deliberate: the existing reusable library intermixes all five levels and all three domains, so a directory-only move or superficial wrapper duplication would create the appearance of compliance without implementing the approved architecture. Continue with the semantic split and dependency crosswalk before atomic path migration; then validate schema closure, v1.2.1/v1.2.2 score fixtures, Composer, renderer and CI.


## 2026-12-30 — CWSR v1.2.2 level-first 5×3 schema decomposition implemented

The user approved implementation and requested that this discussion be saved. The implementation was completed on `research/three-layer-agi`; `master` was not changed.

### Active schema architecture

- Kept `layer2_notation/notation_system/schemas/cwsr-score-v1.2.2.schema.json` at its existing top-level path and preserved its public `$id`. It remains the score entry/validation schema.
- Added fifteen distinct active modules under the level-first matrix:
  - `whole/{work,rhythm,performance}/`
  - `page/{work,rhythm,performance}/`
  - `line/{work,rhythm,performance}/`
  - `character/{work,rhythm,performance}/`
  - `stroke/{work,rhythm,performance}/`
- Added `shared/cwsr-v1.2.2-primitives.schema.json` for reusable cross-level atomic contracts and `shared/cwsr-v1.2.2-structure.schema.json` for the five-level hierarchy/composition. Shared contains no generic WORK, RHYTHM or PERFORMANCE collection schema.
- Structural composition is whole work → page → line → character → stroke. Each node declares its full composed property set and validates the WORK module plus its level-specific RHYTHM and PERFORMANCE schemas. WORK fields are distinct by level; RHYTHM modules constrain event scopes to the relevant structural boundary; PERFORMANCE modules are attached to their containing occurrence.
- The top-level v1.2.2 schema now references the shared structure, whole-level RHYTHM/PERFORMANCE modules, and shared primitive IDs. Its entry path and ID remain unchanged. The composer and PDF renderer APIs were not rewritten; they continue to use the same public entry schema.

### Superseded support schemas and compatibility

Moved the nine superseded flat v1.2.2 support schemas into `schemas/legacy/` without changing their contents or `$id` values:

- `cwsr-score-reusable-v1.2.2.schema.json`
- `cwsr-whole-work-v1.2.2.schema.json`
- `cwsr-page-v1.2.2.schema.json`
- `cwsr-line-v1.2.2.schema.json`
- `cwsr-character-occurrence-v1.2.2.schema.json`
- `cwsr-stroke-v1.2.2.schema.json`
- `cwsr-work-dimension-v1.2.2.schema.json`
- `cwsr-rhythm-dimension-v1.2.2.schema.json`
- `cwsr-performance-dimension-v1.2.2.schema.json`

The offline loader now recursively discovers schemas, including nested active modules and legacy resources. Original archived IDs remain registered so existing external references and historical consumers can still resolve locally. v1.2.1 remains frozen and supported. The loader's analysis-only relaxed stroke-plan mode was updated to target the new structural schema.

Updated the schema README and loader regression tests. The loader test now checks local resolution of all fifteen active module IDs and the archived reusable-schema ID.

### Implementation commits

- `f1d9a28c7cc8a4bfa481a8f0d69eb2c89f417d4f` — initial 5×3 decomposition, entry references, loader recursion, archive moves, README and tests.
- `78b23157d082977b05a5c86df78f39a520b9f7b0` — fixed shared reference closure.
- `3470c3c373ffe7b53b55b792570db44364845981` — explicit composed node property sets and updated relaxed-loader path.
- `adcb9a87f67d88a15b2257eaf18062f009f63344` — included the stroke-level information contract.

### Validation

GitHub Actions run `52648052484` (workflow run 2892) completed successfully on commit `adcb9a87f67d88a15b2257eaf18062f009f63344`:

- CWSR schema and semantic-conformance stage: passed.
- Layer-1 notation-authoring tests: passed (the workflow stage runs this suite after Layer-2 validation).
- Complete repository unittest suite: passed.
- Overall workflow conclusion: `success`.

Two earlier CI attempts exposed composition issues (property evaluation across `unevaluatedProperties`, then a missing stroke-level `information` property). Both were corrected before the successful run; do not treat those earlier attempts as passing.

The container could not clone GitHub because network DNS was unavailable; validation was therefore performed by the repository's GitHub Actions workflow. This implementation does not claim that the 248 taxonomy concepts have completed expert semantic review; that work remains separately unresolved as previously recorded.

Implementation remains confined to `research/three-layer-agi`. No merge, pull request to `master`, or change to `master` was made.


## 2026-12-30 — Atomic CWSR schema directory migration approved and implemented

The user approved the reviewed schema-directory migration and explicitly required the entire change to be delivered as one clean Git commit on `research/three-layer-agi`. The user clarified that **only the standalone character-decomposition schema** is moved into `character/work/`; the canonical character and component entity schemas remain in `character/entity/`. No change is made to the embedded decomposition definitions in the character entity schema.

### Directory rules

- Only `cwsr-score-v1.2.2.schema.json` remains as a schema file directly under `layer2_notation/notation_system/schemas/`; the directory README remains there.
- All five structural levels—whole, page, line, character and stroke—retain the same three domain subdirectories: `work/`, `rhythm/` and `performance/`.
- Character support schemas are classified separately: `entity/` for character/component identity, `work/` for the standalone decomposition schema, `notation/` for character notation records, and `corpus/` for index/shard contracts.
- The domain taxonomy schema moves to `taxonomy/`.
- Shared schemas are separated into `shared/score/`, `shared/semantics/`, `shared/structure/` and `shared/provenance/`.
- The frozen v1.2.1 score schema moves to `legacy/v1.2.1/`; superseded flat v1.2.2 wrappers move to `legacy/v1.2.2-flat/`. Existing legacy schemas remain preserved.
- All existing schema `$id` values are preserved. The move does not change schema semantics or perform an unrelated decomposition-schema refactor.

### Runtime and test path updates

The offline loader discovers v1.2.2 resources recursively and loads v1.2.1 from its new legacy path. Tests that discover schema resources use recursive discovery; direct test references to the taxonomy, character notation, shared semantic core and historical v1.2.1 schemas are updated. The taxonomy manifest and current schema/notation-system READMEs are updated to document the new locations and active version status. The Layer-1 CJK character-corpus importer also reads the relocated character entity, corpus index/shard, source-reference and semantic-core schemas from their new physical paths.

### Atomic delivery and scope

All moves, path-reference changes, documentation updates and this log entry are included in a single Git tree/commit operation. The commit is based on the verified branch head `d37e9cb6ea3833ccb59befd65e4abf86e2e49943`, targets only `research/three-layer-agi`, and leaves `master` untouched. No unrelated ontology or schema-semantic changes are authorized by this decision.

CI validation is to be checked against the resulting commit; no passing test result is claimed by this decision record alone.


## 2026-12-30 — Taxonomy schema 5×3 organization approved and implemented

The user approved extending the five-structural-level × three-domain architecture to taxonomy schemas and requested that this discussion be saved. Implementation is confined to `research/three-layer-agi`. No taxonomy concept data, domain manifests, concept IDs, definitions, evidence or ontology values are migrated or rewritten by this schema-only change.

### Taxonomy data versus taxonomy schemas

- Taxonomy data remains in its existing three peer domain partitions: `taxonomy/work/`, `taxonomy/rhythm/` and `taxonomy/performance/`.
- The schema directory mirrors five levels and three domains under `schemas/taxonomy/{whole,page,line,character,stroke}/{work,rhythm,performance}/`.
- The directory `whole/` maps to the canonical taxonomy scope value `whole_work`; the other directory names match their scope values.
- The fifteen level/domain schemas are concept-level validation views. They require the matching domain and the corresponding scope value. A cross-level concept may validate against multiple applicable views while its canonical record remains stored once.
- The shared taxonomy concept contract is `schemas/taxonomy/shared/cwsr-taxonomy-concept.schema.json`.
- The domain-level taxonomy document schema is `schemas/taxonomy/shared/cwsr-domain-taxonomy.schema.json`; its pre-existing canonical `$id` is preserved.
- The existing semantic-core schema remains authoritative for localized text, ontology, typed relations and related semantic primitives. No duplicate semantic definitions are introduced.

### Compatibility and validation

- The top-level taxonomy manifest's schema path is updated to the shared domain-document schema.
- The domain schema's concept items reference the shared concept contract; its domain and ID-prefix constraints remain.
- Tests validate all three complete domain documents and each concept against every level/domain schema matching its declared scope. They also check that non-applicable scopes do not validate.
- Taxonomy README, schema README and notation-system README document the distinction between domain-partitioned data and level/domain schema views.
- No taxonomy data files, score schemas, composer behavior or renderer behavior are changed by this migration.

This change is delivered as one atomic Git tree/commit operation on `research/three-layer-agi`; `master` remains untouched. CI status is to be verified against the resulting commit before reporting the migration as validated.


## 2026-12-30 — Taxonomy data 5×3 reorganization: classification audit and migration map

The user asked to classify all canonical taxonomy data concepts for a five-structural-level × three-domain directory organization and save the discussion. This is a review artifact only; **no taxonomy data files, manifests, loader behavior, or runtime code have been moved or modified**.

### Audited baseline

- Branch: `research/three-layer-agi`
- Baseline commit: `36d2d250827538b38dfe1d51fd68ccbcdf910ab7`
- Canonical concept total: 248 (WORK 179, RHYTHM 37, PERFORMANCE 32).
- Source partitions audited: 10 WORK concept files, one RHYTHM concept file, one PERFORMANCE concept file.
- The 248 records declare five possible scopes: stroke, character, line, page, whole_work.
- 189 concepts have exactly one declared scope; 59 concepts have multiple scopes.

### Proposed canonical placement rule

- Single-scope concepts go to the corresponding level/domain directory. The scope `whole_work` maps to directory `whole/`.
- Multi-scope concepts remain stored exactly once under `taxonomy/shared/{work,rhythm,performance}/`, preserving their complete scope arrays. They must not be copied into each applicable level directory.
- The shared scope-axis resource remains cross-level shared metadata, not a fourth taxonomy domain.
- WORK script profiles and source-register resources remain supporting WORK resources rather than being misclassified as canonical concepts.
- The 32 Kaishu stroke-type concepts currently nested under `work/stroke_types/kaishu.json` are WORK-domain concepts with stroke scope; proposed destination is `stroke/work/stroke_types/kaishu.json`.

### Classification totals

- WORK: 179 total = 155 single-scope + 24 multi-scope.
- RHYTHM: 37 total = 19 single-scope + 18 multi-scope.
- PERFORMANCE: 32 total = 15 single-scope + 17 multi-scope.
- Overall: 189 single-scope + 59 multi-scope = 248.

The full concept-by-concept source path, target file, domain and scope crosswalk is saved in:
`layer1_intelligence/docs/research_decisions/2026-12-30-taxonomy-data-5x3-migration-map.json`.

### Preservation and approval boundary

The map requires preserving IDs, definitions, semantic definitions, ontology, relations, evidence/provenance, status, semantic review and optional symbols. It requires coordinated updates to manifests, loader, schema validation, Composer, tests, docs and CI. No semantic enrichment, ID renaming, or duplicated records is authorized by this audit.

The user has requested the classification and map, not yet approved execution of the data migration. Await explicit approval of the proposed placement policy and crosswalk before moving any canonical taxonomy data.


## 2026-12-30 — Taxonomy data 5×3 reorganization approved for implementation

The user approved the audited 248-concept taxonomy-data migration and confirmed that delivery must be one atomic commit. Implementation is confined to `research/three-layer-agi`; `master` remains untouched.

### Canonical placement

- Single-scope concepts are stored under the matching structural-level/domain directory; `whole_work` maps to `whole/`.
- Multi-scope concepts remain canonical exactly once under `shared/{work,rhythm,performance}/`, preserving their complete scope arrays.
- The five structural levels are stroke, character, line, page and whole work. The three and only three semantic domains remain WORK, RHYTHM and PERFORMANCE.
- The shared scope-axis resource remains `taxonomy/shared/scopes.json`; WORK script profiles and source register remain supporting resources, not canonical concept partitions.
- The 32 Kaishu stroke-type concepts are placed under `taxonomy/stroke/work/stroke_types/kaishu.json`.

### Preservation and integration

All 248 concept IDs and all existing semantic definitions, ontology fields, typed relations, evidence/provenance, review statuses and optional symbols must be preserved without semantic inference or rewriting. Domain manifests enumerate taxonomy-root-relative partition paths. The loader checks path containment, domain identity, scope-to-directory placement, unique IDs and declared counts. Documentation and structural tests are updated to describe and verify the new layout.

The corrected concept-by-concept migration map is maintained at:
`layer1_intelligence/docs/research_decisions/2026-12-30-taxonomy-data-5x3-migration-map.json`.

### Delivery and validation boundary

All data moves, manifests, loader changes, tests, documentation and this decision record are to be included in one atomic Git commit based on `eb2d192be2d781bb74d670698c1e88772395bdf0`, targeting only `research/three-layer-agi`. No intermediate commits are authorized. No passing CI or test result is claimed until GitHub Actions reports the result for the resulting commit.


## 2026-12-30 — Taxonomy root cleanup and supporting-resource separation

The user approved the taxonomy top-directory cleanup after review. Implement the cleanup as one atomic commit on `research/three-layer-agi`; do not modify `master`.

### Placement rules

1. Keep the taxonomy root focused on the canonical entry-point manifest, domain manifests/directories, shared scope resource, source register and README.
2. Keep the canonical 5×3 concept partitions unchanged.
3. Move the five Chinese-script supporting component/stroke-realization/exemplar catalogues to `taxonomy/supporting/script_catalogues/{kaishu,xingshu,caoshu,lishu,zhuanshu}/`. They remain candidate research catalogues, not approved canonical concepts.
4. Move Japanese Kanji and Korean Hangul comparative resources to `taxonomy/comparative/{japanese_kanji,korean_hangul}/`; do not treat them as additional Chinese calligraphy script profiles.
5. Move the cross-script exemplar annotation batch and record-level taxonomy semantic migration map into Layer-1 research locations.
6. Move the old monolithic `taxonomy.json`, standalone `symbols.json`, and superseded Kaishu v1.0 stroke registry to `taxonomy/legacy/`. The existing Kaishu v1.0 component registry remains archived there.
7. Update active authoring, validation, schema comments, legacy renderer, notation descriptor and documentation. Preserve the content and IDs of moved data; no concept promotion or semantic rewrite is part of this relocation.


## 2026-12-30 — First importer work item: Unihan to canonical character corpus

The user requested that importers be updated one at a time, beginning with the Unicode/Unihan character importer, and that this discussion and decision be saved.

### Scope and ownership

1. The first importer in scope is `layer1_intelligence/knowledge/importers/import_cjk_character_corpus.py`.
2. Its direction is Layer 1 source acquisition and evidence-aware extraction → Layer 2 canonical character corpus at `layer2_notation/notation_system/taxonomy/character/`.
3. The corpus is not a copy of the source archive and is not a score-occurrence store. Each character entity is keyed by its encoded identity; source-specific readings, properties, glyph forms and decomposition analyses remain separately qualified.
4. The current importer already implements this target and writes JSON shards (maximum 1,000 records) plus an `index.json` with exactly `unicode` and `file` fields. The current branch contains importer code and tests; the corpus data-generation step has not been run as part of this work item.

### Approved source policy to preserve

- Unicode Unihan 18.0: encoded character identity and verbatim Unicode properties; Unicode License v3.
- Yi Bai IDS at the pinned revision: primary and alternative structural decomposition candidates; MIT attribution retained. Because upstream data lineage is undocumented, these remain candidate analyses, not independently corroborated facts.
- Preserve source revisions, checksums, license text/checksums, record locators, raw expressions, alternatives, conflicts and parser status.
- Unsupported Yi Bai custom syntax remains verbatim and unresolved; do not guess its grammar.
- Exclude CHISE IDS and CHISE-derived CJKVI IDS from this permissive-source importer because of GPL/CHISE lineage. Keep the archived CJK Decomposition Data and optional `hfhchan/ids` source out pending separate rights and lineage assessment.
- Exclude the legacy 17-character Li Bai sample and all per-poem fixtures from corpus inputs and outputs.
- Do not infer calligraphic stroke order or stroke type. Any future justified annotation must reference existing canonical Layer-2 WORK stroke-type IDs; do not duplicate stroke taxonomy concepts.

### Separation from the old seed importer

`layer1_intelligence/knowledge/import_character_knowledge_seed.py` is a different historical workflow: it imports the 17-character Li Bai knowledge seed into the former Layer-1 SQLite store. It is not the Unihan importer and must not be silently repurposed as the canonical character-corpus generator. The legacy sample remains excluded from the new corpus. Review and disposition of that historical SQLite seed workflow is a separate importer work item.

### Current review finding

The active CJK corpus importer already targets the canonical Layer-2 character corpus and has parser/schema/corpus tests. However, `layer1_intelligence/knowledge/README.md` and `layer2_notation/notation_system/README.md` contained stale statements describing the superseded Unihan + CJKVI + CHISE source combination. Those descriptions are synchronized with the current Unihan + Yi Bai policy in this documentation update. No corpus data are generated or overwritten by this documentation-only step.

### Next validation sequence

1. Run the focused importer tests and schema validation.
2. Review the complete source manifest and rights metadata.
3. Run corpus generation only after those checks pass; validate every shard and index cross-reference.
4. Inspect counts, duplicates, unresolved IDS coverage and representative records before accepting generated corpus data.
5. Keep this work on `research/three-layer-agi`; do not modify `master`.


## 2026-12-30 — Approved CJK character corpus package layout and importer update

The user approved this revised corpus layout and requested that the discussion be saved. This decision supersedes the earlier importer note that placed canonical character entities under `layer2_notation/notation_system/taxonomy/character/`.

- The importer remains Layer 1 at `layer1_intelligence/knowledge/importers/import_cjk_character_corpus.py`; the canonical corpus is a Layer-2 sibling of `notation_system/`, at `layer2_notation/character_corpus/`.
- `entities/` is reserved for separately curated/individually maintained character entity records. Do not duplicate complete records generated in shards there.
- `components/` is reserved for separately curated component records.
- `shards/` contains complete generated character entity records, at most 1,000 per shard.
- `indexes/index.json` is the index. Each entry contains exactly `unicode` and `file`; the file value is corpus-root-relative, e.g. `shards/characters_0001.json`.
- `manifests/corpus_manifest.json` stores source revisions, checksums, licenses, generation metadata and parser policy once, not inside every shard.

Approved implementation: change the importer default output to `layer2_notation/character_corpus/`; create the five subdirectories; write index, shards and manifest at the paths above; store only `schema_version` and `records` in shards; validate the standalone manifest against its own schema; update the index and shard schemas and bump the corpus package schema version to 1.1.0; update tests and documentation. Preserve Unihan 18.0 and pinned Yi Bai IDS source policy and provenance. Do not generate/download/overwrite corpus data during this code migration. Explicit `--overwrite` may affect only importer-managed index, manifest and shard files, never curated `entities/` or `components/` content. Keep the work on `research/three-layer-agi` and leave `master` untouched.


## 2026-12-30 — Discussion: component geometry as evidence for stroke-sequence inference

The user asked whether known character parts and geometric directives relating those parts can be used to infer stroke sequences, and requested that the discussion be saved.

### Research conclusion

Component structure and relative geometry can constrain stroke-sequence inference, but do not generally determine a unique temporal order. Geometry is spatial evidence; stroke order is temporal/orthographic evidence. The system must not assume universal left-to-right, top-to-bottom, enclosure-first or outside-in ordering from component positions alone.

Geometry may validate component placement, support stroke-to-component association, reject impossible partitions, and contribute candidate precedence constraints when a documented writing rule or exact-glyph source explicitly supports the relation. IDS operators are structural decomposition notation, not measured coordinate blueprints. Static font/glyph geometry does not establish brush movement, pen lifts, pressure, speed, timing or artist intent.

### Existing implementation reviewed on `research/three-layer-agi`

- Relative-geometry ownership is already specified in `2026-12-27-crs-relative-geometry-contract-and-character-plan-ir.md`: Layer 2 owns human-usable semantic directives; Layer 3 owns coordinate frames, numeric constraints and solved geometry.
- Recursive exact-glyph component decomposition and conservative operator mapping are documented in `2026-12-28-recursive-character-decomposition-composer.md`.
- `layer1_intelligence/notation_authoring/component_stroke_sequence_inference.py` already combines verified component-local stroke chains with explicitly sourced cross-component precedence constraints, then uses topological sorting to return `unique`, `ambiguous` or `unresolved`.
- The existing inference function does not itself derive cross-component order from geometry. The tests explicitly confirm that relative position without order evidence remains ambiguous.
- Reviewed exact-scope component/stroke evidence remains limited; other glyphs must remain unresolved until evidence is reviewed.

### Code-review finding

The current inference function keys component sequences by component glyph and rejects duplicate leaf glyphs. It therefore cannot distinguish repeated occurrences of the same component (for example, two 木 occurrences in 林). A future design should assign stable component-occurrence IDs and key stroke nodes by occurrence ID plus local stroke index, keeping component glyph/type identity separate. This is a review finding only; no code change is authorized by this discussion.

### Proposed direction

A future pipeline should combine (1) exact-glyph recursive component structure, (2) authored/reviewed relative-geometry relations, (3) sourced component-local stroke sequences, and (4) provenance-bearing cross-component order constraints. Geometry-derived rules must be explicit, versioned and evidence-backed. The solver must abstain when multiple topological orders remain, and surface missing prerequisites, conflicts and cycles rather than inventing an order.

### Scope and preservation

A detailed research note was added at `layer1_intelligence/docs/research_decisions/2026-12-30-component-geometry-stroke-sequence-inference.md`. This is documentation/research capture only. No inference code, schemas, taxonomy, corpus, simulator, authoritative score or reviewed evidence records were changed. Continue on `research/three-layer-agi`; do not modify `master`. Any implementation proposal requires a separate user review and approval.


## 2026-12-30 — Discussion: script-specific 独体字 and character-corpus organization

The user asked whether 独体字 differ across calligraphic scripts and between calligraphy and general writing, how to organize character-corpus subdirectories, and requested that the discussion be saved.

### Research conclusion

An independent character does not have one universal glyph realization or stroke sequence. Written forms and sequences may differ across 楷书、行书、草书、隶书、篆书, across schools/profiles and historical standards, and between calligraphic writing and general writing (including print-oriented and ordinary handwriting conventions). A character may also appear as a component in another glyph, with a positional allograph or other context-specific form.

Therefore, Unicode character identity, exact glyph realization, decomposition, component occurrence/allograph and stroke sequence must be represented separately. A stroke sequence is scoped to an exact written form and applicable profile; it must not be stored as an unqualified property of the Unicode code point.

### Preserve the approved corpus package

Keep the current approved package responsibilities unchanged:

- `entities/`: separately curated character identity records; do not duplicate generated shard records.
- `components/`: separately curated component identities and component knowledge, including non-standalone components such as 扌、氵、艹 and components that can also occur as independent characters.
- `shards/`: generated complete Unicode character records; these remain identity/source-property records, not a store for every script-specific form or inferred stroke sequence.
- `indexes/` and `manifests/`: retain their approved lookup and source/generation metadata roles.

### Proposed profile-scoped resource areas

For future review, consider keeping distinct resources under:

- `forms/{writing_context}/{script}/{profile}/` — exact glyph realizations and source-specific form metadata.
- `decompositions/{writing_context}/{script}/{profile}/` — recursive exact-glyph component trees, occurrence IDs, positional allographs, alternatives and unresolved nodes.
- `stroke_sequences/{writing_context}/{script}/{profile}/` — component-local and whole-character sequences with provenance, applicability and epistemic status.
- `indexes/` — indexes for these resources when justified by lookup needs.

The writing context distinguishes general writing from calligraphic practice; script/profile can further identify script, school, region, period or standard. These paths are a proposed logical organization only. Their exact names, schema boundaries and sharding policy require a separate audit. Do not move or regenerate the existing 102,999-character corpus as part of this discussion.

### Reusable knowledge for default sequence proposals

A future proposal generator should combine three distinct resources:

1. Independent-character reference sequences, indexed by exact written-form/profile.
2. A component library covering standalone and non-standalone components, positional variants/allographs and component-local sequences.
3. An ordering-rule library with explicit applicability conditions and evidence.

Do not assume independent-character sequences transfer unchanged across scripts or writing contexts. Do not simply concatenate component sequences. Geometry may support candidate constraints but does not independently establish temporal order. Whole-character source sequences should serve as independent validation references.

Suggested sequence statuses: `SOURCE_VERIFIED`, `REVIEWED`, `DEFAULT_INFERRED`, `AMBIGUOUS` and `UNRESOLVED`. Every inferred default should retain its exact glyph/profile, input component records, rule-set version, evidence, confidence and diagnostics. Ambiguous results must remain ambiguous.

### Layer ownership and approval boundary

Layer 1 owns source acquisition, extraction, inference proposals and review orchestration. Layer 2 owns canonical accepted identities and profile-scoped notation knowledge. Layer 3 consumes selected sequences for geometry and rendering; it does not invent missing orthographic or calligraphic knowledge.

A detailed section was appended to `layer1_intelligence/docs/research_decisions/2026-12-30-component-geometry-stroke-sequence-inference.md`. This is a research/documentation update only. No corpus directory, schema, importer, generated corpus data, inference code or canonical record was changed. Continue on `research/three-layer-agi`; leave `master` untouched. Any filesystem migration or implementation requires a separate audit and explicit approval.

## 2026-12-30 — Proposed character-corpus split: 独体字 and components by script

The user proposed two top-level corpus branches, `dulizi/` and `components/`, with script-specific subdirectories, and asked how to include general writing.

### Proposed logical directory layout

```text
character_corpus/
├── dulizi/
│   ├── script/
│   │   ├── kaishu/
│   │   ├── xingshu/
│   │   ├── caoshu/
│   │   ├── lishu/
│   │   └── zhuanshu/
│   └── general_writing/
│       ├── standard_print/
│       └── handwriting/
└── components/
    ├── script/
    │   ├── kaishu/
    │   ├── xingshu/
    │   ├── caoshu/
    │   ├── lishu/
    │   └── zhuanshu/
    └── general_writing/
        ├── standard_print/
        └── handwriting/
```

### Meaning and constraints

- `dulizi/` holds independent-character reference knowledge and context-specific forms, decompositions and stroke sequences.
- `components/` holds reusable component knowledge, including non-independent forms such as 扌、氵、艹 and components that are also independent characters.
- `script/` contains the five calligraphic script profiles: 楷书、行书、草书、隶书、篆书.
- `general_writing/` is a separate writing context, not another calligraphic script; `standard_print/` and `handwriting/` distinguish general printed/standard forms and ordinary handwriting when evidence supports the distinction.

Script-specific records must reference stable character/component identities rather than duplicate them. Keep identity separate from exact glyph realization, positional allograph, decomposition and stroke sequence. Preserve source/profile provenance and sequence epistemic status.

The precise nesting of forms, decompositions and sequences remains to be audited against current schemas and importer consumers. This layout is a proposed logical structure, not an approved filesystem migration.

### Scope boundary

This discussion is saved as documentation only. No directories, schemas, importer behavior, corpus records or inference code are changed. Continue on `research/three-layer-agi`; leave `master` untouched.


## 2026-12-30 — General-printing 独体字 import: Unicode index, stroke types and sequences

The user asked to begin importing 独体字 for general printing from GF material already in the project, use Unicode as the character search/index key, include stroke types and stroke sequences, and save this discussion.

### Agreed direction

- Unicode code point is the primary character identity/search key.
- A Unicode identity does not by itself identify one universal printed glyph, writing profile, stroke inventory or stroke sequence. Keep exact printed form and applicable GF standard/edition as separate profile-scoped fields.
- Include stroke types when the source explicitly supports them. Reuse canonical Layer-2 WORK stroke-type IDs rather than duplicating taxonomy definitions.
- Include ordered stroke sequences only when the exact source provides or supports them. Keep the sequence separate from the Unicode identity record and bind it to the exact printed form and standard/profile. Preserve alternatives, exceptions, ordering, source locators and review status.
- Keep OCR/transcription candidates separate from human-reviewed/source-verified data. Do not infer stroke order from stroke count, radicals, IDS decomposition, component geometry or generic ordering rules.
- Layer 1 performs source acquisition, rights review, extraction, provenance and validation; Layer 2 stores accepted character/form/stroke-type references/sequence records; Layer 3 consumes accepted sequences.

### Audit findings before import

1. The active importer `layer1_intelligence/knowledge/importers/import_cjk_character_corpus.py` currently imports Unihan 18.0 identity/properties and pinned Yi Bai IDS candidates. It does not import GF material or character-specific stroke sequences.
2. The approved corpus package remains `layer2_notation/character_corpus/`, with generated complete Unicode records in `shards/`, a Unicode lookup in `indexes/index.json`, curated `entities/` and `components/`, and one provenance manifest.
3. Existing GF 0011—2009 covers main radicals and associated forms; GF 0012—2009 covers character-to-radical assignments. The repository's own extraction note expressly says not to infer 独体字/compound status from GF 0012. These standards are not a direct independent-character catalogue.
4. The existing GF 0011/0012 OCR workflow is candidate-only; accepted rows require page-level visual verification, exact PDF hash and locators, independent review and row-count reconciliation.
5. The project already has a general stroke-knowledge baseline and a Kaishu 32-concept stroke-type catalogue, but the latter remains proposed/review-required. Reuse applicable canonical concepts without treating all entries as validated.
6. The source registry describes GF 0023—2020 as a Mainland standard for 8,105 regular-script characters with five primary stroke features (横、竖、撇、点、折). It may be relevant to general-printing/regular-script stroke types, but the audit has not verified a complete, rights-cleared GF 0023 per-character ordered-sequence dataset in the repository.
7. Other project sources (including Taiwan CNS11643 and APL-licensed Hanzi Writer geometry) have different scopes and licenses; they must not be silently merged into a GF dataset.

### Required source clarification

Before extraction/import, identify the exact GF standard or data file intended. GF 0011/0012 radical tables cannot be used as 独体字 classification. GF 0023—2020 appears relevant to Mainland standard regular-script stroke features, but the exact local artifact, row-level data, redistribution rights and per-character sequence availability still need verification.

This records the direction to prepare the GF import, not a claim that import has happened. No importer code, schema, corpus directory, index, shard, manifest or canonical character data changed. Continue on `research/three-layer-agi`; leave `master` untouched.


## 2026-12-31 — GF 2001—2001 turning-stroke importer: implementation and ID convention

The user approved implementing the GF 2001—2001 importer and saving this discussion. The user clarified the canonical identifier convention:

- Namespace/prefix: `cwsr.work.stroke.type.gf2001_2001.`
- Each concept appends a semantic suffix, for example `cwsr.work.stroke.type.gf2001_2001.heng` or `...heng_zhe`.
- Do not use the entire prefix as every record's ID.
- Do not append source-row identifiers such as `.entry_5_1` to canonical IDs.
- Preserve original GF table numbers `5.1`–`5.25` as source metadata (`source_entry_number`).

### Implemented files

1. Added `layer1_intelligence/knowledge/sources/calligraphy/foundations/gf2001_2001_stroke_table.json`.
   - Contains the 25-row provisional transcription already present in `GF_2001-2001_web_contents.txt`.
   - Each row is explicitly marked `UNVERIFIED_OCR`; glyph and canonical suffix are null.
   - Records printed-page/table-row locators, official PDF path/URL, source scope, and unverified redistribution status.
   - The additional `乚` / 卧钩 mention is recorded separately and is not counted as a numbered table entry.
   - This is a structured staging transcription, not a verified transcription of the PDF.

2. Added `layer1_intelligence/knowledge/importers/import_gf2001_2001_stroke_types.py`.
   - Defaults to read-only dry-run behavior; `--write` is required to write the generated Layer 2 catalogue.
   - Validates the complete 25-row source-number set, row structure, and uniqueness of verified concept suffixes.
   - Only emits rows explicitly marked `VERIFIED_AGAINST_OFFICIAL_PDF`; verified rows must have an exact glyph, a semantic `concept_suffix`, and a printed-page/table-row locator.
   - Builds IDs using `cwsr.work.stroke.type.gf2001_2001.{concept_suffix}`.
   - Retains source entry numbers as metadata, keeps concepts `PROPOSED` and semantic ontology unresolved, and does not assert equivalence with the separate Kaishu catalogue.
   - Refuses to write an empty catalogue. The intended output path is `layer2_notation/notation_system/taxonomy/stroke/work/stroke_types/gf2001_2001.json`.

### Evidence and safeguards

The companion text warns that OCR-derived names and original glyphs need checking against the scanned official table. The PDF's 25 rows have **not yet been visually verified** in this implementation. Consequently no semantic suffixes or glyphs have been guessed, and the importer currently skips all 25 provisional rows. No Layer 2 catalogue was generated or written.

The importer has been committed, but it has **not been executed or tested** in a Python environment. Its syntax, path behavior, dry-run output and write mode still require local validation. No claims of passing tests or CI are made. Redistribution permission for the standard remains unverified.

### Git activity

All changes were made on `research/three-layer-agi`; `master` was not modified. The source transcription and importer were added in separate commits, followed by small importer corrections. This log entry records the implementation state and the remaining PDF-verification/testing work; it does not imply that the 25 entries have been approved or promoted.


## 2026-12-31 — Remove uncleared GF 0023 / GF 0013 local transcriptions

User approved retrieving the existing source-derived records, then removing the two files from the tracked repository because redistribution permission had not been verified.

Retrieved and inspected before removal:
- GF 0023-2020 local transcription: 19 character records; Git blob SHA-1 `8ef2b70ec30ff2ba0ebcc22f0b6aa3b98b935a91`. It encoded five primary stroke-feature codes (横、竖、撇、点、折), not detailed stroke subtypes. The record set was a curated project subset, not the full 8,105-character standard.
- GF 0013—2009 local transcription: 256 unique listed characters; Git blob SHA-1 `aea5f82b6a9a45e142b5a55277044e933da863e0`. The local transcription noted OCR normalization and pending page-image identity checks; its project MIT header did not establish redistribution rights to the underlying standard-derived list.

Removed from `research/three-layer-agi`:
- `layer1_intelligence/knowledge/sources/calligraphy/foundations/character_stroke_sequences_gf0023_2020.json`
- `layer1_intelligence/knowledge/sources/calligraphy/foundations/gf0013_2009_independent_character_standard.json`

Retained official source URLs and source-level metadata. Updated `layer1_intelligence/knowledge/sources/calligraphy/source_registry/gf0023_2020_dataset_metadata.json` to state explicitly that no local transcription is retained and that the prior 19-character subset was removed pending verified redistribution permission. GF 0013 source registry bibliographic metadata and official URL remain; the removed local 256-character transcription is not retained elsewhere as a substitute.

Consumers were inspected: the composer and character-form research loader treat the missing GF 0013 file as unavailable; the CRS adapter treats the missing GF 0023 file as an empty optional source. These paths should therefore fall back rather than load the removed records. No replacement transcription, inferred dataset, score data, or claim of MIT ownership over the standards was created.

Commits on `research/three-layer-agi`:
- GF 0023 removal: `f504513e1c3bf882f093ddbf3f29bb3d5c715d0a`
- GF 0013 removal: `af79aa5e4cca795e0ed7aa2a5b98e2883cfabf9e`
- GF 0023 metadata clarification: `17b15f8a1da718292f77fff6d9b63127172bd3c6`

No changes were made to `master`. CI/test status after these commits remains to be checked.


## 2026-12-31 — GF 2001 importer safeguards and transcription audit

User approved the follow-up implementation after the initial importer audit. Official Ministry of Education PDF text extraction was inspected at the table on printed page 6 (official PDF source URL retained in the staging record). The Chinese table names and table structure were cross-checked against the official PDF text extraction. Exact glyph shapes were **not visually verified** because the scanned PDF page could not be rendered in the available inspection environment. Therefore every row remains `NAME_VERIFIED_GLYPH_PENDING`, all glyphs and semantic suffixes remain null, and no row is eligible for Layer-2 import. No glyph has been guessed.

Updated the staging transcription's full/short Chinese names where the official PDF extraction clarified differences, including entries 5.10–5.25. The supplemental `乚` / 卧钩 item remains separate from the 25 numbered entries. Redistribution permission remains unverified.

Updated the importer to:
- require source redistribution status `redistribution_permission_cleared` before verified rows can pass validation or be written;
- refuse to replace an existing output unless `--overwrite` is supplied;
- reject `--overwrite` unless `--write` is also supplied;
- retain dry-run as the default and continue refusing empty catalogues.

Added unit tests covering name-only/unverified row skipping, glyph/suffix requirements, rights gating, semantic-suffix IDs, overwrite protection, and argument validation. No Layer-2 catalogue was generated or written. The existing 32-entry Kaishu catalogue was inspected; no equivalence mapping or taxonomy merge was performed. Runtime tests still require CI or a repository checkout.

## 2026-12-31 — GF 2001—2001 visual transcription and importer update

The user confirmed that the table transcription is checked and approved proceeding with the official PDF already stored under `layer1_intelligence/knowledge/sources/documents/gf2001_2001/`. The scanned table images for printed pages 6 and 7 were inspected. All 25 numbered entries' full names, short/common names and representative glyph forms were checked against the printed table. The verified transcription includes corrections such as 5.11 `捺钩`, 5.13 `横折竖弯横`, 5.16 `横折捺钩`, 5.17 `竖折横折竖`, 5.20 `横折竖折横折竖`, 5.23 `横折撇折弯竖钩`, and 5.25 `横折竖折横折竖钩`. Printed short/common names remain separate from full names.

### Layer-1 staging update

Updated `layer1_intelligence/knowledge/sources/calligraphy/foundations/gf2001_2001_stroke_table.json`:
- all 25 full/short names reflect the visually checked printed table;
- all 25 representative glyph forms are marked visually checked;
- source locators distinguish printed page 6 (5.1–5.11) and page 7 (5.12–5.25);
- 25 unique semantic suffixes are recorded as proposed IDs, not expert-approved ontology;
- `glyph` remains null because the drawn source forms are not safely representable by approximate Unicode characters; the official PDF page/row is retained as the visual reference;
- the separate supplemental `乚` / 卧钩 note remains outside the 25 numbered rows;
- redistribution permission remains `redistribution_permission_not_verified`.

### Importer changes

Updated `layer1_intelligence/knowledge/importers/import_gf2001_2001_stroke_types.py` to recognize the new status `NAME_AND_GLYPH_VISUALLY_VERIFIED_SOURCE_FORM_NOT_DIGITIZED`. It now:
- validates all 25 source row numbers and uniqueness/format of proposed semantic suffixes;
- requires explicit visual-verification metadata and exact printed-page/row locators;
- rejects approximate Unicode glyph substitutions and preserves `symbol.glyph: null`;
- builds a Layer-2 preview with source PDF/page/row references for each representative glyph;
- retains concepts as `PROPOSED`, ontology as unresolved and semantic review required;
- keeps dry-run as default;
- permits preview generation while rights are uncleared, but blocks all persistent writes until `rights_status` is `redistribution_permission_cleared`;
- retains overwrite protection.

Updated `layer1_intelligence/knowledge/importers/tests/test_import_gf2001_2001_stroke_types.py` for the visually verified/non-digitized glyph workflow, skipped rows, source locators, unique suffixes, rights-gated writes and overwrite protection.

### Validation and boundaries

The importer is designed to preview 25 concepts and skip none for the current staging record. A persistent Layer-2 catalogue was **not** generated because redistribution permission remains unverified. The Python test suite and importer dry-run have not been executed in this environment; tests are added but not claimed to pass. No CI result has been verified.

Changes are on `research/three-layer-agi`; `master` remains untouched. No equivalence with the Kaishu catalogue is asserted, and no stroke-performance semantics are inferred from the printed glyph forms.



## 2026-12-31 — Separate GF 2001 source-document rights from Layer-2 derived-data policy

The user clarified that the Layer-2 taxonomy is a separately structured CWSR representation derived from the published GF 2001—2001 standard, with source references, rather than a redistribution of the MOE-hosted PDF itself. The PDF is an access/verification reference; the published standard is the source of the factual stroke-type labels/classifications.

### Implemented policy split

- Replaced the ambiguous source-level `rights_status` field with `source_document_rights_status`, retaining `redistribution_permission_not_verified`. This records that no permission to redistribute the standard/PDF has been established.
- Added `derived_data_distribution_policy` for the independently authored Layer-2 representation. It records the representation type, project policy approval for Layer-2 distribution with attribution, the non-reproduction assertion, and `legal_review_status: not_assessed`.
- The importer now gates persistent writes on the explicit derived-data project policy, not on permission to redistribute the source document. The generated catalogue carries both fields separately.
- Attribution and standard entry/page/row references remain. No source PDF page images or extended document content are embedded in the Layer-2 catalogue.
- This is a project data-governance decision, not a legal opinion or a claim that the source standard/PDF is freely redistributable.

### Files updated

1. `layer1_intelligence/knowledge/sources/calligraphy/foundations/gf2001_2001_stroke_table.json`
2. `layer1_intelligence/knowledge/importers/import_gf2001_2001_stroke_types.py`
3. `layer1_intelligence/knowledge/importers/tests/test_import_gf2001_2001_stroke_types.py`
4. `layer1_intelligence/docs/dialogue_log.md`

Tests were updated to verify that source-document permission can remain unverified while an independently authored Layer-2 catalogue is written under the explicit project policy, and that writes remain blocked when that policy is absent or not approved. Runtime tests/importer execution are not claimed unless separately run. No Layer-2 output catalogue was generated in this documentation/code update. Changes target `research/three-layer-agi`; `master` remains untouched.


## 2026-12-31 — GF 0023—2020 hybrid extraction workflow

The user approved a text-first/OCR-fallback importer and a dedicated GitHub Actions workflow, with changes committed directly to the existing `research/three-layer-agi` branch from its latest HEAD. No new branch or pull request is intended; `master` remains untouched.

The importer uses Poppler text extraction first. If coverage is incomplete, it OCRs all PDF pages with Tesseract Simplified Chinese and English data, uses OCR only to fill missing UCS rows, and fails on text/OCR conflicts. OCR rows remain marked for visual review. The workflow validates the checked-in PDF, uploads diagnostics only, keeps the full review package in runner temporary storage, and never writes Layer 2. Source redistribution permission remains unverified.

Unit tests cover row parsing, OCR review marking, glyph/UCS mismatch and stroke-count mismatch. A successful real-PDF 8,105-row extraction and CI run must be recorded separately after Actions executes; synthetic tests are not evidence of real-PDF coverage.


## 2027-01-01 — Move character component registries and publish GF0014 candidate inventory

The user approved moving all five script-specific component registries from `taxonomy/supporting/script_catalogues/` into `taxonomy/character/work/script_catalogues/`, and placing the GF 0014—2009 514-entry component registry in that same character WORK subdirectory. The user separately approved publishing the GF0014-derived Layer-2 candidate representation with attribution under an explicit project policy while legal review remains unassessed.

### Approved implementation

- Moved only the five component-registry JSON files (Kaishu, Xingshu, Caoshu, Lishu and Zhuanshu) into `taxonomy/character/work/script_catalogues/{script}/`. Their existing IDs, versions, records and evidence were preserved.
- Stroke-realization records and exemplar character studies remain under `taxonomy/supporting/script_catalogues/{script}/`; the old directory was not moved wholesale.
- Added the GF0014 inventory at `taxonomy/character/work/script_catalogues/gf0014/gf0014_component_registry_v1.0.json`, generated by the new Layer-1 importer.
- Updated resolver/composer paths, script validators, CWSR schema reference comments and taxonomy documentation to the new locations.

### GF0014 inventory and safeguards

- 514 numbered candidate records across 441 groups: 484 Unicode forms and 30 IDS expressions.
- The source transcription contains 510 distinct glyph strings. Four strings repeat across separate sequence records: 丷 (6, 70), 丁 (80, 199), ⺈ (89, 295), and 𧘇 (226, 441). These rows remain distinct; no deduplication or identity merge is performed.
- All records remain `candidate_unverified_in_repository` with `review_required: true`. The importer validates inventory structure and IDs, not visual correctness.
- IDS forms are retained verbatim. No character decomposition is generated from example-character lists; no cross-script identity/allograph mapping or canonical concept promotion is inferred.
- The official source-document redistribution status remains unverified. The third-party transcription source's data license is not stated. The user-approved project policy requires attribution, records legal review as `not_assessed`, and does not claim MIT licensing or legal clearance. No source PDF images or extended document text are embedded in Layer 2.

The work targets `research/three-layer-agi`. `master` remains untouched. CI results are recorded separately after the branch workflow completes.


### CI validation record — 2027-01-01

- Commit `38328793b387567d0787d86258e576ae9b4b13d4` added an explicit CI step for the GF0014 importer.
- GitHub Actions run `53022274521`: the GF0014 candidate-registry dry-run and dedicated importer tests passed (8 tests); the CWSR schema/semantic validation tests passed (28 tests).
- The subsequent 107-test notation-authoring suite failed on two pre-existing branch issues: `test_no_GF0013_membership_is_verified_without_cleared_source` (expected 0, observed 4) and `test_uncleared_resource_files_are_not_bundled` (legacy GF source files remain in the branch tree). Both same failures were present on the parent branch commit before this GF0014/component-registry change (run `52974012615` at commit `3b10f8f0b563b726489118a9653461b08fc59c1f`). The full unittest suite was therefore skipped; the overall workflow is not green.
- The GF0014 importer test step is independently green, including comparison of the committed 514-record registry with deterministic importer output from the source package. No GF0013 data or unrelated source files were changed in this task.


## 2027-01-01 — Treat GF 0013—2009 as normative positive classification evidence

The user confirmed that GF 0013—2009 is the project's authoritative standard for modern common independent-character classification and approved aligning the tests with that evidence policy.

- Exact simplified-form membership in the standard's complete 256-character list is valid positive evidence for a verified 独体字 classification within the standard's scope.
- The four test glyphs 月、上、头、乡 are listed by the standard and must therefore be classified as `independent` with `evidence_status: verified`, `review_required: false`, and the canonical GF 0013 source-record reference.
- The GF 0013 knowledge record remains attributed to the issuing authorities. Its source-derived transcription and `redistribution_permission_not_verified` metadata are preserved; this test change does not assert that the official PDF or a full standard transcription is MIT-licensed.
- Removed GF 0013 from the test's list of forbidden legacy resources. GF 0023 and unrelated resources remain governed by their existing policies and were not changed.
- No classification fallback, compound evidence rule, source registry, Layer-2 taxonomy, or master-branch content was changed.

Changes on `research/three-layer-agi`:
- Updated the GF 0013 classification test to assert verified exact-glyph membership.
- Updated the knowledge-bundling test so GF 0013 is not incorrectly treated as a forbidden removed dataset.
- Full CI must be checked after these commits. The separate GF 0023 forbidden-resource assertion may still fail if that legacy transcription remains present; it was intentionally left unchanged and outside this approval.


## 2027-01-01 — Apply attributed-source retention policy to GF 0023—2020 transcription

The user approved aligning the GF0023 license-scope test with the same project policy applied to the GF0013 source-derived record: an authoritative standard may support research when the retained transcription is attributed and its source/rights status is explicit; it must not be mislabeled as MIT-licensed or treated as proof of redistribution permission.

### Repository-state reconciliation

A branch audit found that the 19-character transcription at `layer1_intelligence/knowledge/sources/calligraphy/foundations/character_stroke_sequences_gf0023_2020.json` is present (blob SHA `fcc11ee80e21822876d7cf892a1b18e8128f1794`), although the earlier removal log and source-registry metadata said it had been removed. The transcription is a curated 19-character subset, not the full 8,105-character standard. It contains five primary stroke-feature codes and does not encode complete subordinate stroke subtypes or brush-performance instructions.

### Implemented policy and tests

- Removed GF0023 from the test list that treats uncleared legacy resources as forbidden files.
- Added a dedicated test asserting that the retained transcription has the expected source identity, 19-record scope, explicit source-derived copyright notice, no asserted license, and matching source-registry rights metadata.
- Corrected GF0023 source-registry metadata to say the limited 19-character transcription is retained as an attributed research transcription, not a complete standard dataset.
- Preserved `license: not_asserted`, `redistribution_permission: not_verified`, and `legal_review_status: not_assessed`.
- Added an explicit project policy requiring attribution and forbidding any claim that the source-derived records are MIT-licensed. No official PDF pages, images, or extended standard text are embedded.
- The general loader test still verifies that non-MIT source records are not silently loaded into the MIT-only character corpus. This change does not relax that loader rule or change the source standard's rights status.

Changes are limited to the license-scope test, GF0023 source-registry metadata, and this dialogue log. Work remains on `research/three-layer-agi`; `master` is untouched. The full CI run must be checked after these commits; no passing result is implied by this log entry.


## 2027-01-01 — GF0023 source-derived transcription policy aligned with GF0013

The user approved aligning the GF0023 license-scope test with the same repository policy used for GF0013: authoritative standards may support attributed, scope-limited research evidence without being represented as MIT-licensed source data. Official-standard authority and redistribution permission remain separate questions.

### GF0023 policy and test changes

- The curated GF0023-2020 transcription remains present as a 19-character research subset, not as the complete 8,105-character standard.
- Its source identity, per-record source locators, source-derived status, attribution requirement, and unverified redistribution permission must remain explicit.
- The project does not assert a license for the source-derived records, does not reproduce the source PDF, and does not claim permission to redistribute the complete standard.
- The license-scope test now verifies these policy fields and record-level source attribution, rather than treating the presence of the limited transcription as a license violation.
- Removed the generated SQLite path from the test's static forbidden-file list: the full unittest suite can create that runtime database as a test side effect. The independent composer test continues to assert SQLite is disabled for default score composition; this change does not authorize SQLite as a canonical corpus.

### CI diagnosis and boundaries

The preceding CI run (53025549999, commit a98516325c80cbda72074dbe6b1ef6c6fcf0acdf) passed the GF0014 candidate registry validation and the CWSR schema/semantic tests, but the complete unittest suite failed only at test_uncleared_resource_files_are_not_bundled. The failure was caused by checking for a SQLite file that can be generated during test execution, not by the retained GF0023 transcription. The GF0023 transcription and its dataset metadata already agree that the retained subset has attributed-research status and no asserted source-derived license.

No source-derived data was relicensed, no PDF content was added, no GF0023 stroke data was enabled in the composer, and no master-branch changes or merge were made. Full CI must be rerun before claiming validation success.


## 2027-01-01 — Replace the incomplete GF 0023 subset with a full review-artifact pipeline

The user clarified that the 19-character GF 0023—2020 transcription is not an acceptable dataset. The target is the complete 8,105-character standard integrated against the canonical Layer-2 character corpus. The user explicitly selected **a review artifact before committing**, not automatic application or commit of enriched corpus data.

### Implemented on `research/three-layer-agi`

- Added `prepare_gf0023_character_corpus_review.py`. It validates a full 8,105-row extraction package, exact glyph/UCS identities, unique codepoints, sequence/count agreement, canonical index coverage, exact canonical record identities and unique matching glyph forms.
- The review builder creates deterministic per-shard delta files. Each proposed character-form claim includes the five primary feature codes, standard attribution, source-reference schema fields, PDF page/table locator, extraction method, review state and explicit limits. It does not overwrite existing corpus data; an identical existing claim is reported as already present, while a conflicting claim fails closed.
- Added focused tests for review generation, non-mutation of the canonical shard, OCR review marking, existing-claim detection and failure on identity/coverage errors.
- Updated the GF0023 Actions workflow: on relevant pushes to this branch it runs the full extraction and builds the corpus review artifact; manual dispatch still supports diagnostics-only or full extraction. The artifact is uploaded for review. The workflow has read-only repository contents permission and contains no commit/push step.
- Removed the obsolete 19-character transcription file and replaced the source-registry status with full-extraction/review-artifact-only pending human review.
- Replaced the license-scope test's 19-row assumptions with checks for the 8,105-character scope, absent local 19-row transcription and preserved source-rights disclosures.
- Updated importer documentation.

### Review and governance boundary

The review artifact is a proposed patch set, not a canonical corpus update. No character shard, index or manifest is modified by the new preview builder. No 8,105-row result is claimed until the real PDF extraction and exact corpus matching complete successfully in GitHub Actions. Human review of the artifact is required before a separate, explicitly approved application/commit step.

GF 0023 source-document redistribution permission remains unverified; no license is asserted for source-derived records and legal review remains unassessed. The five codes remain primary stroke-feature classes only. No detailed stroke subtypes or brush-performance attributes are inferred. `master` remains untouched.


## 2027-01-01 — GF 0023—2020 direct corpus integration on an isolated branch

The user approved replacing the separate review-artifact-then-apply sequence with an isolated integration workflow:

1. Create `integration/gf0023-corpus` from the current `research/three-layer-agi` HEAD.
2. Extract and structurally validate the complete 8,105-character GF 0023—2020 standard.
3. Match every source row to the exact canonical Unicode identity and glyph form.
4. Integrate source-attributed stroke-order claims directly into those forms on the temporary branch.
5. Update corpus source provenance and validate the full schema, shard, index and manifest contracts.
6. Run the complete regression suite and inspect the resulting diff/CI before any merge back to `research/three-layer-agi`.

### Contract and epistemic safeguards

- The existing character-form schema did not allow the review builder's proposed `stroke_order_claims` property. Add an explicit, strict schema definition for the complete claim structure; do not weaken `additionalProperties` or bypass canonical validation.
- Each claim is attached to the exact standardized glyph form and retains GF0023 source ID, PDF SHA-256, standard/table/page locator, extraction method and source-reference object.
- The five codes remain primary stroke-feature classes (横、竖、撇、点、折), not detailed subtype IDs or brush-performance instructions.
- All claims remain `pending_human_review`. OCR-derived rows additionally require visual verification. Automated structural extraction is not represented as expert review or visual verification.
- Record the GF0023 source in the corpus manifest with license `not_asserted`, redistribution permission `not_verified`, attribution required and legal review `not_assessed`. Do not relicense source-derived data as MIT.
- The character index should remain byte-for-byte unchanged if all 8,105 identities already exist; its full schema and cross-reference integrity must nevertheless be validated.
- Commit generated corpus shards and manifest only after schema/provenance/integrity checks and the full regression suite pass.
- Do not merge the temporary branch back to `research/three-layer-agi` without a separate explicit review/merge approval. Keep `master` untouched.


## 2027-01-02 — GF 0023—2020 PDF extraction: sample-first parser correction

The user approved testing representative pages before attempting the complete 8,105-entry extraction.

The previous parser grouped words until the UCS token, but the PDF places the stroke-code digits lower in the same table cell and sometimes across multiple baselines. The OCR fallback reused the same defective row assembler. The parser now pairs serial/UCS anchors, derives row intervals from adjacent anchors, and collects the exact glyph, count and stroke-code digits by cell geometry. Split count tokens and multi-baseline sequences are supported. Glyph/UCS and count/sequence checks remain strict; OCR rows still require visual review.

A bounded sample mode now extracts pages 9, 10, 11, 100, 300 and 580 only. A local prototype against the six-page Poppler diagnostics reconstructed 112 records (26, 26, 26, 14, 14 and 6), with exact glyph/UCS matches and stroke-count/sequence agreement. This is sample evidence only. The workflow is changed so pushes/default manual runs execute sample extraction only; full extraction and corpus integration require explicit manual integrate dispatch. No merge to research/three-layer-agi or master is authorized.


## 2027-01-02 — Promote GF0023 sample workflow to full extraction and isolated-branch integration

After the six-page representative sample passed, the user directed that the sample workflow be converted into the full workflow rather than requiring a separate manual dispatch. On pushes to `integration/gf0023-corpus` that match the workflow's existing path filter, the workflow now runs the complete 8,105-entry extraction, canonical corpus review-package build, application of source-attributed claims, corpus validation, regression tests and conditional commit on this isolated branch. Manual dispatch remains available for diagnostics, sample-only testing or full integration; its default is now full integration.

The full run uses the already sample-validated text extraction mode by default (manual dispatch can select hybrid or OCR). Workflow concurrency no longer cancels an active extraction. The job remains restricted to `integration/gf0023-corpus`, excludes bot-triggered reruns, and cannot push changes to `research/three-layer-agi` or `master`. The corpus commit step stages only canonical character shards and the corpus manifest, and runs only after extraction, review, apply and regression steps succeed.

This workflow change itself triggers the full run on this branch. The resulting Actions run and audit artifact must be inspected before claiming successful 8,105-entry extraction or integration. No merge to `research/three-layer-agi` or `master` is authorized.


## 2027-01-02 — GF0023 text-layer identity recovery; disable automatic OCR

The user directed that verified/exact PDF text must be used without OCR, and approved correcting the parser and workflow after the full run showed 7,906 of 8,105 unique records and zero successful OCR recoveries.

### Findings from failed run 53199620113

- The text-layer extraction produced 7,906 unique records; 199 were missing.
- OCR was triggered automatically because the text-layer count was below 8,105, but it recovered zero records. The extraction then failed before review-package generation or corpus mutation.
- Many row errors were glyph/UCS mismatches: Poppler's PDF font ToUnicode mapping emitted unrelated BMP text (examples included 语、阅、画) at the glyph cell while the same row exposed a distinct UCS codepoint field.
- The previous workflow installed and invoked Tesseract even though the user had already established that the PDF pages were visually verified. This was unnecessary and did not repair the encoding issue.
 
### Approved correction being implemented

- Treat the explicit UCS column in each PDF row as the canonical character identity.
- If the positioned glyph text agrees with the UCS value, retain the direct match. If the PDF text mapping disagrees, use the UCS value to reconstruct the character while retaining the located CJK word only as a geometric anchor for the count/sequence fields.
- Keep stroke-count versus sequence-length validation strict. A missing glyph-cell anchor remains a row error; no guessed sequence or row is accepted.
- Make text-layer extraction the default and remove hybrid automatic OCR. OCR remains available only as an explicit manual mode and only when the text-layer unique identity count is incomplete.
- Install Tesseract only for an explicitly dispatched OCR run. Normal push-triggered extraction installs Poppler only.
- Preserve the extraction diagnostics and require all 8,105 unique identities before corpus review/application. No OCR-derived or unverified data is silently promoted.

This work is confined to `integration/gf0023-corpus`. The canonical corpus is not modified by the parser/workflow change itself. The next full CI run must confirm the 8,105-row result before any corpus integration. `research/three-layer-agi` and `master` remain untouched; no merge is authorized.


## 2027-01-02 — Corpus-first selective CHISE-IDS and CJKVI-IDS retrieval

The user approved integrating CHISE-IDS and CJKVI-IDS as supplementary exact-character IDS sources. This is a selective authoring/retrieval path, not a bulk corpus import.

- The composer checks the canonical Layer-2 character corpus index first. If the exact Unicode character record exists, it takes precedence and external IDS retrieval is skipped even when optional decomposition knowledge is incomplete.
- Only when the exact canonical character record is absent may the composer query CHISE-IDS and CJKVI `ids.txt`. Retrieval is exact-glyph, transient and on demand; the complete datasets and raw source rows are not bundled or persisted.
- Parseable IDS is represented as candidate component elements in the authored score. The score retains source IDs, pinned upstream revision, source URL, line/column locator, declared license, lineage group and expression hash. Raw IDS strings are not copied into the score's source-record metadata.
- CHISE-IDS is GPL-2.0-or-later. CJKVI `ids.txt` follows CHISE terms and is CHISE-derived. Their agreement is one lineage, not independent corroboration. File-specific terms remain explicit; neither source is relicensed as MIT.
- IDS structure does not establish etymology, calligraphic component membership, stroke ownership, stroke order or character-form classification. All retrieved structures remain candidates and require review.
- The general permissive-source corpus importer continues to exclude CHISE/CJKVI; this runtime authoring adapter does not alter the canonical corpus or import either dataset.
- The Li Bai-specific IDS snapshot remains excluded from generic fallback.

Implementation target: `research/three-layer-agi`. Validation must cover canonical precedence, fallback only on canonical absence, transient retrieval, source-lineage handling, candidate status, duplicate glyph occurrences, and fail-closed behavior when the canonical corpus index is unavailable. No changes to `master`.


## 2027-01-02 — Correct IDS retrieval test TSV fixture

The user approved continuing the repair of the failing `test_retrieval_is_cached_but_each_occurrence_gets_its_own_tree` test on `research/three-layer-agi`.

- The test's mocked CHISE/CJKVI response encoded tab and newline delimiters as literal backslash sequences, so the TSV parser could not split the row and no component trees were attached.
- Corrected the fixture to return a valid TSV row with actual tab/newline escape sequences (`\t` and `\n` in Python source). The production parser and retrieval behavior were left unchanged.
- Retained the regression assertions: two occurrences of the same glyph each receive their own component tree, while remote source retrieval is cached once per source URL.
- The neighboring single-occurrence test retains its valid TSV fixture. No corpus data, source policy, or production code was changed.
- CI must confirm the targeted regression and full workflow before this repair is considered validated. All changes remain on `research/three-layer-agi`; `master` is not modified or merged.


## 2027-01-02 — Li Bai CWSR v1.2.2 canonical-corpus-first regeneration preparation

The user approved continuing regeneration of the Li Bai 《静夜思》 Kaishu score instance using the general composer.

- Updated character_knowledge_resolver.py to query the canonical Layer-2 character corpus by exact Unicode identity before inspecting Layer-1 character-specific stroke-sequence records. It resolves the corpus index entry to its shard and verifies the exact cwsr.character.U+XXXX entity ID.
- The resolver distinguishes a valid-index not_found result from canonical_corpus_unavailable (missing/invalid index, invalid shard reference, missing shard, or index/shard inconsistency). It does not treat corpus unavailability as evidence that a glyph is absent.
- Each score occurrence now retains a compact information.attributes.canonical_layer2_character reference containing canonical entity identity, Unicode, source-supported identity status, corpus epistemic status, record path, identity source references, and candidate decomposition IDs/status/source references/limitations. The IDS tree/raw expression is not copied into this identity pointer.
- Existing license-cleared Layer-1 stroke-sequence claims remain a separate enrichment track; they do not redefine canonical identity. The selective CHISE/CJKVI fallback continues to run only for glyphs absent from the canonical corpus and remains fail-closed when the corpus index is unavailable.
- Added tests for exact Unicode lookup, not_found versus unavailable status, index/shard entity mismatch, and retention of canonical identity metadata on actual score occurrences. Existing checks continue to prohibit promotion of candidate IDS data or use of removed stroke sources.
- Retargeted the active ordinary-text Li Bai request to score ID cwsr-libai-jingyesi-kaishu-v1-2-2 and Score Version 1.2.2-draft; retained the poem text unchanged. Updated request evidence rules to require canonical Layer-2 identity first and prohibit use of pending/unreviewed GF 0023-derived claims.
- Important generation gate: the canonical corpus is identity/decomposition knowledge, not a reviewed source of Kaishu stroke plans. The current GF 0023-derived claims are pending human review and redistribution permission is not verified; removed Hanzi Writer geometry data are not restored. The composer must continue to fail closed if any poem character lacks a determinate, permitted stroke plan. No stroke sequence is to be invented merely to force score publication.
- Validation is pending the next Calligraphy test suite run. A score instance has not yet been generated or published. Changes remain on research/three-layer-agi; master is untouched and no merge is performed.


## 2027-01-02 — Reuse existing canonical Layer-2 character instances in Li Bai score preparation

Further audit found 17 reusable cwsr.character records under layer2_notation/notation_instance/instances/characters/, covering all 17 unique glyphs in 《静夜思》. These are Layer-2 character records, not score occurrences or the archived Li Bai score fixtures.

- The records are script-scoped to Kaishu and preserve source provenance for the MIT-selected CJK Decomposition Data snapshot. Their epistemic status is candidate; their decompositions are structure-only candidates and explicitly do not assert calligraphic component membership, stroke order, stroke sequence, or brush execution.
- Updated the resolver to load the matching canonical Layer-2 cwsr.character instance for each exact glyph and retain its record ID, schema version, script profile, source references, candidate decomposition IDs/status/limitations, and candidate component tokens in the score occurrence metadata. It does not copy raw expressions or promote candidate components.
- Expanded regression coverage so all 17 unique poem glyphs must resolve both in the indexed character corpus and in the matching reusable Kaishu character instance. Tests also assert the existing character instances do not contain stroke plans.
- Repository audit found the notation_instance README documents the command python -m layer2_notation.notation_instance.import_character_instances, but that module is absent from the current branch directory. The 17 generated character JSON records are present and usable; regeneration of that importer is a separate reproducibility gap and has not been silently assumed to exist.
- The reusable character records therefore provide identity and candidate structure only. The composer still requires a determinate, source-cleared stroke plan or exact source-supported segmentation for every score occurrence. No such stroke plan is supplied by these 17 records. GF 0023 claims remain pending review and the removed Hanzi Writer dataset is unavailable under current clearance policy. Generation must fail closed until permitted stroke evidence or explicit human-authored stroke plans are supplied.
- CI validation is pending. No score instance has been generated or published. Changes remain on research/three-layer-agi; master remains untouched.


## 2027-01-02 — Canonical character-instance precedence in selective IDS fallback

- Extended the selective CHISE/CJKVI adapter so a script-matching reusable Layer-2 cwsr.character instance also blocks remote IDS fallback, even if the broad indexed character corpus has no entry. Remote IDS is now queried only when both canonical Layer-2 sources are absent.
- The adapter records canonical corpus and canonical character-instance hit/miss counts separately and preserves any richer decomposition provenance already attached by the character resolver rather than overwriting it with a minimal pointer.
- Added a regression test where the corpus index misses but an exact Kaishu Layer-2 character instance exists; no external source is queried, and existing candidate decomposition metadata remains intact.
- The current 17 Li Bai glyph records are present as candidate-only character instances. They do not supply stroke plans. The score generation gate remains intentionally closed until every character has a determinate, permitted stroke sequence or exact source-supported segmentation.
- CI validation for the latest commit is pending. No score output has been generated or committed; master remains untouched.
