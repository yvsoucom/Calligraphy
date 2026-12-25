Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Calligraphy: three-layer prototype

This repository is the first domain-specific experimental implementation in the broader UNH-AGI direction. Calligraphy is the current test domain; this does not imply that a future general Layer 1 must be calligraphy-specific.

## Layer responsibilities

- **Layer 1 — Intelligence:** the `layer1_intelligence/` package coordinates dialogue, evidence-backed knowledge, notation-system development, and notation authoring. `dialogue/` preserves research exchanges; `knowledge/` extracts and retrieves evidence; `notation_system_develop/` researches and evolves notation specifications and contains `score_symbolic/` for symbolic vocabulary/score-rendering development; `notation_authoring/` creates concrete notation artifacts that conform to a selected specification, contains score-extraction utilities/reference materials, and owns human-readable notation renderers (PDF/SVG score sheets); `docs/` preserves architecture and research history.
- **Layer 2 — Notation:** define the human-readable score vocabulary and score instances. The notation definition in `layer2_notation/notation_system/notation.json` defines the vocabulary and grammar. New notation instances will be created under `layer2_notation/notation_instance/instances/<instance_id>/`; the directory is intentionally empty after retiring the previous non-legacy examples. The preserved legacy archive remains at `layer2_notation/notation_instance/shu_dao_score/`. Original source images and evidence remain in Layer 1; Layer-2 instances link to them through provenance metadata rather than duplicating them in per-instance `references/` folders. Coordinates and device calibration are not mandatory.
- **Layer 3 — Realization Layer:** consume Layer-1 knowledge and Layer-2 scores; resolve underspecified details; generate one or more realization plans and outputs for selected agents or backends. Layer 3 does not silently rewrite the source score or claim inferred details are historical facts.

  The reusable brush-action, stroke-physics, and actual calligraphy rendering package is `layer3_implementation/real_calligraphy/`. It generates realizations of calligraphic writing (for example SVG, PNG, or JPEG) from Layer-3 realization data. Layer 3 does not render human-readable notation score sheets; those renderers belong to Layer 1.



## Layer-1 notation rendering and Layer-2 document storage

Human-readable score-sheet generation is part of notation authoring, so its implementation belongs to `layer1_intelligence/notation_authoring/rendering/`. This includes generic CWSR PDF rendering and symbolic-score SVG/PDF/PNG/JPG export. These renderers format notation; they do not simulate brushwork or produce a physical calligraphy realization.

The machine-readable notation instance remains authoritative in Layer 2. A human-readable PDF/SVG counterpart should be stored with that same instance package, with renderer/version provenance where available. Layer 3 consumes the notation instance and is responsible only for interpreting it, compiling realization data, and realizing actual calligraphy through `real_calligraphy/`.

## Five-level CWSR structure

| Level | Chinese term | Main concern |
|---|---|---|
| Stroke | 笔画 | Stroke form, entry, movement, turning, pressure intention and ending |
| Character | 字法 | Stroke order, structure, proportion, balance and intra-character rhythm |
| Line | 行气 | Character sequence, continuity, spacing and line rhythm |
| Page | 章法 | Relationships among lines, margins, density, blank space and page-wide movement |
| Whole work | 全篇章法 | Overall artistic arc, opening, development, climax, resolution, inscription and seals |

Each level has three interacting dimensions: **structure** (what is written and how parts relate), **rhythm** (duration, pace, acceleration, deceleration, pause and continuity), and **performance** (gesture, brush action, dynamics, ink intention and expression).

The score symbols in `layer2_notation/notation_system/notation.json` express semantic intentions, not physical measurements. For example, ↓ indicates pressure intention, → continuity, ↗ acceleration, ∥ a held pause and ↑ lift.

## Layer-3 interpretation pipeline

1. **Score interpretation:** validate the script and hierarchy, parse symbolic events, and preserve score identity and constraints.
2. **Knowledge-assisted resolution:** query the read-only knowledge adapter. Explicit score values take precedence; omitted values may be inferred from available rules.
3. **Performer interpretation:** apply a performer profile to vary tempo, dynamics, gesture and ink semantics without changing the score's required content or constraints.
4. **Performance instance generation:** emit ordered events, timing, inference records, provenance, unresolved fields and a reproducibility hash.
5. **Simulation and evaluation (next implementation stage):** map semantic actions to brush trajectories, geometry, ink behavior and rendering, then evaluate score fidelity and calligraphic plausibility.

The bundled knowledge and performer profiles are provisional/illustrative. They are scaffolding for the adapter and variation mechanism, not expert-validated descriptions of the five scripts or historical calligraphers. Missing rules remain unresolved and are reported. The current interpreter does not generate geometry.

## Generate multiple performances from one score

    from layer3_implementation.interpretation import (
        interpret_score, generate_performance_variants
    )

    score = {
        "score_id": "dragon-kaishu-study-01",
        "notation_version": "0.2.0",
        "script": "kaishu",
        "hierarchy_level": "character",
        "content": "龍",
        "constraints": {"preserve_character": True},
        "events": [
            {"symbol": "↓", "beats": 0.5},
            {"action": "move", "symbol": "→", "beats": 1.0},
            {"symbol": "↑", "beats": 0.25}
        ]
    }

    one_performance = interpret_score(score, performer_profile="restrained")
    variants = generate_performance_variants(score)

All variants retain the same source score ID and score hash, while receiving distinct performance IDs. The same score/profile/knowledge/tempo combination produces a deterministic result. Inferred values are marked in each event with their knowledge status, confidence and source records.

Three initial computational profiles are provided: restrained, expressive and free_flowing. They are illustrative controls, not imitations of named artists.

## Geometry compiler

The geometry compiler remains available for caller-supplied source data. The retired bundled Layer-2 demonstration example has been removed; provide an explicit source file when invoking the compiler.

## Script coverage

The notation indexes 楷书、行书、草书、隶书、篆书. Shared stroke families are a cross-script index only. Script-specific variants and rules must be supported by evidence or expert review and retain provenance.

## Tests

    python -m unittest discover -s tests -v

## Current boundaries

- Knowledge retrieval is currently a local adapter over a supplied dictionary; Layer-1 integration is an extension point.
- Bundled action defaults are generic and provisional, not historically authoritative or script-specific.
- Performer profiles demonstrate controlled variation; they are not validated models of real calligraphers.
- Semantic timing and brush intentions are not yet physical simulation. Geometry, ink dynamics, rendering and device calibration remain separate implementation stages.
- Different performances may vary only within the score's constraints; source score content and constraints are retained unchanged.


## Layer 1 implementation layout

The sole Layer-1 implementation package is `layer1_intelligence/`:

- `layer1_intelligence/docs/` — architecture documentation and curated dialogue history.
- `layer1_intelligence/dialogue/` — persistent dialogue records, CLI, schema, and JSONL import/export.
- `layer1_intelligence/knowledge/` — knowledge extraction and evidence retrieval.
- `layer1_intelligence/notation_system_develop/` — research, design, comparison, validation criteria, and version evolution for notation systems.
- `layer1_intelligence/notation_authoring/` — creation and editing of concrete notation scores and instances against an adopted notation-system version.

The modules preserve source IDs, provenance, privacy, and validation status. Extracted candidates remain unverified until explicit review. The local SQLite database is not committed and does not imply automatic access to ChatGPT conversations.


## Layer-3 realization knowledge and CRS pipeline (2026-12-19)

Layer 3 is the **Realization Layer**, not a computer-only execution layer. A CRS describes what is to be realized and the relevant constraints, provenance, and unresolved details; it does not prescribe that the performer must be software. A realization agent may be a human calligrapher, a robot, a computer-based engine, or a coordinated hybrid. A realization engine is software that may interpret, plan, simulate, or coordinate such realization.

Layer 3 is the Realization Layer. It owns realization knowledge and transforms semantic CWSR notation into CRS instructions that can be interpreted and realized by a human, robot, computer, or hybrid agent. This knowledge is distinct from Layer-2 notation definitions:

- **Layer 2 answers:** what a CWSR symbol, structure, constraint, or score field means.
- **Layer 3 answers:** how a selected realization agent or backend can realize that meaning using a selected brush model, stroke engine, material model, and rendering backend.

The intended pipeline is:

1. Layer 1 authors a semantic score using evidence-backed calligraphy knowledge.
2. Layer 2 validates and stores the authoritative CWSR notation instance.
3. Layer 3 interprets the score and resolves only fields that are genuinely underspecified.
4. Layer 3 compiles a separate **Calligraphy Realization Specification (CRS)**.
5. The CRS is validated and passed to a realization agent or coordinating engine. The agent may be human, robotic, computational, or hybrid; software simulation and rendering are optional realization backends.
6. RSL compares the result with a fixed reference and exports evidence-labelled feedback for Layer 1 review.

### CRS field provenance

Every CRS value that is not explicit in the source score must retain field-level provenance:

- `explicit`: copied from an explicit Layer-2 score field;
- `inferred`: supplied by a named Layer-3 realization-knowledge rule;
- `configured`: selected through an explicit user, performer, or engine profile;
- `generated`: calculated by a deterministic implementation algorithm;
- `unknown`: not resolvable from current score, knowledge, or configuration.

Derived values should include the source score/field, knowledge rule ID and version where applicable, confidence, and transformation record. Unknowns must remain unknown. Conflicting plausible realizations should be represented as separate CRS variants rather than silently collapsed into one answer.

### Layer-3 package responsibilities

- `knowledge.py`: current read-only adapter; provisional generic rules only. It is not yet a complete versioned realization-knowledge repository.
- `interpretation.py`: semantic score interpretation and knowledge-assisted inference.
- `performance.py`: hardware-neutral performance event/timing compilation.
- `instance.py`: current geometry-bearing machine-instance compiler. Its relationship to CRS must be clarified before renaming or moving it.
- `real_calligraphy/`: concrete brush, stroke-physics, and actual calligraphy realization backend (SVG, PNG, JPEG, and related media).
- `rsl/`: bounded recursive simulation/evaluation and feedback export bridge.
- Layer 3 does not contain notation-score PDF/SVG renderers. Human-readable notation documents are generated by Layer 1 and stored with their Layer-2 notation instances.

Do not treat the existing `instance.py` output as a fully specified CRS without a schema and field-level provenance review. The current geometry compiler accepts supplied geometry; it does not reliably infer missing geometry from semantic notation. The current `knowledge.py` defaults are explicitly provisional and must not be presented as historical or expert-validated rules.

## Directory organization policy

Keep repository-wide `tests/`, `benchmarks/`, `tools/`, and the shared runtime artifact workspace `outputs/` at the root:
- `tests/` is the cross-layer verification suite, with test modules grouped or named by layer and integration scope.
- `benchmarks/` contains reproducible cross-layer evaluation cases and datasets.
- `tools/` contains repository-wide maintenance utilities and temporary compatibility entry points. Layer-specific execution tools should live with their owning layer.

Layer-3 implementation subpackages should be created when there is a real implementation boundary and callers/tests can be migrated. Avoid empty placeholder packages and avoid moving files solely for visual symmetry.


## Layer-2 source-reference policy

Layer-2 notation instances must not embed duplicated copies of source images or maintain per-instance `references/` directories. Original witnesses, acquisition records, rights information, and research assets remain in Layer 1. Each Layer-2 instance records traceability through provenance metadata, preferably using stable source IDs and repository-relative Layer-1 paths (or public URLs), with source role, license/rights, retrieval date, and SHA-256 where available. This keeps the notation instance portable within the repository while preserving the evidence chain.

A machine-readable score is authoritative only when its instance metadata explicitly declares it canonical. Human-readable PDF/SVG files are derived renderings when generated from that score; if a human-authored score is the source, its authority must instead be recorded explicitly.


## Layer-2 directory reset (2026-12-19)

The active Layer-2 notation-instance tree has been reset: only the legacy Shu Dao archive is retained from the previous data directories. A fresh empty `instances/` directory is reserved for future instance packages. Retired non-legacy examples are removed from the working tree but remain recoverable from Git history. Original source witnesses remain in Layer 1 and are linked by provenance rather than copied into Layer 2.


## Layer-2 directory reset (2026-12-19)

The active Layer-2 notation-instance tree has been reset: only the legacy Shu Dao archive is retained from the previous data directories. A fresh empty `instances/` directory is reserved for future instance packages. Retired non-legacy examples are removed from the working tree but remain recoverable from Git history. Original source witnesses remain in Layer 1 and are linked by provenance rather than copied into Layer 2.


## Layer-3 real-calligraphy realization outputs

Layer 3 owns the concrete artifacts generated when a CRS is realized by a human, robot, computer, hybrid performer, or another realization backend. These artifacts are downstream products of the Layer-2 notation instance; they are not notation instances and must never replace or modify the authoritative source score.

The repository-level `outputs/` directory is the shared runtime artifact workspace. It is intentionally outside the three implementation layers so that both this project and the broader UNH-AGI orchestration can consume generated results. Producer-specific subdirectories keep outputs organized:

```text
outputs/
└── real_calligraphy/
        └── <realization_id>/
            ├── realization.json
            ├── crs.json
            ├── output.svg
            └── [optional PNG, PDF, animation, or other media]
```

The exact files depend on the output formats produced. The output package should include a manifest (`realization.json`) that records at least:

- unique realization ID and creation timestamp;
- source Layer-2 notation instance ID, version, and content hash;
- CRS schema/version, CRS ID, and content hash;
- realization engine name/version and relevant dependency versions;
- selected brush/material/performer/rendering configuration and random seed where applicable;
- output file names, media types, and SHA-256 hashes;
- links to provenance records for inferred, configured, and generated CRS fields;
- validation status and warnings.

Keep the CRS used for execution with the realization package, or retain an immutable, resolvable reference and hash if it is stored elsewhere. Preserve the original score unchanged. Distinct engine/configuration choices produce distinct realization IDs and outputs; do not overwrite a prior realization silently.

Generated media may be large or reproducible. The output workspace is therefore a runtime artifact area, not a new source-of-truth directory: commit schemas, manifests/examples, and small intentional fixtures, but normally exclude generated run outputs from Git. Human-facing exports such as SVG, PNG, and PDF are derived from the CRS and should retain their manifest provenance.

Layer 1 generates human-readable notation score sheets (PDF/SVG) from authored notation; their resulting documents are stored alongside the corresponding Layer-2 notation instance. The root `outputs/real_calligraphy/` workspace is reserved for actual calligraphy produced by realizing a CRS.
