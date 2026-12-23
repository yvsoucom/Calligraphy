Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Beginner Kaishu Knowledge Foundation

This directory contains reusable, source-backed calligraphy knowledge for notation-system development.

## Current baseline

- `kaishu_beginner_knowledge_v1.json` is the first structured knowledge baseline.
- It follows a conventional beginner learning progression: tools/posture, brush method, stroke forms/order, character structure, line composition, page composition, whole-work organization, rhythm and performance.
- It separates standard teaching knowledge from editorial choices, simulation inferences and unknowns.

## Sources

1. Ministry of Education of the People's Republic of China, `中小学书法教育指导纲要`: https://www.moe.gov.cn/srcsite/A26/s8001/201301/t20130125_147389.html
2. Smithsonian National Museum of Asian Art, `Standard Script (楷書)`: https://asia-archive.si.edu/learn/chinas-calligraphic-arts/standard-script/
3. Taiwan Ministry of Education, `Basic Rules of Stroke Order`: https://stroke-order.learningweb.moe.edu.tw/page.jsp?ID=46&la=1
4. Peking University Library, lecture report on brush method, structure and composition: https://www.lib.pku.edu.cn/2xxzzfw/26xwgg/261xwlb/04cd93dbe62b4897a3366a90fa68d88a.htm
5. Asian Art Museum, `An Introduction to Chinese Calligraphy`: https://education.asianart.org/resources/an-introduction-to-chinese-calligraphy/

## Evidence and optimization policy

Layer-1 agents may propose improvements when sources, examples or validation expose a gap. They must not silently overwrite the active notation grammar. A proposed change should record its source, affected concept, compatibility impact and validation plan. Human/domain review is required before a proposal becomes a registered rule.

A static image can support analysis of visible form and composition, but cannot by itself establish historical brush trajectory, pressure, speed, brush angle or pen-lift timing.

## Validation

Run the structural consistency checks from the repository root:

```bash
python -m layer1_intelligence.knowledge.foundations.kaishu.validate_kaishu_package
python -m unittest tests.test_kaishu_beginner_package
```

The checks verify poem character count/order, four-verse segmentation, source identifiers, the eight-method teaching set, and that unverified stroke sequences remain explicitly untranscribed. They do not replace calligraphy-teacher review.


## Archived example-specific studies

The earlier Li Bai 《静夜思》 self-study, character output, and associated curriculum were moved to `layer1_intelligence/knowledge/legacy/` and `layer1_intelligence/learning/legacy/`. They are preserved as research history only; they are not part of the reusable Kaishu knowledge foundation and are not authoritative source records.
