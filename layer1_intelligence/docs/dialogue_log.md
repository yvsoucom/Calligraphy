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
