Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# CWSR schemas

The only schema file directly in this directory is `cwsr-score-v1.2.2.schema.json`. It is the stable public score entry schema and validation entry point. The README remains here as directory documentation.

## Five structural levels and three domains

The active score architecture has five structural levels—whole work, page, line, character and stroke—and exactly three semantic domains: WORK, RHYTHM and PERFORMANCE. Every level has the same three domain directories:

- `whole/{work,rhythm,performance}/`
- `page/{work,rhythm,performance}/`
- `line/{work,rhythm,performance}/`
- `character/{work,rhythm,performance}/`
- `stroke/{work,rhythm,performance}/`

These fifteen modules describe level-specific domain semantics. The five structural levels are scopes, not additional semantic domains.

The character level also has supporting schema directories for concerns that are not themselves score-domain modules:

- `character/entity/`: canonical character identity/glyph-form schema and reusable component-entity schema.
- `character/work/`: the character WORK score module and the standalone character-decomposition schema. The decomposition schema is placed here as a WORK-related contract; this move does not refactor or remove the character entity schema's existing decomposition definitions.
- `character/notation/`: character notation-record schema.
- `character/corpus/`: character corpus index and shard schemas.

## Other schema families

- `taxonomy/{whole,page,line,character,stroke}/{work,rhythm,performance}/`: fifteen level/domain-specific taxonomy-concept validators.
- `taxonomy/shared/`: shared taxonomy concept and domain-document contracts. The domain-document schema preserves its existing canonical `$id`.
- `shared/score/`: cross-level v1.2.2 score primitives and structural composition contract.
- `shared/semantics/`: domain-neutral semantic core.
- `shared/structure/`: shared structural-scope contract.
- `shared/provenance/`: source-reference and evidence-reference contracts.
- `legacy/v1.2.1/`: frozen v1.2.1 score schema, retained for historical validation.
- `legacy/v1.2.2-flat/`: superseded flat v1.2.2 support wrappers.
- `legacy/`: other historical schemas and the former reusable schema library.

## Stable schema identity and offline resolution

This is a physical directory reorganization. Existing schema `$id` values are preserved; schema identities and external `$ref` targets are not rewritten merely to match their new physical paths. The offline loader recursively discovers schema files, registers them by their canonical IDs, and keeps historical references locally resolvable.

The v1.2.2 entry schema remains at this directory's root. The frozen v1.2.1 schema is loaded from `legacy/v1.2.1/`. The archived v1.2.2 flat wrappers remain in the local registry for compatibility.

## Structural and semantic boundaries

The hierarchy is whole work → page → line → character → stroke. Structural identity and containment are composed in the shared score structural schema. WORK, RHYTHM and PERFORMANCE remain distinct at every structural level.

The RHYTHM modules constrain event scopes to the boundary represented by their level. WORK relations and annotations remain in the WORK modules. PERFORMANCE events, preparation and resources remain in PERFORMANCE modules.

Stroke detail is represented by the character's stroke plan and the stroke-level schemas. The existing v1.2.2 required-field contract is retained; this directory migration does not relax historical validation requirements.

## Other JSON-native contracts

The character entity, component entity, notation-record, source-reference, evidence-reference, semantic-core and structural-scope schemas remain separate contracts. Their placement reflects their primary responsibility rather than treating every supporting contract as a score-domain module.

All schemas use JSON Schema Draft 2020-12. They define portable contracts; they do not certify the truth of records that validate against them. Layer 1 owns source acquisition, evidence and review; Layer 2 owns notation schemas, taxonomies and promoted instances; Layer 3 owns executable interpretation, geometry, trajectories and rendering.


The taxonomy schema matrix mirrors the same five structural levels and three semantic domains. Its fifteen concept schemas validate a concept's domain and applicable structural scope while reusing the shared concept contract. Cross-level concepts can validate against more than one level-specific schema without duplicating the canonical taxonomy record. Taxonomy data itself remains in the three existing domain partitions.
