Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Five-Script Taxonomy Expansion: Shared Validation, Separate Script Knowledge

**Date:** 2026-12-12  
**Branch:** `research/three-layer-agi`  
**Status:** Shared profile validation implemented; detailed catalogues for four non-Kaishu scripts remain future evidence-led work.

## Decision

Extend the Kaishu validation approach across all five CWSR scripts while preserving script-specific knowledge. Reuse schemas, evidence conventions, registration rules, and validation infrastructure. Do not reuse Kaishu stroke forms or character decompositions as if they were universal.

The five scripts are:

- 楷书 (`kaishu`)
- 行书 (`xingshu`)
- 草书 (`caoshu`)
- 隶书 (`lishu`)
- 篆书 (`zhuanshu`)

## Existing project state

The repository already contains separate qualitative profiles in `layer2_notation/notation_system/taxonomy/scripts/` for all five scripts. They describe broad tendencies, stroke-realization topics, connection behavior, performance focus, cautions, and evidence identifiers.

The detailed Kaishu stroke and component registries are a separate, more developed layer. The four other scripts do not yet have equivalent detailed stroke inventories and component candidate registries. A qualitative profile must not be presented as an exhaustive catalogue.

## Implementation added

- `layer2_notation/notation_system/validation/script_profiles.py`: shared structural validator for all five script profiles.
- `tests/test_script_profiles.py`: regression tests for profile presence, script identity, duplicate realization IDs, missing evidence, and profile mismatch.
- `tools/validate_script_profiles.py`: command-line entry point.
- Updated `layer2_notation/notation_system/taxonomy/README.md` with status and evidence-led expansion order.

## Script-specific rules

### 行书

Treat running script as a continuum. Record actual inked connections, implied movement traces, and absent connections separately. Abbreviation and linkage must be tied to an exemplar; do not equate every touching pair with a ligature.

### 草书

Where relevant, distinguish 章草、今草、狂草. Cursive character forms must be linked to recognized conventions or named exemplars. Never create a cursive form by arbitrarily deleting Kaishu strokes. Preserve logical stroke segmentation separately from continuous physical brush traces.

### 隶书

Record period, stele/model, and school where known. The familiar 蚕头雁尾 pattern is characteristic in many examples but is not mandatory for every horizontal stroke.

### 篆书

Distinguish 大篆 and 小篆 before building detailed inventories. Do not infer brush performance directly from carved or cast inscriptions without supporting evidence.

### Shared infrastructure

Each script will eventually have its own stroke-realization registry and context-sensitive character/component records. Reuse the character-composition schema, evidence model, open-world registration path, and structural validation logic. A component's written form and role may vary by script, position, period, school, and exemplar.

## Source basis

1. The Metropolitan Museum of Art, “Chinese Calligraphy”: https://www.metmuseum.org/pt/essays/chinese-calligraphy — historical development of the five scripts; cursive abbreviation and linking; brush, pressure, speed, and ink as expressive variables.
2. Asian Art Museum, “An Introduction to Chinese Calligraphy”: https://education.asianart.org/resources/an-introduction-to-chinese-calligraphy/ — five scripts, formal/informal distinction, and relationship of rhythm, flow, brush, paper, and ink.
3. Asian Art Museum, “Chinese Calligraphy Scripts” teaching PDF: https://education.asianart.org/wp-content/uploads/sites/6/2019/09/Chinese_Calligraphy_Scripts.pdf — concise comparative descriptions of seal, clerical, standard, semi-cursive, and cursive scripts.
4. Cleveland State University Pressbooks, “Introduction to Chinese Scripts and Basic Writing Skills”: https://pressbooks.ulib.csuohio.edu/intro-to-chinese-calligraphy/chapter/introduction-to-scripts-skills/ — teaching material for script and brush fundamentals.
5. China Culture, “Chinese Calligraphy”: https://en.chinaculture.org/sgfw/2004-07/08/content_256508_3.htm — distinctions among 章草、今草、狂草 and running script.
6. Stanford Encyclopedia of Philosophy, “Aesthetics in Chinese Philosophy: Painting and Calligraphy”: https://plato.stanford.edu/entries/chinese-painting-calligraphy/ — historical and aesthetic discussion of cursive writing and disciplined expressive freedom.

These sources support broad script distinctions and research directions. They do not establish every detailed stroke form, component decomposition, or character-specific writing sequence.

## Validation commands

```bash
python tools/validate_script_profiles.py
python -m unittest discover -s tests -p 'test_script_profiles.py'
```

The profile validator checks structural consistency only. The new Python tests were committed but have not been run in the user's local environment during this remote edit.

## Next phases

1. Run profile validator and tests locally.
2. Select a named exemplar for 行书 and create its stroke-realization registry and character records.
3. Repeat for 草书, 隶书, and 篆书 with their own source evidence and distinctions.
4. Add script-aware component candidates only when supported by exemplar or teaching evidence.
5. Add unrelated-text registration tests per script, including unresolved glyphs.
6. Review glyph display and all records with knowledgeable practitioners.
7. Only after those steps consider any script's detailed inventory ready for a validated release.

## Limitations

No detailed non-Kaishu stroke or component inventory is claimed complete by this change. No new geometry, coordinates, vector paths, numeric pressure, or physical brush trajectories are introduced into Layer 2. The current profiles remain provisional and source-supported at the level of broad qualitative tendencies.
