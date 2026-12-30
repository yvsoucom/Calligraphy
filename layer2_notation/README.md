Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Layer 2 — Notation

Layer 2 contains notation-system definitions, authored notation instances, and formally registered notation releases. It is the human-readable and machine-readable interchange layer between Layer-1 intelligence and Layer-3 interpretation.

## Three subdirectories

- `notation_system/` — abstract notation systems: symbols, vocabulary, grammar, structural rules, constraints, schemas, taxonomy and validation. CWSR v1.2.2 is the active score schema; v1.2.1 remains available for historical validation.
- `notation_instance/` — concrete notation instances and scenario fixtures. Superseded or unverified instance artifacts, including the former Li Bai 《静夜思》 experiments, are retained under its `legacy/` directory.
- `registered_notation/` — formally registered, reviewed and released versions of notation systems. A registered release is an immutable/versioned adoption record, distinct from an editable working specification and from a score authored with that specification.

## Current notation-instance organization

```text
notation_instance/
├── instances/
│   ├── yan_zhenqing_yan_family_temple_stele_opening_excerpt_v1.2.1.json
├── performance_scenarios/
└── legacy/
    ├── cwsr_v1_2_0_scenarios/
    ├── exemplar_scores_draft_v0.1.0/
    ├── obsolete_score_drafts/
    └── shu_dao_score/
```

## JSON-native representation

Layer 2 uses JSON Schema contracts plus versioned JSON taxonomy manifests/partitions and JSON notation instances as its canonical interchange representation. Taxonomies contain reusable semantic concepts, not one entry per character. Character records are the single primary knowledge entry points: they contain glyph forms and language profiles, optional per-form independent/compound structural classification and recursive decomposition, and references to reusable component records and calligraphic notation records. Component records contain their own glyph forms. These JSON instances are validated by the schemas. Source acquisition, source/document identity, rights, claims, evidence payloads and review decisions remain Layer-1 responsibilities; Layer-2 records link to them through stable references.

## Source references and provenance

Layer 2 does not maintain duplicated per-instance reference-image folders. Original source images, manuscripts, rubbings, acquisition records and rights metadata belong in Layer 1's shared knowledge/reference corpus. A Layer-2 score instance links to those sources through provenance metadata (stable source ID, role, repository-relative path or public URL, rights/license, retrieval date, and checksum when available).

## Lifecycle

1. Layer 1 researches and develops notation-system specifications and maintains source evidence.
2. The working specification is maintained in `notation_system/`.
3. Concrete works are authored as notation instances in `notation_instance/instances/`, each identifying the notation-system version and relevant Layer-1 source records.
4. A reviewed and validated specification may be registered in `registered_notation/`. Registration must not silently rewrite existing notation instances.
5. Layer 3 interprets a notation instance using its declared system version and relevant implementation knowledge.

CWSR v1.2.2 is the active authoring target. The semantic validator and PDF dispatcher retain v1.2.1 historical compatibility. v1.2.0 is historical input only. The repository's `master` branch remains the untouched baseline; this consolidation is confined to `research/three-layer-agi`.


### CWSR v1.2.2 runtime

New scores are authored against `cwsr-score-v1.2.2.schema.json`. The local
schema loader resolves its modular references offline. Historical v1.2.1
scores remain supported by the semantic validator and version-specific PDF
renderer.


## Canonical character corpus

The reusable CJK character corpus is a Layer-2 resource at `character_corpus/`, separate from the notation-system taxonomy. The taxonomy's `taxonomy/character/{work,rhythm,performance}/` directories contain character-level semantic concepts, not individual character entities.

The corpus package contains curated `entities/` and `components/` areas, `indexes/index.json`, generated `shards/`, and `manifests/corpus_manifest.json`. Generated complete character records live only in shards; entity records are not duplicated. Index file paths are relative to the corpus root. Layer-1 source acquisition and generation remain in `layer1_intelligence/knowledge/importers/import_cjk_character_corpus.py`.
