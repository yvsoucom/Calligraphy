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


## Independent source-grounded study example

`../../records/studies/self_study_li_bai_jingyesi_kaishu_v1.md` records an AI-led study using institutional
and university sources, applies the extracted principles to Li Bai's 《静夜思》,
and defines the next RSL experiment. Treat it as an initial research synthesis,
not expert certification or a replacement for source-level evidence and review.

 
The concrete first-character output for 床 is stored in
`../../records/studies/self_study_li_bai_jingyesi_kaishu_char01_chuang_output.json`. It records the
GF 0023-2020 seven-stroke sequence, the Ministry of Education dictionary's
standard component description, and the remaining unknowns. It is a research
record, not a brush rendering.

 
The source-grounded Layer-2 candidate is
`layer2_notation/notation_instance/legacy/obsolete_score_drafts/libai_jingyesi_kaishu_machine_score_v0.8.0.json`.
This is a historical v0.8.0 score, not an active v1.2.1 candidate. The active
CWSR v1.2.1 instances are under `layer2_notation/notation_instance/instances/`.
