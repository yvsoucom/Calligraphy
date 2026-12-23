Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Calligraphy Learning Roadmap

**Direction:** Learn calligraphy from authentic, well-documented masters and exemplars, then write arbitrary user-provided or self-composed text in the learned style. The goal is not to reproduce one fixed text across five scripts.

## 1. Learning objective

Train a calligraphy system in a way analogous to human study:

1. Observe and study a master's authentic works and reliable reproductions.
2. Build evidence-backed knowledge of that master's script, stroke realization, character construction, spacing, rhythm, line composition and whole-work organization.
3. Practise on varied characters, words, passages and unseen texts rather than memorizing one benchmark text.
4. Learn reusable principles and style characteristics that generalize to characters and text not present in the training examples.
5. Given arbitrary text, plan and generate a coherent calligraphic work in a selected learned style.
6. Evaluate the result for legibility, structural quality, style consistency, rhythm, composition and fidelity to the learned evidence.

A master is a source of style knowledge and exemplars, not a fixed template to trace. The system must not claim to reproduce the master's hand or authorship.

## 2. Training corpus: masters and exemplars

Start with a small, carefully documented set of masters, expanding as source quality and rights permit.

| Script | Initial master / exemplar direction | Learning purpose |
|---|---|---|
| 楷書 | 顏真卿 — 多宝塔碑; 歐陽詢 — 九成宮醴泉銘 | Stroke articulation, character structure, proportion and regularity |
| 行書 | 王羲之 — 快雪時晴帖 and other authenticated/attributed, well-documented witnesses | Continuity, abbreviation, character linkage and line rhythm |
| 草書 | 懷素 — 自敘帖; 張旭 — documented cursive works | Conventional transformations, continuous movement and expressive rhythm |
| 隸書 | 何紹基 — clerical-script works; Han stele exemplars such as 曹全碑 | Clerical forms, horizontal shaping, structure and variation across traditions |
| 篆書 | 鄧石如 — seal-script works; distinguish large-seal and small-seal traditions | Line consistency, rounded turns, symmetry and seal-script construction |

These are initial study directions, not a claim that one master represents an entire script. Keep master-specific styles separate; do not collapse all examples of a script into one undifferentiated style.

For every asset, record artist attribution, work title, date/period if supported, institution/collection, source URL, image rights/license, reproduction type (original, rubbing, copy, photograph, digital reproduction), image resolution, SHA-256, and review status.

## 2A. Contemporary reference track: 田英章 (Tian Yingzhang)

田英章 (1950–2024) is registered as a **contemporary calligrapher**, distinct from historical masters. His practice is strongly associated with 欧楷 (a modern regular-script approach rooted in 歐陽詢's tradition). His published teaching examples can be useful for studying modern, systematic regular-script instruction, stroke presentation, character construction and pedagogical notation. They are not a substitute for historical exemplars or evidence of Tang-dynasty calligraphy.

The artist record is `layer1_intelligence/knowledge/sources/calligraphy/calligraphers/tian_yingzhang/calligrapher.json`. A user-provided ChatGPT conversation is retained there as a research lead; its full transcript and the exact work/image discussed have not yet been independently retrieved or verified. The conversation URL alone is not evidence of image ownership or reuse permission.

Publisher catalogue records identify Tian Yingzhang as the author of contemporary regular-script and running-script teaching materials, including:
- [Shanghai Jiao Tong University Press: 当代书坛名家钢笔书法教程（第一辑）](https://www.jiaodapress.com.cn/Data/BookContent/12495)
- [Shanghai Jiao Tong University Press: 田英章硬笔书法入门教程（楷书笔画偏旁）](https://www.jiaodapress.com.cn/Data/BookContent/12111)

A 2024 report records his death on 28 September 2024. The corpus must therefore describe him as a deceased contemporary calligrapher, not a living artist. See [The Paper, 2024-09-29](https://www.thepaper.cn/newsDetail_forward_28895607).

**Corpus status:** artist identity registered; no individual work or image has yet been admitted. Before adding a work, identify its exact title/edition/publisher, determine whether it is brush or hard-pen calligraphy, acquire a lawful source, and record image-level rights, provenance, retrieval date and SHA-256. Do not assume that a publicly viewable copybook page is licensed for redistribution, model training or derivative use. Keep hard-pen and brush-written examples in separate media categories.

This track is a modern pedagogical/style reference. It does not replace the first historical master-specific pilot, 顏真卿楷書, described below.

## 2B. First historical pilot: 顏真卿 regular script

The first end-to-end master study is 顏真卿 (Yan Zhenqing), beginning with 楷書. The starter source manifest is `layer1_intelligence/knowledge/sources/calligraphy/calligraphers/yan_zhenqing/corpus.json`.

Initial source candidates:
- 《多寶塔碑》 — Smithsonian Freer Gallery, F1976.26; a 20th-century rubbing of the 752 inscription; the object page states CC0 1.0.
- 《顏家廟碑》 — The Met, 1977.375.14a–d; a 20th-century rubbing of the 780 stele, marked Public Domain/Open Access by the Met.
- 《大字麻姑仙壇記》 — CUHK Art Museum, 1994.0061; a Song rubbing of the 771 inscription; metadata only until image reuse rights are confirmed.
- 《顏勤禮碑》 — Smithsonian F1980.31.1a–d; museum-attributed but subject to scholarly authenticity/transmission discussion and media usage conditions; not gold-standard training until reviewed.

The Met 顏家廟碑 image has been acquired and its SHA-256 recorded; it is a 20th-century rubbing and remains subject to historical transmission/authenticity review. A Smithsonian 多寶塔碑 image was previously acquired but its individual media rights are unresolved, so it is retained as archival material and excluded from redistribution/training until clarified. These assets establish source handling only, not a sufficient expert-reviewed training set. Expand to multiple works and witnesses before training; do not treat different rubbings or recut editions as interchangeable.

### Pilot learning and generalization protocol
1. Acquire and checksum the rights-cleared full-work images; preserve source originals unchanged.
2. Record provenance and witness type, then transcribe selected pages into page/line/character observations with source links and uncertainty labels.
3. Have a calligraphy expert review a representative annotation subset before treating it as ground truth.
4. Construct a master-specific style profile from multiple works, keeping each work/witness separately identifiable.
5. Hold out an entire work or source witness—not random crops from the same rubbing—for evaluation.
6. Ask the system to write a short, previously unseen text in the learned Yan-style regular script; evaluate text correctness, character structure, style consistency, rhythm and composition.
7. Do not claim successful learning or generalization until held-out evaluation and human review have been completed.

## 3. Learning progression

### Phase A — Source acquisition and curation
- Collect high-quality images from museums, archives and reliable scholarly repositories.
- Preserve source files unchanged and retain explicit license/attribution metadata.
- Separate authentic works, rubbings, later copies, modelbooks and modern practice examples.
- Reject unclear attribution or provenance from the core training set; optionally retain as low-confidence research leads.

### Phase B — Visual and calligraphic analysis
- Segment works into page, line, character and stroke observations where feasible.
- Record stroke forms, order where observable, joins, proportions, components, spacing, line flow, page composition and seals/inscriptions.
- Separate direct visual observation from conventional knowledge, model inference and unresolved ambiguity.
- Do not infer exact pressure, speed, brush angle, pen lifts or historical movement from static pixels alone.

### Phase C — Style knowledge and notation
- Develop a reusable notation system for structure, rhythm and performance across stroke, character, line, page and whole-work levels.
- Build master-specific style profiles and script-specific rules with evidence links.
- Keep notation-system definitions versioned; each authored instance identifies its notation version.
- Preserve multiple plausible interpretations where the source is ambiguous.

### Phase D — Practice and generalization
- Use varied training material: isolated strokes, common and uncommon characters, compounds, phrases, full passages and different page layouts.
- Include characters and texts withheld from style-profile construction for generalization tests.
- Avoid leakage from a memorized fixed-text benchmark.
- Generate practice exercises that target weaknesses and progressively increase complexity.

### Phase E — Independent writing
- Accept arbitrary text from the user.
- Select a master/style and intended script, format and composition.
- Plan character forms, stroke execution, rhythm, line breaks, spacing and whole-page layout.
- Generate a score and a detailed Layer-3 performance representation.
- Render a calligraphic image or machine-executable brush path where the available evidence and implementation permit.
- Clearly mark generated content as a new work in a learned style, not a historical artifact or exact master replica.

### Phase F — Evaluation and refinement
- Evaluate character correctness and legibility separately from stylistic resemblance.
- Assess stroke/structure quality, spacing, rhythm, line continuity, page composition and consistency.
- Use expert/human review alongside computational metrics; do not treat a similarity score as proof of artistic authenticity.
- Feed review findings back into evidence records and versioned style knowledge.

## 4. Role of the five-script 快雪時晴帖 benchmark

The existing 快雪時晴帖 work remains valuable as:
- a historical 行楷/行書 source-witness study;
- a test case for source provenance, image analysis and notation authoring;
- one evaluation sample for the Wang Xizhi style profile.

It is **not** the central training objective and should no longer drive a plan to create the same 24-character text in all five scripts. The four other masters' works are independent training exemplars, not alternate versions of 快雪時晴帖. The five-script scope remains a coverage goal, but training should be organized around masters, styles, varied texts and unseen-text generalization.

## 5. Three-layer responsibilities

- **Layer 1 — Intelligence:** acquire and assess sources, learn style knowledge, plan practice, compare examples, propose notation improvements and evaluate generated results.
- **Layer 2 — Notation:** represent learned style knowledge and each new writing task as structured notation, preserving text, script, master/style profile, constraints and provenance.
- **Layer 3 — Interpretation and implementation:** turn notation into detailed stroke/performance plans and renderable or executable brush actions.

## 6. Milestones and acceptance criteria

1. **Curated exemplar library:** multiple rights-cleared works for at least one master, with verified provenance and complete metadata.
2. **Master-specific profile:** evidence-linked observations at stroke, character, line and page levels; uncertainty explicitly represented.
3. **Practice set:** varied characters and texts with training/validation/test separation.
4. **First unseen-text generation:** generate a short text not used in the profile-building examples, preserving character correctness and a declared style target.
5. **Longer composition:** generate a multi-line/page work with coherent rhythm and layout.
6. **Multi-master, multi-script generalization:** support additional masters and scripts without merging their distinctive characteristics.
7. **Expert evaluation:** documented human review, limitations and iterative improvements.

A milestone is IMPLEMENTED only when the corresponding repository capability exists; it is VALIDATED only after the stated tests or expert review have actually been completed.
