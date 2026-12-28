<!-- Copyright (c) 2025-2026 Lican Huang. Licensed under the MIT License. -->

# Web Evidence, Component-Local Stroke Order, and Compound-Stroke Audit Workflow

**Date:** 2026-12-28  
**Branch:** `research/three-layer-agi`  
**Status:** Research findings and implementation requirements; composer code integration and validation remain pending.

## 1. Decision: web discoveries become traceable Layer-1 knowledge

When web research produces useful calligraphy knowledge, preserve the exact source URL as a first-class provenance record. Do not leave a fact supported only by a chat answer, search snippet, or transient browsing result.

Each source record should preserve:
- canonical URL and exact page/document title;
- author/creator, publisher or institution, publication date, access date, language, persistent identifier and version where available;
- source type (normative standard, official explanation, peer-reviewed/research publication, university learning resource, museum/catalogue, specialist reference, community/personal page, etc.);
- exact locator (page, section, table, figure, timestamp, or paragraph) and a short faithful evidence excerpt;
- the claim(s) the source supports, and explicit claims it does **not** support;
- source-level reliability rating, rating rubric, rationale, reviewer and review date;
- rights/licence and permitted reuse status;
- retrieval hash/version where page text is retained, and source-change/recheck status.

A URL or search result is a discovery lead, not accepted knowledge. A source rating assesses the source's reliability for a defined purpose; it is not a probability that an individual claim is true. Claim-level review remains mandatory. Conflicting claims remain conflicting; a high-rated source cannot silently erase contrary evidence.

## 2. Provisional source-rating rubric

Use a transparent 1–5 source-reliability rating, with separate dimensions rather than an unexplained single score:

1. institutional/normative authority for this subject;
2. directness and specificity to the exact glyph, script, component or stroke claim;
3. method transparency and traceable evidence;
4. editorial/academic review and author expertise;
5. independence/corroboration and stability of the source.

Record the dimension scores and rationale. A single aggregate may be displayed for triage, but must not drive automatic promotion. Scope matters: an official standard may be 5/5 for its normative definition while being irrelevant to a named historical calligrapher's brush execution.

### Newly discovered sources (initial source-level assessments)

| Source | URL | Initial rating | Appropriate use and limits |
|---|---|---:|---|
| PRC Ministry of Education explanation of GF 0014—2009 and GF 0013—2009 | https://www.moe.gov.cn/jyb_xwfb/gzdt_gzdt/moe_1485/tnull_45766.html | 5/5 | Official explanation of national component segmentation rules and examples; strongest authority for modern standard component decomposition, not historical calligrapher-specific execution. |
| GF 0023—2020, 通用规范汉字笔顺规范 | https://jw.beijing.gov.cn/language/bzgf/202105/P020210512414220837538.pdf | 5/5 | Normative standard for standard-character stroke order and definitions. Its “stroke combination relationship” describes spatial relations (separated/touching/intersecting), not by itself the constituent sequence of a compound stroke. |
| Li & Zhang, “The writing order of modern Chinese character components” (2013), PolyU Scholars Hub record | https://research.polyu.edu.hk/en/publications/the-writing-order-of-modern-chinese-character-components/ | 4/5 | Academic publication record; abstract reports comparison of national component standards, component sequence, and a complete component stroke-order table. Obtain and inspect the full paper before using specific mappings. |
| Li & Zhang, “现代汉字的部件笔顺与部件序”, AMCLE/JMCLE article page | https://www.amcle.org/files/file/19-04-%E7%8E%B0%E4%BB%A3%E6%B1%89%E5%AD%97%E7%9A%84%E9%83%A8%E4%BB%B6%E7%AC%94%E9%A1%BA%E4%B8%8E%E9%83%A8%E4%BB%B6%E5%BA%8F/ | 4/5 | Author/article metadata and abstract support relevance; page links a 1.53 MB paper. Full-text inspection and bibliographic cross-check required before claim promotion. |
| EdUHK “点画飞扬” Chinese Calligraphy Learning Platform | https://cclp-sc.eduhk.hk/ | 4/5 | University-funded learning resource referencing national standards and demonstrating 512 standard components, forms, stroke orders and handwritten structures. Strong educational corroboration; distinguish its pen-calligraphy demonstrations from brush-calligraphy or exact named-style claims. |
| Fudan University, 何远景, “汉典笔顺笔画数据献疑” (2018) | https://cnindex.fudan.edu.cn/e3/45/c42641a516933/page.htm | 4/5 | Academic-library-hosted critique documenting possible errors and inconsistencies in secondary stroke-code datasets. Useful as a caution and cross-check lead, not a normative replacement. |
| Guangming Daily, 李华, “笔画块组合顺序与汉字书写” (2025-04-27) | https://epaper.neamco.com/gmrb/html/2025-04/27/nw.D110000gmrb_20250427_2-07.htm | 3/5 | Journalistic/educational discussion of stroke-block composition order. Useful for discovery and terminology; do not treat as a standard or sole authority. |

Ratings are preliminary source assessments made from the accessible publisher/institution page and abstract, not a claim that every full text has been independently peer-reviewed or inspected. Reassess after full-text review.

## 3. Component research: required evidence chain

For each exact glyph and target script profile, the composer/research workflow must distinguish:

1. **Whole-character stroke sequence** — source-defined stroke order for the exact character form.
2. **Component tree** — exact decomposition and nesting, including component granularity and positional roles.
3. **Component sequence** — order in which components are written, where the source defines it.
4. **Component-local stroke sequence** — the ordered strokes belonging to each component in the target glyph.
5. **Stroke ownership mapping** — a mapping from each character-global stroke occurrence to one component and one component-local index.
6. **Script/form applicability** — simplified/traditional form, standard Kaishu or named style, regional standard, and source witness.
7. **Review state** — verified, reviewed-but-partial, candidate, conflicting, rejected or unresolved.

Do not derive ownership merely by slicing a whole-character stroke-code string at a visually plausible boundary. A component's standard standalone stroke order may differ from its order or stroke form when embedded in a character. Where this occurs, preserve both the standalone component reference and the in-character realization, with explicit evidence.

Component IDs must be occurrence-specific in a score. Repeated identical glyphs are separate character occurrences; each occurrence gets its own component nodes and stroke references. `character_sequence_index` is global within the character. `component_sequence_index` is local within the owning component. Both must be retained.

## 4. Compound-stroke audit: a separate evidence track

A compound stroke is not the same thing as a compound character component, a stroke-block grouping, or a spatial relationship between two strokes.

For every stroke classified as compound, audit:
- exact script/style/glyph context and canonical stroke-family identity;
- whether the written form is one continuous pen/brush movement or multiple independently initiated strokes;
- the constituent sub-stroke/segment sequence and its order;
- whether the pen/brush is lifted, recontacted, paused, or directionally reversed between constituents;
- source evidence (standard definition, authoritative diagram/video, specialist analysis, or direct reviewed observation);
- whether constituent units are stroke primitives, trajectory phases, or merely visual shape descriptors;
- confidence, contradictions, and unresolved details.

Do not infer constituent strokes from a compound stroke's name, taxonomy label, glyph outline, or count of visual corners. A taxonomy label of COMPOUND only triggers an audit. It does not prove the number or identity of constituent strokes. If continuity or segmentation is not documented, retain `UNRESOLVED_CONSTITUENT_SEQUENCE` and leave rhythm unit count unresolved.

The composer should expose separate results for (a) character-component membership and (b) compound-stroke constituent structure. Neither audit should satisfy or override the other.

## 5. Composer capabilities required

Extend the generic composer (not poem-specific fixtures) to:

- ingest retrieved source records with canonical URLs and provenance metadata;
- keep search snippets/retrieved text as unreviewed candidates;
- support reviewer-assessed source ratings with rubric and rationale;
- attach claim-level evidence with exact locators and target glyph/script applicability;
- search separately for component decomposition, component sequence, component-local stroke order, exact-glyph stroke order, and compound-stroke constituents;
- compare source claims and identify conflicts or gaps;
- load only explicitly reviewed, exact-scope records into score composition;
- materialize component trees and stroke memberships from explicit ordered source mappings;
- retain component-local and character-global sequence indices separately;
- annotate compound-stroke constituents only from explicit evidence or human-authored reviewed input;
- emit a research/coverage report listing URLs, source ratings, evidence claims, unresolved questions and review blockers;
- never promote a candidate solely because its source has a high rating or because two datasets share the same derived data.

## 6. Implementation boundary and tests

Relevant existing modules include:
- `layer1_intelligence/knowledge/knowledge_discovery.py` — URL capture, web discovery, reviewed claim records and local knowledge loading;
- `layer1_intelligence/notation_authoring/general_cwsr_composer.py` — generic authoring, component candidates, compound-stroke structure and membership;
- `layer1_intelligence/notation_authoring/tests/test_general_cwsr_composer.py`;
- `tests/test_knowledge_discovery.py`;
- CWSR v1.2.1 schema and semantic validator.

The existing discovery layer already records URLs and access dates, marks search/retrieval as unreviewed, and blocks automatic promotion. The composer already has a fail-closed membership annotator and a separate compound-stroke annotator. The gap is structured source-quality assessment, claim-level exact component evidence, component-local ordered mappings, and reviewed evidence ingestion.

Required regression tests:
- official source metadata and URL preserved;
- rating rationale required and rating cannot auto-promote a claim;
- retrieved snippets remain unreviewed;
- same glyph but different script/form does not match;
- exact reviewed component evidence assigns memberships with distinct local/global indices;
- partial/conflicting evidence remains unresolved;
- candidate decomposition never assigns ownership;
- compound taxonomy label without constituent evidence remains unresolved;
- explicit reviewed constituent sequence is retained in order;
- component evidence cannot satisfy compound-stroke audit and vice versa;
- schema and semantic validation still pass;
- the authoritative Li Bai source score remains unchanged.

No composer code, generated score, authoritative source score, or Layer-3 implementation is changed by this research record. Regeneration and full tests must be reported only after they are actually run.
