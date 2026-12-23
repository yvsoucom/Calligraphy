# CWSR Human Score PDF Layout Specification

**Copyright (c) 2025-2026 Lican Huang**  
**License:** MIT  
**Status:** One recursive hierarchical view; character-aligned multi-row table layout (design corrected 2026-12-23)  
**Branch:** `research/three-layer-agi`

## 1. Purpose

Define the human-readable presentation of a Layer-2 CWSR notation instance. The PDF is a compiled view of the canonical machine-readable JSON score. It is never an independently authored source of notation.

The PDF presents one integrated recursive score view. It follows work → page → line → character table; it does not split the same score into separate page, line and character views.

## 2. Canonical semantic hierarchy

The universal hierarchy is:

`work → pages[] → lines[] → characters[]`

- A work has one or more pages.
- Every page contains one or more lines.
- Every line contains ordered character occurrences.
- A one-page work is represented by one page; a one-line work is represented by one line on that page.
- Traditional vertical writing may specify top-to-bottom character order and right-to-left line order. Direction is explicit score/layout metadata, not an assumption baked into the renderer.
- Inter-character, inter-line, and inter-page gaps are events/relations, not character elements.
- Stroke descriptions are optional Layer-2 annotations. Layer 3 may resolve a character into strokes from named knowledge resources and realize geometry, trajectory, brush action, pressure, angle, ink and rendering.

Legacy `systems[]` and root `lines[]` may be accepted by a compatibility adapter, but new canonical instances should use `pages[].lines[].characters[]`.

## 3. Cross-cutting dimensions

The following dimensions may occur at every applicable hierarchy level:

- `rhythm`: intended timing, duration, pacing, continuity, pauses, accents and cadence.
- `performance`: intended expressive quality, gesture, emphasis, dynamics and execution character.

Their scope changes by level:

| Level | Rhythm scope | Performance scope |
|---|---|---|
| Work | Overall pacing and temporal arc | Overall expressive/execution intention |
| Page | Distribution and flow across the page | Page-wide visual/gestural character |
| Line | Line pacing, continuity and cadence | Line gesture and expressive direction |
| Character | Character duration, emphasis and pauses | Character-specific expression and gesture |
| Stroke (optional notation; detailed realization in Layer 3) | Stroke timing and relative pace | Brush movement and execution intention |

Lower levels may inherit applicable parent constraints and refine them. An explicit lower-level value may override a parent value only according to documented inheritance/override semantics. Missing values remain unspecified; the compiler must not invent them.

## 4. One recursive PDF view

The PDF contains one integrated hierarchical presentation, in depth-first source order:

WORK → PAGE 1 → LINE 1 → CHARACTER TABLE → LINE 2 → CHARACTER TABLE → … → PAGE 2 → …

The work heading and work-level annotations appear first. Each page and its metadata follow. Within each page, each line is shown immediately followed by its character-aligned table. The next line begins only after the previous line's complete table; the next page begins only after the previous page's lines.

### 4.1 Work, page and line scopes

- Work-level identity, script/style, evidence, source text, rhythm, performance and structural annotations may occupy multiple rows.
- Page identity, layout/direction, composition, rhythm and performance may occupy multiple rows.
- Each line has one principal line-summary row, followed immediately by its character table.
- Inter-line rhythm relations appear between the corresponding line subtrees.
- Physical PDF page breaks are continuations of the same logical recursive view, not new semantic views.

### 4.2 Character-aligned multi-row table

Each line's character table has **one column per character occurrence**. A character must never be split across columns, and no two character occurrences may share a column. Character columns preserve the line's exact source order.

The table has multiple semantic rows aligned to those same character columns:

1. **CHARACTER row:** glyph, occurrence index and stable character ID.
2. **RHYTHM row (one or more):** character-scoped rhythm annotations, explicit timing/duration, temporal role and notes. Multiple authored rhythm items may use additional rhythm rows.
3. **PERFORMANCE row (one or more):** character-scoped performance events, actor, time, expression and epistemic status. Multiple events may use additional performance rows.
4. **STRUCTURE row (one or more):** component/structure annotations, supported character attributes, evidence notes and optional stroke-plan information. Each additional structural item may occupy its own row.

The rhythm, performance and structure rows are vertically aligned beneath the character to which each value belongs. If a character has fewer entries than another character in the same table, the unused cell remains blank/unspecified; it must not be filled by copying a neighboring value or inferring an inheritance rule.

At minimum, each character table visibly includes CHARACTER, RHYTHM, PERFORMANCE and STRUCTURE rows. If the score does not provide a value for a domain, display an explicit unspecified marker rather than inventing one. A dash/unspecified marker is not a measured zero and does not mean that the concept is absent from the real-world practice.

Inter-character rhythm relations connect character IDs and are rendered as explicit relation annotations associated with the table. They do not create extra character columns. Relations spanning continuation bands must remain visible.

### 4.3 Continuation and pagination

- A long line may be divided into horizontal continuation bands only when physical page width requires it.
- Each band retains one column per character occurrence, stable order, and the same row-domain structure.
- A continuation band repeats enough character identity to remain unambiguous.
- If a table continues onto another physical PDF page, repeat its column identities and mark it as a continuation of the same line/table.
- Never reorder characters to improve fit.

### 4.4 Symbols and evidence

- Resolve symbols only through the active taxonomy registry.
- Display a readable label with every symbol.
- Show only concepts explicitly present in the score.
- Distinguish authored, prescribed, observed, sourced, inferred, realized and unknown information according to the score's epistemic fields.
- Layer-3 geometry, trajectory, pressure, brush angle and other physical realization details must remain clearly identified as realization output, not silently added as Layer-2 notation.

## 5. JSON/PDF consistency

- Machine JSON is authoritative.
- All PDF views are compiled from the same JSON source.
- No view may add unsupported stroke counts, stroke order, timing, historical attribution or performance facts.
- Distinguish explicit score data, source-backed knowledge, inference, editorial choices, generated realization and unknown/unspecified data.
- Preserve provenance and verification status wherever available.
- The PDF metadata should identify score ID/version, schema version and renderer version.
- Page, line and character ordering in every PDF view must agree with the JSON.

## 6. Implementation and validation criteria

The renderer refactor is complete when:

1. A canonical `pages[].lines[].characters[]` score renders without legacy `systems[]`.
2. A one-page/one-line score renders through the same hierarchy.
3. Page overview reflects declared Zhangfa and direction metadata.
4. Line score displays multiple characters and inter-character rhythm/gap events.
5. Character-detail view has exactly one character occurrence per primary row.
6. Work/page/line/character rhythm and performance are displayed at their own scope when present.
7. Missing values are shown as unspecified rather than inferred.
8. Repeated glyph occurrences remain distinct.
9. Existing legacy Shu Dao and current Li Bai score inputs remain readable through compatibility handling until migrated.
10. Tests verify ordering, scope, gaps, missing values, and JSON-to-PDF consistency.

## 6.1 Corrected layout acceptance criteria (2026-12-23)

The earlier multi-view and one-character-per-row descriptions in this document are superseded by Section 4. The current renderer must satisfy:

1. Exactly one integrated recursive work → page → line → character-table presentation.
2. Every character occurrence has exactly one column in its line's character table.
3. The table has separate aligned rows for CHARACTER, RHYTHM, PERFORMANCE and STRUCTURE.
4. Multiple rhythm/performance/structure items create additional rows, not additional character columns.
5. Missing data remains visibly unspecified; no timing, structure or performance is inferred.
6. Inter-character and inter-line relations remain explicit and associated with their source/target IDs.
7. Pagination preserves the same logical table and source order.
8. The taxonomy/provenance key is supporting legend material, not a second score view.

## 7. Migration note

The existing Shu Dao reference stores `Zhangfa` inside each line. In the normalized hierarchy, Zhangfa belongs to the page. A migration must move page-wide composition/layout information to the page object and retain genuinely line-specific direction, gesture, cadence or rhythm under the line. Do not mechanically copy identical page-level Zhangfa into every line.

The existing PDF renderer currently produces a hierarchical event/stroke-row table. That output may be retained as a technical appendix during migration, but it is not the agreed primary human-score organization described here.


## 8. Implementation status (2026-12-21)

The three-view renderer is implemented in `cwsr_score_renderer.py`:

- Page/Zhangfa overview.
- Multi-character line score with rhythm/performance and gap/rest events.
- Character-detail table with one character occurrence per row.

Compatibility adapters support the current Li Bai `systems[]` score and legacy Shu Dao `lines[].sequence[]` score. Tests cover canonical hierarchy normalization, legacy Shu Dao normalization/PDF generation, explicit gaps and repeated character occurrences.

GitHub Actions run `50788358252` passed: both example PDFs compiled, uploaded and committed, and the complete unittest suite passed.

Generated examples:
- `layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_human_score_v0.8.0.pdf`
- `layer2_notation/notation_instance/shu_dao_score/shu_dao_score1/shu_dao_score_human_score_v1.0.pdf`

The source score JSON files remain in their existing formats for now; canonical schema migration is a separate task. Legacy Shu Dao line-level Zhangfa is preserved and surfaced rather than destructively migrated.


## 9. Visual symbolic notation language (new design requirement, 2026-12-22)

### 9.1 Design objective

Human-readable CWSR scores should use a beautiful, consistent visual symbol vocabulary to represent notation meanings, in the same broad spirit that musical scores use visual marks to communicate timing, rests, accents, dynamics and phrasing. The symbols are semantic notation—not decoration—and should make a score easier to scan and understand without replacing the underlying character text or explanatory labels.

The PDF compiler must render these symbols in the page overview, multi-character line score and character-detail view wherever the corresponding meaning is explicitly present in the source score.

### 9.2 Machine meaning versus visual glyph

- The machine-readable score remains authoritative.
- Store stable semantic symbol IDs/codes and their values in JSON; do not make a Unicode glyph or font character the semantic source of truth.
- A symbol registry maps each semantic code to its display glyph/vector, name, definition, scope, permitted values, and rendering guidance.
- The PDF renderer resolves semantic codes through this registry. This permits a glyph redesign or alternate font without changing score meaning.
- Every symbol must have a documented, unambiguous meaning. Do not overload one glyph with unrelated meanings; use context-qualified variants only when the registry defines them.
- Text labels and accessible descriptions should accompany unfamiliar or potentially ambiguous symbols, especially in the legend and detailed view.

### 9.3 Initial symbol families to design

The following are proposed semantic families, not a finalized glyph set:

| Family | Meaning to communicate | Example visual direction |
|---|---|---|
| Rhythm and duration | Beat, duration, quick/slow pacing, sustained action | Note-like marks, dots, beams or horizontal duration strokes |
| Rest and spacing | Pause, gap, breath, separation between occurrences | Rest-like marks, measured brackets or gap markers |
| Accent and emphasis | Strong emphasis, light emphasis, focal character | Accent marks, weight/size variations or a distinct star-like mark |
| Continuity and cadence | Connected flow, transition, phrase ending, cadence | Slurs, connecting curves, terminal marks |
| Gesture and expressive direction | Rising/falling, opening/closing, flowing/firm movement | Directional curves and arrows with defined semantics |
| Structure and components | Character grouping, component relation, hierarchy | Brackets, connectors and nested grouping marks |
| Evidence and status | Explicit, source-backed, inferred, editorial, generated, unknown | A compact status mark plus a textual key; never rely on color alone |

The actual glyphs and their semantics must be reviewed and fixed in a dedicated symbol registry before broad adoption. Musical notation may inspire visual clarity and compositional elegance, but CWSR must define its own domain-appropriate grammar rather than copying a musical staff or assuming that music symbols already have the desired calligraphic meaning.

### 9.4 PDF legend and symbol presentation

- Add a clearly organized **Symbol Legend / Notation Key** to every generated human-score PDF. For short scores it may appear on the first page or in a compact panel; for longer scores it may occupy a dedicated page.
- The legend must show each glyph, its semantic ID/name, plain-language meaning, applicable scope, and a short example.
- Use the same glyph and visual grammar consistently across all three PDF views.
- Where a symbol appears inline, place it close to the character, event or annotation it qualifies. Avoid making readers search far away to determine its scope.
- The character-detail view should retain readable text labels or descriptions alongside less familiar symbols.
- Symbols must remain distinguishable in grayscale and in ordinary print. Do not encode meaning by color alone.
- Use vector-drawn glyphs or a verified font with reliable glyph coverage; missing-glyph boxes or platform-dependent substitutions are unacceptable.
- Provide a fallback textual rendering when a glyph cannot be rendered reliably.

### 9.5 Semantic and rendering safeguards

- A symbol may be emitted only when its corresponding meaning/value exists in the score or is explicitly derived under documented schema rules.
- An absent or unknown value must not be represented by a symbol that implies a known value. Use a defined “unspecified” indication only if the schema explicitly distinguishes unspecified from unknown or not applicable.
- Preserve the distinction between notation meaning in Layer 2 and physical stroke realization in Layer 3. A gesture symbol in Layer 2 expresses an intended performance quality; it does not by itself assert a measured brush trajectory or geometry.
- Parent-scope symbols may govern child elements only through explicit inheritance rules. The PDF must make inherited scope visually clear.
- Symbol registry versions and renderer versions should be recorded in PDF metadata or the score's generated-document information.

### 9.6 Follow-up implementation sequence

1. Define and review a versioned CWSR symbol registry, including semantic IDs, meanings, scope, values, glyph concepts and examples.
2. Define the JSON representation for symbol annotations and their scope/inheritance.
3. Implement a reusable symbol renderer and legend generator.
4. Integrate symbols into page overview, line score and character-detail views.
5. Add tests for semantic-to-glyph mapping, scope, missing/unknown values, grayscale legibility, font coverage and PDF legend completeness.
6. Regenerate the Li Bai and Shu Dao example PDFs and inspect the visual result.

**Status:** Registry v0.4.0 and PDF symbol/legend integration implemented on 2026-12-22; CI validation and regenerated example PDFs are tracked in the dialogue log.


## 10. Initial registry and renderer implementation (2026-12-22)

The historical standalone registry v0.4.0 (59 entries) is archived at `layer2_notation/notation_system/taxonomy/legacy/cwsr-symbol-registry-v0.4.0.json` and is used only by pre-v1.2.1 compatibility rendering. Current v1.2.1 glyph metadata is embedded optionally in the relevant WORK/RHYTHM/PERFORMANCE concept records. Each entry now includes an example and rendering hint in addition to glyph, category, bilingual meaning and scope. Glyph collisions in the initial set were removed so each registered semantic ID has a distinct glyph in this registry version.

The PDF renderer now:
- Loads the registry as a required input and uses semantic IDs as the lookup key.
- Places explicitly authored page, line and character symbols inline in the corresponding PDF views.
- Adds a registry-backed Symbol Legend / Notation Key section to each PDF, including glyph, ID, Chinese and English meaning, scope and an example.
- Paginates the legend when required and falls back to a readable ID label if a glyph is not covered by the installed symbol font.
- Records the registry version in PDF subject metadata.
- Uses coverage-aware mixed-font rendering for CJK, Latin and notation glyphs.

Tests validate registry ID/glyph uniqueness, presence of meanings/scopes/examples, explicit-ID-only glyph resolution, legend symbol collection and PDF generation. CI must still be used to confirm the complete workflow and generated artifacts after these changes.


### CI validation (2026-12-22)

The final implementation was validated by GitHub Actions run **50875225190**, which completed successfully. Both Li Bai and Shu Dao PDFs compiled, the PDF artifact upload succeeded, the generated PDFs were committed, and the complete unittest suite passed.


## 11. Expanded performance ontology (design draft, 2026-12-22)

Performance is broader than brush technique. It describes the complete artistic event through which a calligrapher prepares, acts, writes, expresses and presents a work. Brush/stroke execution is one facet among embodied movement, gesture, material/tool interaction, artistic expression, temporal phases, transitions, pauses, spatial/social context and presentation.

A separate ontology draft defines the model:
`layer2_notation/notation_system/ontology/CWSR_PERFORMANCE_ONTOLOGY.md`.

Key design constraints:
- Model session-level phases and events in a parallel event structure linked to the canonical work/page/line/character hierarchy. Do not force every event under a character or stroke.
- Support optional preparation/opening, writing/making, pauses, transitions, review, completion/closing and presentation; no phase or ceremony is mandatory.
- Treat Japanese Chadō (茶道) as a comparative reference for considering preparation, ordered gestures, attention, space, intervals and closure—not as a ritual template for calligraphy.
- Distinguish authored intention, observed/documented action, retrieved source knowledge, inference and Layer-3 generated realization.
- Keep Layer-2 semantic intention separate from Layer-3 physical movement, geometry and trajectory.
- Derive future performance symbols from reviewed ontology concepts. Stable semantic IDs/definitions are authoritative; glyphs are replaceable.
- The ontology and symbol vocabulary remain drafts pending domain review. No machine schema or existing score migration is implied by this specification section.


## 12. CWSR v1.2.1 compiler contract (2026-12-22)

The v1.2.1 PDF compiler is implemented in `cwsr_score_renderer_v1_2.py` and is selected by the public `cwsr_score_renderer.py` dispatcher when `schema_version == "1.2.1"`.

- The source hierarchy is read directly from `work.pages[].lines[].characters[]`; optional stroke records are read from `character.stroke_plan.strokes[]`.
- WORK annotations (`work_concept_annotations`, page `composition`, line `flow`, character `structure`), RHYTHM annotations and PERFORMANCE events are rendered at the scope where they occur.
- Concept IDs are resolved only through the manifest-loaded WORK/RHYTHM/PERFORMANCE taxonomy. A concept's optional embedded `symbol.glyph` is a display form; its stable concept ID and definition remain authoritative. There is no v1.2.1 lookup in the retired `symbols.json` registry and no legacy-ID aliasing.
- The PDF contains page overview, multi-character line score, one-character-occurrence-per-row detail, and a compact taxonomy key/provenance section. The key is part of the same document, not a fourth score view.
- Directional layout attributes are displayed or applied only when explicitly declared in page `information.attributes`; missing directions are not guessed.
- Stroke details are optional and remain semantic Layer-2 annotations. Geometry and trajectories remain Layer-3 realization outputs.

**Schema limitation:** CWSR v1.2.1 currently has no dedicated inter-character or inter-line gap-event object. The renderer can display a gap/rest when represented by valid scoped taxonomy annotations, but it cannot create a distinct relational gap event from mere adjacency. Adding a first-class gap relation requires a versioned notation-schema change and is not silently introduced by PDF code.

Sections 9–10 describe the earlier v0.4.0 standalone symbol registry and its legacy renderer integration. That registry remains relevant only to pre-v1.2.1/legacy score exports. It is not the symbol authority for CWSR v1.2.1, whose concepts own optional symbols in the three domain taxonomies.


## 13. First-class gap relations — version boundary clarification (2026-12-22)

The human-score presentation requirement remains that inter-character and inter-line relations should be represented **between** the related occurrences. However, the canonical CWSR v1.2.1 schema does not yet provide typed relation records with explicit endpoint IDs. Earlier compatibility-renderer support for legacy gap events must not be interpreted as proof that canonical v1.2.1 supports this relation model.

The design proposal is recorded in [CWSR Inter-Character and Inter-Line Gap Relations](../../docs/cwsr_gap_relation_schema_proposal_2026-12-22.md). The proposed next schema version separates:

- WORK spatial relations (visible character spacing and line/column spacing);
- RHYTHM temporal relations (pause, duration and continuity between occurrences);
- PERFORMANCE events (actions associated with a transition, where authored or evidenced).

Until that version is accepted and implemented, the v1.2.1 renderer must display only information explicitly represented by v1.2.1 annotations. It must not infer pairwise endpoints from adjacency or turn spatial spacing into temporal pause. This clarification supersedes any implication in earlier layout requirements that every canonical v1.2.1 score can already encode first-class gap events.


## 10. User correction: multi-row character-aligned table (2026-12-23)

The user clarified that the character sequence is **not one single row**. It is a table with one column per character occurrence and multiple aligned semantic rows: a character identity row, a rhythm row, a performance row, and one or more structure-information rows. Additional entries within a domain may create additional rows. Every value remains under its corresponding character column.

This clarification supersedes the earlier wording in Sections 4 and 6 that described a single horizontal character row or one character per row. The single recursive traversal remains unchanged: WORK → PAGE → LINE → that line's multi-row CHARACTER TABLE → next LINE → its table → next PAGE.

The renderer must not put rhythm or performance into a separate view, and must not collapse character-specific information into one unstructured text string. Inter-character relations remain explicit links between character IDs, not extra character columns. Unspecified cells remain unspecified; no inheritance, timing or structural facts are invented.
