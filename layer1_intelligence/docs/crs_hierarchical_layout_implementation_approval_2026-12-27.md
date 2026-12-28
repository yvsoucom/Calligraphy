<!-- Copyright (c) 2025–2026 Lican Huang. SPDX-License-Identifier: MIT. See the repository-root LICENSE file. -->

# CRS hierarchical layout implementation approval — 2026-12-27

**Record type:** User approval of implementation scope; implementation execution blocked pending a runnable repository workspace  
**Repository:** `yvsoucom/Calligraphy`  
**Branch:** `research/three-layer-agi`  
**Master:** Must remain untouched; no merge is authorized.

## User approval

The user explicitly approved the previously audited CRS hierarchical layout proposal and requested that this discussion be saved. Approval covers implementation on the branch above, within the scope below. It does not authorize changing the authoritative Layer-2 score, merging the branch, or modifying `master`.

## Approved architecture

1. Introduce a deterministic Layer-3 layout module at `layer3_implementation/crs/realization/layout.py`.
2. Use hierarchical normalized coordinate frames:
   - Page frame: dimensions, units, orientation, margins and content rectangle.
   - Page layout: calculate line/column regions from writing mode, direction, order, line count and spacing constraints.
   - Line frame: anchor, extent, alignment, direction and ordered character slots.
   - Character frame: normalized local frame, nominal cell/box, anchor, scale and optional offset/rotation.
   - Apply transforms in the explicit order character → line → page → output.
3. Keep Layer-2 composition semantics in WORK; Layer 3 owns coordinate resolution, transforms and rendering. RHYTHM and PERFORMANCE remain semantically distinct and inherited/overridden through the hierarchy.
4. Use A4 portrait (210 × 297 mm) as a default print/export profile only when the source page format is unspecified. Do not write this implementation choice back into the Layer-2 score or present it as historical page evidence.
5. Preserve neutral normalized margins (initially 0.08) and allow explicit/evidence-backed layout overrides. Record whether values are explicit, inherited, composer defaults or Layer-3-derived.
6. Support optional character-local Jiugongge 3×3 and 9×9 guides. They are advisory layout references only and must not constrain, generate or alter source stroke trajectories.
7. Keep source median-point geometry in the character-local frame and transform it without fabrication. Missing geometry and unsupported stroke types remain explicit. Overflow must be reported rather than silently clipped, compressed or distorted.

## Audited Li Bai baseline and invariants

The audited fixture contains one page, four vertical lines/columns and five characters per line (20 characters total):
- 床前明月光
- 疑是地上霜
- 举头望明月
- 低头思故乡

The existing simulator regression baseline is:
- 153 stroke realization entries in the CRS fixture;
- 42 strokes simulated from source geometry;
- 111 unresolved strokes;
- 3 characters with source geometry and 17 unresolved/partial characters.

The implementation must preserve the authoritative Layer-2 source score and its provenance. Layout transforms are implementation results, not source geometry or historical evidence. Geometry coverage and source geometry hashes must remain unchanged.

## Intended implementation files

Existing files expected to be updated:
- `layer3_implementation/crs/schemas/profiles/calligraphy-realization.schema.json`
- `layer3_implementation/crs/validation.py`
- `layer3_implementation/crs/realization/context.py`
- `layer3_implementation/crs/realization/page.py`
- `layer3_implementation/crs/realization/line.py`
- `layer3_implementation/crs/realization/character.py`
- `layer3_implementation/crs/realization/geometry.py`
- `layer3_implementation/crs/realization/rendering.py`
- `layer3_implementation/crs/realization/simulator.py`
- `layer3_implementation/crs/realization/report.py`
- `tests/test_crs_simulation.py`
- relevant Layer-3 realization README files.

New file:
- `layer3_implementation/crs/realization/layout.py`

The Layer-1 Composer layout profile should remain unchanged in the first implementation unless a concrete incompatibility is demonstrated. Prefer keeping A4 selection in the Layer-3 output configuration. If the profile schema requires an incompatible change, increment its version and document migration; do not silently reinterpret existing fields.

## Required validation

- Draft 2020-12 schema validation for both CRS schemas and the unchanged authoritative fixture.
- Unit conversion and A4 portrait/landscape, square and custom page formats.
- Margin/content rectangle bounds and supported writing directions.
- Correct line order, character anchors, variable line lengths/counts and deterministic spacing.
- Explicit/inherited/default/Layer-3-derived precedence and provenance.
- Optional Jiugongge 3×3 and 9×9 guide behavior; prove toggling a guide does not alter source stroke paths.
- Character scale/offset/rotation and known-point transform tests, including transform order and bounds.
- Overflow reporting; no silent clipping, compression, distortion or invented geometry.
- Input/score/fixture immutability and source geometry hash preservation.
- Li Bai regression invariants: 20 characters, 153 CRS strokes, 42 simulated, 111 unresolved.
- Focused CRS tests, full repository test suite, and visual inspection of SVG/PNG/report artifacts.
- Confirm branch remains separate from `master`; no merge.

## Execution status and environment limitation

Approval is recorded, but implementation has **not** been applied in this operation. The current execution environment has no mounted repository checkout, and an attempt to clone the branch failed because the environment could not resolve `github.com`. The GitHub connector can read individual files and perform remote file writes, but it does not provide a runnable local checkout for the required coordinated edits, test suite, generated-artifact inspection and regression checks.

To avoid making untested multi-file changes or claiming validation that did not run, implementation is paused until a repository workspace is available (for example, the repository checkout attached to the project or a working local repository session). No source code, schema, fixture, score or generated artifact was changed by this approval record. `master` remains untouched.
