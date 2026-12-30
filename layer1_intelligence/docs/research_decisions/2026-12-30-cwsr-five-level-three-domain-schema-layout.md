<!-- Copyright (c) 2025-2026 Lican Huang. SPDX-License-Identifier: MIT. See the repository-root LICENSE file. -->

# CWSR schema directory architecture: five structural levels × three domains

**Date:** 2026-12-30  
**Branch:** research/three-layer-agi  
**Status:** User-approved target architecture; implementation/reorganization to be staged and validated.

## 1. Decision

Organize CWSR schemas level-first. The five structural levels are whole work, page, line, character and stroke. Each level owns three separate domain-specific schema families: WORK, RHYTHM and PERFORMANCE. This creates a 5 × 3 schema matrix. The three domains are not represented by one generic schema per domain shared across all five levels.

## 2. Target tree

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

Each domain subdirectory contains its level-specific schema(s). Canonical filenames should be chosen after inventorying existing schema IDs and consumers; illustrative names include whole-work.schema.json, page-rhythm.schema.json and character-performance.schema.json.

## 3. Semantics and responsibility

| Level | WORK | RHYTHM | PERFORMANCE |
|---|---|---|---|
| Whole | Whole-work written composition and spatial organization | Temporal organization of the work as a whole | Whole-work embodied/expressive execution |
| Page | Page layout and page-level written organization | Temporal organization at page scope | Page-level execution and expressive decisions |
| Line | Line arrangement, spacing and written relations | Temporal organization of a line | Actions/expressive execution at line scope |
| Character | Character glyph/form organization and components | Temporal organization within a character | Embodied/expressive execution for a character |
| Stroke | Stroke form and visible structural properties | Temporal organization of a stroke | Brush/action behavior and expressive execution at stroke scope |

These are semantic boundaries, not a claim that every level has identical fields or that every phenomenon must be measurable at every level. Each schema must define what applies at its level. If a domain phenomenon is genuinely inapplicable, represent that explicitly and explain the constraint; do not invent meaningless values.

## 4. Shared directory boundary

The top-level cwsr/shared directory is reserved for contracts genuinely invariant across levels and domains: common identifiers and localized-text shapes; semantic ontology primitives; entity identity and name/representation structures; typed relation and reference mechanics; structural-scope definitions and hierarchy relations; evidence, provenance and review metadata; and common occurrence metadata where its meaning is truly invariant.

Do not place a generic WORK, RHYTHM or PERFORMANCE schema in shared. A level-specific schema may reference shared primitives, but it must state its own semantics, constraints, applicable scope and relationships. Shared primitives must not flatten distinctions between domains or levels.

## 5. Structural hierarchy

The structural hierarchy is whole → page → line → character → stroke. Parent-child containment, ordering, adjacency and optionality must be represented through typed relationships. Stroke-level detail may be absent from a character occurrence when the source/score does not provide it; the stroke schema still exists as a valid level contract.

The five levels are shared structural scopes, not additional CWSR domains. CWSR retains exactly WORK, RHYTHM and PERFORMANCE.

## 6. Separation from taxonomy and instances

The schema tree contains schema contracts only. It does not become the storage location for canonical WORK/RHYTHM/PERFORMANCE taxonomy concepts, canonical CJK character/component entity records, calligrapher/work/resource entities, score instances or individual page/line/character/stroke occurrences.

Those records remain in their established ontology, taxonomy, source-knowledge and notation-instance locations. Schemas validate them and references between them. Names and titles are typed representations of entities/concepts, not taxonomies of every proper name. Reusable stroke types and other reusable semantic concepts require canonical ontology records; individual stroke occurrences reference those concepts.

## 7. Migration requirements

1. Inventory every active, frozen and legacy schema, including $id, $ref, dialect, version and source path.
2. Build the complete transitive $ref dependency graph and identify every loader, validator, Composer, renderer, data file, test and CI reference.
3. Map each existing schema to one of the 15 level/domain slots, a genuinely shared contract, a non-CWSR schema, or a frozen/legacy archive.
4. Split existing generic domain schemas when they combine semantics from multiple levels; do not simply copy one generic schema into five directories.
5. Define each level/domain schema independently, using shared primitives only for invariant structures.
6. Update schema IDs, local references, dispatchers, data version declarations and consumers atomically.
7. Preserve frozen historical schema files and historical validation. Use explicit versioned crosswalks for active migration; do not silently rewrite historical contracts.
8. Remove obsolete active duplicates only after all consumers are migrated and reference-integrity tests prove they are unused.
9. Validate all 15 schemas, all shared references, level/domain constraints, instance conformance, loader dispatch, generated score/PDF workflows and full CI.

## 8. Approval and scope

The user explicitly requested this level-first, domain-specific directory organization and asked that the discussion be saved. This is the target architecture for the ongoing approved schema implementation. Execute in reviewable stages on research/three-layer-agi, keep master untouched, and report exact moves, splits, references, tests and unresolved issues. Do not claim files have already been reorganized until the migration is completed and verified.
