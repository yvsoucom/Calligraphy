Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Directory Structure Audit — 2026-12-19

**Repository:** `yvsoucom/Calligraphy`  
**Branch:** `research/three-layer-agi`  
**Audit basis:** tracked Git tree at the branch head plus inspection of the relevant READMEs and source files. The uploaded local tree was also compared with the remote tree.

## Scope and safeguards

The three-layer architecture is already established and remains the organizing principle:

- `layer1_intelligence/`: research, knowledge, notation-system development, notation authoring, and dialogue.
- `layer2_notation/`: notation-system definitions, notation instances, and registered notation.
- `layer3_implementation/`: interpretation, simulation, rendering, and RSL implementation.

The audit does not delete source images, historical score versions, or research records merely because they appear old or have ambiguous names. `master` is not modified. Local-only and untracked materials are not migrated or deleted by this remote-branch cleanup.

## Confirmed findings

1. The remote branch contains 335 tracked tree entries. The uploaded local tree includes local working-tree entries such as `.git`, `.DS_Store`, `__pycache__`, and root-level `reference_data/` and `reference_sources/` that are not tracked in the remote branch. These are not candidates for remote deletion; the local reference folders require separate provenance/content review.
2. `layer1_intelligence/notation_authoring/reference_resources/` contained only `kaishu_exemplar_catalogue.json`. Its content is a reference catalogue, so it is consolidated into `notation_authoring/reference_source/`. Documentation paths are updated.
3. `layer2_notation/notation_instance/raw_score/eaxmple_strokes2` is a JSON text file, not a directory. Its filename has a typo and no extension. It is renamed to `legacy_shu_dao_raw_score2.example.json`. The sibling `example_strokes.json` is renamed to `legacy_shu_dao_raw_score1.example.json`; both files are retained and documented as legacy examples, not deleted.
4. `rawscoregen.py` and `raw_score_gen/raw_score_generate.py` have distinct roles: the former is an orchestration entry point and the latter contains the image-based extractor it imports. They are not duplicate files and are retained.
5. `notation_instance/shu_dao_score/` is retained as a separate legacy Shu Dao score package. It contains the reference schema/template, authored output, and performer-labelled generated artifacts. It is not a simple duplicate of the CWSR `scores/` collection; consolidating it further requires a dedicated path/dependency migration.
6. `layer1_intelligence/knowledge/reference_data/934675221.jpg` is retained. Existing project history records that its identity/provenance is unknown from the filename alone; it must not be used as a verified exemplar until inspected and matched.
7. The top-level `benchmarks/`, `tests/`, and `tools/` directories remain cross-layer project infrastructure and should not be forced into one layer.
8. The root README and architecture guide contained an outdated example path. The example now resides at `layer2_notation/notation_instance/examples/notation/shi_kaishu.source.json`; the documentation command is corrected.
9. Source inspection found a likely stale path in `notation_authoring/score_json/characterLibrary.py`: its constructed base path points to `layer2_notation/character_library`, while the tracked character library is at `layer2_notation/notation_instance/character_library/`. This is recorded for a follow-up code fix with tests; it is not silently changed in this structural-only commit.

## Changes in this audit pass

- Merge the one-file `reference_resources/` directory into `reference_source/`.
- Rename the two raw-score examples to descriptive, correctly suffixed filenames while preserving their JSON bytes/content.
- Add a README to `raw_score/` clarifying the role and limitations of those legacy examples.
- Correct the outdated geometry-example paths in the root README and architecture guide.
- Update the notation-authoring and reference-source documentation to reflect the consolidated reference directory.
- Append this audit summary to the chronological dialogue log.

## Follow-up candidates — not performed in this pass

- Review whether `knowledge_records/` and `feedback_schema/` should be moved from `notation_authoring/` into a Layer-1 knowledge/feedback package. This requires a full import/path/test scan and a deliberate boundary decision.
- Review whether curriculum files should become a separate Layer-1 learning package or remain under notation authoring.
- Review the legacy `score_json/`, `score_symbol.py`, and `notation_system_develop/score_symbolic/` responsibilities before considering consolidation.
- Consider a unified Layer-2 score hierarchy for CWSR and Shu Dao while preserving their distinct schemas and all historical versions.
- Inspect local-only `reference_data/` and `reference_sources/` before deciding where their assets belong.
- Fix and test the `CharacterLibrary` base-path mismatch.
- Audit font licensing and provenance separately; directory placement alone does not establish redistribution rights.

## Validation status

This is a repository-structure and documentation audit. File renames preserve the existing Git blob contents. No Python test suite or runtime rendering test was executed through the GitHub file API; therefore this pass is not marked as test-validated.
