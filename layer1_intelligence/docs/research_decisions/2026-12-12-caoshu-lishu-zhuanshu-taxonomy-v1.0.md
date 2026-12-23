Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Detailed 草书、隶书、篆书 Taxonomy v1.0

**Date:** 2026-12-12  
**Branch:** `research/three-layer-agi`  
**Status:** Provisional source-supported catalogues; direct witness annotation and practitioner review remain open.

## Decision

Complete the first detailed Layer 2 taxonomy pass for the three scripts not yet covered by dedicated registries: 草书、隶书、篆书. Share schemas and validation patterns, but do not share assumed stroke shapes, component forms, or brush actions across scripts.

## Selected study models

- **草书:** Huaisu 懷素《自叙帖》, a transmitted cursive calligraphy exemplar. Keep 章草、今草、狂草 as distinct historical/style categories; the registry's initial model is a Tang cursive exemplar, not a universal 草书 template.
- **隶书:** Eastern Han 《曹全碑》 (185 CE), studied through its stele/rubbing witness. Rubbing/carved contours do not directly reveal live brush pressure, speed, or pen lifts.
- **篆书:** two explicitly separate model families: 大篆/《石鼓文》 and Qin 小篆. Do not collapse the two into a single seal-script inventory.

## Files added for each script

For each of 草书、隶书、篆书:

- `<script>_stroke_realization_registry_v1.0.json` — 12 candidate stroke/realization descriptors.
- `<script>_component_registry_v1.0.json` — 12 candidate components or analytical units.
- `<script>_exemplar_character_studies_v1.0.json` — 12 study records with unresolved decomposition and unknown stroke order.
- `validation/<script>_taxonomy.py` — structural validator.
- `tests/test_<script>_taxonomy.py` — regression test.
- `tools/validate_<script>_taxonomy.py` — command-line validator.

The taxonomy README now documents all three expansions.

## Research basis

- Metropolitan Museum of Art, Chinese Calligraphy: https://www.metmuseum.org/ru/essays/chinese-calligraphy  
  Historical overview of seal, clerical, running and cursive scripts; abbreviation and linked characters in more cursive writing; brush and ink development.
- Smithsonian National Museum of Asian Art, China's Calligraphic Arts: https://asia-archive.si.edu/learn/chinas-calligraphic-arts/  
  Distinguishes visual tendencies of seal, clerical and cursive scripts and the importance of writing/carving/rubbing as different media.
- Asian Art Museum, Chinese Calligraphy Scripts: https://education.asianart.org/wp-content/uploads/sites/6/2019/09/Chinese_Calligraphy_Scripts.pdf  
  Distinguishes formal/informal scripts and the partly connected semi-cursive versus more abbreviated cursive.
- Smarthistory, Chinese Calligraphy: https://smarthistory.org/chinese-calligraphy-intro  
  Discusses cursive abbreviation and ligatures, Huaisu's 《自叙帖》, and the Cao Quan stele as a clerical-script example.
- Chung Tai World Museum, Cao Quan Stele: https://www.ctwm.org.tw/en/東漢/stele-of-cao-quan  
  Identifies the 185 CE stele and its elegant late-Han clerical style.
- Academia Sinica Museum, Cao Quan Stele: https://museum.sinica.edu.tw/en/collection/5/item/402/  
  Identifies the surviving stele/rubbing as a Han clerical-script artifact.
- Metropolitan Museum of Art, Inscriptions on the Stone Drums: https://www.metmuseum.org/art/collection/search/39890  
  Distinguishes transitional large-seal Stone Drum inscriptions from standardized Qin small-seal writing and describes the rubbing medium.
- Kyoto National Museum, Four Stanzas from Shigu wen: https://knmdb.kyohaku.go.jp/eng/3580.html  
  Documents a later calligraphic study based on Shiguwen and its transmission as an inscription/rubbing.

## Evidence rules

- A category supported by general teaching sources is not automatically an observed feature of a specific character.
- Candidate component lists are not definitive character decompositions.
- All sample character records remain unresolved with unknown stroke order until text-to-image alignment is complete.
- 草书 abbreviations must follow documented conventions or a reviewed exemplar, never arbitrary deletion of Kaishu strokes.
- 隶书 terms such as 蚕头雁尾 and 波磔 are tendencies in selected traditions, not universal requirements.
- 大篆/石鼓文 and Qin 小篆 remain separate model families.
- Carved, cast, and rubbing traces do not by themselves establish original brush motion, pressure, speed, or lift sequence.
- No geometry, coordinates, vector paths, grids, numeric pressure, or physical brush trajectories are introduced into Layer 2.

## Validation

Run locally:

```bash
python tools/validate_caoshu_taxonomy.py
python -m unittest discover -s tests -p 'test_caoshu_taxonomy.py'
python tools/validate_lishu_taxonomy.py
python -m unittest discover -s tests -p 'test_lishu_taxonomy.py'
python tools/validate_zhuanshu_taxonomy.py
python -m unittest discover -s tests -p 'test_zhuanshu_taxonomy.py'
```

The tests are committed but have not been executed in the user's local checkout. Validators check structural integrity only, not calligraphic correctness, transcription, image alignment, stroke order, or expert approval.

## Next step

Pin accessible high-resolution images of the named witnesses, align exact text and character occurrences, annotate each allograph and connection, and obtain practitioner review. Only then promote candidate records to source-observed or verified status.
