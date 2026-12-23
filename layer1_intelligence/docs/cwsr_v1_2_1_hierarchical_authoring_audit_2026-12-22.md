Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# CWSR v1.2.1 Hierarchical Knowledge-Analysis Audit and Authoring Support

**Date:** 2026-12-22  
**Repository:** `yvsoucom/Calligraphy`  
**Branch:** `research/three-layer-agi`  
**Status:** Initial audit and authoring-plan implementation committed; test verification pending.

## 1. Audit conclusion

The main deficiency was not a total absence of hierarchical score fields. The active v1.2.1 schema already has structural nodes for whole artwork, page, line, character and optional stroke. Each of these nodes supports WORK annotations, RHYTHM annotations/relations, PERFORMANCE events, and shared scope information/evidence fields (with scope-specific WORK carriers such as page composition, line flow, and character structure).

The actual deficiency was the Layer-1 authoring workflow. Before this change, `general_cwsr_composer.py` primarily split supplied text into a single page, lines and character occurrences. It retrieved a limited set of glyph candidates for review but did not create a coordinated, per-scope analysis sequence. The score schema allowed richer information than the composer actually authored.

## 2. Existing v1.2.1 capabilities retained

No schema version bump was justified by this first audit because the existing structural/domain containers can hold the required findings. In particular:

- WORK: `work_concept_annotations`, page `composition`, line `flow`, character `structure`, and stroke WORK annotations.
- RHYTHM: scope-local `rhythm.annotations` and supported sibling `rhythm.relations`.
- PERFORMANCE: scope-local `performance.events`.
- Context/evidence: scope `information`, source references, provenance references, and score-level provenance records.
- Optional stroke detail: character `stroke_plan` with stroke-level scope records.

The schema does not itself guarantee that an authoring process has analyzed all three domains at every node. That is an authoring-completeness/workflow responsibility and needs explicit task tracking.

## 3. New hierarchical analysis planner

Added:

`layer1_intelligence/notation_authoring/hierarchical_knowledge_analysis.py`

The planner enumerates the actual score hierarchy and creates a separate pending analysis task for:
1. The whole artwork.
2. Every page.
3. Every line.
4. Every character occurrence.
5. Every stroke occurrence when optional stroke analysis is enabled and a stroke plan exists.

Every task requires all three domains: WORK, RHYTHM and PERFORMANCE. Each task includes:
- stable task and node identifiers;
- parent-context identifiers;
- domain-specific analysis guidance;
- candidate source pointers from the Layer-1 calligraphy knowledge corpus;
- intended score output locations;
- instructions to distinguish inherited context, local findings, cross-level relations and derived observations;
- instructions to mark unknown, not-applicable, unsupported or conflicting information explicitly;
- a pending status until analysis is actually completed.

The evidence scan indexes Han-character matches once per plan. Matching is deliberately conservative in interpretation: a string match is only a source candidate, not proof that the source describes the relevant glyph form, script, calligrapher, work, page or performance.

## 4. Composer integration

Updated `layer1_intelligence/notation_authoring/general_cwsr_composer.py`:
- Calls the hierarchical planner after constructing the draft score.
- Returns the plan as `coverage["analysis_plan"]` for programmatic callers.
- The command-line interface always writes a JSON analysis sidecar, defaulting to `<score-name>.analysis.json`; `--coverage-report` can still choose a custom path.
- The score JSON remains the canonical notation instance. The analysis sidecar is workflow metadata, not a second score and not a claim that the analysis is complete.

Added tests in `tests/test_hierarchical_knowledge_analysis.py` for:
- whole-artwork/page/line/character task enumeration;
- all-three-domain requirements at every scope;
- parent-context references;
- optional stroke tasks;
- coverage of every actual page in a multi-page score;
- pending/incomplete status and conservative evidence semantics.

## 5. Documentation correction

Updated `layer2_notation/notation_system/README.md` to correct stale version statements: v1.2.1 is the active score target and v1.2.0 is retired from active authoring/validation. Added the hierarchical analysis workflow and its current limits.

## 6. Important limits and follow-up work

This change implements a structured analysis-task workflow; it does **not** claim that the task planner itself performs expert calligraphy interpretation or completes the score. The tasks are pending until a human/AI domain-analysis stage reviews the evidence and writes supported results into the relevant CWSR node fields.

Known follow-ups:
- The generic composer currently makes one page from plain text line breaks. It does not yet accept explicit pagination/page-layout input. The planner does analyze every page when a multi-page score is supplied by another authoring path.
- The current task sidecar does not contain completed domain findings. A future execution stage should consume each task, review source candidates, produce structured WORK/RHYTHM/PERFORMANCE findings, and then merge only validated results into the canonical score.
- The semantic validator currently validates taxonomy use, relation endpoints, identifiers and provenance references, but does not enforce that every structural node has a completed analysis task or all three domain containers. That should be designed after the execution/result contract is defined; forcing non-empty annotations would incorrectly encourage fabricated findings.
- PDF rendering should later expose analysis completeness and per-scope unknown/evidence status without treating a pending task plan as score content.
- Multi-page pagination and page-level composition input should be added before claiming that the plain-text composer fully supports whole-artwork/page authoring.

## 7. Verification status

The new unit tests have been added, but the GitHub Actions run triggered by these commits must finish successfully before the implementation is described as tested. Do not infer success from successful GitHub file commits.

The active branch remains `research/three-layer-agi`; `master` remains untouched.
