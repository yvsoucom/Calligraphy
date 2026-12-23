Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Initial Kaishu Stroke and Component Registries

**Date:** 2026-12-12  
**Status:** Initial implementation committed; review required  
**Branch:** `research/three-layer-agi`

## Added artifacts

- `layer2_notation/notation_system/taxonomy/kaishu_stroke_type_registry_v1.0.json`
- `layer2_notation/notation_system/taxonomy/kaishu_component_registry_v1.0.json`
- `layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_component_decomposition_v1.0.json`

## Registry contents

The stroke registry starts with nine principal Kaishu families: 点、横、竖、撇、捺、提、折、钩 and 复合笔画. It also records traditional brush-method vocabulary and qualitative pressure/ink terms separately from the stroke family definitions.

The component registry contains a starter set of reusable components. Each component references stroke-family IDs. These references identify vocabulary used by the component; they are not a verified ordered list of physical stroke events.

The 《静夜思》 decomposition dataset covers all 17 unique characters. Clear examples include 明 = 日 + 月, 地 = 土 + 也, 低 = 亻 + 氐, 思 = 田 + 心, and 故 = 古 + 攵. Ambiguous or incomplete cases are explicitly marked provisional, partial or unresolved.

## Validation

The three JSON files were fetched back from GitHub and parsed. All component-to-stroke references and character-to-component references resolved. The character dataset contains 17 records, matching the poem's 17 unique characters.

## Constraints

- Do not infer whole-character stroke order by concatenating component stroke-family references.
- Keep standard stroke order separate from component decomposition and brush-performance annotation.
- Do not assign unsupported per-stroke brush method, pressure or ink quality.
- Keep geometry, coordinates, grids, paths and machine trajectories out of Layer 2.
- Treat the decompositions as provisional until reviewed against a selected Kaishu model and reliable teaching references.

## Next work

Review and refine decompositions; add explicit ordered stroke instances only after character-level source verification; then add automated schema/reference tests and integrate validated references into a future score version.
