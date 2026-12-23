Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# CWSR Three-Scenario Notation Validation

**Copyright (c) 2025-2026 Lican Huang**  
**License:** MIT  
**Status:** Desk validation completed; practitioner review pending  
**Version:** 0.1.0-draft  
**Branch:** `research/three-layer-agi`

## 1. Purpose and validation method

This document tests the current work / rhythm / performance notation architecture and the proposed CWSR performance event vocabulary against three contrasting calligraphy practices:

1. Quiet traditional studio writing.
2. Large-format live calligraphy with full-body movement and an audience.
3. Structured ceremonial-style presentation.

This is a **conceptual desk review**, not a report of newly observed performances, practitioner interviews, or a software conformance test. The traces below are representative modeling exercises. They identify what the current vocabulary can express, what needs a clearer rule, and which extensions may be needed.

The three notation domains are treated as coordinated peers:

- **Work notation:** identity and authored structure of the work.
- **Rhythm notation:** reusable temporal concepts and values.
- **Performance notation:** session, phases, actors, actions, expression, setting and presentation.

Layer 2 records authored notation, documented observations and attributed source knowledge. Layer 3 may estimate or generate physical movement, geometry, timing and rendering, but those outputs must remain explicitly marked as realizations.

## 2. Shared validation rules

Every scenario is checked against these criteria:

| ID | Criterion | Pass condition |
|---|---|---|
| V1 | Work independence | Work structure can be represented without inventing a performance. |
| V2 | Parallel event stream | Session events can exist outside the character/stroke tree and link to relevant work elements. |
| V3 | Rhythm independence | Rhythm can be absent, partial or detailed without breaking work or performance notation. |
| V4 | Temporal semantics | Intended rhythm, observed timing and generated timing are distinguishable. |
| V5 | Pause semantics | Compositional rest, intended performer pause, observed pause and generated interval are not conflated. |
| V6 | Embodied scope | Body movement, gesture, brush movement and stroke geometry remain distinct. |
| V7 | Context neutrality | No audience, ceremony, music or fixed phase sequence is mandatory. |
| V8 | Provenance | Authorship, observation, inference, source convention and Layer-3 realization are distinguishable. |
| V9 | Cross-reference integrity | Events can link to multiple work elements or rhythm patterns without duplicating event identity. |
| V10 | Extensibility | Unusual or tradition-specific actions can be represented without making them universal core events. |

## 3. Scenario A — Quiet traditional studio writing

### 3.1 Scenario assumptions

A calligrapher works privately at a desk or writing table. The work is prepared and written without an audience, public staging, music or ceremonial requirement. The performer may prepare ink and tools, arrange paper, write, inspect the result and finish the session. Some details may be undocumented and must remain unspecified.

### 3.2 Representative domain trace

| Moment / activity | Work notation | Rhythm notation | Performance notation |
|---|---|---|---|
| Work selected | Work identity and intended structure | None required | Optional session association |
| Paper and tools arranged | Page/layout references if relevant | None required | `prepare.materials`, `arrange.tools`, `position.work` |
| Performer takes position | No new work element | None required | `take.position`; `body.posture` only if known |
| Ink/brush prepared | No new work element | Optional intended pace only if authored | `material.prepare`, `tool.acquire`, `tool.handle` |
| Writing begins | Character/line order and layout | Optional authored grouping, accent or temporal pattern | `writing.begin`; optional local brush events |
| Writing proceeds | Work structure remains authoritative | Intended rhythm may be sparse or absent | `writing.continue`; optional body/arm/hand and tool events when authored or observed |
| Writing ends | Work content is complete or partially complete | Optional cadence/rest if explicitly intended | `writing.complete` |
| Work inspected / tools set down | No automatic change to work structure | No inferred pause | `inspect`, `tool.set_down` |
| Session ends | Work remains independently defined | No timing inferred | Optional `session.complete` / `session.close` |

### 3.3 Validation result

**Pass with minor vocabulary gaps.**

- V1: Pass. The work can exist independently of this particular studio session.
- V2: Pass. Preparation and inspection events are session-level and need not be attached to a character.
- V3: Pass. Rhythm notation can be omitted; no tempo or pause is inferred from a static work.
- V4–V5: Pass if the author distinguishes an authored rest from an observed pause. Existing pause glyphs alone are insufficient to express this distinction.
- V6: Pass. Body posture and arm movement can be recorded separately from brush contact or stroke realization.
- V7: Pass. No audience, music or ceremony is needed.
- V8: Pass in the ontology; implementations must require provenance when a claim is observational or inferred.
- V9: Pass. A session event can reference the whole work or several elements.
- V10: Partial. Signing, sealing, correction/reworking, drying or setting aside a completed work may need more explicit optional event concepts.

### 3.4 Candidate extensions / clarifications

1. Consider optional finishing-action concepts for signing, sealing, mounting or setting aside the work. Do not force all of them into the core vocabulary.
2. Consider a distinct correction/rework relation or event when a performer returns to an earlier work element. A correction is not automatically a new canonical character.
3. Treat drying/waiting as an event only when it is part of the documented session; elapsed time alone does not prove intentional waiting.
4. Do not require a posture value merely because the performer is known to be working at a table.

## 4. Scenario B — Large-format live calligraphy with full-body movement and audience

### 4.1 Scenario assumptions

A performer writes on a large surface in a public or staged environment. Movement may include repositioning, walking, reaching and broad arm movement. The performer may interact with assistants, materials, audience, music or other environmental cues. The sequence can include pauses and replenishment. Not every event is necessarily synchronized to music, and not every audience member responds.

### 4.2 Representative domain trace

| Moment / activity | Work notation | Rhythm notation | Performance notation |
|---|---|---|---|
| Large work and layout planned | Work structure, page/surface layout and intended composition | Optional intended grouping and broad temporal plan | Session association; optional space preparation |
| Surface and tools arranged | Work/page references | None required | `prepare.space`, `position.work`, `arrange.tools` |
| Performer enters / takes position | No new work element | Optional cue timing | `take.position`, `body.posture`, `orient.attention` |
| Audience addressed (if it occurs) | No work mutation | Optional synchronization to a documented cue | `audience.address` |
| Writing begins | Work hierarchy and intended order | Intended tempo/accent if authored | `writing.begin` |
| Performer writes and moves | Character/line composition | Temporal pattern and documented synchronization, if any | `writing.continue` can overlap `body.move`, `arm.move`, gesture and brush events |
| Performer repositions | No forced change to character order | Transition timing if relevant | `body.move`, `reorient`; event linked to space/surface |
| Ink/material replenished | Work structure unchanged | Optional interval; do not infer a rest unless one is documented | `writing.suspend`, `material.prepare`, `writing.resume` if writing is actually suspended |
| Audience responds (if observed) | No work mutation | May be time-linked to performance | `audience.response` with observer/source |
| Work revealed/presented | Work remains the same authored object | Optional closing cadence or timing | `work.reveal`, `work.present`, optional `session.close` |

### 4.3 Validation result

**Pass with important modeling requirements.**

- V1: Pass. The large-format work is structurally described independently of the live event.
- V2: Pass. Body movement, material events and audience events belong to the performance stream and can link to page/line/character references.
- V3: Pass. Rhythm can express intended pacing or documented temporal patterns, but may also be absent.
- V4–V5: Pass only if timestamps/intervals and epistemic status are modeled separately. A visual gap in a video or score is not sufficient evidence of a pause.
- V6: Pass conceptually. The vocabulary distinguishes body/arm/hand movement from brush movement and stroke geometry. Layer-3 trajectory data must not be mistaken for observed body movement.
- V7: Pass. Audience and music are optional.
- V8: Pass conceptually. Audience response, synchronization and movement require observation/source metadata when asserted as facts.
- V9: Pass. One movement event may relate to a spatial region and multiple score elements without being copied into each character record.
- V10: Partial. Assistants, stage cues and synchronization with external media are not yet modeled explicitly enough.

### 4.4 Candidate extensions / clarifications

1. Add an optional `assistant` or `supporting_agent` role to participant metadata, not a mandatory event family. An assistant's action remains an event with its own actor.
2. Represent music, lighting, spoken cues or stage signals as external cue/context entities with timestamps and provenance. Use a `synchronized_with` relation when evidence supports synchronization; do not create a music event for every brush action.
3. Preserve overlap and concurrency. Writing and whole-body movement may occur simultaneously; a simple linear event list must not imply that only one action happens at a time.
4. Distinguish a material-replenishment action from a pause. Writing may continue with a different tool, or it may actually suspend; encode the observed/intended relation rather than assuming one.
5. Audience presence does not imply audience response. Record response only when observed or sourced.

## 5. Scenario C — Structured ceremonial-style presentation

### 5.1 Scenario assumptions

A calligraphy presentation follows a documented, culturally situated sequence of preparation, object handling, opening, writing and presentation/closure. The sequence may be prescribed by a named school, institution, event or practitioner. This scenario is deliberately hypothetical as a validation case; it is not a claim that all calligraphy traditions share one ceremony.

### 5.2 Representative domain trace

| Moment / activity | Work notation | Rhythm notation | Performance notation |
|---|---|---|---|
| Named practice/context established | Work identity and any authored sequence reference | Prescribed timing only if source specifies it | Context metadata: tradition, institution/event, place, source and version |
| Documented preparation steps | Work structure remains independent | Prescribed intervals only if documented | Ordinary preparation/tool/space events plus contextual references |
| Opening action | No automatic work mutation | Prescribed or observed timing, separately labeled | `contextual.action` or a specific general event with context |
| Writing phase | Work/page/line/character structure | Intended and observed timing remain distinct | `phase.begin`, `writing.begin`, movement/tool/expression events |
| Transition / pause | No implied compositional rest | Typed interval with source/status | `transition`, `pause.begin/end` where appropriate |
| Closing / presentation | Work content and presentation metadata | Closing cadence only if specified | Contextualized closing, `work.present`, `session.close` |

### 5.3 Validation result

**Pass with a critical provenance and prescription distinction.**

- V1: Pass. The work remains independently identifiable.
- V2: Pass. Ceremonial or customary actions are session-level events linked to the work, not forced into its character hierarchy.
- V3: Pass. Rhythm may express a prescribed sequence's timing, but only where a source defines it.
- V4–V5: Partial until the data model distinguishes a prescribed convention from a performer's intention and from an observed event.
- V6: Pass. Gestures and object handling are separate from brush/stroke realization.
- V7: Pass only if the context profile is optional and no ceremonial phase is required by the base ontology.
- V8: Partial. The current epistemic labels cover authored intention, observation, source knowledge and inference, but the model should separately record whether a practice rule is customary, prescribed, optional or locally adopted.
- V9: Pass. Contextual events can refer to the work and named sequence without duplicating their event identity.
- V10: Pass in principle, but `contextual.action` must not become an opaque bucket that hides meaningful action semantics.

### 5.4 Candidate extensions / clarifications

1. Add a separate `normative_status` or `practice_status` property, for example: `prescribed`, `customary`, `optional`, `locally_adopted`, `contested`, `unknown`. This is not an epistemic status and must not replace provenance.
2. A named practice should be a contextual profile or external reference with source, community/institution, locality, date/version and applicability. Do not bake its steps into the universal core event list.
3. Prefer a specific general event type (for example, arrange tools, take position, present work) plus a contextual reference. Use `contextual.action` only when the action itself does not fit an existing general concept.
4. Preserve the difference between a prescribed sequence, the performer's stated intention to follow it, and what was actually observed. A source describing a norm is not proof that a performer enacted it.

## 6. Cross-scenario findings

### 6.1 Vocabulary coverage

| Vocabulary area | Quiet studio | Large-format live | Structured contextual presentation | Finding |
|---|---|---|---|---|
| Session/phase lifecycle | Core | Core | Core | Adequate; phases remain optional |
| Preparation/arrangement | Core | Core | Core | Adequate at first-pass level |
| Embodied movement/gesture | Optional | Essential | Context-dependent | Adequate conceptually; avoid excessive anatomy |
| Tool/material interaction | Essential | Essential | Essential | Adequate; signing/sealing/finishing may need extensions |
| Writing lifecycle | Essential | Essential | Essential | Adequate |
| Pause/transition | Optional | Important | Important | Semantics need stronger type distinctions |
| Artistic expression | Optional | Important | Context-dependent | Keep descriptors attributed and open |
| Audience/presentation | Usually absent | Often relevant | Often relevant | Adequate; absence is not a negative event |
| Contextual practice | Usually absent | Optional | Essential as metadata | Need practice/normative metadata |
| External cues / synchronization | Usually absent | Optional | Optional | Add cue references and synchronization relation, not mandatory events |

### 6.2 Existing rhythm registry review

The current draft registry (v0.4.0) already contains temporal and expressive concepts including `beat`, `tempo_mark`, `beat_count`, `short_pause`, `long_pause`, `accelerate`, `decelerate`, `cadence`, `suspension`, `sustain`, `release`, `accent`, `transition` and dynamic marks `p/mp/mf/f`. It also includes work/composition-related concepts such as density, echo, variation and visual flow.

The scenario review identifies the following issues:

1. **Pause glyph ambiguity:** `short_pause` and `long_pause` encode a duration/visual class but do not identify whether the pause is compositional, prescribed, intended, observed or generated. Preserve the glyph if useful, but add typed semantics and provenance.
2. **Tempo convention:** `tempo_mark` currently refers to quarter-note beats per minute. That convention is useful for explicit music synchronization, but should not be the universal time unit for calligraphy. CWSR needs a neutral duration/time representation; BPM is an optional external or musical mapping.
3. **Accent semantics:** distinguish a compositional emphasis, a performer's intended expressive accent and an observed/realized attack. Do not imply that every accent is a measured force peak.
4. **Dynamics semantics:** `p/mp/mf/f` can be interpreted as borrowed musical dynamic notation. If retained, define them as explicitly adopted qualitative expressive levels, not sound volume or measured brush pressure.
5. **Transition and release:** these can be temporal relations, performance actions or expressive descriptors depending on use. Define their semantic type and scope before assigning them to a single domain.
6. **Cross-domain classification:** density, echo, variation and visual flow often describe work composition/visual organization; they should not be treated as exclusively performance-rhythm symbols. Their definitions should state whether they are work properties, performance intentions or both.
7. **No forced music model:** do not require a beat, meter or BPM for a calligraphy session. Absolute or relative duration, sequence order and interval can be represented without musical meter.

### 6.3 Recommended ownership of rhythm concepts

| Concept | Primary semantic owner | Cross-domain use |
|---|---|---|
| Duration, interval, sequence time, tempo value/unit | Rhythm notation | Referenced by work and performance |
| Intended grouping, cadence, accent, rest | Rhythm notation | Work-level intention; may also be referenced by performance |
| Observed pause, actual duration, performed acceleration | Performance event + rhythm value | Observed performance timing; not canonical work structure |
| Generated timing/trajectory | Layer-3 realization | May be linked to Layer-2 intention, never substituted for it |
| Density, echo, visual flow | Work/compositional notation unless explicitly defined otherwise | May be realized or interpreted during performance |
| Expressive intensity/dynamics | Performance expression vocabulary | May reference rhythm values but is not automatically a time unit |

This is a semantic ownership recommendation, not a migration of the current registry.

## 7. Consolidated proposed clarifications

The following are recommended for the next ontology/vocabulary revision. They are **not approved registry entries**:

1. Keep three peer notation domains: work, rhythm and performance.
2. Add a neutral time model to rhythm notation: order, start/end or duration, unit, and optional relative duration. Keep BPM as an optional musical synchronization convention.
3. Add a typed pause/rest distinction: compositional rest; prescribed interval; intended performer pause; observed performer pause; Layer-3 generated interval.
4. Add `normative_status` / `practice_status` metadata for culturally situated conventions, separate from epistemic status and source provenance.
5. Add external cue references and a `synchronized_with` relation for music, speech, lighting or stage signals when relevant and evidenced.
6. Preserve overlapping/concurrent events and actor-specific event records.
7. Consider optional event extensions for signing, sealing, mounting, drying/setting aside, correction/rework and assistant actions. Review each before adding it to the core vocabulary.
8. Use general action types plus contextual references wherever possible; do not create a universal ceremonial event sequence.
9. Keep semantic IDs stable and glyphs provisional. Do not update `symbols.json` until the semantic review and glyph review are separate, completed steps.

## 8. Overall validation outcome

**The three-domain architecture passes the three scenario desk review with qualifications.** The performance event vocabulary is broad enough for a first conceptual representation of all three scenarios. The most important gaps are not a missing large set of action glyphs; they are semantic typing and metadata rules for pauses, temporal values, prescribed practices, concurrent events and external cues.

### What is validated at this stage

- Work notation can remain structurally independent.
- Rhythm notation should remain a distinct shared domain.
- Performance notation should represent the full session/event stream.
- The three scenarios can be represented without mandatory ceremony, audience or music.
- Performance events can link to work structure without being nested under every character/stroke.
- Existing rhythm symbols can remain under review while their meanings are clarified.

### What is not validated

- No real practitioner has reviewed or endorsed the vocabulary in this exercise.
- No final JSON Schema, event API or conformance suite has been tested.
- No registry glyph has been approved by this exercise.
- No empirical timing, motion, pressure or audience-response data has been collected.
- No claim is made that the three scenarios exhaust all calligraphy practices.

## 9. Recommended next step

Revise the ontology and vocabulary text to incorporate the semantic clarifications, then design a small machine-readable example for each scenario. After those examples pass schema-level review, proceed to glyph sketches and a later registry version. Do not change the existing v0.4.0 registry as part of this desk validation.
