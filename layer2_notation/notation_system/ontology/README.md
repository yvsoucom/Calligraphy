# CWSR Notation-System Documentation and Lifecycle

**Active score contract:** CWSR v1.2.1  
**Active schema:** `schemas/cwsr-score-v1.2.1.schema.json`  
**Active taxonomy entry point:** `taxonomy/taxonomy_manifest.json`  
**Branch:** `research/three-layer-agi`

## Normative implementation sources

Use these files for current implementation, validation and authoring:

- `../schemas/cwsr-score-v1.2.1.schema.json` — canonical hierarchical score contract.
- `../schemas/cwsr-domain-taxonomy.schema.json` — modular domain-taxonomy contract.
- `../schemas/cwsr-character-notation-record.schema.json` — separate character-notation-record contract.
- `../taxonomy/taxonomy_manifest.json` and its WORK/RHYTHM/PERFORMANCE manifests — authoritative taxonomy file set.
- `../validation/score_semantic_validator.py` and `../validation/taxonomy_loader.py` — active semantic validation and taxonomy loading.
- `../README.md` — current notation-system implementation overview.

The three domains are peers. WORK contains the work hierarchy and script profiles; RHYTHM and PERFORMANCE are separate semantic domains. The score hierarchy is whole work → page → line → character → optional stroke. The Layer-1 composer authors instances; Layer-1 PDF rendering presents the notation; Layer 3 performs physical realization.

## Historical research documents

Documents in this directory are design records, audits, proposals and migration notes. They are not automatically normative just because they are stored beside the active implementation.

In particular:

- `CWSR_UNIFIED_SCORE_SCHEMA_MIGRATION_MAP.md` — historical proposal based on the pre-v1.2.1 0.7.0 contract.
- `CWSR_UNIFIED_SCORE_SCHEMA_REVIEW.md` — historical comparison of the former score and performance-example schema families.
- `CWSR_SCHEMA_DESIGN_REVIEW.md` — historical review of 0.2.0/0.3.0-draft scenario design.
- `CWSR_LEGACY_ID_AND_CONSUMER_MIGRATION_AUDIT.md` — consumer inventory and legacy-ID migration worksheet; use it as an audit record, not as a runtime contract.
- `CWSR_THREE_DOMAIN_TAXONOMY_BASELINE_AUDIT.md`, symbol classification/inventory documents, and other dated reviews — historical evidence for taxonomy evolution. Proposed mappings or concept classifications in them are not approved merely by appearing in an audit.

Each historical document should retain its original analysis. Its status header must identify whether it is superseded, still an open migration audit, or a non-normative proposal.

## Legacy production resources still awaiting coordinated isolation

The following older resources remain in their former locations pending a complete consumer and regression audit:

- `../notation.json` and `../notation-v1.0.0.json` — earlier notation manifests.
- `../taxonomy/taxonomy.json` and `../taxonomy/symbols.json` — former flat taxonomy and standalone symbol registry.
- `../grammars/cwsr_calligraphy_score_grammar_v0.5.json` and `../legends/cwsr_calligraphy_symbol_legend_v0.5.json` — earlier grammar/legend resources.
- `../taxonomy/*_registry_*.json` and exemplar-study batches — script-specific supporting catalogues. These must be classified individually; they are not automatically obsolete and must not be confused with the modular WORK/RHYTHM/PERFORMANCE taxonomy.
- `../migration/legacy_id_mapping_v0.1.json` — migration evidence only; never load it as a runtime alias resolver.

The pre-v1.2.1 PDF renderer still contains a historical rendering path that reads `taxonomy/symbols.json`, and the legacy renderer regression tests exercise pre-v1.0.0 fixtures. Therefore, do not move or delete the old registry, grammar, legend or fixtures until the legacy renderer/test path is isolated and all consumers are accounted for. New v1.2.1 authoring and rendering must not depend on those resources.

## Archive and deletion policy

1. Preserve historical source data, rights/provenance and Git history.
2. Move superseded implementation assets to a clearly documented legacy archive only after code, tests, CI, tools and documentation no longer depend on their old paths.
3. Keep historical research decisions and migration evidence unless they contain redundant generated output or have been explicitly superseded and indexed elsewhere.
4. Delete only after confirming the file is reproducible, its provenance is retained, and no active or historical regression workflow needs it.
5. Do not infer that a file is obsolete solely from its date, version suffix, or the fact that a newer schema exists.

