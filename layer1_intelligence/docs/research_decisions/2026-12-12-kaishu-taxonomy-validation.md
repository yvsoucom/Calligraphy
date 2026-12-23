Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Kaishu Taxonomy Validation and Open-World Character Registration

**Date:** 2026-12-12  
**Branch:** `research/three-layer-agi`  
**Status:** Implementation added; local Python test execution remains to be run in the user's checkout.

## Goal

Add repeatable structural checks for the reusable Layer 2 Kaishu stroke and component catalogues, protect existing versioned character data, and ensure that an unfamiliar character can be registered without fabricating a component decomposition or stroke order.

## Implementation

### New files

- `layer2_notation/notation_system/validation/__init__.py`
- `layer2_notation/notation_system/validation/kaishu_taxonomy.py`
- `tests/test_kaishu_taxonomy_validation.py`
- `tools/validate_kaishu_taxonomy.py`

### What the validator checks

1. Required stroke fields, unique stroke IDs, script consistency and parent-family references.
2. Required component fields, unique component IDs, script consistency and alias structure.
3. Existing 《静夜思》 v1.0 character records for duplicate characters and missing component references.
4. Generic character-composition records for required fields, allowed status values, component/stroke references, sequence indexes, evidence and the rule that a verified stroke order must contain only verified stroke events.
5. Open-world registration: a new glyph may be recorded with an unresolved element, empty stroke-order list, unknown stroke-order status and explicit unknown evidence.

### Version compatibility

The existing 《静夜思》 decomposition is version 1.0 and references the v1.0 component registry. The validator therefore checks that dataset against its matching v1.0 registry, rather than silently judging old identifiers against the expanded v1.1 registry. The v1.1 registry is checked independently.

## Structural checks performed during implementation

Fetched the committed JSON assets from the feature branch and checked their data relationships:

- 32 unique Kaishu stroke entries.
- 67 unique Kaishu component candidates.
- 17 unique characters in the existing poem dataset.
- All poem component references resolve against the matching v1.0 component registry.
- No duplicate IDs, missing parent-family references, script mismatches or duplicate aliases were found in the v1.1 catalogues.
- A sample unknown-character registration for 龘 contains all required schema fields while leaving stroke order unknown.

These checks are data-integrity checks performed against the committed JSON content. The Python unittest suite has been added but was not executed in a local checkout during this remote repository edit.

## Commands to run locally

From the repository root:

```bash
python tools/validate_kaishu_taxonomy.py
python -m unittest discover -s tests -p 'test_kaishu_taxonomy_validation.py'
```

## Important limitations

- Passing validation means structural consistency only. It does not certify calligraphic correctness, component segmentation, stroke glyph appearance, historical practice, or the stroke order of any character.
- The 32 stroke entries and 67 component candidates remain curated reference inventories pending glyph/font and practitioner review.
- The current poem decomposition remains provisional.
- The generic character-record validator is a lightweight implementation of the published schema contract, not a full JSON Schema engine.
- No geometry, coordinates, vector paths, numeric pressure, physical trajectories or invented brush-performance cues have been added to Layer 2.

## Next steps

1. Run the two commands above in the local project and report any environment/import/test failures.
2. Add source-verified character records for unrelated text, keeping unknown characters unresolved until evidence is obtained.
3. Review Unicode glyph rendering across the fonts used by the project.
4. Add explicit schema validation using a declared JSON Schema dependency if the project chooses to adopt one.
5. After the Kaishu workflow is stable, reuse the validation framework for Xingshu, Caoshu, Lishu and Zhuanshu without conflating their stroke taxonomies.
