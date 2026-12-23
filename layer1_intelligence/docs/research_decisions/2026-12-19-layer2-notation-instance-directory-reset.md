Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Layer-2 Notation Instance Directory Reset — 2026-12-19

**Repository:** `yvsoucom/Calligraphy`  
**Branch:** `research/three-layer-agi`

## Decision and resulting structure

The active `layer2_notation/notation_instance/` tree is intentionally minimal:

```text
notation_instance/
├── README.md
├── README_cwsr_score_renderer.md
├── instances/
│   └── .gitkeep
└── shu_dao_score/
    ├── legacy_raw_score_examples/
    ├── legacy_authored_scores/
    └── [original legacy Shu Dao archive]
```

Only the legacy Shu Dao archive is retained from the previous active data directories. The new `instances/` directory is empty and reserved for new per-instance score packages. No speculative empty folders were added.

## Preserved legacy material

The original `shu_dao_score/` archive was preserved. Two explicitly Shu Dao raw-score examples and their README were moved from the former `raw_score/` directory into `shu_dao_score/legacy_raw_score_examples/`. The historical 快雪時晴帖 JSON authored in the legacy Shu Dao format was moved from `scores/` into `shu_dao_score/legacy_authored_scores/`.

## Retired active material

The former `character_library/`, `examples/`, `instances/`, `raw_score/`, and `scores/` contents were removed from the active Layer-2 tree. This includes old five-script drafts, Li Bai beginner-baseline score versions, historical 快雪時晴帖 symbolic score drafts, and the old demonstration source file. They remain recoverable from earlier Git commits; they are not active or authoritative current instances.

The retired renderer/notation sample JSON files needed for automated regression tests were relocated to `tests/fixtures/notation_instances/`. These are test fixtures only and are not Layer-2 notation instances.

## Code, tests, and documentation

- Authoring documentation now describes the empty per-instance destination and legacy-only Shu Dao archive.
- The legacy Shu Dao-format authoring utility writes under `shu_dao_score/legacy_authored_scores/`.
- The generic CWSR symbolic-score authoring utility requires an explicit `--input` and defaults its output to a new per-instance directory.
- Renderer and character-record tests now read the retired sample JSON from test fixtures.
- Obsolete 快雪時晴帖 tests tied to removed active drafts were retired.
- CI no longer attempts to render deleted active Layer-2 sample files. Renderer coverage remains in the unit tests.

## Boundaries

No original legacy Shu Dao files were deleted or rewritten. The repository-wide source corpus remains in Layer 1. New instances must reference Layer-1 source records through provenance metadata and must not duplicate source images into Layer 2. `master` remains untouched.
