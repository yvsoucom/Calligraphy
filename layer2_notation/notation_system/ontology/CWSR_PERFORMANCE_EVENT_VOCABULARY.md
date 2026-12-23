Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# CWSR Performance Event Vocabulary and Symbol-Family Proposal

**Copyright (c) 2025-2026 Lican Huang**  
**License:** MIT  
**Status:** Proposal for calligraphy-domain review; not a stable standard  
**Version:** 0.1.0-draft  
**Related ontology:** `CWSR_PERFORMANCE_ONTOLOGY.md`  
**Branch:** `research/three-layer-agi`

## 1. Purpose

This document derives a first controlled event vocabulary and symbol-family architecture from the CWSR Performance Ontology and a preliminary review of documented calligraphy, live shodō performance and Chadō as a comparative embodied-practice reference.

The vocabulary describes the **whole artistic performance**, including preparation, embodied movement, material/tool interaction, writing, expressive action, pauses, interaction, and presentation. Brush execution is one family, not the whole model.

This is a semantic proposal. It does not yet assign final glyph shapes or modify the v0.4.0 symbol registry. Proposed IDs are identifiers for review; they are not approved public standard IDs.

## 2. Evidence-informed design findings

The preliminary review suggests these requirements:

1. Chinese calligraphy practice can involve the coordination of posture, body, arm, hand, balance, breathing, vision and emotion. Large-scale and public forms may involve full-body movement, walking, repositioning, pauses and material replenishment.
2. Contemporary Japanese shodō performance can emphasize the live event, large-format writing, music, spatial atmosphere and the relationship between performer and audience. It should be representable without assuming that every calligraphy session is a public performance.
3. Chadō research provides useful comparative questions about preparation, purposeful object handling, gaze, gesture, sequence, smooth transitions, attention and closure. Tea-specific etiquette, ritual steps and meanings must not be copied into calligraphy as universal rules.
4. Calligraphy must also remain representable as quiet, private, informal, instructional, spontaneous or non-ceremonial practice.

The vocabulary therefore separates general event structures from tradition-specific practices and optional contextual metadata.

## 3. Vocabulary design rules

- Event type, event value, temporal data and expressive description are separate fields.
- A symbol identifies a semantic concept; it must not ambiguously combine several actions.
- A glyph is not the semantic identifier. Glyph proposals follow domain review.
- The event actor, target object/material, space and score association are explicit when known.
- Events may be session-level, phase-level, work-level, page-level, line-level, character-level, inter-element or stroke-level.
- Not every event is a writing event; not every writing event is a brush-stroke event.
- Intention, observation, inference and Layer-3 realization must remain distinct.
- No numeric value is implied by qualitative words such as “strong”, “calm” or “fast”. Units and measurement methods are required for measured values.
- No fixed lifecycle is mandatory. A session can start directly with writing, omit presentation, or contain repeated/overlapping phases.
- Cultural terms require attribution and context; avoid flattening different schools or traditions into one generic ritual.

## 4. Proposed event families

The IDs below use a provisional `cwsr.perf.*` namespace. Final naming and registry integration remain subject to review.

### 4.1 Session lifecycle and phase control

| Proposed ID | Meaning | Notes |
|---|---|---|
| `cwsr.perf.session.begin` | Performance/session begins | Boundary event; distinct from first brush contact. |
| `cwsr.perf.phase.begin` | A named phase begins | Requires phase type/reference. |
| `cwsr.perf.phase.end` | A phase ends | Does not necessarily end the session. |
| `cwsr.perf.session.complete` | Performance/session is complete | Distinct from completion of writing alone. |
| `cwsr.perf.session.close` | Closing action or closure phase | Optional; may include tool handling or presentation. |
| `cwsr.perf.phase.repeat` | A phase/action sequence repeats | Use explicit relation to the repeated phase/event. |

Suggested phase values (not separate glyphs by default): `preparation`, `orientation`, `writing`, `intermission`, `review`, `completion`, `presentation`, `reflection`, `other`.

### 4.2 Preparation, orientation and arrangement

| Proposed ID | Meaning | Notes |
|---|---|---|
| `cwsr.perf.prepare.materials` | Prepare materials | E.g. paper, ink, water; specify objects where known. |
| `cwsr.perf.arrange.tools` | Arrange tools | Does not imply a prescribed arrangement. |
| `cwsr.perf.position.work` | Position or orient the writing surface/work | Include spatial reference only if known. |
| `cwsr.perf.prepare.space` | Prepare or arrange the space | Optional contextual event. |
| `cwsr.perf.take.position` | Performer takes a working/presentational position | Do not infer seated/standing posture. |
| `cwsr.perf.orient.attention` | Performer directs attention toward an object/work/space | Requires target or observation basis where available. |

### 4.3 Embodied movement and gesture

| Proposed ID | Meaning | Notes |
|---|---|---|
| `cwsr.perf.body.posture` | Body posture or posture change | Value describes posture; not a quality ranking. |
| `cwsr.perf.body.shift` | Body weight/position shifts | Only encode if authored or observed. |
| `cwsr.perf.body.move` | Performer moves through space | Direction/path is optional and separately represented. |
| `cwsr.perf.arm.move` | Arm movement | Layer-2 action intention or observation, not measured trajectory. |
| `cwsr.perf.hand.gesture` | Hand/finger gesture | May be independent of brush contact. |
| `cwsr.perf.gesture.direct` | Gesture directs attention or indicates an object/work | Target can be performer, object, work or audience. |
| `cwsr.perf.gesture.present` | Gesture used to present/reveal a work | Presentation event, not stroke event. |
| `cwsr.perf.gesture.other` | Other documented/authored gesture | Requires description and provenance. |

Avoid over-specific anatomical vocabularies in the first release. If more detailed tracking is later needed, define a separate kinematic/biomechanical extension.

### 4.4 Material and tool interaction

| Proposed ID | Meaning | Notes |
|---|---|---|
| `cwsr.perf.tool.acquire` | Acquire/pick up a tool | Target tool required if known. |
| `cwsr.perf.tool.handle` | Handle or manipulate a tool | Generic action; use a more specific type only when needed. |
| `cwsr.perf.tool.set_down` | Set down a tool | May be a transition or closure action. |
| `cwsr.perf.material.prepare` | Prepare or replenish a material | E.g. grind ink, add water, re-ink brush. |
| `cwsr.perf.material.apply` | Apply/use material | Distinguish from the written mark itself. |
| `cwsr.perf.material.change` | Change material/tool state or selection | Record what changed when known. |

### 4.5 Writing and brush execution

| Proposed ID | Meaning | Notes |
|---|---|---|
| `cwsr.perf.writing.begin` | Writing action begins | Distinct from session begin. |
| `cwsr.perf.writing.continue` | Writing continues | Can relate to line/character sequence. |
| `cwsr.perf.writing.suspend` | Writing is suspended | Distinct from a completed rest between score elements. |
| `cwsr.perf.writing.resume` | Writing resumes | Link to prior suspended activity. |
| `cwsr.perf.writing.complete` | Writing action or designated written segment completes | Does not necessarily close the session. |
| `cwsr.perf.brush.contact` | Brush contacts writing surface | Local execution event; optional in a character-first score. |
| `cwsr.perf.brush.lift` | Brush lifts from surface | Do not infer from a visual gap unless evidence supports it. |
| `cwsr.perf.brush.direction` | Intended/observed brush direction | Direction value is separate; realized trajectory belongs to Layer 3. |
| `cwsr.perf.brush.pressure` | Pressure intention or measured/observed pressure | Must state epistemic status; quantitative units only for actual measurements. |
| `cwsr.perf.brush.speed` | Speed/tempo of brush action | Distinguish qualitative tempo from measured speed. |
| `cwsr.perf.brush.continuity` | Continuity/connection of brush action | Do not confuse visual connectedness with uninterrupted physical contact. |

### 4.6 Temporal events and transitions

| Proposed ID | Meaning | Notes |
|---|---|---|
| `cwsr.perf.pause.begin` | Pause begins | Pause has a temporal interval. |
| `cwsr.perf.pause.end` | Pause ends | Can be followed by resumption or another phase. |
| `cwsr.perf.transition` | Transition between actions/phases/states | Requires source and target when known. |
| `cwsr.perf.wait` | Intentional waiting | Distinguish from an unobserved gap. |
| `cwsr.perf.inspect` | Inspect or contemplate the work/material | Can be a phase or event. |
| `cwsr.perf.reorient` | Reorient performer, tool, work or attention | Specify target/agent where known. |

A pause is not automatically a rest in the written score. The former is a performance interval; the latter may be a notated compositional relation. They may be linked but should not be conflated.

### 4.7 Artistic and expressive action

| Proposed ID | Meaning | Notes |
|---|---|---|
| `cwsr.perf.expression.emphasis` | Expressive emphasis/accent | Qualitative or authored, not automatically force measurement. |
| `cwsr.perf.expression.restraint` | Restraint or controlled limitation | Attribution required if interpretive. |
| `cwsr.perf.expression.spontaneity` | Spontaneous/improvisatory intention or description | Does not mean absence of preparation. |
| `cwsr.perf.expression.intensity` | Expressive intensity | Avoid unsupported numeric scale. |
| `cwsr.perf.expression.mood` | Mood/affective description | Requires author/observer/source attribution. |
| `cwsr.perf.expression.focus` | Focus/concentration as authored or documented quality | Not a physiological diagnosis or measurement. |
| `cwsr.perf.expression.dynamics` | Expressive change over time | Link to affected interval/event; value sequence optional. |
| `cwsr.perf.expression.silence` | Deliberate silence/quiet as part of presentation | Only when contextually meaningful and documented. |

The expression vocabulary should initially prefer open, attributed descriptors rather than imposing a universal emotion taxonomy.

### 4.8 Audience, social interaction and presentation

| Proposed ID | Meaning | Notes |
|---|---|---|
| `cwsr.perf.audience.address` | Performer addresses or acknowledges audience | Optional audience reference. |
| `cwsr.perf.audience.response` | Audience response is recorded | Observation with provenance; not inferred from presence. |
| `cwsr.perf.work.reveal` | Work is revealed/displayed | May be a distinct event after writing. |
| `cwsr.perf.work.present` | Work is formally or informally presented | Does not imply ceremony. |
| `cwsr.perf.performer.explain` | Performer explains/demonstrates the work | Optional instructional/presentational action. |
| `cwsr.perf.document` | Performance or work is documented/recorded | Specify medium if known. |

### 4.9 Context and tradition-specific actions

Use a generic event plus contextual metadata for tradition-specific practices unless domain review establishes a stable, reusable semantic concept.

| Proposed ID | Meaning | Notes |
|---|---|---|
| `cwsr.perf.contextual.action` | Culturally or institutionally situated action | Requires tradition/context/source; not universal. |
| `cwsr.perf.customary.sequence` | Documented customary sequence | Link to an attributed source or named practice. |
| `cwsr.perf.instruction` | Instruction, demonstration or correction context | Can include gesture and object references. |

Do not add Chadō-specific steps as general CWSR events. If a calligraphy event explicitly adopts a named practice, record it as contextualized practice with source and attribution.

## 5. Cross-cutting event properties

These are properties/relations, not separate event glyphs in the initial proposal.

| Property | Suggested values/shape | Purpose |
|---|---|---|
| `scope` | session, phase, work, page, line, character, inter_element, stroke | Where the event applies. |
| `epistemic_status` | authored_intention, observed_action, source_knowledge, inference, layer3_realization, unknown | What kind of claim is made. |
| `temporal` | sequence_index, start, end, duration, unit | Event ordering and timing. |
| `actor_ref` | performer/agent ID | Who performs or observes the action. |
| `target_ref` | work/object/material/person/space ID | What the action is directed toward. |
| `tool_refs` | list of tool IDs | Which tools are involved. |
| `score_associations` | typed references | Link event to score structure without forced nesting. |
| `expression` | descriptor + attribution | Expressive qualities and interpretations. |
| `provenance` | source/observer/author/method | Evidence trail. |
| `confidence` | optional documented scale | Only for inference/recognition where method is defined. |
| `realization_ref` | Layer-3 artifact/reference | Link to generated kinematics/rendering without merging it into Layer 2. |

## 6. Initial symbol-family architecture

The first implementation should group visual symbols into families. The family marker is a visual grammar aid, not part of every semantic ID unless registry design later chooses that form.

| Family code (provisional) | Coverage | Initial recommendation |
|---|---|---|
| `PF` | Session and phase boundaries | Distinct opening/start, phase boundary and completion concepts. |
| `PA` | Preparation and arrangement | Material/tool preparation and positioning. |
| `PB` | Body movement and posture | Body, arm, hand and spatial movement. |
| `PT` | Tool/material interaction | Acquire, handle, set down, prepare/replenish. |
| `PW` | Writing/brush execution | Writing lifecycle and optional local brush actions. |
| `PX` | Pause and transitions | Pause, wait, resume, transition, inspect. |
| `PE` | Artistic expression | Emphasis, restraint, intensity, mood, dynamics. |
| `PS` | Social/presentation | Audience, reveal, present, explain, document. |
| `PC` | Contextual/tradition-specific | Context marker and attributed custom/practice. |

Do not finalize glyph geometry yet. Candidate glyphs must be distinct at small print size, monochrome-safe, font-independent where possible, and visually distinguishable from existing rhythm/structure symbols. The legend must state semantic meaning and applicable scope.

## 7. Example performance sequences

These are illustrative patterns, not prescribed protocols.

### 7.1 Quiet studio writing

`session.begin → prepare.materials → take.position → writing.begin → writing.complete → inspect → session.complete`

This model does not require audience, music, ceremony or formal presentation.

### 7.2 Large-format live calligraphy

`session.begin → prepare.space → arrange.tools → take.position → audience.address? → writing.begin ↔ body.move / arm.move / brush actions → pause / material.prepare → writing.resume → writing.complete → work.reveal → session.close`

The event stream may be synchronized with music or audience events when documented. Full-body movement is not reduced to brush trajectory.

### 7.3 Instructional or demonstration setting

`session.begin → prepare.materials → explain/demonstrate → gesture.direct → writing.begin → inspect → correct/demonstrate → writing.complete → audience.response?`

Teaching gestures and audience responses are optional events with separate actor roles.

### 7.4 Culturally contextualized presentation

A documented tradition-specific opening or closing may be represented as `contextual.action` with a named practice, source, place/context and attribution. It is not generalized to all calligraphy performances.

## 8. What should receive symbols first?

Recommended first symbol implementation subset:

1. Session begin / completion.
2. Phase begin / end.
3. Preparation / arrangement.
4. Performer movement / gesture.
5. Tool/material interaction.
6. Writing begin / suspend / resume / complete.
7. Pause begin / end and transition.
8. Expressive emphasis / dynamics (with attributed values).
9. Work reveal / presentation.

This subset covers the lifecycle and artistic performance beyond the brush while keeping the first release manageable. Detailed pressure, trajectory, anatomical tracking and emotion taxonomies should wait for a separate reviewed extension.

## 9. Review checklist before registry integration

For each proposed event and glyph:
- Is the concept distinct from existing CWSR rhythm, structure, position and provenance symbols?
- Is it an event type, value, relation, phase or descriptive facet? Do not mix these categories.
- Is its scope explicit and appropriate?
- Can it be used without requiring a ceremony or audience?
- Does it distinguish authored intention from observation and inference?
- Does it avoid implying Layer-3 geometry or measured motion?
- Is the concept culturally neutral, or is its cultural scope and source explicit?
- Can the symbol be read in grayscale and at score size?
- Is the glyph distinct from all existing registry glyphs?
- Does the notation key explain the symbol with a concise example?

## 10. Preliminary references

The following sources informed this preliminary review. They are a starting bibliography, not a complete literature review or a substitute for calligraphy practitioner review.

1. Shi, Xiongbo. *The Embodied Art* (doctoral thesis; discussion of bodily posture, feet, whole-body gesture and calligraphic practice). University of Canterbury repository: https://ir.canterbury.ac.nz/bitstream/handle/10092/14659/Shi%2C%20Xiongbo%20final%20PhD%20thesis.pdf
2. “Self-cultivation through art: Chinese calligraphy and the body.” *Educational Philosophy and Theory* (2021). https://doi.org/10.1080/00131857.2021.1977624
3. “Locating vernacular creativity outside the ‘urban cool’ in Beijing: ephemeral water calligraphy.” *Cultural Geographies* (2022). https://pmc.ncbi.nlm.nih.gov/articles/PMC9436388/
4. “VR Body Calligraphy – Somatic Grammar of Performative Chinese Calligraphy.” City University of Hong Kong thesis record. https://scholars.cityu.edu.hk/en/studentTheses/vr-body-calligraphy-somatic-grammar-of-performative-chinese-calli/
5. “Shodo Performance — A World of Vibrant Brushstrokes.” *Highlighting Japan*, October 2025. https://www.gov-online.go.jp/hlj/en/october_2025/october_2025-10.html
6. “Experience the World of Calligraphy with All Five Senses.” *Highlighting Japan*, September 2025. https://www.gov-online.go.jp/hlj/en/september_2025/september_2025-10.html
7. Ota et al. “Motion Analysis of the ‘Temae’ in Japanese Tea Ceremony.” 2008 conference proceedings. https://doi.org/10.1299/jsmedmc.2008._323-1_
8. Chen, Lin. “Environmentally coupled depictive gestures in tea ceremony lessons.” *Gesture* 23(1/2), published online 2025. https://doi.org/10.1075/gest.24029.che
9. “Site-Specific Performance of Chinese Calligraphy,” in *Brush-and-Ink: Materiality and Multimodality*, Hong Kong Baptist University repository. https://scholars.hkbu.edu.hk/files/130847303/Brush-and-Ink_Materiality_and_Multimodality_Volume_1.pdf

## 11. Status and next step

This vocabulary is **v0.1.0-draft**. Event IDs and family codes are proposals for review. No glyphs are approved, and no changes to `symbols.json`, machine schemas, score instances, renderers, PDFs or tests are implied.

Next: practitioner/domain review of the event list; merge, split or rename event concepts; then create glyph sketches and integrate only the reviewed subset into a new registry version.


## 12. Relationship to work notation and rhythm notation

The performance event vocabulary is one of three coordinated notation domains:

- **Work notation** describes the authored work and its structural organization (work, pages, lines and characters).
- **Rhythm notation** is a distinct, shared temporal vocabulary for duration, interval, tempo, grouping, recurrence, accent, suspension, rest and temporal relations.
- **Performance notation** describes the session and its events, including preparation, movement, tool/material actions, writing, expression, transitions and presentation.

Rhythm notation is neither wholly contained by performance notation nor an unrelated system. Both work notation and performance notation may reference it.

### 12.1 Work rhythm versus performance rhythm

- **Intended/work rhythm:** temporal structure authored in the work or score, such as grouping, relative duration, recurring patterns, intended accents or rests.
- **Performance timing/rhythm:** timing intended, observed or realized in a particular session, such as actual tempo, duration, acceleration, hesitation, pause, resumption or variation.

An intended rest does not prove an actual pause. An observed pause does not automatically alter the work's canonical structure. Record epistemic status and provenance. Layer-3 timing estimates or generated motion remain realization data, not historical fact.

### 12.2 Three-scenario validation matrix

All three scenarios are required for the initial vocabulary review:

| Scenario | Work notation | Rhythm notation | Performance notation |
|---|---|---|---|
| Quiet traditional studio writing | Work/page/line/character structure and layout | Optional intended grouping, pace or rests; actual timing may remain unspecified | Preparation, posture, tool handling, writing, inspection and completion; no audience or ceremony required |
| Large-format live calligraphy with full-body movement and audience | Work structure and large-format/page composition | Intended/observed tempo, pauses, accents and synchronization only where supported | Body/arm movement, spatial repositioning, gestures, material replenishment, writing, audience interaction and presentation |
| Structured ceremonial-style presentation | Work structure and explicitly authored sequence | Prescribed and/or observed timing and intervals, with provenance | Contextualized preparation, opening, object handling, writing, closing and presentation; culturally specific actions require attribution |

The scenarios test different risks: over-ritualizing ordinary practice; reducing public performance to brush strokes; and universalizing a culturally specific procedure.

### 12.3 Rules for vocabulary review

1. Keep compositional rest, intended performer pause, observed performer pause and generated timing interval distinct.
2. Keep body movement, gesture, brush movement and stroke geometry distinct.
3. Allow rhythm references to be absent, partial or detailed.
4. Do not duplicate an event merely because it references multiple work elements or rhythm patterns.
5. Keep cultural/contextual events optional and attributed.
6. Do not finalize glyphs until the three scenarios pass semantic review.

No event IDs or glyphs are finalized by this architectural clarification.


## 13. Three-scenario validation findings (2026-12-22)

The proposed vocabulary was desk-reviewed against quiet traditional studio writing, large-format live calligraphy with full-body movement and audience, and a structured culturally contextualized presentation. All three scenarios are representable at the conceptual level, with qualifications. The review is documented in `CWSR_THREE_SCENARIO_VALIDATION.md`.

The most important gaps are semantic rather than a lack of event names:
- Distinguish compositional rest, prescribed interval, intended performer pause, observed performer pause and Layer-3 generated interval.
- Do not make quarter-note BPM the universal time model. Use neutral time/duration values; BPM is optional when explicitly synchronized with music.
- Distinguish compositional emphasis, intended expressive accent and observed/realized attack.
- Define borrowed `p/mp/mf/f` dynamics as qualitative expressive levels if retained; do not imply sound volume or measured brush pressure.
- Add optional practice/normative metadata (prescribed, customary, optional, locally adopted, contested, unknown) separately from epistemic status and provenance.
- Support overlapping events, actor-specific actions and external cue references with a `synchronized_with` relation when evidenced.
- Consider optional extensions for signing, sealing, mounting, drying/setting aside, correction/rework and assistant actions; these are candidates, not approved core events.

**Outcome:** the three-domain architecture and current event vocabulary pass a conceptual desk review with qualifications. This is not practitioner endorsement, schema validation or glyph approval. Registry v0.4.0 remains unchanged; no glyphs or event IDs are finalized by this review.


## 14. Machine-readable event field contract (0.2.0-draft)

The first Draft 2020-12 example schema is maintained at `layer2_notation/notation_system/schemas/cwsr-performance-example-0.2.0.schema.json`.

For machine records, use distinct fields for:
- `event_type`: semantic event identifier (provisional `cwsr.perf.*` vocabulary).
- `event_scope`: the level to which the event applies (session, phase, work, page, line, character occurrence, inter-element relation or optional stroke).
- `temporal`: sequence index and optional start/end/duration; a sequence index is not a clock timestamp.
- `epistemic_status`: authored intention, documented observation, retrieved source knowledge, inference, Layer-3 realization, unknown, or synthetic fixture.
- `provenance`: source type and source identifier/locator; it is not a substitute for epistemic status.
- `score_associations`, `rhythm_refs`, `actor_ref`, and relation endpoints: typed references to stable IDs.

Relations use `relation_type`, `from_event`, and `to_event`. The allowed relation vocabulary is provisional and includes temporal, structural and semantic links. Work-level and performance-level rhythm records are separate collections and use `rhythm_type` rather than the ambiguous earlier `kind` field.

The examples are explicitly synthetic fixtures. They must not encode invented event traces as actual observed actions or retrieved source knowledge. Normative/practice status belongs to contextual metadata and remains independent of epistemic status.

This contract is draft and scoped to the scenario example family. It does not finalize event IDs, glyphs or the full public vocabulary.


## 15. Follow-up Schema Conformance Corrections (2026-12-22)

The 0.2.0-draft scenario contract standardizes every score association on the `refs` array, even for a single target. `illustrative_assumption` is permitted only as a contextual `practice_context.source_status` value in this example family; it remains separate from event epistemic status. Events may use `context_ref` to reference the contextual practice record, and tests verify that the target `context_id` exists. These changes preserve the distinction between an invented scenario premise and observed or retrieved knowledge.


## 16. Identifier, time, and phase semantics for future schema revisions

The 0.2.0-draft example contract uses document-local IDs resolved within typed entity collections. Future references across documents must be qualified by document identity and entity type; a bare local ID is not a global identifier.

A sequence index is ordinal only. It cannot be interpreted as a timestamp, elapsed duration, beat position, or proof of non-overlap. Any future timestamp or synchronization value must declare its time basis and clock domain. Preserve the distinction between elapsed time, absolute instants, and media-synchronized positions; retain provenance and epistemic status for estimates and observations.

Performance phases are proposed as optional named entities referenced by events, not as mandatory steps or a universal lifecycle. Phase membership is separate from event scope and from session/writing lifecycle semantics. See `CWSR_SCHEMA_DESIGN_REVIEW.md` for the full recommendation and proposed 0.3.0-draft tests.


## 17. 0.3.0-draft temporal and phase contract

The 0.3.0-draft example schema requires each performance record to declare a time basis. `sequence_only` means that only ordinal ordering is asserted; `elapsed` values require a unit and origin; `absolute` values use RFC 3339 instants with explicit offsets; and `media_synchronized` positions require a media reference and timeline unit. A sequence index is never a timestamp or proof of non-overlap. Event timing values must match the declared basis.

Optional phase entities are referenced through `phase_refs`, not by overloading `event_scope`. An event may belong to multiple phases. Phases are context-dependent groupings, not universal lifecycle stages; their epistemic status and provenance are retained. The schema and tests are documented in the scenario README. These are draft example-family semantics, not finalized universal CWSR vocabulary.
