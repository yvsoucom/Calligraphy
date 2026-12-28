Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Layer 3 — Realization

Layer 3 is the Realization Layer. It interprets immutable Layer-2 score instances and supports realization by human, robotic, computational, or hybrid agents through performer, gesture, material, simulation, and rendering models. The score is the semantic input; dense execution geometry is derived at this layer and must retain provenance and uncertainty.

## Current audited layout

| Current path | Responsibility / status |
|---|---|
| `interpretation.py` | Active symbolic score interpretation, performer variation, and inference provenance. It is not yet the complete CWSR v1.2.1-to-CRS compiler. |
| `knowledge.py` | Active knowledge adapter used by score interpretation. |
| `performance.py` | Active semantic performance vocabulary and timeline compilation. |
| `performers/profiles.json` | Active performer profiles loaded by `interpretation.py`. |
| `instance.py`, `cli.py` | Active, tested machine-notation compiler path with explicit coordinate-bearing input. Keep as a separate compatibility/tooling path until a CRS adapter replaces it. |
| `gesture_utils.py` | Active normalization helper imported by `real_calligraphy/draw_stroke.py`. |
| `real_calligraphy/draw_stroke.py`, `stroke_physics.py`, `svg_renderer.py` | Active legacy geometry-first realization baseline. Retain while the score-first executor is developed. |
| `real_calligraphy/draw_character.py`, `draw_component.py`, `stroke.py`, `stroke_engine.py`, `stroke_plugins.py`, `stroke_registry.py`, `stroke_render_system.py`, `generate_real_calligraphy.py` | Active or compatibility-linked orchestration and rendering path. Do not move until import and API migration is implemented. |
| `real_calligraphy/legacy_ai_artist.py` | Historical performer adapter, but still imported by `cwsr.py` and the legacy raw-score workflow and covered by a compatibility test. Not unused; retain at its current path for now. |
| `real_calligraphy/legacy/draw_strokes_nouse.py` | Unreferenced historical duplicate implementation moved from `draw_strokes_nouse.py`. No repository import or test reference was found. |
| `rsl/` | Active recursive self-loop controller and reference-comparison research tools. The superseded CWSR simulator bridge, its schema, and procedural seed artifacts are archived under `rsl/legacy/`. |
| `assets/fonts/` and `fonts.py` | `fonts.py` is imported by legacy PDF workflows and references DejaVuSans. Two other bundled TTFs have no code references in the repository; their licensing and asset disposition need a separate explicit review. No font files were changed in this audit. |

## Recommended target organization

This is a staged target, not a bulk-move instruction. Introduce package boundaries with adapters and tests before moving active modules.

```text
layer3_implementation/
  crs/
    core/                 # CRS envelope, schemas, validation, source-score linkage
    compiler/             # CWSR v1.2.1 -> semantic realization plan / CRS
    realization/          # renderer-neutral realized events and artifacts
  calligraphy/
    composition/           # spatial constraints and score-level composition
    performer/             # performer profiles and style constraints
    gesture/               # stroke actions, phases, timing, trajectory derivation
    brush/                 # brush profile, tip, orientation, contact and bristles
    ink/                   # loading, transfer, pooling, depletion and drying
    paper/                 # absorbency, texture and spreading
  simulation/
    protocols/             # backend interface and capability declarations
    heuristic/             # current geometry-driven baseline adapter
    taichi_backend/        # future experimental backend, only after benchmark
  rendering/
    svg/                   # SVG writer
    raster/                # PNG/JPEG renderer adapters
    conversion/            # format conversion utilities
  rsl/                     # recursive refinement and reference comparison
  legacy/                  # only genuinely retired modules/artifacts
```

Avoid a package per stroke family or per simulator implementation. Keep stable domain interfaces and plug different performers/backends/renderers into them.

## Audit rules

1. Do not move active code merely because it is old or contains the word `legacy`.
2. Check imports, CLI entry points, tests, documentation examples, and external compatibility shims before every move.
3. Keep CWSR v1.2.1 unchanged. Simulator-specific brush physics and dense trajectories belong in Layer 3.
4. Keep geometry-driven rendering as a baseline until the score-first path passes regression tests.
5. Keep source-score IDs, source-event IDs, provenance, confidence, unresolved status and alternative realizations in derived CRS records.
6. Do not confuse pressure intention with physical pressure, or pressure with rendered width/opacity.
7. Do not move or delete binary font assets without a licensing and dependency decision.

## Scope of the 2026-12-24 directory audit

- Moved only the unreferenced `real_calligraphy/draw_strokes_nouse.py` into `real_calligraphy/legacy/draw_strokes_nouse.py`.
- Added a README explaining the historical archive.
- Kept active modules in their current locations to avoid breaking imports and behavior before package adapters exist.
- Did not modify CWSR, simulator logic, schemas, dependencies, or fonts.
- The CRS rename was validated structurally and with fixture-reference checks. Full Draft 2020-12 meta-schema validation and end-to-end human/robot/computer realization conformance remain outstanding.


**Realization scope:** CRS is performer-neutral. A realization agent can be a human calligrapher, robot, computer-based engine, or hybrid. Simulation and rendering are optional backends, not requirements of the CRS contract. The existing `layer3_implementation/` directory name is retained for repository-path stability; the architectural name of Layer 3 is **Realization Layer**.


## CRS-driven calligraphy simulation baseline

layer3_implementation/crs/realization/calligraphy_simulator.py is the first CRS-consuming computer-realization adapter. It validates a CRS instance, follows the realization hierarchy back to source stroke nodes, and passes source-linked median geometry through the existing StrokePhysics and SVGRenderer components.

- The adapter simulates only strokes with source-linked median_points; it does not call the older CWSR-shaped simulator bridge or the generic procedural seed-geometry helper.
- Median points are treated as dataset-derived geometric guides, not as observed historical brush trajectories. Brush width, pressure, wetness, dry-brush effect and motion are explicitly implementation-selected baseline settings.
- Missing geometry remains unresolved. Placeholder labels in the output are not counted as simulated calligraphy.
- The first Li Bai 《静夜思》 run covers 42 of 153 strokes across 3 of 20 characters. The other 111 strokes remain unresolved because this source score supplies no median geometry for them.
- The workflow writes SVG, PNG and a machine-readable execution/provenance report under artifacts/calligraphy/libai_jingyesi/.
- This is a partial digital realization of the supplied source geometry, not a reconstruction of Li Bai's handwriting or a historical calligrapher's performance.


## CRS hierarchical page layout

The CRS computer-realization adapter derives output page, line and character frames in Layer 3. A4 portrait at 96 DPI is the default export canvas only; it does not imply that the source score or historical witness used A4 paper. The simulator accepts an `output_page` profile for landscape, square or custom output dimensions. Layout uses normalized margins, direction-aware line/character ordering and pitch-derived character cells. Overflow is reported in the run report.

Jiugongge 3×3 and optional 9×9 grids are character-local advisory guides. They are not stroke geometry. Source median points remain in their source-local coordinate frame and are only transformed for rendering; no missing trajectory is synthesized. The committed CRS fixture and Layer-2 CWSR source are not rewritten by the validation workflow.


## Scope of the 2026-12-27 Layer-3 directory audit

- The public CRS simulator remains the current score-driven entry point: `layer3_implementation.crs.realization.simulate_crs_instance`.
- Archived the old CWSR-shaped `rsl/cwsr_simulator.py`, its implementation-instance schema, and its procedural seed SVG/JSON under `rsl/legacy/`. The old bridge had no repository imports or tests, accepted a CWSR-shaped `systems[].characters[].stroke_plan` input, and offered generic procedural family paths. It is superseded by the CRS hierarchy simulator, which accepts a CRS instance and leaves missing source geometry unresolved.
- Kept `rsl/recursive_self_loop.py` in the active RSL package as the reusable orchestration core; it is not yet wired end-to-end to the CRS simulator and should receive dedicated integration tests before being described as an operational closed loop.
- Kept `rsl/reference_comparison/compare_poem.py` as a standalone research utility; no bulk archival based solely on lack of imports.
- Kept `real_calligraphy/legacy_ai_artist.py` and the linked geometry-first renderer modules because existing `cwsr.py`, legacy raw-score workflows, or internal renderer imports still reference them.
- Kept `instance.py`/`cli.py`, `interpretation.py`, `knowledge.py`, `performance.py`, `gesture_utils.py`, and `fonts.py` because they have test, documentation, or workflow references.
- The bundled font files were not moved or deleted. DejaVuSans is loaded by `fonts.py`; the two additional TTF files have no discovered code references, but require a separate licensing/asset decision before disposition.
- No Layer-2 score, CRS fixture, schema contract, or master-branch content was changed by this directory cleanup.
