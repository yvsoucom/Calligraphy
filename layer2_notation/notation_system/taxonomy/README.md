# CWSR Taxonomy and Symbols

This directory contains the controlled classification vocabulary and semantic symbol registry for the Calligraphy Writing Score Representation (CWSR).

## Files

- `taxonomy.json` — five scripts, five composition levels, three dimensions, stroke-family index, multi-scale structure/rhythm/performance vocabularies, and evidence policy.
- `symbols.json` — stable semantic IDs, display glyphs, scopes, and score syntax.

## Five composition levels

1. Stroke — 笔画
2. Character — 字法
3. Line — 行气
4. Page — 章法
5. Whole work — 全篇章法

Structure (结构), rhythm (节奏), and performance (表现) apply at every level. The line-level concept 行气 concerns the flow and relations within a line; page-level 章法 concerns the arrangement of lines, columns, blank space, and overall page composition.

## Multi-scale taxonomy

- **Character:** component topology, proportion, center axis, opening/closure, white-space distribution, density, balance, stroke grouping, local rhythm, brush gesture, and ink expression.
- **Line:** character sequence, line axis, inter-character spacing, size/orientation variation, continuity and discontinuity, grouping, pulse, tempo curve, ink sequence, and transfer of gesture.
- **Page / 章法:** column order and shape, margins, density map, blank-space network, visual center, balance, inscription/signature/seal placement, page-wide rhythm, visual route, and energy.
- **Whole work:** format, textual architecture, section sequence, opening/development/climax/resolution where appropriate, inscription relationships, macro-rhythm, expressive development, and coherence.

These are descriptive dimensions, not mandatory formulas. A work may not exhibit every category. Interpretations should account for format, script, period, school, calligrapher, and exemplar.

## Rhythm and performance

Rhythm is modeled at all five levels: stroke, character, line, page, and whole work. Its vocabulary includes tempo, duration, accent, pause, continuity, grouping, density, momentum, cadence, suspension, and release.

Performance describes intended or inferred brush action and expression: gesture, entry, pressure intention, speed intention, brush orientation, turning, lifting, connection, ink condition, and expressive quality. Terms such as pressure and speed are qualitative unless an instance explicitly supplies measured values and units. Layer 2 is not a device-control protocol; Layer 3 interprets scores into execution.

## Symbol policy

Machine data must use stable symbol IDs; glyphs are visual renderings only. A symbol/event must carry a hierarchy scope and target unit where relevant. Glyph reuse is permitted only when IDs/categories disambiguate the meaning. Symbols do not imply fixed duration, force, speed, or coordinates.

Grouping and line-boundary marks are editorial score notation. They must not be mistaken for historical manuscript layout unless verified from the source. Numeric parameters are optional instance-level values with units, provenance, and uncertainty.

## Five script profiles

The `scripts/` directory contains separate qualitative profiles for kaishu, xingshu, caoshu, lishu, and zhuanshu. Shared stroke families are cross-script indexes only. Specific forms and performance conventions require exemplar evidence; large-seal and small-seal traditions must remain distinguishable.

## Status and versioning

- Taxonomy: **0.3.0**, provisional.
- Symbol registry: **0.2.0**, provisional.
- CWSR notation system: **0.2.0**.

These are working definitions, not formally registered or expert-validated releases. Existing notation instances must retain the notation-system version against which they were authored.


## Script-specific development status

All five qualitative script profiles are stored separately in `scripts/`:

- `kaishu.json` — 楷书
- `xingshu.json` — 行书
- `caoshu.json` — 草书
- `lishu.json` — 隶书
- `zhuanshu.json` — 篆书

These files describe script tendencies, stroke-realization topics, connection behavior, performance focus, cautions, and evidence identifiers. They are not exhaustive stroke catalogues or character-component registries.

The Kaishu script currently has separate detailed v1.1 stroke and component candidate registries. The other four scripts are at the qualitative-profile stage. Their detailed catalogues must be developed from named exemplars and script-specific sources; do not copy Kaishu forms or invent universal components.

A shared profile validator is available:

```bash
python tools/validate_script_profiles.py
python -m unittest discover -s tests -p 'test_script_profiles.py'
```

Passing these checks means profile data are structurally consistent. It does not mean that the script has an expert-verified stroke inventory, character decomposition, or executable brush model.

### Recommended expansion order

1. 行书 — begin with a named running-script exemplar and preserve visible, implied, and absent connections as distinct observations.
2. 草书 — separate 章草、今草、狂草 where relevant; record character-specific cursive conventions rather than deriving them by deleting Kaishu strokes.
3. 隶书 — distinguish period, stele, and model; document horizontal forms and terminal treatments from exemplars.
4. 篆书 — distinguish 大篆 and 小篆 before cataloguing; do not infer brush gestures from carved or cast traces alone.

For each script, build its own stroke-realization registry and context-sensitive component/character records. Share stable schema and validation rules, not assumptions about stroke shape or performance.


## 行书 detailed catalogue — Lanting Xu v1.0

The first detailed 行书 study is based on the transmitted witness tradition of Wang Xizhi's 《兰亭集序》, not a claimed reconstruction of the lost autograph.

- `xingshu_stroke_realization_registry_v1.0.json` — 12 realization topics; distinguishes inked, implied, absent, and uncertain connections.
- `xingshu_component_registry_v1.0.json` — 12 candidate component/whole-character families; all remain pending direct image annotation.
- `xingshu_lanting_character_studies_v1.0.json` — 12 character occurrence studies; stroke order and decomposition intentionally remain unknown.
- `validation/xingshu_taxonomy.py`, `tests/test_xingshu_taxonomy.py`, and `tools/validate_xingshu_taxonomy.py` — structural validation.

Run:

```bash
python tools/validate_xingshu_taxonomy.py
python -m unittest discover -s tests -p 'test_xingshu_taxonomy.py'
```

Passing validation means structural consistency only. The next step is to pin a specific high-resolution witness image and annotate individual character occurrences before claiming observed forms or verified stroke sequences.


## Detailed 草书、隶书、篆书 catalogues v1.0

The first provisional detailed catalogues for the remaining scripts have been added. They share a data/validation pattern but retain independent script vocabulary and exemplar models.

### 草书 — Huaisu 《自叙帖》

- `caoshu_stroke_realization_registry_v1.0.json`
- `caoshu_component_registry_v1.0.json`
- `caoshu_exemplar_character_studies_v1.0.json`
- `validation/caoshu_taxonomy.py`, `tests/test_caoshu_taxonomy.py`, `tools/validate_caoshu_taxonomy.py`

The vocabulary includes recognized abbreviation, continuous gesture, intra-/inter-character linkage, reduced components, lift/restart, turning, ink appearance, and substyle distinctions. 章草、今草、狂草 must not be collapsed into one form system.

### 隶书 — 《曹全碑》

- `lishu_stroke_realization_registry_v1.0.json`
- `lishu_component_registry_v1.0.json`
- `lishu_exemplar_character_studies_v1.0.json`
- `validation/lishu_taxonomy.py`, `tests/test_lishu_taxonomy.py`, `tools/validate_lishu_taxonomy.py`

The vocabulary covers 蚕头/雁尾 tendencies, 波磔, horizontal expansion, vertical anchoring, angular turns, flattened structure, and rubbing evidence limits. These are not universal rules for every 隶书 school.

### 篆书 — 《石鼓文》 and Qin 小篆

- `zhuanshu_stroke_realization_registry_v1.0.json`
- `zhuanshu_component_registry_v1.0.json`
- `zhuanshu_exemplar_character_studies_v1.0.json`
- `validation/zhuanshu_taxonomy.py`, `tests/test_zhuanshu_taxonomy.py`, `tools/validate_zhuanshu_taxonomy.py`

The registry explicitly keeps 大篆/石鼓文 separate from Qin 小篆. It records even-line, rounded-turn, curvilinear and symmetry tendencies, as well as the evidence limits of carved/cast/rubbing traces.

### Validation commands

```bash
python tools/validate_caoshu_taxonomy.py
python -m unittest discover -s tests -p 'test_caoshu_taxonomy.py'
python tools/validate_lishu_taxonomy.py
python -m unittest discover -s tests -p 'test_lishu_taxonomy.py'
python tools/validate_zhuanshu_taxonomy.py
python -m unittest discover -s tests -p 'test_zhuanshu_taxonomy.py'
```

All character studies remain unresolved until aligned to an exact witness image. Structural validator success is not expert or image validation.


## Target architecture: three domain taxonomies and separate symbol registries

CWSR is one notation system with three coordinated semantic domain modules: **WORK**, **RHYTHM**, and **PERFORMANCE**. They are not the five calligraphy scripts and are not three unrelated notation systems. The five scripts (楷书、行书、草书、隶书、篆书) are WORK script profiles. The five composition levels (stroke, character, line, page, whole work) remain a separate shared scope axis that can apply across domains.

The target model separates two resources:

- **Taxonomy:** domain → family → category → concept; describes meaning, classification, scope, evidence and relations.
- **Symbols:** optional reusable notation tokens linked to taxonomy concepts; each symbol has one domain owner and a globally unique canonical ID. Not every concept requires a glyph. Score occurrences remain in notation instances.

Target directory architecture, candidate family groups, cross-domain brush-action/visible-result links, existing-file dispositions and migration safeguards are documented in [`ontology/CWSR_LAYER2_THREE_DOMAIN_TAXONOMY_AND_SYMBOL_ARCHITECTURE.md`](../ontology/CWSR_LAYER2_THREE_DOMAIN_TAXONOMY_AND_SYMBOL_ARCHITECTURE.md).

**Migration status:** The existing `taxonomy.json` v0.3.0 and `symbols.json` v0.4.0 remain unchanged. No catalogue files or IDs have been moved or rewritten yet. The next gate is a complete consumer/path/score-reference audit and explicit migration map; only then should production files be reorganized.


## Updated target: taxonomy concepts own optional symbols

The earlier parallel `taxonomy.json` / `symbols.json` organization is the legacy arrangement, not the target architecture. The approved target is three domain taxonomy files—`work_taxonomy.json`, `rhythm_taxonomy.json`, and `performance_taxonomy.json`—with an optional `symbol` object embedded in each applicable concept record. There will be no separate canonical symbol registry, no old-ID aliases and no runtime backward-compatibility resolver.

The migration specification in [CWSR Layer-2 Three-Domain Taxonomy and Symbol Architecture](../ontology/CWSR_LAYER2_THREE_DOMAIN_TAXONOMY_AND_SYMBOL_ARCHITECTURE.md) Section 12 is authoritative and supersedes earlier sections that describe separate registries or a compatibility period.

The temporary mapping worksheet is `../migration/legacy_id_mapping_v0.1.json`. It is an audit/build input only and must not be loaded at runtime. It will be deleted in a cleanup commit after all data and consumers have been migrated and verified.

**Current state:** `taxonomy.json` v0.3.0 and `symbols.json` v0.4.0 are still unchanged legacy production files. The audit and mapping worksheet do not mean that any score IDs have already been rewritten.


## Draft domain taxonomy files created

The forward-only target taxonomy files now exist:

| Domain | File | Concepts |
|---|---|---:|
| WORK | `work_taxonomy.json` | 77 |
| RHYTHM | `rhythm_taxonomy.json` | 32 |
| PERFORMANCE | `performance_taxonomy.json` | 29 |

Each file uses one concept-record structure. The concept owns its optional embedded `symbol` object; concepts without a glyph omit that field. The files include:
- 41 symbol-bearing concepts seeded from the proposed legacy-ID mappings;
- additional concepts structured from the existing v0.3.0 work, rhythm and performance taxonomy material;
- shared composition-scope axis and script-profile references;
- explicit `PROPOSED` review status and evidence requirements.

The common structural schema is `../schemas/cwsr-domain-taxonomy.schema.json`. It enforces domain-qualified IDs and the no-alias/no-runtime-resolver policy. A forward-only score schema draft is `../schemas/cwsr-score-v1.0.0.schema.json`; it accepts dotted concept IDs, removes the standalone symbol-registry version pin, requires per-domain taxonomy versions, separates sequence verification from subtype verification, and rejects the deprecated duplicate character-level `stroke_events` field.

**Important:** These are draft target files, not yet the live production source. The old `taxonomy.json`, `symbols.json`, active score instances, original score schema, authoring code and renderer remain unchanged while the coordinated migration is prepared. No old IDs are accepted by the new score schema. The temporary mapping worksheet links each proposed mapping to its target file; it is not loaded at runtime.

 
**Latest implementation state (2026-12-22):** The three draft domain files now exist with 77 WORK, 32 RHYTHM and 29 PERFORMANCE concepts. The common taxonomy schema is `../schemas/cwsr-domain-taxonomy.schema.json`; the forward-only score schema is `../schemas/cwsr-score-v1.0.0.schema.json`; the forward-only notation manifest is `../notation-v1.0.0.json`. A standard-library structural test is in `../../../tests/test_cwsr_domain_taxonomies.py`.

All new concepts remain `PROPOSED`. The old files and runtime consumers are still the current production path pending coordinated migration. Do not interpret the existence of the target files as a completed score migration.

 
**Contextual refinement (2026-12-22):** The RHYTHM taxonomy now has 34 concepts (12 with embedded symbols). Li Bai score review added `cwsr.rhythm.sustain` for the 12 character-level `RHYTHM.SUSTAIN` occurrences and `cwsr.rhythm.continuity` as a proposal for the four line-level occurrences paired with `RHYTHM.CONTINUE`. The fifth `continuity` occurrence at whole-work scope remains unresolved. All records remain `PROPOSED`.


## Observable WORK counterparts of brush methods

Brush-method concepts remain owned by PERFORMANCE, but calligraphy reconstruction and simulation also require a separate WORK description of the visible trace. These are not duplicate meanings or one-to-one proof of physical actions. The WORK taxonomy therefore includes proposed, independently defined observable features:

- `cwsr.work.stroke.start_appearance`: visible stroke-start morphology (related to, but not identical with, 藏锋 / 露锋).
- `cwsr.work.stroke.terminal_appearance`: visible terminal morphology (related to, but not identical with, 回锋 / 出锋).
- `cwsr.work.stroke.contour_profile` and `cwsr.work.stroke.axis_trace`: observable contour and apparent visual axis (useful for describing the result associated with 中锋 / 侧锋, but not proof of actual tip orientation or trajectory).
- `cwsr.work.stroke.width_profile`: visible width variation (related to, but not identical with, 提按 or measured pressure).
- `cwsr.work.stroke.turning_geometry`: visible shape at a turn (related to, but not identical with, 转锋).

Layer 3 can use WORK features as visual targets/constraints and PERFORMANCE concepts as process instructions or hypotheses for producing them. A finished image may support WORK annotation without supporting a unique PERFORMANCE inference. All six concepts are PROPOSED and require expert/source review before production use.


## Expanded WORK taxonomy — stroke, component and script-form coverage

The WORK taxonomy describes the written artifact and its orthographic/visual organization. It is being expanded in coordinated layers rather than by flattening all concrete glyphs into one universal list.

### Stroke classification

- Shared cross-script families: 点、横、竖、撇、捺、提、折、钩 and 复合笔画.
- Compound strokes are modeled as one orthographic stroke unit with an ordered internal segment sequence; this is distinct from the sequence of separate strokes in a character.
- Visible connection is classified separately as 实连、意连 or 断开.
- Script-specific abbreviation, merging and stroke variants are recorded only when supported by a particular character form and exemplar.
- The Kaishu v1.1 stroke registry currently contains 32 candidate stroke types. It remains pending practitioner and glyph review; its inventory must not be copied wholesale to other scripts.

### Components and character structure

- Distinguish character, graphic component, subcomponent, positional allograph, historical allograph, and script-specific character form.
- Record semantic component (形旁/意符), phonetic component (声旁/声符), and dictionary radical (部首) as different linguistic/indexing roles. These roles are not interchangeable and may require external orthographic evidence.
- Preserve recursive component hierarchy, component position/order, repeated components, multi-component layouts, and directional enclosure patterns.
- Common structural patterns such as 独体、左右、左中右、上下、上中下、半包围 and 全包围 remain useful, but are not an exhaustive grammar.
- Component identity must be separated from its concrete glyph form. For example, a component may have a positional form such as 水/氵, and historical or script-specific forms must be retained as separate allographs.

### Five-script treatment

Each script keeps its own realization catalogue and exemplar evidence. Current candidate inventories in this branch are uneven: Kaishu has a 32-entry stroke-type registry and a 67-entry component registry; Xingshu, Caoshu, Lishu and Zhuanshu each have a 12-topic stroke-realization registry and a 12-entry component candidate registry. These counts describe catalogue contents, not verified coverage. The four 12-entry stroke files are realization-topic catalogues, not exhaustive stroke-type dictionaries.

- **楷书:** retain its current candidate basic/compound stroke catalogue and component inventory; review glyphs and component identities against selected exemplars.
- **行书:** distinguish inked connection, implied connection and separation; preserve abbreviation, merged stroke groups, lift/restart and context-specific component forms.
- **草书:** distinguish 章草、今草、狂草 and named models where relevant; record conventional abbreviation and component reduction only with recognized forms and exemplar provenance.
- **隶书:** preserve model-specific 蚕头、雁尾、波磔 and structural tendencies; do not universalize one stele.
- **篆书:** distinguish 大篆/石鼓文 from 秦小篆; preserve historical component forms and do not infer brush action from carved, cast or rubbing traces.

### Evidence and boundary rules

- Stroke-family classification is a cross-script index, not a claim that all scripts share the same concrete stroke shapes.
- The same character content may have multiple script allographs; character identity, component decomposition, script form and exemplar realization remain separate.
- A component decomposition may be uncertain or model-dependent. Candidate status must not be silently promoted to verified.
- WORK records visible form and orthographic structure. PERFORMANCE records embodied brush actions. RHYTHM records temporal organization.
- Exact coordinates, contours as vector paths, control points and renderer parameters remain Layer-3 implementation data; Layer-2 WORK may specify qualitative form and source-backed constraints.
- All newly added central concepts remain PROPOSED pending practitioner, source and exemplar review.


## Systematic five-script stroke and component catalogue expansion

This expansion addresses the uneven per-script candidate catalogues. It is a **progressive evidence-backed inventory**, not a claim that every historical or calligraphic component form has already been enumerated.

### Current candidate catalogue sizes

| Script | Stroke catalogue | Component identity candidates |
|---|---:|---:|
| 楷书 | 32 stroke types | 100 |
| 行书 | 24 realization topics | 73 |
| 草书 | 24 realization topics | 73 |
| 隶书 | 24 realization topics | 72 |
| 篆书 | 24 realization topics | 76 |

The four expanded stroke files are realization catalogues, not a universal list of all possible strokes. Their additions cover script-specific tendencies such as running-script connection and compression, cursive conventional abbreviation and ligature, clerical stroke modulation and 波磔, and seal-script line/structure and historical-witness variation.

### Component inventory model

- Each script retains its own component registry and exemplar context.
- The added cross-script entries use `canonical_identity` and the modern `glyph` only as a **lookup identity**. They do not claim that the modern glyph is the actual historical or calligraphic shape in 行书、草书、隶书 or 篆书.
- `script_allograph` is deliberately null until a named witness is directly inspected. Its status remains `pending_direct_exemplar_annotation`.
- Existing and added component records include standalone/compound use, enclosure, positional or other component roles, and character examples. These examples are retrieval aids, not proof that a given exemplar contains the exact decomposition.
- Component identity, visual segmentation, semantic role, phonetic role, dictionary radical, historical form and script allograph must remain separate. A modern character's decomposition must not be projected backwards onto a seal or other historical form without evidence.
- Recursive decomposition is allowed. A component can itself contain subcomponents; a character may admit competing analyses or model-specific forms.
- The component inventory is intentionally open-ended. “All components” is an ongoing coverage goal to be approached by selected corpus/witness coverage and gap audits, not a finite universal list or a claim that these current counts are complete.

### Script-specific research boundaries

- **行书:** Smithsonian museum material supports stroke condensation and linking; the catalogue adds visible inked/implied connections, stroke reductions/mergers, contextual component compression and model variation. The Lanting Xu transmitted-copy tradition remains the current exemplar frame; the lost Wang Xizhi autograph is not treated as directly observable.
- **草书:** Smithsonian and China Culture sources distinguish cursive abbreviation and continuous movement and describe 章草、今草、狂草. The catalogue keeps these substyles distinct and requires a recognized convention plus a named witness for each cursive component form.
- **隶书:** Smithsonian and Met sources support modulated/tapered strokes and sweeping endings. 蚕头、雁尾、波磔 and flattened structure are treated as tendencies of selected models, not universal rules. Rubbing/carving mediation is explicitly recorded.
- **篆书:** Smithsonian distinguishes 大篆 and 秦小篆. Unicode/ISO materials show that Small Seal datasets and Shuowen versions preserve distinct source and variant forms. Large Seal is not treated as one uniform script; component structures are witness- and edition-specific.
- **楷书:** the existing 67 component candidates are supplemented to 100; the 32-entry stroke registry is retained. This does not validate the existing entries or imply that all Kaishu positional forms are represented.

### Evidence policy and next validation

New entries remain candidates. The next stage is not another blind list expansion: select named exemplar images and transcriptions per script, annotate actual character occurrences, record source edition/object/image locator, distinguish certain from uncertain decomposition, and add observed script allographs as separate records. For 篆书, choose a defined corpus (for example, a specified 《說文解字》 edition or a named 石鼓文 witness); for 隶书, identify individual steles; for 草书, identify 章草、今草 and 狂草 exemplars separately; for 行书, retain the transmitted-copy identity.

All five script component registries and the four smaller stroke-realization registries are candidate catalogues. No score instance, notation schema, renderer, or runtime consumer was changed by this catalogue expansion. Direct image annotation, practitioner review, formal schema validation and automated tests remain pending.


## First five-script exemplar annotation batch

Dataset: `five_script_exemplar_annotation_batch_01.json`.

This first batch establishes five named witnesses—顏真卿《多寶塔碑》 (Met object 1977.375.13), 王羲之傳《快雪時晴帖》 (NPM 故書000141), 懷素《自敘帖》 (NPM 故書000062), 何紹基《隸書橫幅》 (NPM 贈書000260), and 鄧石如《荀子宥坐篇軸》 (Palace Museum 新00187665)—and indexes 58 characters from short opening excerpts.

The dataset stores conservative modern component-identity candidates where useful, while leaving every script allograph and image crop pending. No script-specific component form is asserted until a crop from the exact witness is aligned and reviewed. For Kaishu, the transcription comes from a separate NPM rubbing of the same stele and is explicitly marked as a parallel witness, not as a transcription extracted from the Met image. The Lishu excerpt omits the institution's unclear opening character and excludes the separate running-script colophon.

Rights are recorded per source rendition: The Met object image is Public Domain; NPM offers a 1MP CC0 and 6MP CC BY 4.0 option for the cited records; the Deng Shiru image's Public Domain Mark is a Commons-reported status and remains subject to exact-file/jurisdiction review. No image binary is added by this batch.
