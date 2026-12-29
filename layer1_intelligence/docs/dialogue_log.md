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
