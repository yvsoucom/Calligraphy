Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Notation System

This directory contains the abstract, reusable CWSR notation-system definition, schemas, grammar, legends, ontology specifications, taxonomy and validation tools. Concrete notation instances belong in ../notation_instance/; reviewed releases belong in ../registered_notation/.

## CWSR taxonomy

The forward-only taxonomy draft is manifest-driven:
- taxonomy/taxonomy_manifest.json is the top-level entry point.
- taxonomy/work/manifest.json, taxonomy/rhythm/manifest.json and taxonomy/performance/manifest.json define the three peer domains.
- Shared scope definitions are stored once under taxonomy/shared/scopes.json.
- Canonical concept data is partitioned under taxonomy/{stroke,character,line,page,whole}/{work,rhythm,performance}/; multi-scope concepts are stored once under taxonomy/shared/{work,rhythm,performance}/.
- Every domain manifest enumerates taxonomy-root-relative concept partition paths; WORK script profiles remain under taxonomy/work/script_profiles/.

A concept owns its canonical domain-qualified ID and optional embedded symbol object. Score instances reference concept IDs; renderers resolve glyph metadata from the concept. There is no standalone canonical symbol registry, duplicate symbol inventory, legacy alias table or runtime legacy-ID resolver in the target model.

The modular draft taxonomy contains 179 WORK, 37 RHYTHM and 32 PERFORMANCE concepts (248 total across 26 canonical partition files). Single-scope concepts are stored under their matching structural level/domain; multi-scope concepts remain once under the matching shared domain directory with their complete scope arrays. WORK retains the character-analysis-model vocabulary; decomposition node structures and IDS operator arity are defined in the Character JSON Schema, not in a separate taxonomy. All concepts remain PROPOSED; this structural migration does not approve any character-level assertion or imply expert approval.

## CWSR score schema versions

- `schemas/cwsr-score-v1.2.2.schema.json` is the active public score entry and validation contract. The general composer emits v1.2.2; the offline schema loader and PDF dispatcher retain version-specific behavior.
- `schemas/legacy/v1.2.1/cwsr-score-v1.2.1.schema.json` is frozen and remains supported for historical score validation and rendering.
- `schemas/taxonomy/shared/cwsr-domain-taxonomy.schema.json` validates the manifest-driven WORK, RHYTHM and PERFORMANCE taxonomy.
- `schemas/character/entity/cwsr-character.schema.json` defines canonical CJK-wide character identity and glyph forms; `schemas/character/entity/cwsr-component-entity.schema.json` defines reusable component entities.
- `schemas/character/work/cwsr-character-decomposition-v1.2.2.schema.json` is the standalone character-decomposition contract, classified under character WORK. The character entity schema retains its existing embedded decomposition definitions; this directory move does not refactor them.
- `schemas/character/notation/cwsr-character-notation-record.schema.json` defines the separate structure-first, sequence-second character notation-record contract.
- Shared semantic, structural-scope, provenance and score contracts live under `schemas/shared/{semantics,structure,provenance,score}/`.
- Superseded flat v1.2.2 support wrappers are archived under `schemas/legacy/v1.2.2-flat/`; other historical schemas remain under `schemas/legacy/`. Their original schema IDs are preserved for offline compatibility.

New score authoring targets v1.2.2. v1.2.1 remains a frozen historical validation target; v1.2.0 is retired from active authoring and validation. Do not add compatibility aliases or runtime legacy-ID resolution beyond the offline registration of preserved schema IDs.

## Legacy taxonomy and production resources

The older `notation.json`, `taxonomy/legacy/taxonomy.json` and `taxonomy/legacy/symbols.json` resources are retained as historical production artifacts. The legacy PDF renderer reads the archived symbol registry explicitly; new v1.2.2 authoring and rendering use the manifest-loaded three-domain taxonomy.

## Character notation records

- schemas/character/notation/cwsr-character-notation-record.schema.json defines the structure-first, sequence-second character record.
- validation/character_record.py checks cross-field invariants that JSON Schema cannot express, including event coverage, component membership and component-local order relative to the authoritative whole-character sequence.
- Layer 2 records symbolic stroke identity and evidence only; geometry and physical brush trajectories remain outside this character record.

## Hierarchical knowledge-analysis authoring

The v1.2.2 score structure provides WORK, RHYTHM and PERFORMANCE containers at whole-work, page, line, character and optional stroke scopes. The general Layer-1 composer now emits a separate hierarchical analysis-plan sidecar with one pending analysis task for the whole artwork, every page, every line, every character occurrence, and any existing stroke occurrences when stroke analysis is selected.

Each task requires all three domains and carries parent-context IDs, source-candidate pointers, domain guidance, and explicit instructions to record unknown/unsupported properties rather than inventing details. Retrieved source matches are candidates only; they are not treated as verified facts. The sidecar is a work plan, not a completed score and not a substitute for human/agent domain analysis. Completed, evidence-backed findings belong in the corresponding scope's CWSR domain containers and information/provenance fields.

The current generic composer still constructs a single page from plain text line breaks. Multi-page scores supplied through other authoring paths are analyzed page by page by the planner; explicit page-layout/pagination authoring remains a follow-up capability.


## Local-first knowledge gap and web discovery

Layer-1 authoring now includes a local knowledge coverage assessment and emits targeted web research requests for each uncovered task/domain. Only explicitly reviewed/verified knowledge records matching the domain and scope count as coverage; source candidates alone do not.

The discovery utility normalizes injected search-provider results into provenance-aware, unreviewed candidates. It records source identity, URL, dates, locator, language, rights/license status, and task/domain association. Claims require explicit evidence text and locators; verification requires corroboration and cannot bypass rights restrictions. Search snippets are discovery leads, not verified evidence. The utility exposes unresolved outcomes such as unknown after search, conflicting sources, rights blocked, and search unavailable.

The composer currently creates research requests in its analysis sidecar. A configured runtime search provider and subsequent source inspection/review workflow are needed to execute searches and curate reusable knowledge. Search results are not automatically promoted into the trusted corpus.


### Optional web-assisted knowledge discovery

The generic CWSR composer can execute its local knowledge-gap requests using the existing Layer-1 Brave Search provider and safe public-document reader. Run with `--web-search` and set `BRAVE_SEARCH_API_KEY`; use `--web-read-limit` to bound source-page retrieval. The analysis sidecar records source candidates and retrieved excerpts with unreviewed status. Retrieval does not itself create verified claims or promote knowledge into the trusted corpus. Grouped queries preserve their target task IDs and use the relevant line/character context.

## CWSR v1.2.2 schema status

The v1.2.2 score contract is the active authoring and validation target. Its stable entry schema remains at `schemas/cwsr-score-v1.2.2.schema.json` and composes the five structural levels—whole work, page, line, character and stroke—with separate WORK, RHYTHM and PERFORMANCE modules at each level. The offline loader recursively discovers active and archived schemas and resolves preserved canonical IDs locally. The general composer emits v1.2.2; the PDF dispatcher retains version-specific rendering, including historical v1.2.1 support.

The v1.2.1 score schema remains frozen under `schemas/legacy/v1.2.1/`. This directory organization does not change score semantics, relax required fields, or refactor the character decomposition model.

## Canonical CJK character ontology corpus

Canonical character identity records and source-scoped glyph/decomposition analyses are stored under `layer2_notation/character_corpus/`, not under `taxonomy/character/`. The latter contains only character-level WORK, RHYTHM and PERFORMANCE taxonomy concepts. The corpus is not a per-score character-occurrence directory. The Layer-1 acquisition and generation entry point is `layer1_intelligence/knowledge/importers/import_cjk_character_corpus.py`.

The importer currently uses Unicode Unihan 18.0 for encoded-character identity and Unicode properties, and a pinned Yi Bai IDS release for candidate structural decompositions. The importer preserves source-specific provenance, raw IDS expressions, alternatives, unsupported syntax and uncertainty. Yi Bai IDS is not treated as independently corroborated because its upstream data lineage is undocumented. CHISE IDS and CHISE-derived CJKVI IDS are excluded from this permissive-source importer; the legacy 17-character Li Bai sample is also excluded.

The output consists of `shards/` JSON files containing at most 1,000 complete character records each, `indexes/index.json` whose entries contain exactly `unicode` and `file` (a corpus-root-relative shard path), and a separate `manifests/corpus_manifest.json`. `entities/` and `components/` are reserved for separately curated records; generated shard records are not duplicated there. Layer 1 owns source acquisition, licensing, parsing and evidence review; Layer 2 owns the canonical character entities and their source-scoped candidate analyses. No per-character calligraphic stroke sequence or stroke type is inferred. Where later evidence supports a stroke-type annotation, it must reference an existing canonical WORK taxonomy ID.

The importer code is MIT; the generated corpus retains source-specific licensing and attribution and is not automatically MIT-licensed. The corpus should be generated only after the importer, schema and source-license checks pass.
