# Layer 1 and Layer 2 Outdated-File Audit — 2026-12-23

**Repository:** `yvsoucom/Calligraphy`  
**Branch:** `research/three-layer-agi`  
**Scope:** Recursive tree inventory of all files under `layer1_intelligence/` and `layer2_notation/` (316 files at audit baseline).  
**CI baseline:** GitHub Actions run [#1285](https://github.com/yvsoucom/Calligraphy/actions/runs/51188309478), commit `f0a1fe1bae42dca0a625ddcb732d973b7f43ad33`, passed.

## 1. Audit result

The inventory does not justify deleting all old files. It identifies four different classes that must not be conflated:

1. **Current normative/active files** — used by CWSR v1.2.1 authoring, validation, taxonomy loading, evidence retrieval and rendering.
2. **Historical research and regression evidence** — older decisions, drafts, scores, source snapshots and tests that remain useful for traceability.
3. **Compatibility shims / legacy production paths** — old import paths and renderers that still have explicit consumers; remove or relocate only after a dependency scan and regression migration.
4. **Misplaced or stale documentation/assets** — files whose location or documentation makes historical resources look active, or whose descriptions no longer match the implementation.

The audit corrected documentation and status labels where the evidence was clear. It did **not** delete or move source data, scores, images, schemas, taxonomies or compatibility modules. The current legacy consumers have not yet been completely isolated, so mass relocation would be unsafe.

## 2. Layer 1 classification

### 2.1 Keep as active

- `layer1_intelligence/notation_authoring/general_cwsr_composer.py` — generic CWSR v1.2.1 composer; not poem-specific.
- `character_knowledge_resolver.py` and `hierarchical_knowledge_analysis.py` — knowledge resolution and hierarchical analysis planning.
- `notation_authoring/tests/` — current authoring tests.
- `notation_authoring/rendering/pdf/cwsr_score_renderer_v1_2_1.py` — canonical v1.2.1 PDF compiler.
- `notation_authoring/rendering/pdf/cwsr_score_renderer.py` — schema-version dispatcher; its pre-v1.2.1 fallback still contains historical rendering logic and reads the old symbol registry.
- `notation_authoring/rendering/pdf/legacy/cwsr_score_renderer_v1.py` — archived v1.0.0 renderer, imported by the public schema dispatcher and its dedicated historical regression test.
- `knowledge/sources/calligraphy/` — shared source witnesses, work/calligrapher records, rights and provenance metadata.
- `knowledge/sources/calligraphy/foundations/` and relevant source-backed knowledge records — reusable source data; preserve evidence and source identity.
- `notation_system_develop/` — notation-system research, source verification, claim-level knowledge and proposal workflow. This is Layer-1 notation-system engineering, not Layer-2 score-instance storage.
- `learning/` — RSL feedback and curriculum integration; not superseded by the CWSR v1.2.1 score change.
- `dialogue/` and `docs/dialogue_log.md` — research history and structured dialogue persistence.

### 2.2 Correctly archived; retain

- `notation_authoring/legacy/` — v1.0.0 candidate builder, old Shu Dao authoring, raw-score extraction and old score utilities.
- `notation_authoring/rendering/pdf/legacy_symbolic/` — old symbolic PDF implementation.
- `notation_authoring/rendering/svg/symbol_score_renderer.py` — legacy symbolic-score renderer.
- `knowledge/records/studies/` — AI-led study records. Their own status labels correctly describe them as preliminary research, not expert-certified knowledge.
- Dated `docs/research_decisions/` and other dated audit records — retain as historical decision evidence, not current normative specifications.

### 2.3 Compatibility shims; candidate for later removal

These files are tiny re-exports, not independent active implementations:

- `notation_authoring/score_json/` → `notation_authoring/legacy/score_json/`.
- `notation_system_develop/score_symbolic/` → `notation_authoring/rendering/pdf/legacy_symbolic/`.
- `layer1_intelligence/agents/gen_score_agent.py` → Layer-3 legacy realization adapter.

**Recommendation:** keep temporarily. Remove only after a repository-wide import/path scan confirms no tests, scripts, user workflows or external callers rely on the old import names. Their README descriptions should continue to call them compatibility paths.

### 2.4 Poem-specific fixture generator

`notation_authoring/libai_jingyesi_v1_2_1_scenarios.py` and the three Li Bai text requests are example/regression fixtures, not the general authoring engine. Keep them as bounded test material. Do not expand the poem-specific module into a production composer for arbitrary works.

### 2.5 Knowledge assets needing metadata follow-up

- `knowledge/reference_data/934675221.jpg` has an opaque numeric filename. The tree inventory alone does not establish its subject, source, rights, or whether it is still referenced. **Do not delete it.** Locate its source metadata/consumer and either rename with provenance or retain with a manifest entry.
- The Kaishu beginner knowledge package is a first structured foundation and is not automatically obsolete because newer CWSR taxonomy exists. Validate its source links and status before any migration.
- Calligrapher/work records without local images (including Tian Yingzhang metadata) are intentional metadata-only records unless a work-specific acquisition record says otherwise.

## 3. Layer 2 classification

### 3.1 Current normative contract and active instances; keep

- `notation_system/schemas/cwsr-score-v1.2.1.schema.json` — active canonical score schema.
- `schemas/cwsr-domain-taxonomy.schema.json` and `schemas/cwsr-character-notation-record.schema.json` — separate active shared contracts.
- `notation_system/taxonomy/taxonomy_manifest.json` and manifest-declared WORK/RHYTHM/PERFORMANCE partitions — current taxonomy entry point and domain contents.
- `notation_system/validation/` — active taxonomy loading, score semantic validation, character-record validation and conformance tests.
- `notation_instance/instances/libai_jingyesi_v1.2.1_scenarios/` — current v1.2.1 regression instances.
- `registered_notation/README.md` — intentionally empty registration placeholder; no formal release is registered yet.

### 3.2 Correctly archived historical instances; retain

- `notation_instance/legacy/cwsr_v1_2_0_scenarios/` — historical v1.2.0 JSON/PDF fixtures.
- `legacy/exemplar_scores_draft_v0.1.0/` — unreviewed five-script exemplar drafts; useful research candidates, not approved notation instances.
- `legacy/obsolete_score_drafts/` — v0.8.0 scores and v1.0.0 migration drafts.
- `legacy/shu_dao_score/` — historical Shu Dao score set; preserve its original data and output provenance.

Some legacy Shu Dao SVG paths point to identical Git blobs. This suggests duplicate generated assets, but path references and provenance must be checked before de-duplication. Do not delete them solely because their blob hashes match.

### 3.3 Historical 0.3.0 performance scenario family; location needs future cleanup

`notation_instance/legacy/performance_scenarios_v0.3.0_draft/` now contains three archived synthetic examples with a separate `notation_domains` root and `cwsr_example_version: 0.3.0-draft`. Their schema is already under `notation_system/schemas/legacy/cwsr-performance-example-0.3.0.schema.json`; the complete unittest suite retains `tests/test_cwsr_performance_scenarios.py` as a historical regression test.

These are not current CWSR v1.2.1 score instances. The README now labels them historical and documents the archived schema path.

**Completed in follow-up:** moved the directory to `notation_instance/legacy/performance_scenarios_v0.3.0_draft/`, updated the focused regression test and all active directory guides, and preserved all three JSON fixture contents unchanged.

### 3.4 Legacy production resources still in active-looking paths; do not move yet

- `notation_system/notation.json` and `notation-v1.0.0.json` — old notation manifests.
- `taxonomy/taxonomy.json` and `taxonomy/symbols.json` — former flat taxonomy and standalone symbol registry.
- `grammars/cwsr_calligraphy_score_grammar_v0.5.json` and `legends/cwsr_calligraphy_symbol_legend_v0.5.json` — older grammar/legend.
- `migration/legacy_id_mapping_v0.1.json` — temporary migration evidence, not a runtime alias table.
- `taxonomy/*_registry_*.json`, exemplar-study files and `five_script_exemplar_annotation_batch_01.json` — script-specific supporting catalogues; classify individually, not as the canonical modular taxonomy.

The old `cwsr_score_renderer.py` fallback still reads `taxonomy/symbols.json` for pre-v1.2.1 inputs, and legacy regression tests cover older score fixtures. The v1.2.1 compiler dispatches to its dedicated path and does not use that registry.

**Remaining recommendation:** extract the pre-v1.0.0 rendering fallback and its registry helpers from the public dispatcher into a separate legacy module, then scan all Python imports, JSON manifest paths, tests, CI, scripts and documentation. Only after that can the old flat manifest/taxonomy/grammar/legend and migration worksheet be moved into a documented `notation_system/legacy/` archive. The script-specific catalogues may instead belong in Layer-1 knowledge if their role is evidence/character knowledge rather than notation-system definitions; decide file by file.

### 3.5 Historical ontology and schema documents

The ontology directory contains valuable design history, but several documents still described the pre-v1.2.1 0.7.0 / 0.2.0-draft / 0.3.0-draft schema families as current.

- Added `notation_system/ontology/README.md` to distinguish current normative implementation files, historical research documents and pending legacy production resources.
- Marked `CWSR_UNIFIED_SCORE_SCHEMA_MIGRATION_MAP.md`, `CWSR_UNIFIED_SCORE_SCHEMA_REVIEW.md` and `CWSR_SCHEMA_DESIGN_REVIEW.md` as historical/superseded.
- Kept legacy-ID, symbol classification and taxonomy baseline audits as migration/research evidence. Proposed mappings in those files are not approved runtime contracts.

## 4. Documentation corrections committed during this audit

- `layer1_intelligence/notation_authoring/README.md` — corrected renderer module path, single recursive multi-row layout, and fixture-generator command.
- `layer1_intelligence/notation_authoring/rendering/pdf/README.md` — corrected v1.2.1 layout description, composer invocation and test filename.
- `layer1_intelligence/notation_authoring/rendering/pdf/cwsr_score_renderer.py` — corrected public module/function docstrings to describe schema dispatch and the v1.2.1 single-view layout.
- `layer1_intelligence/docs/human_score_presentation_audit_2026-12-22.md` — labelled the earlier three-view layout as historical and superseded.
- `layer1_intelligence/docs/cwsr_v12_pdf_renderer_implementation_2026-12-22.md` — labelled the earlier three-view/one-character-per-row implementation as historical.
- `layer1_intelligence/docs/cwsr_v1_2_1_hierarchical_authoring_audit_2026-12-22.md` — updated validation status to record CI run #1285.
- `layer2_notation/notation_instance/legacy/performance_scenarios_v0.3.0_draft/README.md` — retained the historical schema and provenance explanation at the new archive location.
- `layer2_notation/notation_system/ontology/` — added an index README and marked three pre-v1.2.1 schema design documents as historical.

## 5. Controlled archive migrations

The initial audit made no destructive changes. The subsequent bounded migration moved only two historical resources after preserving their contents and updating consumers:
- the three 0.3.0-draft performance fixtures and README now live under `notation_instance/legacy/performance_scenarios_v0.3.0_draft/`; their focused regression test points to the archived path;
- the v1.0.0 PDF renderer now lives under `notation_authoring/rendering/pdf/legacy/`, and the public dispatcher imports it from that package.

No source evidence, active v1.2.1 score, taxonomy, schema or compatibility shim was deleted. The pre-v1.0.0 renderer fallback remains in the dispatcher pending a separate extraction. Ambiguous image assets remain pending provenance review.

## 6. Follow-up work

1. **Completed:** move the 0.3.0 performance scenario family under the Layer-2 legacy archive and update its regression test path.
2. **Partially completed:** move the v1.0.0 PDF renderer into an explicit Layer-1 legacy package; the pre-v1.0.0 compatibility renderer remains in the dispatcher and needs extraction.
3. Run a repository-wide import/path scan for old flat registry, manifest, grammar, legend and schema references.
4. Move old notation manifests and flat taxonomy resources into `notation_system/legacy/` only after that scan passes.
5. Classify each script-specific component/realization/exemplar catalogue as Layer-1 evidence or Layer-2 notation-system vocabulary.
6. Resolve provenance for `knowledge/reference_data/934675221.jpg`.
7. Remove compatibility re-exports only after confirming no supported caller depends on them.
8. Re-run schema, semantic, authoring, renderer, complete unit and PDF artifact checks after each migration batch.

**Validation boundary:** CI run #1285 passed for the earlier v1.2.1 implementation baseline. The final migration/test-import correction commit `ae19baa213e58bcb49b3d0537ea1d939eeb10a9b` passed GitHub Actions run #1336 (`51210761954`): schema/semantic conformance, scenario generation, both PDF compilation steps, artifact upload and the complete unittest suite all succeeded.

**Branch boundary:** all changes remain on `research/three-layer-agi`; `master` is unchanged.


## Follow-up implementation — 2026-12-23

- Archived the three CWSR 0.3.0-draft performance scenario JSON files and their README under `layer2_notation/notation_instance/legacy/performance_scenarios_v0.3.0_draft/`. The JSON contents were copied unchanged; the original active-looking paths have been removed after the archived copies and test path were verified.
- Updated `tests/test_cwsr_performance_scenarios.py` to read the archived fixtures. The focused test remains in the main test suite so its historical schema/reference/time-model regression coverage continues to run.
- Updated Layer-2 root, notation-instance and legacy archive documentation. The 0.3.0-draft family is no longer presented as an active instance directory.
- Moved the CWSR v1.0.0 renderer module to `layer1_intelligence/notation_authoring/rendering/pdf/legacy/cwsr_score_renderer_v1.py`, added a legacy package README, and updated the public dispatcher and `tests/test_cwsr_v1_authoring_renderer.py` to import the archived renderer from that package.
- The pre-v1.0.0 renderer is still embedded in `cwsr_score_renderer.py` and still reads the historical standalone symbol registry. It was deliberately not split in this change because its normalization, font and registry helpers are coupled to that path. This is a remaining extraction task, not a completed isolation.
- `tests/test_cwsr_score_renderer.py` remains as regression coverage for the public dispatcher and legacy inputs; `tests/test_cwsr_v1_2_1_pdf_renderer.py` remains the dedicated current v1.2.1 renderer suite.


## 5. Follow-up: taxonomy symbol registry archival (2026-12-23)

The earlier Section 3.4 note that the standalone symbol registry should not yet be moved is superseded by a targeted compatibility migration.

- The original v0.4.0 registry was preserved unchanged at `layer2_notation/notation_system/taxonomy/legacy/cwsr-symbol-registry-v0.4.0.json`.
- The legacy PDF dispatcher and legacy score-symbol utility now reference the archived path. Historical notation/taxonomy metadata pointers were updated.
- The active CWSR v1.2.1 taxonomy schema treats `symbol` as an optional concept-owned display glyph. The active modular loader and v1.2.1 renderer do not load the archived registry.
- The coverage review found 43 embedded glyph-bearing concepts across 187 taxonomy concepts. The other concepts are not assigned arbitrary glyphs; typed values, relations, measurements, descriptions and evidence are more appropriate for many of them. Legacy scope delimiters and epistemic/verification marks remain score-grammar/status concerns, not taxonomy concepts.
- The archived registry remains required for pre-v1.2.1 compatibility until those consumers and historical score reproduction requirements are retired.

This follow-up does not assert that CI has passed. The complete workflow must be checked after the migration commits.


**Follow-up detail:** The historical registry pointers now identify archive version 0.4.0; the migration map preserves the original path as provenance, and the legacy Lishu fixture points to the archive. Per-score historical version pins were not rewritten.
