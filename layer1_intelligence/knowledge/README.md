# Layer-1 knowledge — JSON-native, license-aware corpus

Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

## Canonical representation

The Calligraphy/UNH knowledge architecture is JSON-native.

- **Layer 1** owns source/document identity, rights and license metadata, claims, evidence, research activity, trust assessments, review decisions, import provenance and revision history.
- **Layer 2** owns reusable JSON Schemas, notation taxonomies, canonical character ontology records and notation instances. A canonical character identity/glyph/decomposition record is distinct from a character occurrence in an authored score.
- **Layer 3** owns executable interpretation, geometry, trajectories, simulation and rendering.

JSON Schema defines the contracts; JSON instances carry the records; taxonomy JSON carries reusable concepts. SQLite is not the source of truth. The historical SQLite schema code and schema-v6 table map remain as migration documentation, but the tracked database binary has been removed from this branch. The composer does not consult SQLite unless a caller explicitly supplies a legacy cache path.

## Resource license policy

This branch currently uses a strict MIT-only default for bundled third-party data:

1. Project-authored code, schemas, taxonomies and prose are MIT.
2. Third-party data are eligible for automatic inclusion in an MIT score only when the exact data license is explicitly MIT, CC0 or Public Domain and the source/version is recorded.
3. CC BY, Taiwan OGDL, APL, GPL/LGPL, CC BY-SA, non-commercial-only, custom, mixed, unknown or uncleared terms are not silently treated as MIT. Some permissive licenses may coexist with MIT code under separate notices; that requires an explicit multi-license decision and is not automatic.
4. Bibliographic metadata, source URLs, license descriptions and source-lineage assessments may remain when the underlying dataset or document is not copied.
5. A public webpage, government standard, museum image or downloadable file is not automatically free to redistribute. Rights are assessed at the exact asset/file level.

See root `LICENSE_AUDIT.md` for the 2026-12-29 removals, retained resources and rationale.

## Current retained knowledge

- `sources/calligraphy/source_registry/sources.json` and `source_registry/decomposition_datasets.json` are bibliographic/rights metadata only. They do not bundle the referenced third-party datasets.
- `sources/calligraphy/foundations/character_decomposition_cjk_decomp_mit_2026.json` is a small, explicitly MIT-selected CJK pictorial-decomposition snapshot. Records remain `SOURCED_CANDIDATE` and require exact-glyph review; they do not establish etymology, calligraphic component membership, stroke ownership or brush execution.
- `sources/calligraphy/foundations/standard_stroke_knowledge.json` is project-authored general knowledge synthesis with source references. It is not a copied per-character stroke-order dataset.
- `records/character_knowledge/libai_jingyesi_v1.0.0.json` contains project-authored concise paraphrases and bibliographic references; the underlying dictionary and commentary sources have not been relicensed as MIT. No long verbatim source text is included.
- `records/character_structure/character_decomposition_source_assessment_2026-12-28.json` is project-authored source-trust and lineage analysis, not a redistribution of the referenced IDS datasets.
- `sources/calligraphy/reviewed/kaishu_component_stroke_evidence_v1.json` now retains source metadata and limited project-authored analytical findings only. Exact-glyph mappings and stroke-sequence transcriptions from uncleared sources were removed.

## Composer and retrieval behavior

- The general CWSR composer is JSON/file-first. SQLite retrieval is disabled by default; `knowledge_database_path` is an explicit legacy opt-in only.
- CNS11643 retrieval is disabled by default because its Taiwan Open Government Data License is separate from MIT. An explicit research opt-in must preserve that separate license and must not be represented as MIT data.
- Exact-glyph file records are automatically consumed only when their own license or registered source license is explicitly MIT, CC0 or Public Domain. Unknown, GPL/LGPL, APL, CC BY/CC BY-SA, custom or mixed-license records remain source leads and are skipped.
- Multi-source IDS comparison similarly filters source assertions to explicitly MIT/CC0/Public-Domain datasets.
- If no license-cleared stroke sequence or human-authored stroke plan exists, composition remains unresolved and fails closed. The system must not infer missing stroke order or execution.
- Web research, source discovery and candidate extraction do not automatically promote claims or source data into Layer 2.

## Legacy database code and import notes

The former `data/layer1_intelligence/knowledge.sqlite3` binary was removed because it contained mixed source-derived records whose redistribution terms were not cleared. The old schema/migration code, importer code and schema-v6-to-JSON mapping remain for historical engineering reference only. The SQLite database workflows and resource-import workflows were removed. Do not recreate or repopulate the database from old import packages or Git history.

The old schema-v6 table mapping is retained at `layer2_notation/notation_system/ontology/sqlite-v6-to-json-contract-map.json`; it describes ownership and target JSON contracts, not a live database or a completed JSON export. No lossless database-to-JSON migration is claimed.

## Review requirements

Source trust, rights clearance, document review, claim verification, exact-glyph decomposition review and character-form assessment are independent states. A source can be reputable but not redistributable; a licensed dataset can contain inaccurate entries; a candidate decomposition remains a candidate until reviewed. Preserve raw expressions, source revisions, evidence locators, contradictions and uncertainty. Do not promote source metadata or source trust into semantic truth.


## CJK character ontology corpus

The canonical character corpus is stored under layer2_notation/notation_system/taxonomy/character/ as approximately 1,000-record JSON shards plus index.json. Every index entry has exactly two fields: unicode and file.

Layer 1 owns acquisition, source revision pinning, source-license assessment, extraction, IDS parsing, lineage/conflict reconciliation, provenance and corpus generation. The importer is knowledge/importers/import_cjk_character_corpus.py. It acquires exactly three sources: Unicode Unihan 18.0, cjkvi-ids and CHISE-IDS. The legacy 17-character Li Bai sample is explicitly excluded from all inputs and outputs.

CJKVI ids.txt is CHISE-derived. Matching entries are retained with both source references but are not treated as independent corroboration. Alternative IDS expressions remain separate candidate analyses. Original expressions and source locators are preserved.

The corpus contains third-party data under source-specific terms (Unicode License v3 and CHISE GPL-2.0-or-later terms for the IDS datasets). The root MIT license covers importer code only and does not relicense the generated corpus. Keep the generated corpus and its source notices distinct from MIT-only derived score packages; do not silently redistribute corpus records as MIT.

Unihan, CJKVI IDS and CHISE IDS do not provide a verified per-character calligraphic stroke sequence/type mapping. The importer therefore does not invent stroke assignments. Any future stroke-type annotation must reference existing canonical Layer-2 WORK stroke-type concept IDs; unresolved mappings remain unresolved.


The importer stores all Unihan property/value pairs verbatim in the character record's source_properties object, in addition to normalized language-profile readings. This prevents loss of properties not yet modeled by the ontology; raw values remain source data, not silently interpreted semantic facts.
