<!-- Copyright (c) 2025-2026 Lican Huang. Licensed under the MIT License. -->

# Independent Source-Grounded Study: Li Bai's 《静夜思》 in Kaishu

**Study date:** 2026-12-18  
**Study type:** AI-led source research and project-state analysis  
**Status:** Initial research synthesis; not a human-certified calligraphy curriculum and not a completed RSL experiment.

## 1. Purpose

This record demonstrates how Layer 1 should learn calligraphy without requiring a human to supply every fact. The learner discovers authoritative resources, extracts bounded claims, compares sources, applies the claims to a concrete poem, identifies what remains unknown, and turns the findings into a testable RSL research plan.

The example is Li Bai's 《静夜思》 in beginner Kaishu. The goal is not to imitate a single image blindly. It is to learn general Kaishu principles, apply them to the poem, then use a lawful and well-documented exemplar to test notation and implementation.

## 2. Sources studied and what they support

### S1 — Asian Art Museum, "An Introduction to Chinese Calligraphy"

URL: https://education.asianart.org/resources/an-introduction-to-chinese-calligraphy/

Institutional educational resource. It explains the five major scripts, distinguishes formal Kaishu from more fluid Xingshu and Caoshu, describes character placement within an imagined square, and relates rhythm and flow to character size, ink darkness, and writing speed.

**Extracted claims:**
- Kaishu is a formal, legible script with distinct strokes; Xingshu and Caoshu allow more fluidity and connection.
- Script and an individual calligrapher's style are different concepts.
- Rhythm and flow involve size, ink contrast, and speed, not merely equal spacing.
- Brush, paper, and ink interact; ink loading and brush state affect visible outcomes.

**Use in this project:** support the beginner Kaishu choice, script separation, and the structure/rhythm/performance dimensions. It does not provide character-specific stroke order for this poem.

### S2 — The Metropolitan Museum of Art, Dawn Delbanco, "Chinese Calligraphy"

URL: https://www.metmuseum.org/zh/essays/chinese-calligraphy

Museum art-historical essay. It describes calligraphy as a balance of order and dynamism, discusses character balance and proportion, the flexible hair brush, ink loading, pressure and speed, and traditional vertical columns read from right to left.

**Extracted claims:**
- Stroke order contributes to balance, proportion, memorization, and continuous rhythm.
- Kaishu articulates individual strokes through complex brush movements and integrates them into a balanced character whole.
- Brush flexibility, tip/side use, pressure, speed, and ink loading affect stroke appearance.
- Traditional page composition commonly uses vertical columns read right to left.
- Artistic freedom operates within learned conventions; rules and expressive variation are not opposites.

**Use in this project:** support character-level structural analysis, page-level reading conventions, and a distinction between symbolic stroke semantics and Layer-3 performance parameters. The essay is general art history, not a per-character manual.

### S3 — Columbia University, Asia for Educators, "Chinese Calligraphy"

URL: https://afe.easia.columbia.edu/special/china_1000bce_calligraphy.htm

University teaching resource with a staged introduction and practical brush exercises.

**Extracted claims:**
- Characters consist of ordered brushstrokes; the teaching material introduces rhythm and design as part of learning.
- Its regular-script section describes line-width modulation and more upright verticals, and says students traditionally master regular script before moving to other styles.
- It contrasts the more fluid movement and joined strokes of running script with regular script.
- The practical exercises ask learners to observe the effects of brush grip, ink state, and speed rather than treating strokes as static outlines.

**Use in this project:** support the staged beginner curriculum and controlled experiments with brush/ink variables. Its pedagogical statements should be treated as teaching guidance, not universal historical law.

### S4 — Smithsonian National Museum of Asian Art, "Two Poems by Li Bai in cursive script"

URL: https://asia-archive.si.edu/object/F1987.1/

Collection record for Dong Qichang's early-17th-century handscroll, accession F1987.1. The object is identified as cursive/running-cursive calligraphy and is read right to left. The record states that usage conditions apply to the image; it also contains a CC0 notice for the image, which must be checked against the specific asset and terms before reuse.

**Use in this project:** a useful example that Li Bai's poetry has been treated as calligraphic subject matter across periods and scripts. It is NOT the same poem 《静夜思》, is NOT Kaishu, and must NOT be used as the target image for the present Kaishu whole-poem comparison. It may later serve as a separate script/style study, with source metadata retained.

## 3. Synthesized knowledge for the Kaishu learner

The sources support the following initial learning model:

1. Learn the script category before learning a master's personal style. Kaishu is the controlled baseline; do not mix its stroke rules with Xingshu or Caoshu abbreviations.
2. Learn stroke families and character-specific sequences separately. A family label such as 横 or 撇 is not a complete description of the subtype, brush entry, turn, lift, or ending.
3. Analyze a character as a structured whole: components, relative proportion, support, center of gravity, stroke spacing, density, and white space.
4. Analyze a line as a relation among characters: sequence, size, spacing, axis, density, continuity, and cadence.
5. Analyze the page as a composition: orientation, columns, reading direction, margins, line relations, visual flow, and intentional blank space.
6. Treat brush and ink as a dynamic performance system. Pressure, speed, ink state, brush-tip use, and gesture affect the result, but exact historical values require direct instructional or time-based evidence.
7. Separate script conventions from an individual style and from editorial choices made for a teaching composition.

These are source-supported general principles. They do not establish the exact appearance or execution of any individual character in 《静夜思》.

## 4. Applying the study to 《静夜思》

### Text and scope

The current project score uses this 20-character simplified-text variant, arranged as four five-character verses:

- 床前明月光
- 疑是地上霜
- 举头望明月
- 低头思故乡

The score itself records that the exact text edition is still pending selection. The four-line division is the poem's textual organization; a proposed four-column vertical page layout is an editorial teaching design, not a claim about a historical manuscript.

### What the current score already contains

Current artifact:
`layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_symbolic_score_v0.5.json`

The artifact uses the CWSR structure/rhythm/performance dimensions and the stroke/character/line/page/whole-work levels. It contains per-character stroke plans and source references to GF 0023-2020 for primary stroke-feature classification. It also explicitly leaves detailed subtypes and many execution fields unresolved.

The score is a draft, not a finished historically grounded performance score.

### A concrete first character: 床

The current score records 床 as a seven-stroke character and gives the primary feature-family sequence:

`点 → 横 → 撇 → 横 → 竖 → 撇 → 点`

It provisionally describes the component topology as semi-surrounding, with 广 over 木. This is a useful starting hypothesis for a structural lesson, but the relative component proportions, exact white-space relations, and brush execution are not established by that label.

A responsible next study should:
- verify the character-specific sequence against the cited standard and an independent character reference;
- locate legible Kaishu examples of 床 in lawfully usable exemplars;
- compare component placement and stroke proportions across more than one exemplar;
- record common structure separately from exemplar-specific style;
- avoid deriving pressure, speed, brush angle, or historical gesture from a static glyph image.

### Known gaps across the poem

The repository's RSL comparison README records that the current score has unresolved primary-family events for 疑、霜、望. These must remain unresolved until verified; the learner must not infer missing labels from visual plausibility.

The score's structure annotations are provisional. Its rhythm, accents, dynamics, and expressive arc are editorial choices for a teaching score, not historical performance facts.

## 5. RSL: how the project should learn from its own attempts

The existing RSL controller and CWSR simulator provide the right overall loop:

1. Layer 1 researches and records source-backed knowledge.
2. Layer 2 stores an immutable, versioned score candidate.
3. Layer 3 compiles the score to a separate implementation instance and renders it.
4. A comparator evaluates the result against one fixed, lawful reference.
5. Evidence-labelled findings return to Layer 1 as pending feedback.
6. A revised candidate is created and the loop repeats within explicit limits.

Relevant implementation:
- `layer3_implementation/rsl/recursive_self_loop.py`
- `layer3_implementation/rsl/cwsr_simulator.py`
- `layer3_implementation/rsl/reference_comparison/compare_poem.py`
- `layer3_implementation/rsl/reference_comparison/libai_jingyesi_reference_manifest.json`
- `layer1_intelligence/notation_authoring/feedback_schema/export_rsl_run.py`
- `layer1_intelligence/notation_authoring/curricula/rsl_feedback_to_curriculum.py`

### Current RSL blockers

- The whole-poem reference manifest has no locally acquired immutable reference image, no verified image hash, and no character crop boxes. Therefore the comparator cannot produce valid whole-poem or character metrics yet.
- The currently listed exact-poem image candidate is attributed by its hosting page to Tian Yingzhang, but the rights record is unresolved. It must not be committed or redistributed without permission or a suitable license.
- The generated geometry batch is a low-confidence procedural bootstrap, not a reconstruction of the characters.
- The comparator currently measures page/character geometry (silhouette, Chamfer, projection). It does not establish historical authenticity, artistic quality, brush action, or correct stroke semantics.
- Component/stroke metrics require reliable segmentation and correspondence; they must remain omitted until those are available.
- The current RSL controller is callback-driven. It does not itself discover sources, author improved notation, or decide which machine findings are true.

### Required next RSL experiment

1. Select a lawful, exact-text Kaishu reference image (permission-granted, licensed, or verified public domain). If no such source is available, create a new commissioned/reference performance with documented authorship and rights.
2. Acquire the image locally; record source page, attribution, license/permission, asset hash, and immutable storage location.
3. Mark the 20 character boxes and the four line groups; preserve the original image and crop manifest.
4. Render a baseline candidate. Keep all procedural geometry visibly labelled as procedural and do not call it a completed calligraphy reconstruction.
5. Compare page and character metrics under a documented registration policy. Keep unsupported stroke/component metrics absent.
6. Export per-iteration RSL feedback. Review each discrepancy and classify it as a notation gap, knowledge gap, geometry gap, rendering gap, reference/alignment issue, or unresolved finding.
7. Use accepted findings to propose a knowledge or notation revision. Do not silently overwrite verified knowledge or the source score.
8. Run the next candidate against the same fixed reference. Track best candidate, hashes, objective components, and stop reason.

### Better objective design

Do not optimize one pixel score. Use separate, observable dimensions:
- character identity and stroke-count/order agreement, only where the source sequence is verified;
- character silhouette and component topology;
- proportion, spacing, and negative-space distribution;
- line rhythm and page composition;
- ink appearance only when scan/photo conditions make comparison fair.

A geometric improvement must not automatically be interpreted as a calligraphic or historical improvement. Machine feedback remains pending review until evidence is examined.

## 6. What "learning by itself" should mean in this project

For this project, independent learning is an operational research capability, not a claim that a chat model changes its underlying model weights during a conversation.

Layer 1 should be able to:
- discover and rank sources using provenance and evidence quality, not popularity alone;
- read and compare multiple sources;
- extract claims with source locators and confidence;
- detect missing knowledge and conflicting claims;
- formulate targeted research questions;
- create structured knowledge proposals and notation candidates;
- use Layer-3 results to decide what to study next;
- preserve rejected hypotheses, uncertainty, source changes, and revision history.

Human experts remain valuable reviewers and can correct the learner, but the AI should not require a human to provide every fact or every next learning task. Human review is a quality gate for high-impact changes, not the only learning mechanism.

## 7. Immediate implementation sequence

1. Create a Layer-1 source-research record format and a source acquisition/review workflow.
2. Build a Li Bai study record from the sources above and link each extracted principle to its source.
3. Resolve the poem's text edition and the three missing stroke-family cases.
4. Acquire a lawful fixed Kaishu reference and annotate all 20 characters.
5. Connect the current score, simulator, comparator, and RSL controller in a reproducible run script.
6. Add tests for provenance, fixed-reference immutability, unresolved data, candidate versioning, and feedback export.
7. Only after the pipeline is operational, expand the learner from this poem to unseen characters and additional Kaishu exemplars.

## 8. Source register

| ID | Source | Role | Limits |
|---|---|---|---|
| S1 | Asian Art Museum, An Introduction to Chinese Calligraphy | Script distinctions, rhythm, brush/ink overview | General education, not character-level authority |
| S2 | The Metropolitan Museum of Art, Chinese Calligraphy | Art history, brush/ink, balance, page conventions | General essay, not a stroke-order manual |
| S3 | Columbia University, Asia for Educators, Chinese Calligraphy | Beginner pedagogy and practice | Teaching resource, not universal historical rule |
| S4 | Smithsonian National Museum of Asian Art, Two Poems by Li Bai in cursive script | Object metadata and separate Li Bai calligraphy case | Different poems and script; image rights conditions must be checked |

## 9. Status and limitations

This is a source-grounded initial study carried out for this project. It is not a claim of expert certification, a completed autonomous web-crawling agent, a completed RSL run, or a validated final score. No RSL metrics are claimed because the fixed reference image and character crops are not yet available. Tests and CI have not been run as part of this research note.

 
## 10. Follow-up source study and concrete learning output

A more specific source search was then performed for the first character, 床.

### S5 — GF 0023-2020, 床 row in the seven-stroke table

URL: https://jwc.hntou.edu.cn/yywz/zlxz/202403/P020240321636511685938.pdf

The located table row gives 床 as seven strokes and records the stroke-order feature codes:

`4 1 3 1 2 3 4`

This matches the current score's family sequence:

`点 → 横 → 撇 → 横 → 竖 → 撇 → 点`

This is the strongest source in this small study for the standard primary stroke sequence. It does not specify the calligraphic subtype, brush entry/exit, pressure, speed, or a specific calligrapher's style.

### S6 — Taiwan Ministry of Education, Dictionary of Chinese Character Variants, A01203 床

URL: https://dict.variants.moe.edu.tw/dictView.jsp?educode=A01203

The dictionary's standard-form note states: 「广」下作「木」，中豎不鉤，寫法參「木」字。

This supports the standard component arrangement (广 above 木) and the unhooked central vertical in 木. It does not provide measured proportions or a calligraphy-exemplar-specific style. The score's semi-surrounding classification remains an analytical label; the cited dictionary passage confirms the component arrangement but does not itself assign that taxonomy.

### S7 — Wikimedia Commons, Regular-script-samples.svg

URL: https://commons.wikimedia.org/wiki/File:Regular-script-samples.svg

The file is a CC0 vector-tracing comparison of regular-script samples attributed to premodern inscriptions by Ouyang Xun, Ouyang Tong, Yan Zhenqing, Liu Gongquan, and Zhao Mengfu. It is a useful lawful comparative resource for broad Kaishu conventions and differences among models. It is not a copybook of 《静夜思》 and should not be treated as a source for 床 unless the relevant glyph is present in a selected sample.

### S8 — Jiangyou Li Bai Memorial Museum, 1980 Gao Shukai cursive-script 《静夜思》

URL: https://lbjng.cn/cp/sh/20250714160333164877/

The museum catalogue identifies an exact-poem cursive-script banner on paper by Gao Shukai (1918–2006). This is valuable metadata for a separate cursive-script study, but it is not a Kaishu model. The catalogue does not establish an image reuse license; the image is not acquired or reused.

### Concrete Layer-1 output

Added machine-readable learning result:

`layer1_intelligence/notation_system_develop/knowledge/self_study_li_bai_jingyesi_kaishu_char01_chuang_output.json`

The record separates:
- the standard seven-stroke sequence and source codes;
- the dictionary-supported component arrangement;
- the still-provisional structural classification;
- editorial rhythm;
- unknown brush-performance details;
- unresolved proportions and glyph-specific geometry.

This is a real structured research output derived from the current score and the newly located sources. It is not a rendered calligraphy character and not a completed RSL result.

### Updated next step

The first character now has a better evidence base for stroke sequence and standard component description. The next useful research step is to locate a lawful Kaishu exemplar that actually contains 床 (or a comparable form of 广 and 木), then compare multiple premodern models before assigning proportions or a style profile. The exact-poem museum example is cursive and cannot be substituted for the Kaishu target.

 
### Layer-2 candidate created from the new evidence

A separate candidate score was added:

`layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_symbolic_score_v0.8.0_candidate.json`

It is based on the existing score version 0.7.0. The candidate updates only the first character's evidence record: the standard component arrangement is now linked to the Ministry of Education dictionary, while the semi-surrounding classification, proportions, center of gravity, white-space balance, and brush performance remain provisional or unknown. The seven-stroke sequence is retained from GF 0023-2020. The candidate is marked pending domain review; the previous score file remains unchanged.
