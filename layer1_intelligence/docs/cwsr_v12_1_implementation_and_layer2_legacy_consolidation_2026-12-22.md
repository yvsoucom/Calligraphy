Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# CWSR v1.2.1 Implementation and Layer-2 Legacy Consolidation

**Date:** 2026-12-22  
**Repository:** `yvsoucom/Calligraphy`  
**Branch:** `research/three-layer-agi`  
**Scope:** Implement the v1.2.1 relation extension, make it the active authoring/rendering target, archive superseded Layer-2 notation instances, and preserve the discussion.

## 1. Version status

CWSR **v1.2.1** is now the active score schema and authoring target. The versioned JSON Schema is:

`layer2_notation/notation_system/schemas/cwsr-score-v1.2.1.schema.json`

The former `cwsr-score-v1.2.0.schema.json` has been moved to `schemas/legacy/`. v1.2.0 is not an active authoring, validation, or rendering target. Its original scenario files are retained in the Layer-2 legacy archive.

The three Li Bai 《静夜思》 scenario JSONs have been copied forward to `notation_instance/instances/libai_jingyesi_v1.2.1_scenarios/`, with `schema_version` and score-version identifiers updated. Their content and provenance are preserved. No spatial or temporal relation was fabricated during migration.

## 2. v1.2.1 relation model

The schema adds two explicit pairwise relation carriers:

- `page.work_relations[]`: WORK spatial relations between line occurrences on the same page.
- `line.work_relations[]`: WORK spatial relations between character occurrences on the same line.
- `page.rhythm.relations[]` and `line.rhythm.relations[]`: RHYTHM temporal relations between the corresponding sibling occurrences.

Each relation has a stable `relation_id`, explicit `from_id` and `to_id` endpoints, a domain-specific `concept_id`, and relevant value/status/provenance fields. Numeric spatial measurements require both a unit and a reference frame. Numeric temporal values require a unit.

The semantic validator checks:
- relation ID uniqueness within the score;
- relation carrier scope (page/line only);
- endpoint resolution to sibling nodes of the expected structural type;
- distinct endpoints and forward order in declared sibling order;
- domain and taxonomy scope/status of each concept;
- numeric measurement units/reference frames and temporal units;
- provenance references.

Relations are never inferred from adjacency, font metrics, rendered whitespace, or line/character ordering. WORK spatial distance, RHYTHM temporal pause/duration, and PERFORMANCE events remain separate semantics.

The composer accepts explicit page and line relation inputs. It does not derive relations automatically. The PDF renderer displays page- and line-level spatial/temporal relations as labeled relation records in the corresponding overview/line views.

## 3. Active code and tests

Updated to v1.2.1:
- `layer1_intelligence/notation_authoring/general_cwsr_composer.py`
- `layer1_intelligence/notation_authoring/libai_jingyesi_v1_2_1_scenarios.py`
- `layer1_intelligence/notation_authoring/rendering/pdf/cwsr_score_renderer.py`
- `layer1_intelligence/notation_authoring/rendering/pdf/cwsr_score_renderer_v1_2_1.py`
- `layer2_notation/notation_system/validation/score_semantic_validator.py`
- CWSR schema, PDF layout specification, READMEs and CI workflow.
- Scenario tests renamed to `test_cwsr_v1_2_1_scenarios.py`; PDF test renamed to `test_cwsr_v1_2_1_pdf_renderer.py`.
- Added `tests/test_cwsr_v1_2_1_relations.py` for schema/semantic relation validation, endpoint ordering, numeric spatial measurement requirements, and composer relation input.

## 4. Layer-2 notation-instance archive

Superseded and inactive artifacts were moved without rewriting their Git blobs:

- `notation_instance/legacy/shu_dao_score/`: former Shu Dao archive, retained unchanged.
- `notation_instance/legacy/cwsr_v1_2_0_scenarios/`: original v1.2.0 JSON/PDF scenario artifacts.
- `notation_instance/legacy/obsolete_score_drafts/`: early Li Bai v0.8.0 outputs and v1.0.0 migration drafts.
- `notation_instance/legacy/exemplar_scores_draft_v0.1.0/`: five-script exemplar review drafts whose direct-image review and migration remain pending.

Kept active:
- `notation_instance/instances/libai_jingyesi_v1.2.1_scenarios/`: active CWSR v1.2.1 instances.
- `notation_instance/performance_scenarios/`: reusable performance-context fixtures still used by scenario tests/workflows.

Layer-1 source evidence, reference corpus and provenance records were not moved into Layer-2 legacy. The archive inventory is documented in `notation_instance/legacy/README.md`.

## 5. Governance and known limitations

- The existing taxonomy relation concepts are marked PROPOSED. The implementation does not imply expert approval; production semantic use still requires the project's normal evidence/review process.
- Existing v1.2.0 instances with no explicit relation evidence remain relation-free after migration.
- The v1.2.1 test suite and PDF build are being checked by GitHub Actions. A successful CI result must be recorded only after the workflow reports completion.
- The historical v1.0 renderer path remains a compatibility path where retained by the dispatcher; it is not the current authoring target.
- The active branch is `research/three-layer-agi`; `master` remains untouched.

## 6. Discussion preservation

This implementation follows the user's direction that v1.2.1, not v1.3.0, should be the incremental version; that v1.2.0 should be retired from active use; and that unused/superseded Layer-2 notation-instance files should be moved into a clearly documented legacy directory.

This record describes the implementation and archive decisions. CI status is intentionally not claimed here until verified.
