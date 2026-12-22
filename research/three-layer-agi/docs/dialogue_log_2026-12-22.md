# Calligraphy Discussion Log — 2026-12-22

## Topic

Retaining `libai_jingyesi_v12_scenarios.py` as regression fixtures and integrating it with general notation authoring through Shu Dao mode.

## Decision

Keep `libai_jingyesi_v12_scenarios.py`. Do not delete it or turn it into a second authoring engine.

Its role is to provide stable, reproducible scenario inputs and regression expectations. The scenarios can be supplied to the general authoring pipeline using a Shu Dao input mode. General authoring should then generate the coordinated Layer-2 score instances for the scenario.

## Why retain the scenario module?

The scenario module preserves known test cases and expected properties across refactoring and improvements to notation authoring. It supports regression testing of:

- Source content and character sequence (for the Li Bai `静夜思` example).
- Task requirements and calligraphy/script constraints.
- Required coverage across score scopes, such as stroke, character, line, page, and whole work.
- Cross-module consistency among WORK, RHYTHM, and PERFORMANCE.
- Stable structural and semantic properties of generated instances.

The fixture should hold scenario definitions and expected assertions, not duplicate the general authoring logic or become a separate notation system. Where historical/generated outputs are retained for comparison, they should be clearly identified as regression baselines rather than authoritative new outputs.

## Proposed workflow

1. Load a scenario from `libai_jingyesi_v12_scenarios.py`.
2. Pass it to Layer-1 general notation authoring with `Shu Dao` selected as the input/domain mode.
3. General authoring interprets the scenario against the reusable CWSR notation system.
4. Author three coordinated Layer-2 notation instances:
   - **WORK** — script/work structure, strokes, characters, lines, pages, and composition (章法).
   - **RHYTHM** — timing, intervals, continuity, and rhythmic organization.
   - **PERFORMANCE** — execution/performance instructions, gestures, and performance characteristics.
5. Layer 3 selects suitable interpreters/engines, interprets the coordinated instances, and produces execution/rendering outputs.
6. Regression tests compare generated instances and execution results against fixture expectations.
7. Evaluation/feedback can inform later Layer-1 notation-system engineering and instance-authoring improvements.

## Architecture clarification

CWSR (Shu Dao) is one reusable notation system with three domain modules: WORK, RHYTHM, and PERFORMANCE. These are not three independent notation systems. A particular Li Bai `静夜思` task produces three coordinated score instances under those modules.

The five scripts (楷书、行书、草书、隶书、篆书) are WORK script profiles, not peer modules alongside RHYTHM and PERFORMANCE. Stroke, character, line, page, and whole-work are shared scope levels.

This follows the established three-layer separation:

- **Layer 1:** general coordination, notation-system engineering, and general/specific notation-instance authoring.
- **Layer 2:** reusable notation systems/specifications and task-specific notation instances.
- **Layer 3:** reusable interpretation/implementation capabilities and task-specific interpretation/execution.

The workflow remains: Select/Develop notation system → Author instance(s) → Select implementation → Execute → Evaluate → Revise, with feedback across the layers.

## Implementation guidance

- Retain `libai_jingyesi_v12_scenarios.py` as a fixture source.
- Add or use a Shu Dao input adapter/mode in the general authoring entry point; avoid embedding authoring logic in the fixture module.
- Generate WORK, RHYTHM, and PERFORMANCE instances from the same scenario through one coordinated authoring operation, with shared scenario/work identity and explicit cross-references.
- Keep each generated instance separately identifiable and validatable, while preserving their common provenance.
- Tests should verify that all three instances are generated, that their shared identifiers and references agree, and that each module covers its own required semantics.
- Do not confuse the three score instances with three independent notation systems.
- Keep `master` untouched; this discussion belongs on `research/three-layer-agi`.

## Status

Architectural decision and proposed workflow recorded. This log does not claim that the Shu Dao adapter or three-instance generation has already been implemented or tested.
