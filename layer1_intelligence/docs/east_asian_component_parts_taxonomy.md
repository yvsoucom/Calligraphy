<!-- Copyright (c) 2025–2026 Lican Huang. SPDX-License-Identifier: MIT. See the repository-root LICENSE file. -->

# East Asian Calligraphy Component-Parts Taxonomy
**Status:** Architecture proposal; not a claim of completed script catalogues or implementation  
**Project:** Calligraphy  
**Branch:** `research/three-layer-agi`

## 1. Purpose and governing principle

This taxonomy provides a common way to describe the parts and composition of East Asian written forms while preserving the fact that Han characters, Japanese Kana, and Korean Hangul are not the same kind of writing system.

The project is an East Asian calligraphy research and implementation project. Its long-term scope includes Chinese, Japanese, and Korean traditions. The initial active implementation may remain Chinese Kaishu and Yan Zhenqing's 《多寶塔碑》; that staging decision does not narrow the architecture.

**Do not force every script into one universal component inventory.** Reuse a shared metadata and relationship model, while maintaining script-family-specific taxonomies and evidence.

## 2. Taxonomy levels and data entities

Keep the following entities distinct. They are related, but must not be collapsed into one generic "component" record.

1. **Writing-system / script profile** — language or tradition, script family, orthography, region, period, and relevant writing conventions.
2. **Encoded character or grapheme identity** — an abstract identity used for reference and interchange (where an encoding standard provides one). An encoded identity is not a glyph drawing or a calligraphic execution.
3. **Component / constituent identity** — a reusable structural unit in a particular script-family model, where the relevant analysis supports such an identity.
4. **Component form / allograph** — a visible realization of an identity, qualified by script, region, orthography, period, position, style, and exemplar as applicable.
5. **Composition rule** — a rule or observed relation describing how units combine (for example, Han component arrangement, Hangul Jamo composition, or Kana diacritic/combination behavior).
6. **Character-/grapheme-specific occurrence** — the actual use of a constituent in a particular character or written unit, with its local form, position, role, order constraints, and evidence.
7. **Calligraphic realization** — the written execution of an occurrence: stroke/gesture sequence, brush or writing-tool behavior, trajectory, timing, pressure, rhythm, and layout. This belongs to the implementation/notation layers appropriate to the project and must not be inferred from a component identity alone.

An occurrence is not the same thing as the reusable identity. Two occurrences of the same identity may have different forms, positions, stroke realizations, and source evidence.

## 3. Shared cross-script metadata model

Every identity, form, rule, and occurrence record should support the following fields where applicable:

- stable record ID and record type;
- script family and script profile ID;
- language/tradition, region/jurisdiction, orthography, and time period;
- canonical label, aliases, Unicode or other encoding references (when applicable);
- parent/child or composition relationships, with explicit relation type;
- form/allograph ID and displayed glyph or symbolic representation;
- positional scope and contextual conditions;
- structural role (for example, semantic, phonetic, radical/indexing, phonological, or purely graphic), allowing multiple roles and unknown values;
- source/exemplar identifier, attribution, URL or archive reference, access/licence terms, retrieval date, and integrity hash where available;
- claim type, source applicability, confidence, review status, and uncertainty;
- alternative analyses and conflict records;
- derivation method and audit trail for rule-derived data;
- validation status, reviewer/acceptance record, and schema version.

Do not assume every field is meaningful for every script. Use explicit null/not-applicable/unknown states rather than inventing values.

### Relationship vocabulary

Use typed relations rather than inferring equivalence from visual resemblance:

- `same_identity_as` — only where identity equivalence is supported;
- `has_form` / `allograph_of` — identity-to-form relation;
- `positional_form_of` — context-conditioned form;
- `historical_form_of` — historically related form;
- `orthographic_correspondence` — correspondence across orthographies, not necessarily identical identity or shape;
- `component_of` / `subcomponent_of` — structural membership;
- `composed_from` — composition relation, with order/position where applicable;
- `variant_of` — source-supported variant relation whose exact semantics must be stated;
- `derived_from` — historical or graphic derivation, not identity;
- `used_as_radical_index` — indexing function, not proof of a full structural component analysis;
- `functionally_related_to` — semantic/phonetic/phonological relation, not necessarily graphic decomposition.

Never use a generic `equivalent` relation where a more precise relation is available.

## 4. Family A — Han-character constituent taxonomy

**Coverage:** Chinese Hanzi, Japanese Kanji, and Korean Hanja, including Simplified Chinese, Traditional Chinese, Japanese and Korean regional glyph conventions and historically relevant forms.

### A1. Han character identity

Represent a Han character identity separately from its regional glyph realizations. Unicode Han unification or a shared code point can support an encoded-character relationship; it does not prove identical regional shape, component segmentation, stroke order, calligraphic execution, reading, meaning, or historical use.

### A2. Structural constituent classes

Use the following as analytical classes, not as an assertion that every tradition uses one identical segmentation standard:

- **Basic constituent/component** — a reusable unit recognized by an applicable component inventory or well-supported analysis.
- **Compound constituent** — a multi-part unit that may itself contain subcomponents.
- **Subcomponent** — a constituent nested inside a compound constituent.
- **Stroke-level graphic element** — a stroke or stroke-like element; keep distinct from a semantic component unless the source explicitly classifies it as one.
- **Enclosing / frame constituent** — a component that encloses or partially encloses another part; record the exact enclosure relation and opening/closure behavior.
- **Position-conditioned form** — a component form altered by left/right, top/bottom, enclosing, or other placement.
- **Historical or script-specific constituent form** — a form attested in a defined historical script, regional tradition, or calligraphic exemplar.
- **Indexing radical** — a dictionary or indexing classification. It may coincide with a structural constituent, but that must be established rather than assumed.

### A3. Functional annotations

Functional roles are annotations on identities or occurrences, not mutually exclusive component classes:

- semantic component;
- phonetic component;
- semantic-and-phonetic component;
- radical/indexing role;
- purely graphic/structural role;
- uncertain or disputed role.

A source that establishes semantic or phonetic function does not automatically establish the exact graphic decomposition or stroke order.

### A4. Regional and historical form profiles

For each relevant form, preserve separate profile dimensions:

- Simplified Chinese;
- Traditional Chinese;
- Japanese;
- Korean/Hanja;
- historical forms and named calligraphic traditions (with period and exemplar);
- other regional or specialist forms when evidence warrants them.

Do not collapse visually corresponding forms into one glyph record. Do not transfer a stroke sequence from one orthographic form to another merely because they are related. Record explicit mappings and uncertainty.

### A5. Evidence scope

- GF 0014—2009 supports claims within its modern commonly used Chinese-character component scope.
- GF 3001—1997 supports claims within its GB 13000.1 repertoire and its own component/group/related-form definitions. Its repertoire is mixed and includes Simplified and non-Simplified characters and Japanese/Korean characters, but this does not make it a universal normative component ontology for Japanese or Korean calligraphy.
- Chinese standards are not automatically normative for Japanese or Korean component segmentation or calligraphic practice.
- Use appropriate national standards, specialist scholarship, dictionaries/databases, and primary exemplars for the target region, script, period, and claim.
- Preserve each source's own grouping and related-form distinctions; do not count glyph labels as independent canonical identities without checking those relations.

## 5. Family B — Japanese Kana constituent taxonomy

Kana are not to be represented as ordinary Han components, even though Kana historically developed from forms of Chinese characters.

### B1. Kana script profiles

Maintain separate profiles for:
- Hiragana;
- Katakana;
- historical Kana, including Hentaigana where project scope and source coverage justify inclusion.

Each profile should specify period, orthographic convention, region/tradition, and relevant calligraphic context.

### B2. Kana grapheme units and modifiers

Distinguish:
- base Kana grapheme;
- small Kana form and its contextual function;
- voiced/semi-voiced mark (dakuten / handakuten) as a modifier/mark, not a Han-style component;
- contracted or combined Kana sequences (for example, combinations involving small ゃ/ゅ/ょ) as orthographic/graphemic composition, not automatically as a single primitive component;
- historical variant Kana forms (including Hentaigana) with source-backed correspondence to modern forms;
- ligatures or cursive connections where relevant as written/execution phenomena, not automatically as underlying grapheme identity.

### B3. Calligraphic realization

Kana calligraphy may have connected, abbreviated, or highly stylized realizations. Record the base grapheme identity, historical/formal variant, and actual connected execution separately. Do not infer a unique modern Kana identity from a cursive image without qualified evidence.

## 6. Family C — Korean Hangul constituent taxonomy

Hangul requires a distinct compositional model. Its Jamo are alphabetic units arranged into syllable blocks; a syllable block must not be modelled as a Han-character component decomposition.

### C1. Jamo identity classes

Distinguish:
- consonant Jamo;
- vowel Jamo;
- compound/complex Jamo where recognized by the applicable orthographic or historical system;
- historical Jamo and obsolete forms when included in the project scope.

Preserve the target orthography and historical period. Do not assume a modern inventory covers historical Hangul materials.

### C2. Positional and compositional forms

Represent separately:
- underlying Jamo identity;
- positional/allographic realization (initial/choseong, medial/jungseong, final/jongseong, where applicable);
- compound Jamo or multi-Jamo sequence;
- syllable-block composition;
- actual written/calligraphic occurrence.

A Jamo's positional form is not a new unrelated identity merely because its shape or placement changes. Conversely, do not collapse distinct Jamo identities because their forms look similar.

### C3. Syllable-block composition

A Hangul syllable block is a composed orthographic unit. Record:
- the constituent Jamo identities;
- their roles/positions in the block;
- the applicable composition/layout rule;
- any optional or absent final consonant position;
- the rendered block form;
- the calligraphic execution of each constituent and the overall block.

Keep orthographic composition rules separate from the temporal order and gesture sequence used by a calligrapher. The block's spatial arrangement does not, by itself, prove the exact writing order.

### C4. Calligraphic realization

Model brush/pen execution, stroke grouping, stroke order, spacing and balance as separately evidenced realization data. Do not assume that a generic digital Hangul font or static syllable-block image establishes traditional calligraphic stroke sequence.

## 7. Cross-family comparison without false equivalence

The following shared concepts can be reused across the three families:
- abstract identity vs visible form vs occurrence;
- typed composition/constituent relations;
- positional or contextual forms;
- historical variants;
- provenance, claim scope, uncertainty and review;
- calligraphic realization metadata.

The following must remain family-specific unless a source and a well-defined abstraction justify a mapping:
- Han component segmentation and radical/indexing systems;
- Kana grapheme and modifier/sequence structures;
- Hangul Jamo inventory and syllable-block composition.

Do not equate a Han component, a Kana grapheme, and a Hangul Jamo simply because each can be described informally as a "part".

## 8. Layer allocation in the Calligraphy architecture

- **Layer 1 — Agent / notation-system engineering and authoring:** defines reusable taxonomy concepts, evidence policies, script profiles, composition rules, and notation-system specifications. It does not perform the detailed brush geometry.
- **Layer 2 — Notation systems and instances:** stores the shared metadata model, family-specific taxonomies, regional/historical forms, character/grapheme/Jamo occurrences, source-backed score instances, unresolved candidates, and explicit uncertainty/review states.
- **Layer 3 — Implementation:** interprets Layer-2 instances and applicable knowledge to produce script-specific stroke/gesture geometry, trajectories, brush behavior, layout and rendered output; reports discrepancies through the established feedback loop.

Reuse infrastructure where possible, but permit family-specific modules and validators. A shared schema must not erase distinctions required by a script.

## 9. Evidence and acceptance rules

1. Identify the exact claim before selecting a source: identity, decomposition, form, positional variant, historical relationship, stroke order, execution, function, or composition rule.
2. Match source applicability to script, language/tradition, region, orthography, period, and claim type.
3. Keep decomposition evidence separate from stroke-order evidence and calligraphic-execution evidence.
4. Static images can support visual-form and possible decomposition hypotheses; they cannot establish temporal stroke order or brush trajectory.
5. Preserve low-confidence candidates and competing analyses. Distinguish candidate availability from verified acceptance and record why confidence is limited.
6. A Traditional Chinese form may be consulted as additional evidence for a related Simplified form, but its component sequence or stroke order must not be transferred automatically. Record the mapping and uncertainty.
7. Derived relations must be labelled as derived, carry rule IDs and audit trails, and remain subject to review/acceptance gates. Do not relabel a rule-derived candidate as source-verified.
8. A Unicode code point, dictionary radical, font glyph, or successful renderer output is not, by itself, proof of component decomposition or calligraphic correctness.
9. Preserve source attribution, object IDs, licence/access terms, retrieval date and SHA-256 where available.
10. Do not promote a candidate to canonical active knowledge until its identity/form/occurrence type and evidence status have been reviewed.

## 10. Staged development plan

1. **Shared model first:** define schemas for identity, form, typed relation, occurrence, composition rule, evidence claim and calligraphic realization.
2. **Han pilot:** continue the current Chinese Kaishu pilot and evidence-qualified 《多寶塔碑》 work. Validate identity/form/occurrence separation and regional form mapping before expanding the catalogue.
3. **Japanese Kanji bridge:** add Japanese profile and regional form evidence to the Han model without treating Chinese standards as automatically normative.
4. **Kana pilot:** select a small, well-sourced Hiragana/Katakana set; add modifier and sequence handling; then assess historical Kana/Hentaigana scope.
5. **Korean Hanja bridge:** add Korean-specific Han forms and evidence.
6. **Hangul pilot:** define Jamo and syllable-block composition schemas and test positional forms separately from writing order and brush execution.
7. **Cross-family validation:** ensure no validator forces Kana or Hangul through Han component rules and no shared identity operation erases regional or historical distinctions.

## 11. Explicit non-goals and current status

This document defines a proposed taxonomy and data architecture. It does **not**:
- claim that complete Chinese, Japanese or Korean catalogues already exist;
- establish final canonical identities for the user's 100 candidate labels;
- certify the component decomposition or stroke order of any character;
- change the current CWSR schema, composer, resolver, renderer, score instances or component catalogue;
- claim that Japanese Kana or Korean Hangul modules are implemented;
- replace script-, region-, period- and exemplar-specific source research.

All implementation and catalogue changes require separate, evidence-backed tasks and tests. The active development branch remains `research/three-layer-agi`; `master` remains untouched.

## 10. Layer-1 SQLite schema v4 relationship model

The Layer-1 knowledge database is a research/evidence store, not a second copy of the Layer-2 CWSR taxonomy. Schema v4 references canonical Layer-2 WORK concept IDs through the notation_concept_refs table, retaining domain, taxonomy file and current taxonomy status. A reference to a PROPOSED concept does not promote that concept or any factual claim.

### 10.1 Character form classification

character_form_assessments remains the single assessment table for both 独体字 and 合体字. Its taxonomy_concept_id foreign key points to cwsr.work.character.structure.single_component for an independent/single-component assessment, or cwsr.work.character.structure.compound_character for a compound-character assessment. The assessment remains evidence-scoped and can have multiple conflicting or historical/script-specific assertions. The taxonomy ID labels the notation concept; it does not certify the assessment.

### 10.2 Component identity, form and registry record

- component_entities stores a reusable component-identity candidate or reviewed identity.
- component_forms stores a particular glyph form and its script profile, linked to one component entity by a foreign key.
- component_registry_entries preserves source-native registry IDs and source/document provenance; nullable foreign keys link it to an entity and form only when that mapping is explicitly represented.

Matching glyph strings alone do not establish identity. Existing registry rows are migrated as distinct source-specific candidate entities; they are not merged across sources or scripts. Legacy components rows are retained and migrated as legacy_unreviewed identities/forms. The old components table remains a compatibility surface during transition, not the authoritative normalized model.

### 10.3 Decomposition assertions and occurrence tree

- character_decompositions remains one source-/method-specific decomposition assertion.
- character_decomposition_parts stores individual occurrences. Its self-referencing parent_part_id foreign key represents nested structures; sequence preserves sibling order.
- Component occurrences can reference component_entities, component_forms and component_registry_entries through foreign keys. Unknown or unreviewed identities remain nullable rather than being guessed from glyph similarity.
- IDS operator nodes use node_type='operator' and reference cwsr.work.character.structure.ids_topological_operator; component nodes reference cwsr.work.character.component.unit. The taxonomy's decomposition_tree concept describes the overall tree model, not a claim that a specific character's decomposition is correct.
- parts_json is retained as a historical snapshot/compatibility field. New writes populate normalized rows; Layer-1 retrieval reads normalized rows first.

### 10.4 Integrity and governance

All inter-table relations use SQLite foreign keys. Taxonomy references are seeded from the current WORK taxonomy manifest's listed concept files; IDs are not redefined in Layer 1. Candidate imports remain candidates, source-specific IDs and licensing/provenance remain intact, and no automatic Layer-2 promotion occurs. Run PRAGMA foreign_key_check and PRAGMA integrity_check after migration.
