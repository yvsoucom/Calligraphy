Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# CWSR v1.2.1 Version and Legacy Consolidation Decision

**Date:** 2026-12-22  
**Repository:** `yvsoucom/Calligraphy`  
**Branch:** `research/three-layer-agi`  
**Decision status:** Agreed direction; implementation not yet performed.

## 1. Version decision

The proposed gap-relation enhancement should be released as **CWSR v1.2.1**, not v1.3.0.

Rationale: the intended change is an incremental extension of the existing CWSR v1.2.0 model, not a broad redesign or a new architectural generation. Keep the change narrowly scoped and preserve the established WORK / RHYTHM / PERFORMANCE model and canonical hierarchy wherever possible.

CWSR v1.2.1 is to become the single active version for ongoing authoring, validation, rendering, tests, examples, and documentation.

## 2. Status of v1.2.0

CWSR v1.2.0 is retired as the active development target. New work must not continue to target v1.2.0, and the project should not maintain two parallel active schemas or authoring paths.

However, “out of active use” does **not** mean deleting its history or destroying the ability to understand old data:

- Preserve v1.2.0 schemas, fixtures, renderer code, and documentation when they are useful for historical reference or migration.
- Move superseded and genuinely unused v1.2.0 implementation material into an appropriately named `legacy/` area.
- Retain only the minimum compatibility/migration support that is demonstrably needed. Such support must be explicitly labeled legacy/compatibility and must not be presented as the current authoring path.
- Do not fabricate v1.2.1 relation records when migrating v1.2.0 instances. A relation can be migrated only when its endpoints and semantics are explicitly supported by source data.
- Do not delete unique reference data, provenance, research records, or regression evidence merely because an implementation is no longer active.

## 3. v1.2.1 gap-relation extension

Add first-class relation records while keeping the three semantic domains distinct:

1. **WORK spatial relations** describe visible layout/spacing between two structural occurrences:
   - character-to-character relations within a line;
   - line-to-line relations within a page.
2. **RHYTHM temporal relations** describe pauses, duration, continuation, or transitions between two writing units. A visible spatial gap must never be treated as proof of elapsed time.
3. **PERFORMANCE transitions** describe actions associated with a transition and remain distinct from both spatial distance and temporal duration.

Use explicit endpoint IDs and stable relation IDs. Keep the data carrier as small and consistent with v1.2.0 conventions as practical. The earlier proposal's detailed validation requirements remain applicable: endpoint resolution and scope checks, unique IDs, domain/scope correctness, explicit units/reference frames for numeric measurements, provenance and epistemic status, and no inference from sibling adjacency.

The existing taxonomy vocabulary may be reused where appropriate, but concepts marked PROPOSED must not be represented as expert-approved. Confirm concept IDs, scope, and status during implementation.

## 4. Repository consolidation

Audit the active branch and make v1.2.1 the one coherent current implementation. Update all current references to the new version, including as applicable:

- schema and version declarations;
- taxonomy manifests and concept references;
- authoring/composer code;
- validators and migration/compatibility adapters;
- PDF renderer and layout specification;
- fixtures and examples, including the Li Bai 《静夜思》 scenarios;
- unit/integration tests and CI workflows;
- READMEs, developer documentation, and research decision records.

Move old, superseded, and unused files into a clearly structured `legacy/` directory, preserving meaningful relative organization and adding a short README explaining what is archived, why, and whether any compatibility use remains.

Do not move a file merely because it has an old date or version number. First determine whether it is still used by current code, tests, CI, examples, migration, or provenance. Keep active shared utilities in their current active locations. Avoid duplicate competing implementations.

## 5. Compatibility and migration policy

- v1.2.1 is the current canonical schema and authoring target after implementation.
- v1.2.0 is historical/legacy input, not a parallel current format.
- Any v1.2.0 reader or migration adapter retained must be isolated and labeled as legacy compatibility.
- Migration must preserve original data and provenance, report unsupported or ambiguous information, and never infer spatial or temporal relations from ordering, adjacency, font metrics, or rendered appearance alone.
- Generated PDFs and other presentations must identify the schema/version they represent.
- Layer-3 geometry, trajectories, and brush realization remain separate from Layer-2 notation relations.

## 6. Implementation sequence

1. Inventory every v1.2.0 reference, schema, implementation, fixture, test, and CI entry point on `research/three-layer-agi`.
2. Classify each item as active-to-update, required compatibility, archival legacy, or removable duplicate. Preserve unique evidence and provenance.
3. Define the smallest v1.2.1 schema delta for explicit WORK and RHYTHM relations (and PERFORMANCE only where an actual transition record is required).
4. Implement and validate the v1.2.1 path end-to-end.
5. Move only confirmed unused/superseded material into `legacy/`; update imports and all references.
6. Run the full test suite and CI; inspect generated PDFs and verify that no current workflow silently invokes a legacy renderer.
7. Record the migration map and commit the work on `research/three-layer-agi`. Keep `master` untouched.

## 7. Scope of this saved decision

This document records the versioning and consolidation direction only. No schema, code, fixtures, tests, CI, or legacy-directory moves are made by this decision record itself.
