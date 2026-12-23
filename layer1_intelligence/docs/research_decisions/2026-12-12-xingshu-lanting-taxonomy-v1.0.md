Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Xingshu Taxonomy v1.0: Wang Xizhi's Lanting Xu

**Date:** 2026-12-12  
**Branch:** `research/three-layer-agi`  
**Status:** Provisional source-supported catalogue; direct image annotation and practitioner review remain open.

## Decision

Develop 行书 as its own script-specific notation catalogue, beginning with the transmitted witness tradition of Wang Xizhi's 《兰亭集序》. Do not derive it by simply transforming the Kaishu registry. Preserve the distinction between general teaching conventions, observations on a selected transmitted copy, editorial analysis, simulation inference, and unknown information.

The autograph is lost. This work therefore studies the surviving copy/rubbing tradition, not the original brush traces. The initial target is the Palace Museum-described 神龙本 tradition, but character-level image locators have not yet been assigned. A future update must name the exact image source and edition before marking observations as source-observed.

## Implemented assets

- `layer2_notation/notation_system/taxonomy/xingshu_stroke_realization_registry_v1.0.json`
  - 12 reusable realization topics: basic-family continuity, inked/implied/absent connections, abbreviation, merged gesture, entry, rounded turning, hook/pick, dot transition, lift/restart, contextual variants.
  - Connection states are explicitly separated: inked, implied, absent, uncertain.
  - Each entry carries evidence and review status.
- `layer2_notation/notation_system/taxonomy/xingshu_component_registry_v1.0.json`
  - 12 candidate component/whole-character families, including 亻, 宀, 木, 林, 山, 竹, 艹, 水, 一 and recurring 之 variants.
  - Candidate decomposition is not asserted as verified; model-specific allographs remain open.
- `layer2_notation/notation_system/taxonomy/xingshu_lanting_character_studies_v1.0.json`
  - 12 candidate character studies drawn from the standard transcription for later image alignment.
  - All character decompositions and stroke orders remain unresolved/unknown. Repeated 之 occurrences are separate study records.
- `layer2_notation/notation_system/validation/xingshu_taxonomy.py`
- `tests/test_xingshu_taxonomy.py`
- `tools/validate_xingshu_taxonomy.py`

## Evidence and source interpretation

1. Chinese senior-high school art textbook, *中国书画* (selective compulsory), Lanting Xu and Xingshu learning unit: https://v3.ykt.cbern.com.cn/65/document/f7a761c407d34224a489ce4b0df0e105/pdf.pdf  
   Supports teaching-level descriptions: pointillism may be reduced or connected; character components relate through echo, balance, avoidance and density; the Lanting Xu copy tradition is an important Xingshu model.
2. Palace Museum Youth, *No. 1 Running Script in the World — Lantingji Xu*: https://young.dpm.org.cn/en/info/1082  
   Supports attribution/context and the fact that the original is lost and copies are the study witnesses.
3. National Palace Museum, Dingwu edition exhibition: https://south.npm.gov.tw/english/ExhibitionsDetailE003110.aspx?Cond=44394d27-cc5d-42cf-bffa-a967969d4275&State=2&appname=Exhibition3113EN  
   Supports the transmission through copies and rubbings and the status of the Dingwu witness.
4. HKU Chinese Calligraphy collection record: https://www.learning.hku.hk/ccch9051/group-24/exhibits/show/chinesecalligraphydevelopment/item/34  
   Supports work identity, running-script classification, 324-character/28-column description and copy tradition.

## Rules

- Do not label a connector as inked unless the image shows a continuous trace. Keep implied movement and absent connection distinct.
- Do not assign exact stroke order from a modern Kaishu standard to a running-script character.
- Do not infer pressure, speed, ink condition, or brush angle from a reproduced or engraved witness without explicit evidence.
- Do not flatten repeated characters into one template; repeated 之 forms are separate occurrences and may differ.
- Do not add coordinates, paths, grids, or physical brush trajectories to Layer 2.
- Candidate component identity is not a claim that a component has the same shape in every character.

## Validation

Run locally:

```bash
python tools/validate_xingshu_taxonomy.py
python -m unittest discover -s tests -p 'test_xingshu_taxonomy.py'
```

The tests are added but must be run in the user's local checkout. The validator checks structural consistency only; it does not certify artistic correctness, image alignment, stroke order, or expert approval.

## Next research phase

1. Select and pin an accessible high-resolution image of one named Lanting Xu witness (e.g. Palace Museum 神龍本 or a specified Dingwu rubbing).
2. Create image locators for each studied character occurrence.
3. Annotate repeated 之 forms separately and compare their structural/performance differences.
4. Only then assign observed component allographs, inked/implied/absent connections, and character-specific stroke events.
5. Obtain practitioner review before promoting any entry from candidate/provisional to verified.
