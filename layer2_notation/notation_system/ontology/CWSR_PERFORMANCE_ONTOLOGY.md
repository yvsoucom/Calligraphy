Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# CWSR Performance Ontology

**Copyright (c) 2025-2026 Lican Huang**  
**License:** MIT  
**Status:** Design draft for domain review  
**Version:** 0.1.0-draft  
**Branch:** `research/three-layer-agi`

## 1. Purpose and scope

This document defines a domain model for performance in Calligraphy Writing Score Representation (CWSR). **Performance means the complete artistic event through which a calligrapher prepares, acts, writes, expresses, and presents a work. It is not synonymous with brush technique.**

Brush and stroke execution are important, but they are only one part of a larger event that may include bodily movement, gestures, preparation, interaction with materials and space, expressive decisions, pauses, transitions, audience-facing presentation, and—where culturally appropriate—ceremonial or customary actions.

Japanese Chadō (茶道, the Way of Tea) is a comparative source of questions about ordered preparation, purposeful gestures, attention, spatial arrangement, pauses, transitions and closure. It is **not** a template to impose on calligraphy. CWSR must represent calligraphy practices on their own terms; a formal ceremony is never assumed.

The ontology is a semantic design layer. It does not prescribe one performance style, cultural tradition, choreography, or aesthetic ideal.

## 2. Core principles

1. **Whole-event first:** model the performance/session as an event sequence; do not reduce it to a list of strokes.
2. **Multiple scales:** represent session-level phases and actions as well as local writing/execution events.
3. **Separate intention, observation and realization:** an intended expressive quality, an observed action and a machine-generated physical trajectory are different kinds of information.
4. **Layer boundaries:** Layer 2 records notation meaning and authored performance intention; Layer 3 interprets, simulates or realizes it. Layer 3 may produce detailed movement/geometry, but must not silently rewrite Layer-2 meaning.
5. **No forced ceremony:** opening, preparation, ritual, audience interaction and closing are optional and context-dependent.
6. **Temporal order matters:** preserve order, overlap, duration, pause, transition and simultaneity where known.
7. **Evidence and provenance:** identify who authored or observed a statement, its source, confidence/review status and whether it is inferred.
8. **Symbol semantics before glyph design:** stable semantic IDs and definitions are authoritative; glyphs are replaceable visual renderings.
9. **Unspecified is not zero:** missing information must remain missing; unknown, unspecified and not-applicable must be distinguishable when the schema supports them.
10. **Cultural care:** document culturally specific terms and practices with their context; do not generalize one tradition as universal.

## 3. Conceptual model

A CWSR performance is a temporally ordered collection of **phases**, **events** and **relations**, associated with a work and optionally with one or more performers, materials, tools, spaces and audience/presentation contexts.

### 3.1 Main entities

| Entity | Definition |
|---|---|
| Performance / Session | The bounded artistic event in which a work is prepared, created, performed or presented. A session may contain one or more works or work segments. |
| Phase | A meaningful segment of the session, such as preparation, writing, pause, review or presentation. Phases are descriptive, not mandatory ritual stages. |
| Event | An occurrence or intentional action with a temporal position or interval. Events may be bodily, material, expressive, writing-related, contextual or presentational. |
| Performer / Agent | A person or group performing, assisting, observing or documenting an event. Roles must be explicit; do not infer them from an action alone. |
| Action | A specific activity, such as preparing ink, positioning paper, moving, gesturing, writing, pausing, inspecting or presenting. |
| Object / Material / Tool | Relevant paper, brush, ink, inkstone, water, seal, table, mounting or other objects. Record only when relevant and known. |
| Space / Setting | Physical and presentational environment, arrangement and spatial relationships. |
| Expression | An authored or attributed expressive quality, intention or interpretive description (for example, restrained, forceful, contemplative or spontaneous). These are descriptors, not objective measurements. |
| Relation | Ordering, overlap, transition, interruption, resumption, association, causation (only when supported), or qualification between entities/events. |
| Observation | A documented account of what was visibly or audibly observed, with observer/source and limits. |
| Realization | Layer-3 output such as estimated or generated body/arm/hand/brush movement, stroke geometry, timing or rendered media. It must be labeled as realization, not source fact. |

### 3.2 Performance event categories

The following categories are an initial controlled-vocabulary proposal. They are not a claim that all events must occur in every performance.

- **Preparation and arrangement:** prepare materials; prepare the space; arrange tools; position paper/support; prepare the body or stance.
- **Opening and orientation:** enter or take position; orient toward the work; establish attention; signal or begin the session.
- **Embodied movement and gesture:** posture change; body/arm/hand movement; spatial movement; gesture toward tools, work or audience; handling or repositioning materials.
- **Writing and making:** begin writing; write a character/line/section; change tool or material; apply a seal or other finishing action when relevant.
- **Expressive action:** deliberate emphasis, restraint, acceleration, deceleration, suspension, variation, spontaneous action or other authored expressive decision.
- **Pause and attention:** pause, wait, contemplate, inspect, recover, or allow an interval. A pause is an event/interval, not an empty character.
- **Transition and reorientation:** move between phases, positions, tools, materials, works or modes of action.
- **Review and response:** inspect the work, make a correction, respond to an audience, or document/refelect on the result.
- **Completion and closure:** finish writing, set down tools, withdraw, reveal, mount, sign, seal, or otherwise close/present the work where applicable.
- **Contextual / ceremonial action:** culturally situated actions or conventions, recorded only with appropriate source/context and without assuming universality.

### 3.3 Performance phases

A session may use phases such as:

`preparation → opening → performance/making → pause or transition → review → completion/closing → presentation`

This is an illustrative sequence, not a required workflow. Phases may be omitted, repeated, nested, reordered or overlap. A spontaneous or informal writing session can be modeled without inventing ceremonial stages.

## 4. Dimensions of performance

These dimensions are orthogonal facets, not mutually exclusive classes. One event may carry several facets.

| Dimension | What it describes | Examples |
|---|---|---|
| Temporal | Order, duration, pace, pause, overlap, recurrence | starts, continues, pauses, resumes, ends |
| Embodied / spatial | Body position and movement in space | seated/standing if documented, reach, turn, reposition |
| Gestural / interactional | Meaningful actions involving performer, tools, materials or audience | pick up brush, prepare ink, present work |
| Material / tool | Use and state of materials/tools | ink preparation, tool change, paper arrangement |
| Writing execution | Writing-related action and brush/stroke intention | begin stroke, connect, lift, press, vary pace |
| Artistic / expressive | Intended or attributed expressive character | restrained, vigorous, flowing, solemn, playful |
| Compositional | Relationship of action to work structure | opening mark, focal character, line transition, final gesture |
| Social / presentational | Performer-audience and display relationship | reveal, explain, demonstrate, invite viewing |
| Cultural / contextual | Situated conventions, setting and practice | tradition-specific etiquette or ceremony, with attribution |

Avoid turning subjective qualities into unsupported numeric scales. If a quantitative measure is useful, define its measurement method, unit, source and uncertainty separately.

## 5. Temporal and structural relations

The ontology should support these relations where applicable:

- `precedes` / `follows`: temporal ordering.
- `overlaps`: two events occur during intersecting intervals.
- `contains`: a session contains phases; a phase contains events.
- `starts` / `ends`: event or phase boundary.
- `pauses` / `resumes`: interruption and continuation of an activity.
- `transitions_to`: change from one phase/action/state to another.
- `acts_on`: performer action directed toward an object, material, work or person.
- `uses`: action uses a tool or material.
- `occurs_at`: event occurs in a space or setting.
- `expresses` / `is_described_as`: an event or phase is associated with an expressive descriptor, with attribution.
- `associated_with_score_element`: event relates to a work, page, line, character occurrence or optional stroke annotation.
- `observed_by` / `documented_by`: observation provenance.
- `realized_as`: a Layer-2 intention or event is interpreted into Layer-3 output. This relation must preserve the distinction between source intention and generated realization.

Do not infer causality from temporal succession. Use a relation such as `causes` only when supported by evidence and appropriate to the domain.

## 6. Linking performance to the CWSR score hierarchy

The existing score hierarchy remains:

`work → pages[] → lines[] → characters[]`

Performance events form a **parallel event structure** linked to this hierarchy, rather than being forced underneath every character.

Possible association targets:

- **Work/session:** the entire performance, including preparation, opening, overall arc and closure.
- **Phase:** a segment that may span several pages, lines or characters.
- **Page:** page-level arrangement, movement or expressive composition.
- **Line:** a continuous line action or transition between lines.
- **Character occurrence:** a local action or expressive intention associated with a specific character occurrence.
- **Inter-element relation:** a pause or transition between characters, lines or pages.
- **Optional stroke:** a local writing-execution intention, only when the score explicitly needs it.

A session-level gesture need not be assigned to a character. An event may relate to multiple score elements or to none. The schema should use explicit references/associations and must not duplicate one event merely to make it appear under several hierarchy nodes.

The three human-score views continue to serve different purposes:

1. **Page overview:** spatial page composition plus relevant page/session events and symbol annotations.
2. **Multi-character line score:** sequential writing and associated transitions, rests and expressive events.
3. **Character detail:** character-specific notation and only those performance events genuinely associated with that occurrence.

A future session/performance overview may be added when a score documents a full performance. It should show phases/events in temporal sequence and must not replace the three established score views.

## 7. Intention, observation, source knowledge and realization

Every assertion should carry an epistemic/provenance classification. At minimum distinguish:

- `authored_intention`: explicitly specified by the calligrapher or score author.
- `observed_action`: directly documented or observed; identify observer and recording/source when available.
- `source_knowledge`: derived from a cited domain or cultural source.
- `inference`: interpreted by a person or system; identify method/agent and confidence when meaningful.
- `layer3_realization`: generated or estimated physical/action representation.
- `unknown` / `unspecified` / `not_applicable`: distinct states where appropriate.

An expressive label such as “calm” may be an author's intention, an observer's interpretation, or a documented description from a source. Those are not interchangeable. A generated movement path does not prove that the historical calligrapher moved in that exact way.

For every externally sourced or culturally specific practice, preserve source identity, attribution, relevant context, access/version information where available, and review status.

## 8. Suggested machine representation (illustrative, not schema-final)

The following is a conceptual shape, not a committed JSON Schema or finalized API:

```json
{
  "performance": {
    "performance_id": "session-001",
    "scope": "session",
    "status": "draft",
    "participants": [],
    "context": {},
    "phases": [
      {
        "phase_id": "phase-prepare",
        "phase_type": "preparation",
        "events": [
          {
            "event_id": "event-prepare-materials",
            "event_type": "prepare_materials",
            "facets": ["material_tool", "embodied_action"],
            "actor_ref": "performer-1",
            "object_refs": [],
            "temporal": {},
            "score_associations": [],
            "expressions": [],
            "epistemic_status": "observed_action",
            "provenance": []
          }
        ]
      }
    ],
    "relations": []
  }
}
```

Recommended event fields for future schema design:

- Stable `event_id` and controlled `event_type`.
- Optional `phase_ref`, `actor_ref`, `object_refs`, `space_ref`.
- `temporal`: order index and/or start/end/duration; units and time source must be explicit.
- `facets`: one or more ontology dimensions.
- `score_associations`: typed references to work/page/line/character/inter-element/stroke IDs.
- `expressions`: descriptors with author/source/interpretation status.
- `relations`: explicit event-to-event relations.
- `epistemic_status` and `provenance`.
- Optional Layer-3 realization reference, kept outside authored Layer-2 facts.

The final schema must define identifier conventions, cardinality, reference validation, time units, controlled vocabularies, extension behavior and inheritance rules before production use.

## 9. Relationship to the symbol registry

The current CWSR symbol registry v0.4.0 is a draft and should not be treated as a complete performance vocabulary.

Future symbol families should be derived from reviewed ontology concepts, potentially including:

- session/phase boundaries: opening, phase start/end, completion;
- preparation and arrangement;
- bodily movement and gesture;
- tool/material interaction;
- writing action and local execution;
- transition, pause, resumption and continuity;
- artistic expression and emphasis;
- presentation and audience-facing action;
- provenance/epistemic status.

A symbol should denote a semantic concept or a defined value, not an ambiguous pictogram. Event type and event value are separate: for example, “pause” is an event type, while its duration is a temporal value. The legend must identify scope and meaning. The registry should not encode a culturally specific practice as a universal action without qualification.

## 10. Chadō as a comparative design reference

Chadō is useful here as a prompt to look beyond the central technical action and consider how an artistic practice may be shaped by preparation, objects, space, ordered gestures, attention, intervals, transitions and closure.

CWSR should extract **general modeling questions**, not copy Chadō's ritual forms:
- What happens before the visible act of writing?
- How are tools and materials prepared or arranged?
- How does the performer move and interact with the work and space?
- Which actions are deliberate gestures rather than incidental motion?
- How do pauses and transitions shape the experience?
- How is the work concluded and presented?
- Which actions are specific to a documented tradition, practitioner or context?

A calligraphy performance may be private, informal, spontaneous, demonstrative, instructional, ceremonial or public. The ontology must accommodate these variations without ranking them or assuming one is more authentic.

## 11. Open design questions for domain review

1. Which event types are essential to the first CWSR performance vocabulary, and which should remain extensions?
2. Should session/performance records be embedded in each work score or referenced as a separate linked document?
3. What controlled vocabulary is appropriate for embodied movement without overclaiming anatomical precision?
4. How should culturally specific actions and terms be represented and reviewed?
5. Which expressive descriptors are useful and sufficiently interpretable across calligraphers and schools?
6. What evidence is required to label an event as observed rather than inferred?
7. Which performance events should appear in the current three PDF views, and when is a dedicated session view justified?

## 12. Acceptance criteria for a future implementation

- The model represents a complete session with optional phases and ordered events, including events before and after writing.
- It represents bodily movement, material/tool interaction, artistic expression, writing execution and presentation as distinguishable facets.
- It does not require a ceremony or fixed phase sequence.
- Events can associate with work/page/line/character/inter-element/stroke scopes without being forced into the character tree.
- Temporal order, duration, pause, resumption, overlap and transition can be represented without conflation.
- Authored intention, observation, source knowledge, inference and Layer-3 realization remain distinguishable and traceable.
- Unknown, unspecified and not-applicable values are not silently converted into known values.
- Symbol IDs and meanings are stable independently of glyph design.
- Tests cover event ordering, associations, optional phases, scope, provenance, ambiguity and cultural/context metadata.

## 13. Status

This is a **conceptual ontology draft for review**, not a finalized schema or stable standard. No existing score JSON is migrated by this document. No new performance glyphs are declared approved. Registry v0.4.0 remains a draft. Renderer, PDF, schema and test changes should follow domain review of this ontology.



## 14. Evidence review and first event vocabulary

A preliminary practice review supports treating calligraphy performance as an embodied, temporal and socially situated artistic event, not merely brush execution. Chinese calligraphy sources discuss whole-body coordination, posture, balance, breathing, emotion and large-scale movement. Contemporary shodō performance sources describe live writing in relation to music, space and audience experience. Chadō motion and gesture studies provide comparative insight into preparation, deliberate object handling, gaze, gesture, sequence and smooth transitions.

These sources support broadening the model; they do not establish a universal calligraphy protocol. Quiet/private practice, spontaneous writing, teaching, public performance and culturally contextualized presentations must all remain representable.

The first proposed controlled event vocabulary and symbol-family architecture is maintained separately in:

`CWSR_PERFORMANCE_EVENT_VOCABULARY.md`

That proposal distinguishes session/phase lifecycle, preparation, embodied movement, tool/material interaction, writing/brush execution, temporal transitions, artistic expression, social presentation and culturally contextualized actions. It also proposes an initial review subset and source bibliography.

The event IDs and family codes in that document are provisional. They are not approved registry entries or glyph assignments. Practitioner/domain review is required before registry integration.


## 15. Relationship among work, rhythm and performance notation

The CWSR notation architecture should distinguish three coordinated domains:

1. **Work notation** describes the work as an authored/compositional object: work identity, pages, lines, characters, ordering, layout, structural grouping and score-level relationships.
2. **Rhythm notation** describes temporal organization shared by the work and its performance: duration, interval, tempo, grouping, recurrence, accent, suspension, rest and other defined temporal relationships.
3. **Performance notation** describes the complete event of performing or making the work: session and phase lifecycle, preparation, bodily movement, gestures, material/tool interaction, writing actions, expression, transitions, audience interaction and presentation.

Rhythm notation should **not** be wholly nested inside performance notation, nor treated as an unrelated subsystem. It is a coordinated, cross-cutting notation domain with its own semantic vocabulary. Work notation and performance notation may both reference it.

### 15.1 Two distinct rhythmic perspectives

- **Work-level / prescribed rhythm:** temporal relationships authored as part of the work or score, such as intended grouping, relative duration, spacing/rest relationships, recurring patterns or emphasis. These describe intended temporal organization, whether or not a particular performance follows it.
- **Performance-level / realized rhythm:** timing as intended, observed or realized in a particular session, such as actual tempo, duration, acceleration, deceleration, hesitation, pause, resumption and temporal variation.

These perspectives must not be conflated. A score's intended pause is not evidence that a performer actually paused; an observed pause does not automatically become part of the work's canonical structure. Each assertion retains its epistemic status and provenance. Layer 3 may estimate or generate timing, but that realization remains distinct from Layer-2 notation.

### 15.2 Domain boundaries and references

- Work notation owns the canonical work hierarchy and structural identity.
- Rhythm notation owns definitions of temporal concepts, units, relations and rhythmic values.
- Performance notation owns session/phase/event semantics and links to actors, tools, materials, spaces and presentation context.
- A performance event can reference a rhythm value or temporal pattern; it does not redefine the rhythm vocabulary.
- A work element can reference an intended rhythmic pattern without becoming a performance event.
- A pause/rest must be typed by semantic context: compositional rest, intended performance pause, observed performer pause, or generated timing interval.
- Shared identifiers and typed references connect the domains without duplicating semantic definitions.

The three domains are coordinated peers at the notation-system level. Rhythm is cross-cutting in use, but has a distinct semantic responsibility.

### 15.3 Validation against three contrasting practices

All three scenarios are required in the first domain validation:

| Scenario | Work notation | Rhythm notation | Performance notation |
|---|---|---|---|
| Quiet traditional studio writing | Work/page/line/character structure and intended layout | Optional intended grouping, pace or rests; actual timing may be unrecorded | Preparation, posture, tool handling, writing, inspection and completion; no audience or ceremony required |
| Large-format live writing with full-body movement and audience | Work structure plus large-format/page composition | Intended and observed tempo, pauses, accents, synchronization or temporal variation when evidenced | Whole-body/arm movement, spatial repositioning, gestures, material replenishment, writing, audience interaction and presentation |
| Structured ceremonial-style presentation | Work structure and any explicitly authored sequence | Timing and intervals prescribed by or observed in the documented presentation | Contextualized preparation/opening/handling/writing/closing/presentation events, with tradition-specific actions attributed to their source and context |

The third scenario tests whether the ontology can represent a structured ceremonial presentation without treating its steps as universal. The first tests whether the model works without audience or ceremony. The second tests whether it can represent movement and social context beyond brush execution.

### 15.4 Validation rules

For each scenario, reviewers should check whether the work can be described without inventing performance events; performance events can remain a parallel event structure; rhythm can be absent, partial or detailed; intended rhythm and realized/observed timing remain separate; compositional rests differ from performer pauses; body movement differs from brush/stroke movement; cultural actions remain optional and attributed; and one event can reference multiple work elements or rhythm patterns without duplication.

This three-domain arrangement is the design decision for the next validation stage. Detailed schemas, final event IDs, rhythm vocabulary consolidation and glyph design remain pending review.


## 16. Three-scenario validation outcome

The current work/rhythm/performance notation architecture and the proposed performance event vocabulary have been desk-reviewed against (A) quiet traditional studio writing, (B) large-format live calligraphy with full-body movement and an audience, and (C) a structured culturally contextualized presentation. All three are representable at the conceptual level, with qualifications. The detailed scenario traces and findings are in `CWSR_THREE_SCENARIO_VALIDATION.md`.

The review confirms that work notation can remain structurally independent, rhythm notation is a shared peer domain, and performance notation models the complete session/event stream. It also identifies semantic refinements: typed pause/rest meanings; neutral time units with BPM optional rather than universal; distinct compositional, intended and observed accents; explicit qualitative semantics for borrowed dynamic marks; practice/normative status separate from epistemic provenance; support for overlapping events and external cues; and optional extensions for finishing, signing/sealing, correction/rework and assistants.

This is a conceptual desk review, not practitioner endorsement or schema/software validation. No symbol registry entries, glyphs, schemas, score instances, renderer code or tests were changed. Registry v0.4.0 remains unchanged and draft.


## 17. Draft machine-readable contract (0.2.0-draft)

A Draft 2020-12 JSON Schema now defines the example-family contract at `layer2_notation/notation_system/schemas/cwsr-performance-example-0.2.0.schema.json`. It validates the coordinated `work`, `rhythm` and `performance` domains while keeping their semantic ownership separate.

The contract standardizes:
- `event_type` versus `event_scope`; `temporal` data is a separate object.
- `epistemic_status` and `provenance` as separate fields. Synthetic fixtures use `synthetic_fixture` for both epistemic labeling and provenance source type; they do not claim to be observations.
- `rhythm_type`, `value_status`, optional duration/quantity, and separate work/performance rhythm collections.
- Stable local IDs and typed references for actors, rhythm records, work elements and performance-event relations.
- Relation fields `relation_type`, `from_event`, and `to_event`.
- Explicit concurrency via `concurrency_group` and/or `overlaps`; sequence indices alone do not prove concurrency or non-concurrency.
- Contextual `normative_status` independently of epistemic status.

The schema is deliberately scoped to this CWSR example family; it is not yet the universal schema for every CWSR score or all future notation domains. Cross-record reference integrity is tested separately because JSON Schema alone does not conveniently enforce all local ID-reference constraints.

The three examples were upgraded to version 0.2.0-draft. Automated tests are in `tests/test_cwsr_performance_scenarios.py` and use the repository's existing `jsonschema` CI dependency. No glyph or registry decision follows from this schema draft.


## 18. Follow-up Conformance Corrections (2026-12-22)

The first local conformance run identified three mismatches between the 0.2.0-draft schema, examples, and tests. The contract is clarified as follows:

- Score associations use `association_type` plus `refs` (an array), including when exactly one work/page/line/character reference is associated.
- `practice_context.source_status` may be `illustrative_assumption` when the context premise is invented for a synthetic example. This is distinct from each event's `epistemic_status` and does not imply historical evidence.
- An event may carry `context_ref`, which points to `performance.context.practice_context.context_id`; conformance tests resolve this reference.

The schema continues to declare JSON Schema Draft 2020-12. That URI names the JSON Schema dialect and is not a project release date.


## 19. Schema design review: identifiers, temporal domains, and phases

The post-0.2.0 design review recommends retaining document-local, entity-type-scoped identifiers. References must resolve against the target collection identified by the typed reference property. Bare IDs are not globally resolvable outside their containing document; any future cross-document reference must carry document identity and target type explicitly.

The review also confirms that `temporal.sequence_index` is an ordering index only. It is not a timestamp or a duration and does not imply non-overlap. A future schema revision should declare an explicit time basis (sequence-only, elapsed, absolute, or media-synchronized) before accepting timestamps or media positions. Units, origin/anchor, clock/time-zone or media reference, uncertainty, epistemic status and provenance must remain explicit. BPM is optional music synchronization, not a universal clock.

Finally, a future revision should support optional first-class performance phases. Events may reference phases, but phase membership must remain distinct from `event_scope`, session/writing lifecycle events, and event relations. No universal phase sequence is implied; phases may be absent and may overlap where the represented practice requires it.

Detailed recommendations, migration cautions and test requirements are in `CWSR_SCHEMA_DESIGN_REVIEW.md`. The 0.2.0-draft schema remains unchanged pending acceptance and a coordinated 0.3.0-draft migration.


## 20. CWSR scenario contract 0.3.0-draft

The coordinated example-family schema is now versioned as 0.3.0-draft at `layer2_notation/notation_system/schemas/cwsr-performance-example-0.3.0.schema.json`. It retains document-local, entity-type-scoped identifiers and requires conformance tests to enforce uniqueness within each typed collection and resolution against the correct target collection.

Each performance record declares a `time_model`: `sequence_only`, `elapsed`, `absolute`, or `media_synchronized`. Sequence indices remain ordinal only. Elapsed values require an explicit unit and origin; absolute instants use RFC 3339 with explicit offsets; media positions require a media reference and timeline unit. Event timing values must agree with the declared basis. The current examples do not claim absolute or media-synchronized timing.

Optional first-class phases are represented in `performance.phases`; events may refer to one or more phases using `phase_refs`. Phases do not impose a universal sequence, replace lifecycle events, or imply mutual exclusivity. The live synthetic example demonstrates overlapping phase membership. The 0.2.0-draft schema is retained as a historical contract; renderer integration remains deferred pending review and validation of this revision.
