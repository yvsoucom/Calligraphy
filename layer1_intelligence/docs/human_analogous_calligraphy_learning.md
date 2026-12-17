<!-- Copyright (c) 2025-2026 Lican Huang. Licensed under the MIT License. -->

# Human-Analogous Calligraphy Learning

## Purpose

The Calligraphy system should learn and practise calligraphy through a staged process analogous to human learning. It should not begin by optimizing rendered pixels or treating a famous work as a collection of paths to copy. It should acquire general calligraphy knowledge, study specific masters, practise imitation, diagnose errors, and eventually create new works under explicit stylistic and compositional intentions.

This is a computational learning design inspired by human practice. It does not claim that a machine has human bodily experience, aesthetic judgement, or consciousness.

## Learning progression

### 1. Acquire foundational calligraphy literacy

Learn and organize evidence-backed knowledge about script families and variants; stroke families and detailed types; stroke order and grouping; character components and their structural relationships; character construction, balance, proportions, center of gravity, and negative space; line/page composition; rhythm, continuity, emphasis, and expressive principles.

These are Layer-1 knowledge records. Their formal symbolic representation belongs to Layer 2. Preserve source, tradition, scope, confidence, and uncertainty. Do not assume a rule is universal when it is specific to one script, period, school, or exemplar.

### 2. Learn brush and ink performance

Acquire knowledge about brush posture and control; 起笔、行笔、收笔; turns, lifting, pressing, direction, speed, and continuity; pressure, brush-tip deformation, contact width, and ink loading; ink density, water content, dry/wet effects, edge behaviour, and texture; transitions and timing among strokes.

Static images alone generally cannot uniquely reveal the actual motion, pressure, or timing that produced a mark. Use instructional videos, demonstrations, written teaching sources, and multiple exemplars when available. If evidence is insufficient, represent alternative plausible interpretations and uncertainty rather than inventing a single historical execution.

Layer 1 stores knowledge and evidence. Layer 2 may encode symbolic performance intentions. Layer 3 turns those intentions into candidate brush/ink actions and physical simulation parameters.

### 3. Study famous calligraphers and works

Build separate, provenance-rich exemplar collections for calligraphers, works, scripts, periods, and traditions. Study stroke habits and variants; component construction and character structure; proportions, spacing, balance, and negative space; rhythm and relationships across a line; page composition and whole-work organization; and brush/ink characteristics observable or documented in the source.

Distinguish general calligraphy knowledge from exemplar-specific style knowledge. For example, Ouyang Xun's 《九成宮醴泉銘》 can inform an Ouyang-style Kaishu profile; it must not silently redefine all Kaishu. A modern complete-poem copy may serve as a text/layout comparison target but is not a historical witness to the Tang period.

### 4. Practise imitation progressively

Imitation should proceed from simpler to more complex units:

1. Stroke exercises and stroke transitions.
2. Individual characters and components.
3. Groups of related characters.
4. Phrases and lines.
5. Complete pages or works.

For each exercise, identify the selected exemplar and target unit; construct or author a symbolic score using Layer-2 notation; select a style/performer profile and documented knowledge; generate one or more Layer-3 implementation candidates; simulate/render each candidate; compare against the fixed exemplar at evidence-supported levels; diagnose discrepancies and propose targeted revisions.

Imitation is not synonymous with tracing. A traced outline can be useful as a comparison signal, but it does not by itself teach stroke order, brush action, rhythm, or the generative principles behind the form.

### 5. Diagnose and correct through a recursive learning loop

Route findings to the responsible layer:

- Stroke identity, type, order, script convention, or component interpretation → Layer 1 knowledge and Layer 2 notation.
- Symbolic structure or score grammar → Layer 2 notation-system/instance review.
- Gesture, brush dynamics, pressure, timing, ink simulation, or generated geometry → Layer 3.
- Unsupported or ambiguous observations → retain as unresolved or competing hypotheses.

Keep the original exemplar immutable during a comparison run. Preserve source score, candidate implementation, render, metric definitions, hashes, provenance, and iteration history. Machine findings are proposals, not automatically verified facts. Compare structure and semantics as well as appearance; omit unsupported metrics rather than assigning guessed values.

### 6. Transfer learning and create original works

After practising one or more exemplars, the system should be able to apply general calligraphy knowledge to unseen characters or texts; distinguish shared script rules from the style of a particular master; select or blend explicitly requested style influences without losing provenance; create a new score and composition for arbitrary text; generate several valid performances of the same symbolic score; and develop a controlled, named system style/profile from learned principles.

Creation must not merely paste together memorized glyph images. It should generate from symbolic structure, learned stroke/character principles, composition knowledge, and performance models. Where the system borrows an exemplar-specific feature, record that influence. A new work should have its own score and implementation artifacts and should not be mislabeled as a historical work or a faithful reproduction.

## Three-layer responsibility

| Layer | Learning responsibility | Main artifacts |
|---|---|---|
| Layer 1 — Intelligence and knowledge | Acquire, organize, compare, validate, and revise general knowledge and exemplar-specific knowledge | Knowledge records, exemplar catalogues, source evidence, style descriptions, uncertainty and review records |
| Layer 2 — Notation | Express strokes, order, components, structure, rhythm, and composition in a stable symbolic language | Notation-system definitions, symbolic scores, versioned notation instances |
| Layer 3 — Implementation | Interpret scores and knowledge into candidate physical performances and renderings | Detailed implementation instances, brush/ink parameters, geometry, simulations, comparison outputs |

RSL connects the three layers. It must be able to improve knowledge and notation as well as the implementation model; it is not merely renderer tuning.

## Style and knowledge separation

Maintain at least these distinct knowledge scopes:

- general_script_knowledge
- calligrapher_style_knowledge
- work_specific_observations
- performance_model
- unresolved_hypotheses

Do not merge these scopes merely because a feature appears in one famous work. A single exemplar is evidence about that exemplar; broader style claims require comparison across multiple works and appropriate historical context.

## Suggested first learning curriculum

For the current 《静夜思》 Kaishu project:

1. Establish a foundational Kaishu knowledge base, keeping standard stroke classifications distinct from detailed calligraphic subtypes.
2. Study Ouyang Xun's 《九成宮醴泉銘》 as the primary historical style exemplar and Yan Zhenqing's 《多寶塔碑》 as a contrasting exemplar.
3. Use a complete, rights-cleared 《静夜思》 copy as the exact-text composition target; do not assume that a modern copy is a historical source.
4. Practise a small set of characters and components before attempting all 20 poem character occurrences.
5. Build brush/ink performance knowledge from sources that actually support dynamic claims; static images alone cannot establish exact pressure and timing.
6. Progress from character imitation to line and whole-work composition, then create a new Kaishu work from an independently authored score.

## Open research questions

- Define a machine-readable exemplar/style knowledge schema with evidence and scope.
- Define how to represent brush and ink knowledge when evidence is static, dynamic, textual, or contradictory.
- Design a curriculum scheduler that selects the next exercise based on unresolved knowledge and demonstrated weaknesses.
- Define style-transfer controls that preserve the distinction between general script rules and individual calligrapher characteristics.
- Establish evaluation that distinguishes memorization, imitation, generalization to unseen characters, and original composition.
- Decide how human review confirms or rejects machine-proposed knowledge revisions.

## Status

This document records an accepted research direction and proposed curriculum. It does not claim that the complete human-analogous learning system has already been implemented or validated.


## Initial machine-readable implementation

The first implementation artifacts now define the data contracts and a proposed curriculum:

- `layer1_intelligence/notation_authoring/knowledge_records/schemas/exemplar-style-knowledge.schema.json` — separates general script knowledge, calligrapher style, work-specific observations, performance models, and unresolved hypotheses.
- `layer1_intelligence/notation_authoring/knowledge_records/schemas/brush-ink-knowledge.schema.json` — distinguishes static visual evidence from dynamic and instructional evidence, including temporal resolution and inference limits.
- `layer1_intelligence/notation_authoring/knowledge_records/schemas/calligraphy-exercise.schema.json` — defines progressive exercise stages, prerequisites, assessment, weakness signals, and human-reviewed completion.
- `layer1_intelligence/notation_authoring/reference_resources/kaishu_exemplar_catalogue.json` — records the selected Ouyang Xun and Yan Zhenqing exemplars and the provisional Tian Yingzhang exact-text reference, including rights status.
- `layer1_intelligence/notation_authoring/curricula/kaishu_jingyesi_foundation_v0.1.json` — initial six-stage curriculum for the Kaishu 《静夜思》 project.

These artifacts are initial contracts and seed data, not a validated runtime learning system. Exercises remain blocked when evidence or rights prerequisites are unmet. No source images or unverified dynamic brush claims are included.


## Adaptive exercise selection

An initial Layer-1 curriculum selector has been added at
`layer1_intelligence/notation_authoring/curricula/select_next_exercise.py`.
It checks prerequisite completion, evidence availability, exemplar asset and
rights state, required human review, and observed weakness signals. It ranks
eligible exercises by matched weaknesses, then difficulty and curriculum order,
and reports explicit blockers for exercises that cannot yet proceed.

The selector is a recommendation mechanism, not an automatic assessor. It does
not verify evidence authenticity or mark work complete. Its progress input is
defined by `curricula/schemas/curriculum-progress.schema.json`; an empty starter
record is provided at `curricula/kaishu_jingyesi_progress.example.json`.

## RSL feedback integration with the curriculum

The RSL-to-curriculum adapter is implemented at
`notation_authoring/curricula/rsl_feedback_to_curriculum.py`. It accepts
Layer-1 feedback records only after explicit acceptance. Each finding must be
mapped during review to one or more existing curriculum weakness-signal IDs
using `curriculum_weakness_signals`; the adapter never guesses a signal from
a metric, finding label, or free-text description.

Only top-level `review_status: "accepted"` records are integrated, and
unresolved findings are excluded. Feedback IDs and reference/candidate hashes
are retained in the progress record. Duplicate feedback IDs are ignored,
unknown signal IDs are reported, and a new output progress file is written
without overwriting the input.

The resulting weakness signals influence exercise priority only. They do not
bypass prerequisites, evidence and exemplar-rights checks, or human-review
requirements, and they do not mark exercises complete. This preserves the
distinction between RSL diagnosis, reviewed learning evidence, and curriculum
completion.

## Exporting RSL history into reviewable feedback

The controller now exposes its reference descriptor in the run result and
records a canonical hash for each detailed implementation instance. The
Layer-1 exporter at
`notation_authoring/feedback_schema/export_rsl_run.py` converts each iteration
into a separate record conforming to the feedback schema.

The exporter requires the actual immutable source-image SHA-256 and a stable
reference asset ID. A hash of the descriptor is not interchangeable with the
image hash. It preserves metrics and candidate hashes, but defaults unsupported
finding classification, scope, and evidence to unclassified, unspecified, and
unresolved. Every exported record remains pending review and has no curriculum
weakness mapping.

The complete learning-feedback path is therefore: RSL comparison → formal
feedback export → human review and explicit signal mapping → progress update →
adaptive exercise selection. Only the reviewed/accepted stage may influence
curriculum priority.
