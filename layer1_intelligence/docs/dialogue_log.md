

## 2026-12-22 — Define the CWSR Performance Ontology

**Record type:** Ontology design draft and repository documentation update; domain review pending  
**Branch:** `research/three-layer-agi`

### User request
The user approved defining the CWSR Performance Ontology and asked that the discussion and result be saved.

### Core definition
Performance in CWSR is the complete artistic event through which a calligrapher prepares, acts, writes, expresses and presents a work. It is broader than brush technique. Brush/stroke execution is one facet among embodied movement, gestures, material/tool interaction, artistic expression, temporal phases, transitions, pauses, spatial/social context and presentation.

Japanese **Chadō (茶道, the Way of Tea)** is used as a comparative reference for considering preparation, ordered actions, gestures, attention, spatial arrangement, intervals, transitions and closure. It is not a template to copy into calligraphy, and the ontology does not assume that every calligraphy performance is ceremonial.

### Ontology model defined
Created a conceptual model with:
- **Performance/session:** the bounded artistic event.
- **Phases:** optional segments such as preparation, opening, writing/making, pause, review, completion/closing and presentation.
- **Events/actions:** temporally ordered occurrences, including embodied movement, tool/material actions, writing, expression, transitions and audience-facing presentation.
- **Actors, objects/materials/tools and spaces:** explicit participants and contextual entities where known.
- **Expressions:** authored or attributed expressive qualities, not objective measurements by default.
- **Relations:** precedes/follows, overlaps, contains, pauses/resumes, transitions_to, acts_on, uses, occurs_at, expresses, score association, observation and realization links.
- **Observations and realizations:** documented actions are distinguished from inferred or Layer-3-generated movement/geometry.

### Architectural decisions and safeguards
- Performance events form a **parallel event structure** linked to the existing `work → pages[] → lines[] → characters[]` score hierarchy. They are not forced underneath a character or stroke.
- Events may be associated with the work/session, phase, page, line, character occurrence, inter-element relation or optional stroke. A session-level gesture may have no character association.
- The model supports temporal order, duration, overlap, pause, resumption and transition where known.
- Distinguish authored intention, observed/documented action, retrieved source knowledge, inference, and Layer-3 realization. Preserve provenance and uncertainty.
- Keep Layer-2 semantic intention separate from Layer-3 physical movement, geometry and trajectory.
- Preparation/opening/closing and cultural/ceremonial actions are optional and context-dependent. No fixed ritual sequence is imposed.
- Subjective expressive terms must be attributed; do not turn them into unsupported measurements.
- Stable semantic IDs and definitions precede glyph design. Registry v0.4.0 remains a draft and is not claimed to contain the complete performance vocabulary.

### Repository changes performed
1. Created `layer2_notation/notation_system/ontology/CWSR_PERFORMANCE_ONTOLOGY.md` (version 0.1.0-draft), defining the purpose, entities, event categories, dimensions, temporal relations, score associations, provenance model, illustrative machine representation, Chadō comparison, open review questions and future acceptance criteria.
2. Updated `layer1_intelligence/notation_authoring/rendering/pdf/HUMAN_SCORE_LAYOUT_SPEC.md` with Section 11, linking the human-score design to the expanded performance ontology and recording its constraints.
3. Appended this record to `layer1_intelligence/docs/dialogue_log.md`.

### Not performed / status
- This is a conceptual ontology draft, not a finalized JSON Schema or production API.
- No symbol registry entries or glyphs were added or approved.
- No existing score JSON was migrated.
- No renderer, PDF, test or workflow was changed, and no CI validation is claimed for this documentation-only update.
- Domain review is required before implementing schema, symbol families or renderer behavior.
- All changes are on `research/three-layer-agi`; `master` remains untouched.
