<!-- Copyright (c) 2025-2026 Lican Huang. Licensed under the MIT License. -->
# Research Decision: Source-Grounded Stroke Types and Stroke Order in Layer 1

**Date:** 2026-12-16  
**Status:** Accepted architecture; source-backed baseline expanded; character-level ingestion remains ongoing.

## User requirement

Stroke types and stroke order may be determined from calligraphy and Chinese-character knowledge retrieved from the web. This knowledge must be preserved in Layer 1 and used to author symbolic scores. This discussion must be saved in the consolidated dialogue log.

## Accepted architecture

- **Layer 1** retrieves standards, educational resources, scholarship and exemplar-specific evidence; normalizes terminology; records provenance; compares variants; and marks confidence/status.
- **Layer 2** authors notation instances. Each character's ordered strokes and stroke types are represented with stable notation IDs and links to Layer-1 knowledge.
- **Layer 3** interprets and renders; it must not independently invent stroke types, segmentation or order.
- A standard sequence is applicable only to the exact character form, jurisdiction and script covered by its source.
- Regular-script order is not automatically the historical segmentation/order in 行書、草書、隸書、篆書.
- Conflicting sources and accepted alternatives remain separate, with provenance.

## Research findings

### Mainland China official standard: GF 0023-2020

The Ministry of Education and National Language Commission's 《通用规范汉字笔顺规范》 specifies stroke orders for 8,105 characters in the Commonly Used Standard Chinese Character Table. It defines stroke as the smallest writing unit in a regular-script Chinese character and stroke order as the sequence and direction of strokes. Its five primary stroke features, in order, are 横（一）、竖（丨）、撇（丿）、点（丶）、折（乛）. Subordinate features are classified in relation to these. This five-feature model is a formal standardization/indexing model, not an exhaustive taxonomy of brushwork.

Primary source: https://www.moe.gov.cn/jyb_sjzl/ziliao/A19/202103/W020210318300204215237.pdf

### Mainland China terminology standard: GF 0017-2013

GF 0017-2013 defines stroke, stroke feature, stroke order, character components and character structure. It requires conformity with referenced standards including GF 3002-1999 for stroke order.

Primary source: https://www.moe.gov.cn/ewebeditor/uploadfile/2015/03/02/20150302164910787.pdf

### Taiwan Ministry of Education resource

The Taiwan MOE Learning Program for Stroke of Chinese Characters publishes 17 basic stroke-order principles. Its FAQ says the resource contains animations for 6,063 characters and explicitly acknowledges accepted alternative orders for some characters (including 戈、方、升). It explains that order can vary with character, component and writing context. This is a separate regional regular-script teaching resource and must not be silently merged with Mainland GF 0023-2020.

Rules: https://stroke-order.learningweb.moe.edu.tw/page.jsp?ID=46&la=1

FAQ and variant discussion: https://stroke-order.learningweb.moe.edu.tw/page.jsp?ID=47&la=1

## Operational rule hierarchy

For a specific character, Layer 1 should prefer: (1) applicable official character-specific standard/database for the exact regional form; (2) recognized MOE character-specific resource; (3) scholarly/university reference; (4) reputable pedagogical reference; (5) explicitly labeled inference from general rules. General rules are useful for retrieval, explanation and consistency checks, but are not sufficient by themselves to assert a complete character-specific sequence.

## Required character-level record

Preserve character, Unicode code point, regional form, jurisdiction, script, stroke count, ordered identities, source terminology, source ID/URL, source glyph/animation reference, status, confidence, alternatives and notes. Never overwrite source terminology with the project's normalized family name.

Sequence status values: official_standard, source_transcribed, cross_source_agreement, inferred_from_rules, exemplar_observed, disputed, unknown, unverified.

## Script-specific boundary

- 楷書: standard regular-script sequences provide an initial baseline for the exact regional form.
- 行書: linking, simplification and altered segmentation require running-script references or exemplar observation.
- 草書: conventionalized abbreviation and connected forms require specialist cursive references.
- 隸書: preserve clerical-specific forms and proportions; use regular-script order only as a cautious comparison baseline.
- 篆書: distinguish seal-script traditions and historical forms; do not assume modern regular-script decomposition/order applies.

## Files updated

- `layer1_intelligence/notation_authoring/reference_source/standard_stroke_knowledge.json` — version 1.1.0; official regional feature models, source-backed rules, character-level evidence policy and Layer-1 workflow.
- `layer1_intelligence/notation_authoring/reference_source/sources.json` — added GF 0023-2020, GF 0017-2013, Taiwan MOE rules and FAQ.
- `layer1_intelligence/notation_authoring/reference_source/README.md` — clarified regional scope and evidence requirements.

## Next work

1. Retrieve exact sequences for characters in Li Bai's 《靜夜思》 from the applicable standard and record exact character forms.
2. Compare Mainland and Taiwan resources where applicable; preserve regional differences.
3. Build a structured character-level sequence dataset with source IDs and validation.
4. Only then replace Layer-2 unverified placeholders with evidence-backed stroke types and order.
5. For the Lishu example, obtain Lishu-specific evidence rather than copying a Kaishu sequence.

## Validation status

- [IMPLEMENTED] Layer-1 knowledge and source register updated.
- [IMPLEMENTED] Official source URLs and scope recorded.
- [OPEN] Character-by-character sequence ingestion is not complete.
- [OPEN] Existing unverified score placeholders remain unverified; this general update does not resolve them.
- [OPEN] Run JSON validation and CI after the next integration.
