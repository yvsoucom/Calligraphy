Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# CWSR WORK Domain — Expanded Taxonomy Research Draft

**Version:** 0.1.0-research-draft  
**Research date:** 2026-12-22  
**Branch:** `research/three-layer-agi`  
**Status:** Research synthesis and proposed taxonomy; expert review and source-exemplar validation pending  
**Canonical namespace proposal:** `cwsr.work.*`  
**Production status:** Not integrated into `symbols.json`; no legacy IDs or scores migrated.

## 1. Purpose and boundary

The WORK domain describes the authored visual-linguistic work as an object and its compositional organization. It covers:

1. Stroke and stroke-occurrence structure as part of the written form.
2. Character/component identity, decomposition and spatial composition.
3. Character sequence and line organization.
4. Page, column, margin, blank-space and inscription layout.
5. Whole-work format, sectioning and macro-composition.

WORK does **not** own elapsed time, tempo, pauses or synchronization (RHYTHM), nor the physical act of writing, brush movement, pressure, tool handling or session events (PERFORMANCE). A WORK feature may link to a RHYTHM or PERFORMANCE record without changing ownership.

A stroke is represented here as a graphic/work element with a structural identity, order, direction and relation to other elements. Its physical brush execution belongs to PERFORMANCE. A visible gap or connection between two strokes is a work-form observation; the time spent between them belongs to RHYTHM or PERFORMANCE depending on whether it is authored, intended, observed or realized.

## 2. Evidence and confidence policy

Each concept/variant should carry:
- `evidence_status`: `SOURCE_SUPPORTED`, `EXPERT_REVIEW_REQUIRED`, `PROJECT_DEFINED`, `INFERRED_FROM_EXEMPLAR`, or `UNRESOLVED`.
- `source_refs[]`: stable source ID(s), with creator/institution, title, URL/identifier, access date, relevant section/page/object and supported claim.
- `script_scope[]`: one or more of `kaishu`, `xingshu`, `caoshu`, `lishu`, `zhuanshu`; never infer that a variant applies to all scripts.
- `tradition_scope`: e.g. large-seal/small-seal, clerical-period/model, cursive tradition, named calligrapher or exemplar.
- `license_status`: source-content license/reuse status. Research paraphrases do not authorize copying source text, diagrams or collection images.

This draft paraphrases sources and does not embed third-party images. It does not claim practitioner consensus or exhaustiveness.

## 3. WORK hierarchy

| Level | Scope | Primary entities |
|---|---|---|
| Stroke | A graphic stroke or compound stroke within a character | stroke form, stroke occurrence, stroke order, direction, connection |
| Character | A character's internal graphic organization | character form, components, component instances, topology, proportion, negative space |
| Line | Ordered characters and line-level relations | character sequence, line axis, spacing, alignment, linkage |
| Page | A page/sheet/leaf or surface composition | columns, margins, regions, density fields, blank-space regions, inscriptions, seals |
| Whole work | Complete authored artifact | format, sections, pages, textual/visual hierarchy, inscription/signature/seal relations, global coherence |

These levels are analytical scopes, not a mandatory hierarchy for every artifact. A work can include multiple scripts, marginalia, colophons, seals, inserted sheets or non-textual elements.

## 4. Stroke taxonomy

### 4.1 Shared cross-script index

The following are broad index families, not a claim that every script realizes each family identically:

| Family | Chinese label | Working definition | Notes |
|---|---|---|---|
| `dian` | 点 | Dot-like or compact stroke | Orientation and shape vary by context/script |
| `heng` | 横 | Predominantly horizontal stroke | Includes short/long and rising/falling variants |
| `shu` | 竖 | Predominantly vertical stroke | Includes straight, curved and hooked realizations |
| `pie` | 撇 | Left-falling stroke family | Length, curvature and terminal form vary |
| `na` | 捺 | Right-falling stroke family | May have spreading/pressing terminal forms |
| `ti` | 提/挑 | Rising stroke | Direction and terminal treatment vary |
| `zhe` | 折 | Turning/bending stroke family | Turning is a structural path feature; physical brush action is PERFORMANCE |
| `gou` | 钩 | Hooked terminal or stroke family | Often composed with another principal stroke |
| `compound` | 复合笔画 | Conventionally recognized multi-part stroke form | Must specify conventional identity and script/exemplar |

A second, independent feature model should describe a stroke without forcing it into a single family:
- orientation: horizontal, vertical, diagonal, curved, mixed, indeterminate;
- path: straight, curved, angular, turning, looped, compound;
- extent: short, medium, long, contextual/relative;
- terminal: blunt, tapered, hooked, flared, rounded, square, open/connected;
- connectivity: isolated, touching, joined, overlapping, crossing, implied continuation;
- structural role: principal, secondary, enclosing, linking, dot/mark, component-internal;
- certainty: directly observed, conventionally identified, reconstructed, uncertain.

These are WORK form descriptors. Brush entry, pressure, speed, lifting, rotation and physical trajectory are PERFORMANCE attributes.

### 4.2 Compound and conventional stroke forms to catalogue

The detailed inventory should consider, at minimum, the following conventional families and variants, subject to script-specific confirmation:

- 横类：短横、长横、斜横、弧横、带折横、带钩横；
- 竖类：短竖、长竖、垂露竖、悬针竖、弧竖、带钩竖；
- 撇类：短撇、长撇、斜撇、竖撇、弧撇、兰叶/曲势类（仅在有明确传统/范本时采用）；
- 捺类：斜捺、平捺、反捺、长捺、短捺、波势/雁尾类（需区分书体与范本）；
- 点类：侧点、垂点、挑点、长点、相向点、相背点、组合点；
- 提/挑类：短提、长提、斜提、竖向挑、复合提；
- 折类：横折、竖折、撇折、斜折、多段折、圆转/方折（作为转折形态特征，不直接当作跨书体通用笔法）；
- 钩类：横钩、竖钩、弯钩、斜钩、卧钩、竖弯钩、横折钩、横撇弯钩等；
- 组合类：横折弯、横折提、竖弯、竖弯钩、撇点、撇折、横折弯钩、横折折折等，具体名称与边界应与采用的规范字形/书法范本对齐。

The inventory must distinguish (a) a named conventional stroke, (b) a structural path assembled from simpler segments, and (c) a visually similar form in a particular calligrapher's hand. Do not collapse them.

### 4.3 Five script profiles: separate realization catalogues

**楷书 / Kaishu (regular/standard script)**
- Treat individually articulated strokes and legible character construction as a useful baseline, not as a universal geometric template.
- Catalogue clear stroke identities, entry/path/turn/terminal variants, compound strokes, stroke order and component proportions.
- Record model-specific differences (e.g. named calligrapher/stele/model) rather than creating one generic “Kaishu form”.
- Evidence base includes museum descriptions of standard script's distinct, balanced, clearly articulated strokes and the Asian Art Museum's eight-stroke teaching model. These support a broad baseline, not a complete master-specific dictionary.

**行书 / Xingshu (running/semi-cursive script)**
- Catalogue retained, abbreviated, joined, implied and omitted stroke relations separately.
- Record connection type between successive strokes and between characters: visible ink connection, brush-lift transition inferred from exemplar, spatially implied continuation, or uncertain.
- Record stroke compression, simplification, changed ordering where supported, character linking and script-specific variants.
- Do not infer that every apparent connection is physically continuous or that every missing-looking stroke is omitted; use exemplar-level observation and confidence.

**草书 / Caoshu (cursive/grass script)**
- Separate 章草, 今草 and 狂草 where the source/exemplar supports those distinctions; do not use a single “cursive” bucket.
- Catalogue conventional abbreviation patterns, merged strokes, continuous brush-written units, character-specific forms, linked characters and highly transformed components.
- Preserve character identity and reading uncertainty independently from visual-form description.
- Never derive cursive forms by mechanically deleting Kaishu strokes. Cursive conventions can alter the number and organization of strokes; specialist exemplar evidence is required.

**隶书 / Lishu (clerical script)**
- Catalogue horizontal emphasis, wave-like/flared terminals (where present), characteristic turning and angularity, and period/model-specific stroke forms.
- Keep 波磔/蚕头燕尾 as named stylistic features with evidence, not mandatory properties of every clerical stroke.
- Separate Han clerical, early/archaic transitional forms and later revival styles where relevant.
- Museum sources support the distinctive historical development of clerical script and the brush-enabled terminal effects; exact variant definitions require named rubbings/models.

**篆书 / Zhuanshu (seal script)**
- Separate 大篆 and 小篆 before defining detailed variants; where useful, identify sub-traditions and named inscriptional sources.
- Catalogue balanced/curvilinear versus angular forms, line continuity, symmetry, proportional systems and character-specific component transformations only from named exemplars.
- Distinguish brush-written seal calligraphy from carved/cast inscription traces. A carved line is not direct evidence of the original brush trajectory.
- Do not impose the small-seal profile on large-seal or bronze/oracle-derived forms.

### 4.4 Stroke order and relation model

Represent stroke order as an ordered relation with optional source and confidence, not as a universal hard-coded rule:
- `precedes`, `follows`, `same_group_as`, `connects_to`, `touches`, `crosses`, `overlaps`, `encloses`, `continues_visually`, `corresponds_to`.
- A conventional stroke order may be recorded separately from an observed exemplar order.
- Script and character-specific deviations must be representable.
- The WORK graph records visible/structural connection; RHYTHM records temporal interval; PERFORMANCE records whether/how the brush lifted or moved.

## 5. Character component taxonomy

### 5.1 Component identity is not the same as radical indexing

Distinguish:
- **Component:** a graphic subunit used to construct a character.
- **Radical/indexing component (部首):** a dictionary/indexing convention; not every component is a radical.
- **Semantic component (形旁):** a component contributing semantic classification or association.
- **Phonetic component (声旁):** a component historically/structurally associated with pronunciation.
- **Independent character component (成字部件):** a component that can itself function as a character.
- **Non-character component (非成字部件):** a graphic component that is not independently used as a character in the relevant system.
- **Script-specific component form:** a component's actual form in a named script/tradition/exemplar.
- **Calligraphic component instance:** a component as written in one character occurrence, with local shape/proportion/placement.

Do not assume a component's modern simplified form is interchangeable with its traditional, seal, clerical or cursive form. Store identity, variant form and instance geometry separately.

### 5.2 Component inventory classes

The WORK component catalogue should be organized by both identity and function, with overlapping tags allowed:

1. **Radical/index families:** e.g. 人/亻, 口, 心/忄/㣺, 手/扌, 水/氵, 火/灬, 木, 艹, 言/讠, 糸/纟, 金/钅, 足/⻊, 辵/辶, 阜/阝, 邑/阝, 食/饣, 衣/衤, 示/礻, 犬/犭, 玉/王, 日, 月, 山, 石, 田, 目, 女, 子, 宀, 广, 厂, 门/門, 辛, 雨, 鱼/魚, 馬/马, 鳥/鸟, 龍/龙, 龜/龟, etc.
2. **Stroke-derived/simple components:** 一、丨、丶、丿、乙、亅、冫、丷、亠、冖、凵、匚、卩 and other source-defined forms.
3. **Common non-radical components:** 亘、各、夬、攵、殳、戈、弋、斤、方、无/旡、尧/堯 and others, with exact forms verified.
4. **Semantic/phonetic compounds:** component records with optional semantic/phonetic role and historical/lexical confidence. Do not assert that a modern graphic decomposition is always etymologically correct.
5. **Scriptal variants:** seal/clerical/regular/running/cursive forms of the same component identity, with variant links and exemplar evidence.
6. **Calligrapher/model variants:** named forms tied to a specific work, stele, rubbing, edition or collection object.

The examples above are an initial coverage checklist, not a final canonical component list. A complete component inventory must be generated from selected authoritative character/component datasets and validated against calligraphic exemplars.

### 5.3 Component topology and composition operators

Use a topology grammar for composition. Unicode IDS provides an established abstract operator set that can be used as a reference model:

| Operator | Abstract relation | CWSR interpretation |
|---|---|---|
| ⿰ | left + right | horizontal two-part composition |
| ⿱ | above + below | vertical two-part composition |
| ⿲ | left + middle + right | horizontal three-part composition |
| ⿳ | above + middle + below | vertical three-part composition |
| ⿴ | full enclosure | enclosing component around interior |
| ⿵ | enclosure from above | top enclosure |
| ⿶ | enclosure from below | bottom enclosure |
| ⿷ | enclosure from left | left enclosure |
| ⿸ | enclosure from upper-left | upper-left enclosure |
| ⿹ | enclosure from upper-right | upper-right enclosure |
| ⿺ | enclosure from lower-left | lower-left enclosure |
| ⿻ | overlay | overlapping/overlaid components |
| ⿼ / ⿽ | specialized enclosure forms | retain standard operator semantics and source-defined operand order |
| ⿾ / ⿿ | unary transformation operators | encode only when the adopted IDS profile requires them |

CWSR should support a syntax tree with typed operands and explicit operand order. The IDS string is a structural description, not a guarantee of one correct decomposition, actual glyph geometry or calligraphic stroke order. Different decompositions may be legitimate under different conventions; preserve decomposition method/source and allow alternatives.

Additional project-level relations may be needed beyond IDS:
- `adjacent_to`, `separated_from`, `interpenetrates`, `overlaps`, `touches`, `shares_stroke_with`, `surrounds`, `supports`, `aligns_with`, `balances`, `echoes`.
These should be typed relationships, not new IDS operators unless a formal grammar extension is justified.

### 5.4 Character structural classes

Initial structural classes:
- single/independent form (独体);
- left-right (左右), left-middle-right (左中右);
- top-bottom (上下), top-middle-bottom (上中下);
- full enclosure (全包围);
- upper, lower, left, right, upper-left, upper-right, lower-left or other partial enclosure (半包围 variants);
- overlay/interpenetration (交叠、穿插);
- nested or multi-level composition;
- non-standard/historical/variant structure requiring exemplar-specific decomposition.

These are descriptive patterns, not an exhaustive closed partition. A character may have a nested tree and cross-cutting visual relations at the same time.

### 5.5 Character-level WORK features

Inventory the following as typed attributes/relations:
- component count and hierarchy;
- component identity and scriptal form;
- component order and topology;
- relative width/height/area/visual weight;
- component displacement and axis relation;
- center of visual gravity and asymmetry;
- enclosure, opening, closure and internal negative space;
- stroke density and local spacing;
- interpenetration, avoidance and shared-stroke relations;
- local alignment, correspondence and contrast;
- character bounding region and orientation;
- variant form, legibility status and decomposition confidence.

Do not encode subjective judgments such as “beautiful”, “strong” or “elegant” as objective structural facts. Attributed aesthetic annotations may be linked separately.

## 6. Line, page and whole-work taxonomy expansion

### 6.1 Line / 行气

**Sequence and organization**
- character order, column/line identity, reading direction, sequence exceptions;
- line start/end, line continuation, line break and section boundary (structural records, not necessarily symbols);
- character grouping and phrase grouping as WORK structure; timing belongs to RHYTHM.

**Spatial relations**
- inter-character distance, overlap, contact, alignment, baseline/axis, tilt, curvature;
- character scale sequence, orientation sequence, local clusters and isolated characters;
- line width, line height, line length, column spacing and relative displacement.

**Visual relations**
- repetition, variation, contrast, correspondence, echo, visual continuity/discontinuity;
- density distribution, blank intervals, visual route and local emphasis;
- visible linkage must be distinguished from implied gestural linkage.

### 6.2 Page / 章法

**Format and regions**
- sheet/leaf/canvas dimensions and orientation;
- vertical/horizontal writing arrangement, column count, column order and direction;
- margins, edge zones, title region, main-text region, inscription/colophon region, signature region, seal region;
- ruled/unruled layout, frames, borders, mounting or album context where documented.

**Spatial composition**
- column length/shape/spacing/axis;
- page-level density field and blank-space network;
- visual center, balance/counterbalance, asymmetry and compositional tension;
- region adjacency, overlap, alignment and hierarchy;
- seals and inscriptions as located elements with size, orientation and relation to text.

### 6.3 Whole work

- physical format: handscroll, hanging scroll, album leaf, fan, screen, stele/rubbing, letter, copybook/model, manuscript or other documented type;
- internal sequence: page/sheet/section order, inserts, missing leaves and uncertain ordering;
- textual architecture: title, main text, dedication, inscription, colophon, signature, seal and later additions;
- multi-script/multi-hand regions and attribution boundaries;
- macro-compositional development and recurring visual motifs;
- coherence and variation across sections/pages;
- provenance, source witness, edition/rubbing/recension and conservation/display context as descriptive metadata.

Terms such as opening, development, climax and resolution are optional analytical interpretations, not mandatory components of every work.

## 7. Candidate canonical ID model (not yet registered)

Canonical WORK IDs should be stable, lowercase, globally unique and semantically narrow. Examples of proposed family patterns:

- `cwsr.work.stroke.family.dot`
- `cwsr.work.stroke.form.kaishu.vertical_hook`
- `cwsr.work.stroke.relation.precedes`
- `cwsr.work.component.class.radical`
- `cwsr.work.component.relation.left_of`
- `cwsr.work.character.structure.left_right`
- `cwsr.work.character.feature.negative_space`
- `cwsr.work.line.relation.alignment`
- `cwsr.work.page.region.margin`
- `cwsr.work.page.feature.density_field`
- `cwsr.work.work_format.handscroll`

These are examples of namespace shape only. Do not create production IDs from them until the full inventory, ownership, aliases and schema are reviewed. Prefer separate typed vocabularies for high-cardinality component identities and script/exemplar variants rather than enumerating every component as a glyph symbol.

## 8. Suggested machine model

A WORK record should separate reusable definitions from authored occurrences:

- `definition_id`: canonical reusable concept/component/stroke-form identifier;
- `occurrence_id`: document-local identity for this occurrence;
- `script`, `tradition`, `exemplar_ref`;
- `character_ref`, `component_parent_ref`, `stroke_order_index`;
- `topology_operator` and ordered `operands[]` for component decomposition;
- `relations[]` with typed target and directionality;
- `attributes{}` for relative proportions, orientation, enclosure and other WORK values;
- `evidence_status`, `source_refs[]`, `confidence`, `alternative_readings[]`.

A character occurrence may contain a component tree and a separate stroke-order sequence. The two representations are related but not identical: a component tree describes spatial composition; stroke order describes writing sequence.

## 9. External source register for this research pass

Access date for all web sources below: **2026-12-22**.

| Ref | Source | Use in this draft | Reuse/licensing note |
|---|---|---|---|
| W01 | Asian Art Museum Education, “An Introduction to Chinese Calligraphy” — https://education.asianart.org/resources/an-introduction-to-chinese-calligraphy/ | Five scripts; distinction between script and individual style; square character space; stroke order and composition | Educational web content; paraphrased only; no image/text reproduction |
| W02 | Smithsonian National Museum of Asian Art, “China’s Calligraphic Arts” — https://asia-archive.si.edu/learn/chinas-calligraphic-arts/ | Script distinctions, development and stylistic differences | Institutional educational content; paraphrased only |
| W03 | The Metropolitan Museum of Art, Dawn Delbanco, “Chinese Calligraphy” — https://www.metmuseum.org/it/essays/chinese-calligraphy | Historical development of seal, clerical, running, cursive and standard scripts; brush and line traits | Museum essay; paraphrased only |
| W04 | Smithsonian National Museum of Asian Art, “Understanding Chinese Characters” — https://asia.si.edu/education/educator-resources/teaching-china-with-the-smithsonian/lesson-plans/understanding-chinese-characters/ | Running/cursive abbreviation and linkage; clerical and standard-script characteristics | Institutional educational content; paraphrased only |
| W05 | Asian Art Museum Education, “An Introduction to Chinese Character and Brushstrokes” — https://education.asianart.org/resources/an-introduction-to-chinese-character-and-brushstrokes/ | Eight-stroke teaching model, stroke order, pressure/ink observations | Educational web content; paraphrased only |
| W06 | Unicode Consortium, Unicode 16.0 Core Specification, Chapter 18 — https://www.unicode.org/versions/Unicode16.0.0/core-spec/chapter-18/ | IDS grammar and component-position operators | Unicode specification; use normative operator semantics with attribution; verify applicable version |
| W07 | Unicode Ideographic Research Group, HKSCS-2016 IDS principles, IRGN2438 — https://www.unicode.org/irg/docs/n2438-HSourceIDS.pdf | IDS decomposition principles and alternative-decomposition caution | Standards-group document; cite and attribute; do not assume every calligraphic form is covered |
| W08 | Chinese national standard GB/T 12200.2-94 (government-hosted PDF) — https://www.moe.gov.cn/ewebeditor/uploadfile/2015/01/12/20150112165112869.pdf | Definitions distinguishing stroke, stroke order, component, indexing component and radical | Government-hosted standard text; verify current validity/status and applicable scope before treating as current normative requirement |
| W09 | Asian Art Museum Education, “Words as Art: An Introduction to Chinese Calligraphy” — https://education.asianart.org/wp-content/uploads/sites/6/2019/09/Calligraphy-workshop.pdf | Basic stroke teaching diagram and stroke families | Educational PDF; no diagram reproduced; paraphrased terms only |

## 10. Known limitations and research gaps

1. This pass establishes a taxonomy architecture and broad concept coverage; it does not yet contain an exhaustive, source-verified inventory of all stroke variants or character components.
2. The five script profiles need a named-exemplar programme: at least one carefully documented model per script, then additional periods/schools/calligrapher variants.
3. Kaishu's existing detailed catalogue and the provisional Xingshu/Caoshu/Lishu/Zhuanshu files must be reconciled against this domain model before duplicating or renaming content.
4. Component identities need a defined source corpus and licensing policy. Dictionary radicals alone are insufficient for all graphic components; Unicode IDS is a structural description system, not a complete calligraphy decomposition authority.
5. GB/T 12200.2-94 should be checked for current status and whether its definitions remain applicable; it is not treated here as the sole normative basis.
6. No expert/practitioner validation has yet been conducted. Every script-specific stroke form should be checked against named primary works/rubbings and qualified domain review.
7. No RHYTHM or PERFORMANCE inventory is expanded in this file; their existing drafts remain separate and must be expanded in later phases.

## 11. Recommended next research/implementation sequence

1. Audit the exact existing Kaishu stroke/component catalogues and all four other script profile/catalogue files; map each item into the WORK taxonomy without changing IDs.
2. Select a named exemplar set for each script, with object IDs, provenance, image access/reuse status and stable source references.
3. Build five script-specific stroke realization tables, including variants, terminal forms, connection types and explicit uncertainty.
4. Build a component identity dataset and decomposition grammar with alternative decompositions and script-specific forms.
5. Extend line/page/whole-work controlled vocabularies and define which are WORK symbols versus typed structural records.
6. Review the full WORK inventory and legacy-ID mapping before registering canonical IDs or migrating any score.

## 12. Status and non-actions

This file is a research draft. It does not claim a complete or validated symbol inventory. No production registry, score, schema, renderer, validator, PDF or test was changed. No legacy ID was migrated or removed. The draft's example IDs are not registered canonical IDs. Continue on `research/three-layer-agi`; keep `master` untouched.


## 13. Reconciliation with existing script catalogues (2026-12-22)

A focused branch-file audit located the following existing candidate inventories:

| Script | Stroke-realization catalogue | Component catalogue | Current evidence/review status |
|---|---|---|---|
| 楷书 | Stroke types are represented canonically in `taxonomy/stroke/work/stroke_types/kaishu.json`; the earlier v1.0 catalogue is archived | `taxonomy/character/work/script_catalogues/kaishu/kaishu_component_registry_v1.1.json`: candidate inventory | Candidate inventory; expert/exemplar review remains distinct from canonical concept status |
| 行书 | `taxonomy/supporting/script_catalogues/xingshu/xingshu_stroke_realization_registry_v1.0.json` | `taxonomy/character/work/script_catalogues/xingshu/xingshu_component_registry_v1.0.json` | Transmitted Lanting Xu / Shenlong witness tradition; direct image annotation and practitioner review pending |
| 草书 | `taxonomy/supporting/script_catalogues/caoshu/caoshu_stroke_realization_registry_v1.0.json` | `taxonomy/character/work/script_catalogues/caoshu/caoshu_component_registry_v1.0.json` | Huaisu 《自叙帖》 / 今草 model family; image annotation and practitioner review pending |
| 隶书 | `taxonomy/supporting/script_catalogues/lishu/lishu_stroke_realization_registry_v1.0.json` | `taxonomy/character/work/script_catalogues/lishu/lishu_component_registry_v1.0.json` | 《曹全碑》 stele/rubbing witness; carved trace must not be treated as direct brush-motion evidence |
| 篆书 | `taxonomy/supporting/script_catalogues/zhuanshu/zhuanshu_stroke_realization_registry_v1.0.json` | `taxonomy/character/work/script_catalogues/zhuanshu/zhuanshu_component_registry_v1.0.json` | 《石鼓文》 large-seal and Qin small-seal are explicitly separated; carved/cast/rubbing limitations recorded |

The current supporting catalogues are stored outside the canonical 5×3 partitions. Their counts are catalogue-local and must not be confused with the 248 canonical concepts. They remain candidate/research records pending their own evidence and review gates.

### Important content-level observations

- The Xingshu catalogue already distinguishes visible inked connection, implied connection, no connection, abbreviation, merged stroke groups, lift/restart and context-specific variants. Preserve these as distinct observable/work-form semantics; do not flatten them into one generic “continuity” symbol.
- The Caoshu catalogue explicitly warns against arbitrary deletion of regular-script strokes and distinguishes character-specific cursive conventions, continuous gestures, intra-/inter-character links and substyle variants.
- The Lishu catalogue scopes itself to the Cao Quan Stele witness and explicitly says a rubbing cannot reveal original pressure, speed or lift sequence.
- The Zhuanshu catalogue separates large-seal and small-seal models and records that carved/cast contours are not direct brush-motion data.
- The component catalogues are candidate inventories with positional and composite forms; their own status fields require image annotation and/or practitioner review. Component IDs such as `KAI.COMP.*`, `XING.COMP.*`, `CAO.COMP.*`, `LI.COMP.*` and `ZHUAN.COMP.*` are legacy/local catalogue IDs, not yet the proposed global `cwsr.work.*` canonical IDs.

### Reconciliation rule

Do not duplicate these catalogues blindly into a new master list. The next pass should map every existing candidate record to:
1. a reusable component/stroke-form definition (or a project-defined descriptive feature);
2. a script, substyle, named exemplar and witness;
3. evidence and confidence status;
4. a WORK-vs-PERFORMANCE ownership decision;
5. a proposed canonical ID and explicit legacy alias.

Where a current record describes a brush action (e.g. lift/restart, exposed entry or a physical gesture) rather than a visible work-form property, retain its source record but classify its semantic ownership carefully; the WORK record may link to a PERFORMANCE record instead of owning the concept.


## 14. Complete five-script catalogue discovery and Kaishu audit (2026-12-22)

### 14.1 Kaishu stroke catalogue located

The 2026-12-22 research note referred to a Kaishu stroke-type registry v1.1.0. That filename is not present in the current branch tree. The only standalone v1.0.0 registry is now archived under `taxonomy/legacy/`; the current canonical Kaishu stroke-type concepts are maintained under `taxonomy/stroke/work/stroke_types/kaishu.json`.

The 32 v1.1 stroke-type entries are:
点、横、竖、撇、捺、提、横折、横撇、横钩、横折钩、横折提、横折弯、横折折、横斜钩、横折弯钩、横撇弯钩、横折折撇、横折折折钩、横折折折、竖提、竖折、竖钩、竖弯、竖弯钩、竖折撇、竖折折、竖折折钩、撇点、撇折、斜钩、弯钩、卧钩。

These are a useful practical stroke-type inventory for the selected Kaishu catalogue. They should not be confused with the traditional eight brushstroke categories illustrated through 永 (永字八法). The Smithsonian's Kaishu teaching page describes eight types—侧、勒、努、趯、策、掠、啄、磔—as a teaching framework for the brush movements in standard script. The Asian Art Museum teaching material also uses an eight-basic-stroke introduction. The 32-entry catalogue is a finer-grained named-form vocabulary, not a contradiction or a replacement for the pedagogical eight.

### 14.2 Kaishu ownership split: WORK vs PERFORMANCE

The same Kaishu registry currently combines several semantic categories. Preserve the data, but classify it into separate domain concepts during the future migration:

| Existing vocabulary | Proposed owner | Treatment |
|---|---|---|
| 32 named stroke forms (点、横、竖、撇、捺、提 and compound forms) | WORK | Retain as script-specific graphic/stroke-form definitions, with exemplar variation |
| 藏锋、露锋 | PERFORMANCE | Brush-entry method/action; a visible result may be separately annotated in WORK |
| 中锋、侧锋 | PERFORMANCE | Brush-orientation/method actions |
| 回锋、出锋 | PERFORMANCE | Brush finishing/exit actions; visible terminal shape can be described independently in WORK |
| 提按 | PERFORMANCE | Pressure modulation/action; do not encode as a stroke family |
| 转锋 | PERFORMANCE | Physical brush turning action; a visible angular/rounded turn is a separate WORK observation |
| 轻、中、重、提、按 | PERFORMANCE when describing applied pressure | If used as visual weight/line-width labels, define a separate WORK appearance scale; do not reuse one ID for both |
| 浓、淡、润、燥、枯、飞白 | WORK for visible ink appearance; PERFORMANCE for ink-load/material/handling causes | Split observed appearance from inferred physical cause; avoid inferring pressure or speed from appearance alone |

This split is an ownership recommendation for the three-domain model, not a claim that calligraphy scholarship uses these terms in only one way. A single physical event may have a PERFORMANCE description and a visible WORK result linked by provenance.

### 14.3 Five-script profile files inspected

The five profile files under `taxonomy/scripts/` are all present:

| Script | Profile | Current status | Existing broad profile |
|---|---|---|---|
| 楷书 | `scripts/kaishu.json` | `PROVISIONAL_SOURCE_SUPPORTED` | Clearly articulated individual strokes; distinct units and balanced character structure |
| 行书 | `scripts/xingshu.json` | `PROVISIONAL_SOURCE_SUPPORTED` | Semi-cursive continuum; abbreviation, connection and implied links |
| 草书 | `scripts/caoshu.json` | `PROVISIONAL_SOURCE_SUPPORTED` | Strong abbreviation/transformation; continuous and cross-character links possible |
| 隶书 | `scripts/lishu.json` | `PROVISIONAL_SOURCE_SUPPORTED` | Often horizontally expansive/flattened; model-specific wave-like terminals |
| 篆书 | `scripts/zhuanshu.json` | `PROVISIONAL_SOURCE_SUPPORTED` | Often even line weight, rounded turns and balanced organization; large/small seal distinctions |

All five profiles cite the existing taxonomy source register. They are useful script overviews, but each has only four broad `stroke_realization` entries. They are not complete stroke-type catalogues. Their `performance_focus` arrays contain action-oriented descriptions and should be split from WORK ownership when the three-domain registry is designed.

### 14.4 Component catalogue status

Five script-specific component catalogues are present:
- Kaishu v1.1: 67 candidate components.
- Xingshu v1.0: 12 candidates.
- Caoshu v1.0: 12 candidates.
- Lishu v1.0: 12 candidates.
- Zhuanshu v1.0: 12 candidates.

Total: 115 candidate records. The Kaishu v1.1 file explicitly supports positional variants, contextual variants and multiple decompositions, and cautions that component analysis is not the same as radical indexing or etymology. The other four are also candidate sets awaiting witness/image annotation and practitioner review.

### 14.5 Exemplar character-study coverage

Located character-study files:
- Xingshu Lanting: 12 character candidates.
- Caoshu exemplar: 12 character candidates.
- Lishu exemplar: 12 character candidates.
- Zhuanshu exemplar: 12 character candidates.

Total: 48 candidate character studies. The inspected directory listing did not show a corresponding Kaishu character-study dataset. The Xingshu file is marked `textual_candidate_set_pending_witness_alignment`; the other three are marked as pending witness alignment. These records must not be described as image-verified glyph studies until each character is aligned to a specific page/line/position in the actual witness.

### 14.6 Script taxonomy boundary: five practical scripts vs six historical script families

Some museum overviews describe six major historical scripts by counting oracle-bone script separately, while practical modern calligraphy teaching commonly presents five basic scripts: seal, clerical, running, cursive and standard. This project’s five-script inventory remains consistent with the user's scope. Oracle-bone script should be documented as a historical/inscriptional source tradition or future extension, not silently inserted as a sixth peer profile. Large-seal and small-seal are sub-traditions that must remain distinguishable within the Zhuanshu profile. Sources: Smithsonian National Museum of Asian Art, “China's Calligraphic Arts” and “Understanding Chinese Characters”; Asian Art Museum Education, “An Introduction to Chinese Calligraphy”; The Metropolitan Museum of Art, “Chinese Calligraphy”.

### 14.7 Updated inventory counts and caveats

The repository currently contains:
- 32 Kaishu named stroke forms in v1.1;
- 48 stroke-realization records across the four non-Kaishu script catalogues (12 each);
- 115 script-specific component candidates (67 + 12 × 4);
- 48 candidate exemplar character studies (12 × 4, with no Kaishu study file located);
- five broad script profiles.

These counts describe current repository records only. They do not constitute a total canonical WORK inventory: the 32 Kaishu entries are named stroke types, while the other 48 are realization descriptions; these are not necessarily comparable one-to-one units. Component candidates are not exhaustive, and character-study candidates are not verified glyph annotations.

### 14.8 Source register additions and confirmation

The existing `taxonomy/sources.json` includes five sources:
- The Metropolitan Museum of Art, “Chinese Calligraphy”.
- Asian Art Museum Education, “Five Basic Scripts”.
- Smithsonian National Museum of Asian Art, “China's Calligraphic Arts”.
- Smithsonian National Museum of Asian Art, “Understanding Chinese Characters: Chinese Scripts Styles”.
- Cleveland State University Pressbooks, “Introduction to Chinese Scripts and Basic Writing Skills”.

This research pass additionally consulted:
- Smithsonian National Museum of Asian Art, “Standard Script (楷書)” — https://asia-archive.si.edu/learn/chinas-calligraphic-arts/standard-script/ — supports the Yong-based eight-stroke teaching model and Kaishu's distinct, balanced strokes.
- Asian Art Museum Education, “Words as Art: An Introduction to Chinese Calligraphy” — https://education.asianart.org/wp-content/uploads/sites/6/2019/09/Calligraphy-workshop.pdf — supports an eight-basic-stroke teaching model.
- University of Michigan Museum of Art, “The Lo Chia-Lun Calligraphy Collection” — https://umma.umich.edu/support/donate/gifts-of-art/the-lo-chia-lun-calligraphy-collection/ — provides a concise five-script educational comparison.
- Smarthistory, “Chinese calligraphy, an introduction” — https://smarthistory.org/chinese-calligraphy-intro/ — supports script distinctions and notes mixed-script regions/colophons in individual works.

Access date for these additional sources: 2026-12-22. Sources are paraphrased; no third-party image or diagram is reproduced. Institutional overviews support broad script tendencies, not exhaustive technical definitions.

## 15. Revised next actions

1. Keep the five-script profile files as orientation summaries, but make detailed stroke forms, structural relations, visual attributes and physical brush actions separate typed inventories.
2. Normalize the 32 Kaishu stroke names against the adopted reference standard and selected Yan Zhenqing 多宝塔碑 witness; identify forms that are generic stroke types versus model-specific realizations.
3. For Xingshu/Caoshu/Lishu/Zhuanshu, expand beyond 12 generic realization descriptions through image-aligned, named-exemplar annotations—not by inventing parallel lists of Kaishu stroke names.
4. Create the missing Kaishu exemplar character-study set only after the 多宝塔碑 source image's object/provenance/reuse status and page/character coordinates are fixed.
5. Reclassify existing brush vocabulary and `performance_focus` arrays as PERFORMANCE candidates; split observed ink appearance from inferred material/gesture causes.
6. Define a source-witness alignment schema: collection/object ID, work/title, calligrapher/attribution, date/period, witness type (original/stele/cast/rubbing/copybook/facsimile), page/leaf/line/character coordinates, image URL, license/reuse status, retrieval date, image hash, annotation version and reviewer.
7. Only after the above, prepare a candidate global `cwsr.work.*` inventory and alias map. Do not yet change the 59-symbol production registry or score pins.


### GF 0014—2009 standard component inventory (2027-01-01)

The 514-row GF 0014 candidate inventory is stored at `taxonomy/character/work/script_catalogues/gf0014/gf0014_component_registry_v1.0.json`. It is a national-standard component inventory, not a sixth calligraphy script and not a character-decomposition dataset. All 514 rows remain candidates pending row-level visual review; the 30 IDS forms are retained verbatim. Repeated glyph strings remain distinct by GF0014 sequence ID. No cross-script equivalence or character membership is inferred.
