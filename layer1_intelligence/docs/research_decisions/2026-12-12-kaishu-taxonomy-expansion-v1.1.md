Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Kaishu Taxonomy Expansion v1.1

**Date:** 2026-12-12  
**Status:** Implemented as an extensible reference catalogue; expert review and automated validation pending  
**Branch:** `research/three-layer-agi`

## Objective

Expand Layer 2 from a poem-specific starter vocabulary toward a reusable Kaishu notation taxonomy that can support arbitrary Chinese text. This release is an extensible baseline, not an exhaustive or fully certified catalogue.

## Added assets

### 1. Stroke registry v1.1

Path: `layer2_notation/notation_system/taxonomy/kaishu_stroke_type_registry_v1.1.json`

Contains 32 named entries:
- Six foundational forms: 点、横、竖、撇、捺、提.
- Twenty-six commonly catalogued derived/compound forms, including 横折、横撇、横钩、横折钩、横折提、横折弯、横折折、横斜钩、横折弯钩、横撇弯钩、横折折撇、横折折折钩、横折折折、竖提、竖折、竖钩、竖弯、竖弯钩、竖折撇、竖折折、竖折折钩、撇点、撇折、斜钩、弯钩、卧钩.

Each entry has a stable ID, name, display glyph, label, kind, definition, script, evidence category and review status. The display glyph is not an executable path and may render differently across fonts. The Chinese name and stable ID are the semantic identifiers; glyph correctness remains reviewable metadata.

### 2. Component registry v1.1

Path: `layer2_notation/notation_system/taxonomy/kaishu_component_registry_v1.1.json`

Contains 67 candidate reusable components and positional forms. Examples include 人、亻、口、囗、日、月、木、水、氵、火、灬、土、山、石、田、雨、宀、广、讠、言、心、忄、手、扌、足、⻊、艹、⺮、虫、鱼、鸟、马、车、舟、金、钅、礻、衤、攵 and others.

Entries are candidates, not universal decomposition rules. A component may be a complete character, positional variant or pedagogical unit. Context-specific differences must be preserved. Homophonous pinyin names must not collide in stable IDs.

### 3. Character composition schema

Path: `layer2_notation/notation_system/schemas/cwsr_character_composition_schema_v1.0.json`

Defines an extensible character record with:
- glyph, script and analysis type;
- decomposition status and ordered elements;
- references to components or individual stroke instances;
- independent stroke-order sequence and verification status;
- evidence/provenance and alternative decompositions;
- explicit unresolved/new-registration pathways.

A character can be registered even if its decomposition or stroke order is not yet known.

## Reference sources

1. SF/Z JD0201002-2010 Appendix A, 汉字笔画名称表: https://www.moj.gov.cn/pub/sfbgw/zwfw/zwfwbgxz/202101/P020210122423060808657.pdf
2. Unicode CJK Strokes proposal N2647: https://unicode.org/irg/docs/n2647-CJKStrokes.pdf
3. Cheng & Tsui, Basic Strokes: https://www.cheng-tsui.com/sites/default/files/ic_1_tb_simplified4th_edition.pdf

These sources support common stroke names and forms. They do not establish a universal exhaustive taxonomy for all calligraphic traditions, nor do they determine stroke-specific brush methods, pressure or ink for a particular model.

## Layer boundary and evidence rules

- Stroke identity, character stroke order, component decomposition and brush performance are separate data dimensions.
- Do not infer a complete character stroke sequence by concatenating component definitions.
- Do not automatically assign 藏锋、露锋、中锋、侧锋、提按, pressure or ink to every stroke.
- Keep uncertain glyphs, aliases, decomposition and source conflicts marked provisional or unknown.
- Layer 2 remains semantic: no coordinates, grids, vector paths, pixel measurements, numeric force or physical brush trajectories.
- Layer 3 may later interpret validated notation into machine-level execution details.

## Current validation status

The registries contain 32 stroke entries and 67 component candidates. JSON files were constructed and committed; automated schema/reference tests and full practitioner review have not yet been completed. The inventory must not be described as exhaustive.

## Next steps

1. Implement automated schema validation and registry-reference tests.
2. Review all display glyphs and stroke-name variants against source tables and fonts.
3. Add context-sensitive component variants and alternative decompositions.
4. Test registration with unrelated texts containing previously unseen characters.
5. Verify each character's complete stroke order independently against authoritative character-level references.
6. Add script-specific taxonomies for 行书、草书、隶书、篆书 while retaining the shared notation framework.
