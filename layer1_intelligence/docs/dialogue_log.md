## 2026-12-21 — Layer 2 Minimum Notation Element: Character or Stroke?

**Record type:** Architecture discussion; provisional recommendation only  
**Branch:** `research/three-layer-agi`

### User question and constraints
- User asked whether the minimum element in Layer 2 should be a stroke or a character.
- The alternative under consideration is to make the character the Layer-2 unit and let Layer 3 derive/fill in its strokes using calligraphy knowledge.
- User explicitly requested discussion and preservation of the discussion, with **no code changes**.

### Two design alternatives

**A. Stroke-level minimum**
- Layer 2 represents each character as an ordered sequence of stroke units.
- Layer 3 realizes each specified stroke as geometry, trajectory, brush behavior and rendered output.
- Benefit: stroke identity and order are explicit in the notation instance.
- Cost: every Layer-2 instance carries more detail and may require stroke-level authoring even when the source notation only specifies a character.

**B. Character-level minimum**
- Layer 2 represents a character occurrence as the basic semantic notation unit.
- Layer 3 resolves the character through its knowledge resources, derives its stroke decomposition/order, and generates the physical realization.
- Benefit: Layer 2 remains compact and focused on notation rather than implementation detail.
- Cost: Layer 3 must handle incomplete, variant or ambiguous character knowledge and must not pretend that uncertain decompositions are verified.

### Provisional recommendation for further discussion
- Prefer the **character as the minimum semantic element in Layer 2**.
- Treat strokes as a lower-level realization structure that Layer 3 can derive from authoritative or curated calligraphy knowledge.
- Layer 2 may optionally carry explicit structural hints or constraints when they are part of the notation being authored (for example, a specified script/style, component grouping, or an explicitly required stroke order). Such hints do not require every score to enumerate all strokes.
- Layer 3 should resolve the character into strokes and then compile detailed realization data such as stroke geometry, trajectories, brush entry/exit, pressure, speed, angle, timing, ink behavior and rendering.
- This preserves the established boundary: Layer 2 expresses notation meaning; Layer 3 supplies realization details.

### Required safeguards for Layer 3 knowledge-based completion
Layer 3 must distinguish:
1. information explicitly specified by the Layer-2 score;
2. information retrieved from a named knowledge source;
3. information inferred by the implementation;
4. configurable or style-dependent choices;
5. information generated during realization; and
6. unresolved or unknown information.

Each derived element should retain source/provenance and, where appropriate, confidence or review status. If multiple decompositions or style variants are plausible, Layer 3 should expose the ambiguity or request a choice rather than silently changing the notation's meaning.

### Scope and status
- This is a design recommendation recorded for continued discussion, **not yet a final architecture decision**.
- No source code, score files, schemas, tests, workflows or directory structures were changed as part of this discussion.
- The existing Li Bai score's character/stroke hierarchy and current Shu Dao data are not modified by this record.
- `master` remains untouched.


## 2026-12-21 — CWSR Human PDF: Page Overview, Line Score and Character Rows

**Record type:** Agreed human-score layout direction and implementation specification  
**Branch:** `research/three-layer-agi`

### User decision
- User accepted the recommendation to provide both a character-by-character detailed score and a multi-character continuous score view.
- User requested implementation of the direction and preservation of the discussion.

### Agreed PDF organization
The human PDF is compiled from the canonical Layer-2 JSON and contains three primary views:

1. **Page overview:** one overview per page, showing Zhangfa/page composition, declared writing direction, line arrangement, character order/positions, and page-level rhythm/performance.
2. **Multi-character line score:** several characters displayed in sequence, with line rhythm/performance, character-level annotations, inter-character gaps/rests and cadence. It is analogous to a music score in sequential organization, but it is not forced into a musical staff.
3. **Character-detail score:** one character occurrence per row. Each row presents character identity/structure information, rhythm, performance, position and evidence/verification status. Optional stroke annotations are supplementary.

An optional stroke-by-stroke appendix may be retained for detailed symbolic stroke information. It must not replace the character-row primary view or confuse Layer-2 notation with Layer-3 geometry/trajectory realization.

### Canonical hierarchy and dimension scope
- Universal hierarchy: `work → pages[] → lines[] → characters[]`.
- Single-page and single-line works use the same hierarchy.
- Zhangfa/page composition belongs to the page level, not duplicated as a line-level field.
- Traditional vertical writing direction is explicit metadata: characters top-to-bottom and lines right-to-left when declared.
- Rhythm and performance are cross-cutting dimensions available at work, page, line and character levels; optional stroke-level annotations may also be represented.
- Parent rhythm/performance may be inherited and refined by lower levels under explicit semantics. Missing values remain unspecified.
- Inter-character gaps/rests are events/relations, not character elements.
- Character is the minimum semantic Layer-2 element. Stroke descriptions are optional; Layer 3 may resolve characters using sourced knowledge and generate detailed physical realization.

### Repository work performed
- Inspected the existing Shu Dao score, the CWSR score schema and the Layer-1 PDF renderer on this branch.
- Added `layer1_intelligence/notation_authoring/rendering/pdf/HUMAN_SCORE_LAYOUT_SPEC.md` as the implementation specification.
- The specification defines the three PDF views, canonical hierarchy, rhythm/performance scope, provenance safeguards, legacy compatibility and acceptance tests.
- The current renderer still emits a hierarchical event/stroke-row table. The specification explicitly identifies that as legacy/technical appendix output, not the agreed primary human-score layout. The renderer refactor and its tests remain follow-up implementation work; no claim is made that the new three-view PDF has already been generated.
- No Layer-2 score instance or existing PDF was migrated in this commit.
- `master` remains untouched.

### Implementation specification
`layer1_intelligence/notation_authoring/rendering/pdf/HUMAN_SCORE_LAYOUT_SPEC.md`


## 2026-12-21 — Implement Three-View CWSR Human Score PDF and Regenerate Examples

**Record type:** Implementation, tests, CI validation and generated artifacts  
**Branch:** `research/three-layer-agi`

### User request
User approved implementing the previously agreed human PDF design and asked to save this discussion.

### Implemented renderer behavior
Updated `layer1_intelligence/notation_authoring/rendering/pdf/cwsr_score_renderer.py` to produce three primary views from the same input JSON:

1. **Page/Zhangfa overview:** page composition and direction metadata, line arrangement and character positions. Legacy line-stored Zhangfa is surfaced as legacy data rather than silently reinterpreted.
2. **Multi-character line score:** multiple characters in sequence, with line-level rhythm/performance, per-character rhythm/performance, and explicit gap/rest events.
3. **Character detail:** one character occurrence per primary row, including page/line/position, glyph, structure/components, rhythm, performance, stroke-annotation availability and evidence/status.

The renderer retains the existing `build_event_stream` API for legacy tests and symbolic event inspection. It supports canonical `pages[].lines[].characters[]`, existing Li Bai `systems[].characters[]`, generic root `lines[]`, and legacy Shu Dao `lines[].sequence[]` with `type=interval` records. Repeated occurrences remain separate. Stroke geometry is not promoted into Layer 2.

### Tests added
Updated `tests/test_cwsr_score_renderer.py` with tests for:
- Canonical page/line/character normalization, including explicit gap events.
- Legacy Shu Dao sequence normalization and interval preservation.
- PDF generation from the legacy Shu Dao score.
- Repeated glyph occurrences retaining distinct rhythm values.

### CI and generated PDFs
Updated `.github/workflows/layer1-tests.yml` to:
- Compile the Li Bai v0.8.0 human score PDF.
- Compile a Shu Dao human score PDF from the legacy Shu Dao JSON.
- Upload both PDFs as one CI artifact.
- Commit both generated PDFs beside their corresponding score data.
- Serialize workflow runs and rebase artifact commits to avoid concurrent push races.

GitHub Actions run **50788358252** completed successfully. Both PDF compilation steps, artifact upload, generated-PDF commit, and the complete `python -m unittest discover -s tests -v` suite succeeded.

Generated and verified in the repository tree:
- `layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_human_score_v0.8.0.pdf`
- `layer2_notation/notation_instance/shu_dao_score/shu_dao_score1/shu_dao_score_human_score_v1.0.pdf`

### Implementation notes and boundaries
- The existing Shu Dao source is still a legacy schema. Its line-level `Zhangfa` field has not been destructively migrated; the renderer preserves/displays that source information while using page-level layout metadata where available.
- The existing Li Bai machine score remains in its current `systems[]` form and is supported by a compatibility adapter. It has not yet been migrated to canonical `pages[].lines[].characters[]`.
- The PDFs are compiled presentations, not new independent notation sources.
- No Layer-3 stroke geometry or trajectory data was added to Layer 2.
- `master` remains untouched.

### Main implementation commits
- Renderer: `2317f0f`
- Legacy Zhangfa handling: `a9a6ed1`
- Tests: `217f1a4`
- CI PDF generation and concurrency/rebase hardening: `70c4e21`, `4552148`, `2f12b69`, `2b80524`
- Generated PDFs: `3cd5061`


## 2026-12-22 — CWSR Human Scores: Beautiful Semantic Symbols and PDF Legend

**Record type:** New human-score notation design requirement; implementation pending  
**Branch:** `research/three-layer-agi`

### User requirement
The user specified that human scores should use beautiful symbols to represent meanings, in a way broadly comparable to musical scores, and that the meanings of those symbols should be added to the human-score PDF. The user requested that this discussion be saved.

### Agreed design direction
- Human-readable CWSR scores should develop a coherent visual symbolic notation language. Symbols should communicate meaning at a glance, not serve as decoration.
- The visual language should be inspired by the clarity and compactness of musical notation, while remaining a CWSR-specific notation grammar rather than forcing calligraphy into a musical staff.
- Candidate symbol families include rhythm/duration, rests and spacing, accent/emphasis, continuity/cadence, expressive gesture/direction, character structure/components, and evidence/provenance status.
- The exact glyph inventory is not finalized. Each glyph must have one documented meaning, and its use must be consistent across page overview, multi-character line score and character-detail view.

### Machine/PDF relationship
- Machine-readable JSON remains authoritative and stores stable semantic symbol IDs/codes and values, not merely font glyphs.
- A versioned symbol registry maps each semantic code to its glyph/vector, name, definition, scope, allowed values and rendering guidance.
- The PDF compiler renders the glyphs from the semantic annotations.
- Every PDF should include a Symbol Legend / Notation Key showing each glyph, its ID/name, plain-language meaning, applicable scope and a short example.
- Symbols should appear close to the event or character they qualify. Less familiar symbols should retain text labels or explanations in the detailed view.
- Symbols must be legible in grayscale and ordinary print; meaning must not depend on color alone. Missing-font glyphs require a reliable vector or textual fallback.

### Semantic safeguards
- Do not render a symbol unless its meaning is present in the score or explicitly derived under documented schema rules.
- Distinguish unspecified, unknown and not-applicable states; do not imply a value where none exists.
- Make parent/child scope and inheritance visually clear.
- Keep Layer-2 expressive intention distinct from Layer-3 physical realization. A Layer-2 gesture symbol does not claim a measured stroke trajectory or geometry.
- Record symbol-registry and renderer versions with generated-document metadata.

### Follow-up work (not performed in this discussion)
1. Design and review the first version of the CWSR symbol registry.
2. Define JSON fields and scope/inheritance rules for symbol annotations.
3. Implement symbol glyph rendering and automatic PDF legend generation.
4. Integrate symbols into all three PDF views.
5. Add tests for mappings, scope, unknown/missing values, grayscale legibility, font coverage and legend completeness.
6. Regenerate and visually inspect the Li Bai and Shu Dao PDFs.

### Repository changes
- Updated `layer1_intelligence/notation_authoring/rendering/pdf/HUMAN_SCORE_LAYOUT_SPEC.md` with Section 9, “Visual symbolic notation language”.
- Appended this discussion to `layer1_intelligence/docs/dialogue_log.md`.
- This is a design/specification update only. Existing PDFs, score JSON files, renderer code and tests have not been changed.
- Changes are on `research/three-layer-agi`; `master` remains untouched.


## 2026-12-22 — Implement CWSR Symbol Registry and Human PDF Notation Key

**Record type:** Registry design, renderer implementation, tests and CI validation pending  
**Branch:** `research/three-layer-agi`

### User request
User approved proceeding with the CWSR visual-symbol design and asked to save this implementation discussion.

### Registry implementation
Updated `layer2_notation/notation_system/taxonomy/symbols.json` to version **0.4.0**, draft for review, containing 59 semantic symbol IDs. Registry entries include:
- Stable semantic ID and visual glyph.
- Category, bilingual Chinese/English meaning and applicable scope.
- A usage example and rendering hint.
- Design rules that separate machine meaning from replaceable glyph rendering.

Resolved repeated-glyph collisions in the earlier registry so each ID has a distinct glyph in v0.4.0. The registry remains a draft for domain review; the first glyph set is not claimed to be a final universal standard.

### PDF renderer implementation
Updated `layer1_intelligence/notation_authoring/rendering/pdf/cwsr_score_renderer.py`:
- Loads the versioned registry and maps authored semantic IDs to glyphs.
- Displays explicitly authored page-level symbols in the page/Zhangfa overview.
- Displays line and character symbols in the multi-character score.
- Displays character symbols alongside the glyph in the character-detail rows.
- Adds a dedicated, automatically paginated **Symbol Legend / Notation Key** view to every generated PDF. It includes each used glyph, stable ID, Chinese and English meaning, applicable scope and example.
- Uses the registry to avoid guessing meanings from free text. The legend includes authored symbols plus the structural hierarchy delimiters used by the renderer.
- Adds font-coverage-aware glyph rendering and a readable ID fallback for unsupported glyphs.
- Records the symbol-registry version in PDF subject metadata.

### Tests added
Updated `tests/test_cwsr_score_renderer.py` to check:
- Registry version and minimum inventory size.
- Unique IDs and unique glyphs.
- Every entry has a meaning, scope and example.
- Only known, explicitly authored IDs resolve to glyphs.
- Legend collection includes authored symbols and structural delimiters but does not invent unrelated symbols.

### Validation status
The code, registry and tests have been committed to `research/three-layer-agi`. GitHub Actions is expected to run from the branch push; the final CI result and regenerated PDF artifacts must be checked before calling the implementation validated.

### Main commits
- Registry v0.4.0: `5f99081`
- Renderer symbol integration: `9333c76`
- Registry/legend tests: `bc97063`
- PDF glyph layout and legend refinement: `46c3938`

### Scope and safeguards
- Existing machine score JSON files were not rewritten; this implementation consumes their explicit `notation_symbols` annotations where present.
- Symbols are semantic visual marks, not decorative icons and not claims about measured Layer-3 brush geometry.
- Existing PDF files are regenerated by the CI workflow, not manually edited.
- All work is on `research/three-layer-agi`; `master` remains untouched.


### Follow-up implementation refinement (2026-12-22)
- Added a font-coverage fallback to inline page, line and character symbol rendering. If the configured Unicode fonts cannot display a registered glyph, the PDF shows its stable `[symbol_id]` label instead of a missing-glyph box.
- The workflow run triggered during the rapid implementation pushes successfully compiled both Li Bai and Shu Dao PDFs, but was cancelled before artifact upload and unit tests completed by a later push. Full CI validation is therefore still pending; do not treat that partial run as a passing suite.
- Latest renderer refinement commit: `cf6e499`.


### Final CI validation and regenerated examples (2026-12-22)
GitHub Actions run **50875225190** completed with conclusion `success`:
- Dependency/font installation succeeded.
- Li Bai human-score PDF compilation succeeded.
- Shu Dao human-score PDF compilation succeeded.
- PDF artifact upload succeeded.
- Generated PDF commit succeeded.
- Complete unittest suite succeeded.

The generated PDFs were committed as `1a2b6f56dbc990306fc7afa50a2f2f2798379a7f` and verified in the branch tree:
- `layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_human_score_v0.8.0.pdf` (50,124 bytes).
- `layer2_notation/notation_instance/shu_dao_score/shu_dao_score1/shu_dao_score_human_score_v1.0.pdf` (27,716 bytes).

The successful workflow is available at https://github.com/yvsoucom/Calligraphy/actions/runs/50875225190.
The final implementation is CI-validated; the registry itself remains a draft for domain review. `master` remains untouched.


## 2026-12-22 — CWSR Performance Symbols and Multi-Row Overview Score Layout

**Record type:** Human-score notation and layout requirements; implementation pending  
**Branch:** `research/three-layer-agi`

### User requirements
The user identified two required refinements after the initial symbol registry v0.4.0 and PDF integration:

1. A dedicated and sufficiently expressive family of **performance symbols** must be created.
2. The score should be presented primarily through symbols, rather than relying on prose labels or a text/table report.
3. The page/overview score layout must be corrected: score rows must not all be compressed or placed into one horizontal row. Multi-row scores should be organized in a readable sequence, taking inspiration from the multiple systems/rows of musical scores.

### Performance-symbol design requirements
- Define a coherent performance-symbol family in the versioned registry.
- Candidate semantic dimensions include speed/tempo, pressure or intensity, emphasis/accent, continuity, transition, beginning/ending, pause/rest, and expressive change.
- These are semantic categories to design and review, not a claim that every category or glyph is already implemented.
- Each symbol requires a stable semantic ID, a distinct and legible glyph, a precise definition, applicable scope, allowed values where relevant, and usage examples.
- Performance symbols must be usable consistently at the appropriate work, page, line and character scopes; stroke-level use remains optional and must not confuse Layer-2 expressive notation with Layer-3 measured physical behavior.
- The same semantic ID must retain the same meaning across overview, multi-character line score, character detail and legend.
- The machine-readable semantic ID/value is authoritative. The glyph is a replaceable visual rendering of that meaning.
- Avoid ambiguous glyph reuse and avoid inventing performance values when the source score leaves them unspecified.

### Symbol-first score presentation
- The human score should communicate its content primarily through the registered notation symbols.
- Symbols should be placed next to, above, below or otherwise unambiguously associated with the character/event they qualify.
- Text should remain available where needed for character identity, headings, explanations, accessibility, and the notation key; it should not replace the symbolic score with a prose-heavy report.
- The legend must explain every symbol used in the score, including its ID, meaning and scope.
- Maintain grayscale/print legibility and a reliable fallback when a font lacks a glyph.

### Multi-row overview layout
- The page overview must preserve the actual multi-line/page composition instead of flattening all score lines into one horizontal row.
- Arrange score lines as vertically stacked rows/systems, inspired by the sequential organization and readable line breaks of musical scores.
- Keep character/event order, symbol association, alignment, spacing and row boundaries clear.
- When a row reaches its available width, continue on a subsequent row/system or page according to deterministic layout rules; do not shrink or concatenate the entire work into one excessively long row.
- Keep the distinction between page overview, multi-character line score and character-detail view. The overview summarizes the page composition; the line score presents a readable sequence; the detail view provides focused information.
- This is inspiration from music-score layout, not a requirement to use a five-line musical staff or musical semantics for calligraphy.

### Follow-up implementation and review
1. Review the current v0.4.0 registry against calligraphy-domain knowledge and identify missing or weak performance concepts.
2. Propose and review performance glyph designs before treating them as stable standard symbols.
3. Extend the registry with versioned performance-symbol entries and validation for unique IDs/glyphs and complete definitions.
4. Refactor the overview renderer to lay out multiple score rows/systems with deterministic wrapping and page continuation.
5. Ensure all score views use symbols consistently and that the legend is complete.
6. Add tests for performance-symbol mappings, scope, missing/unknown values, multi-row layout, row wrapping, ordering, page breaks, glyph fallback and legend completeness.
7. Regenerate and visually inspect both Li Bai and Shu Dao PDFs.

### Status and repository boundaries
- This entry records requirements and design direction only. No registry, score JSON, renderer, PDF, test or workflow was changed as part of this discussion.
- Symbol registry v0.4.0 remains a draft pending calligraphy-domain review; performance-symbol completeness and the corrected overview layout are not yet claimed as implemented.
- All work remains on `research/three-layer-agi`; `master` remains untouched.


## 2026-12-22 — Expand CWSR Performance Beyond Brush Technique to Artistic and Ceremonial Performance

**Record type:** Conceptual clarification and design requirement; implementation pending  
**Branch:** `research/three-layer-agi`

### User clarification
The user clarified that **performance is not only about the brush**. It must also account for movement and the calligrapher's artistic performance as a whole. The user specifically referred to Japanese **Chadō (茶道, the Way of Tea)** as an analogy/reference point, including the performance's beginning and its unfolding actions, rather than considering only the technical execution of brushstrokes.

This clarification expands the meaning of CWSR performance. It does not assert that calligraphy is the same as Chadō, nor that every calligraphy presentation is a formal ceremony.

### Expanded conceptual scope
CWSR performance should be considered at several connected but distinguishable dimensions:

1. **Physical and tool execution**
   - Brush movement, stroke direction, speed, pressure, contact, continuity, transitions, pauses, and tool handling.
   - These may inform Layer-3 realization when they specify or derive physical execution. A symbolic intention in Layer 2 must not be misrepresented as measured geometry or trajectory.

2. **Embodied movement and performer action**
   - The calligrapher's posture, body/arm/hand movement, gestures, spatial movement, preparation, positioning, and interaction with paper, brush, ink and other materials.
   - These actions may occur before, during or after writing and are not reducible to individual strokes.

3. **Artistic expression and presentation**
   - The calligrapher's expressive choices, attention, restraint, spontaneity, concentration, dramatic emphasis, rhythm, tension, mood, and the way the work is presented to an observer.
   - The notation should distinguish an intended expressive quality from a physical measurement or an interpretation inferred by an observer.

4. **Opening, sequence and closure**
   - The beginning/preparation of a performance, transitions between phases, pauses, resumption, completion, and closing/presentation.
   - These are performance events that may organize an entire session and need not correspond to a character or stroke.

5. **Ceremonial, spatial and social context**
   - Where relevant, the setting, arrangement of materials, customary or ritualized actions, audience relationship, viewing/presentation conditions, and cultural context.
   - Chadō offers a useful comparative reference for thinking about preparation, ordered actions, gestures, pauses, attention and the coherence of a complete artistic experience. These concepts should be adapted carefully and only where meaningful to calligraphy.

### Notation and architecture implications
- Do not define one narrow “brush performance” symbol family and treat it as the complete performance model.
- Develop a layered performance vocabulary that can express both local execution and the larger artistic event.
- Performance events may have work/session, phase, page, line, character, inter-character transition, gesture/action and optional stroke scopes. The schema should not force every event into the character/stroke hierarchy.
- A possible session-level sequence is preparation/opening → performance actions and writing phases → pauses/transitions → completion/closing/presentation. This is a conceptual example, not a mandatory ceremony or fixed sequence.
- Keep the semantic distinction between **what the performer intends or performs**, **what an observer can document**, and **what Layer 3 physically realizes or measures**.
- Preserve provenance and epistemic status: explicitly authored intention, observed/documented action, retrieved cultural/domain knowledge, implementation inference, generated realization, and unknown/unresolved information must not be conflated.
- Symbols should be designed for these different semantic dimensions and scopes. A symbol's ID and definition remain authoritative; its glyph is only the visual representation.
- The symbol-first score can remain concise: use symbols and a clear event sequence as the primary presentation, with text used for headings, character identification, explanations and the notation key.

### Relationship to prior requirements
This clarification extends the 2026-12-22 requirements for performance symbols and multi-row score layout. It does not replace the three-view score design (page overview, multi-character line score and character detail), and it does not change the requirement that all views use one consistent semantic registry. The page overview and any future session/performance overview should be able to show the larger sequence of actions without flattening it into a single row.

### Follow-up work (not performed in this discussion)
1. Review calligraphy performance practice and relevant cultural references, using Chadō as a comparative model rather than a template to copy.
2. Define the CWSR performance ontology: event types, phases, actors, objects/tools, temporal ordering, scope, relations and provenance.
3. Separate performance-level, embodied-action, artistic-expression and brush-execution concepts in the semantic registry.
4. Design symbol families and visual grammar for opening/closing, preparation, movement/gesture, action, transition, pause, expression and presentation; validate each glyph with domain review.
5. Determine how session-level events relate to work/page/line/character scores without forcing unrelated events into character or stroke records.
6. Update the human-score layout specification, machine schema, renderer and tests only after the ontology and symbol semantics are reviewed.

### Status and repository boundaries
- This entry records a conceptual clarification and requirements only.
- No registry, schema, score JSON, renderer, PDF, test or workflow was changed as part of this discussion.
- Symbol registry v0.4.0 remains a draft pending calligraphy-domain review; this broader performance model is not yet implemented or finalized.
- All work remains on `research/three-layer-agi`; `master` remains untouched.
