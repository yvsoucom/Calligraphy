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
