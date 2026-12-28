<!-- Copyright (c) 2025-2026 Lican Huang. SPDX-License-Identifier: MIT. See the repository-root LICENSE file. -->

# CRS Relative-Geometry Contract and Character Realization Plan IR

**Date:** 2026-12-27  
**Status:** Phase 1 design specification — Phase 1 and Phase 1.1 accepted by user; implementation proposal recorded; implementation not yet authorized  
**Scope:** Contract and intermediate-representation design only  
**Repository branch:** `research/three-layer-agi`  
**Normative language:** “MUST”, “MUST NOT”, “SHOULD” and “MAY” express proposed requirements for a future implementation. They do not mean the repository currently implements them.

## 1. Purpose and boundary

Define a Layer-3 CRS contract capable of realizing calligraphic form from Layer-2 notation semantics, optional authored spatial relationships, verified character structure and execution-level geometric constraints, rather than replaying copied font geometry. Define the Character Realization Plan (CRP) intermediate representation that connects CWSR/CRS notation to geometric construction, gesture/brush simulation and rendering.

This document is a design contract, not a final JSON Schema, implementation specification for a particular artist, or claim that all calligraphic features can already be inferred. Phase 1 does not authorize code, schema, taxonomy, score, fixture or simulator changes.

### 1.1 Ownership

| Data | Owner | Contract |
|---|---|---|
| Work identity, notation concepts, character/stroke/component identity, event sequence and WORK/RHYTHM/PERFORMANCE intentions; reusable notation vocabulary for realization-relevant attributes, relative geometry, positions, proportions, scale relationships, spatial/topological relations, composition and traditional writing grids | Layer 2 CWSR | Taxonomies define the human-usable semantic vocabulary that may be expressed. Individual score fields remain optional unless the score contract marks them essential. No copied font outlines, sampled centreline arrays or pre-rendered glyph paths. |
| Executable CRS constraints and geometry instances: coordinate-frame instances, numeric anchors, numeric proportions/placements, transform matrices, solved spatial/topological constraints and continuity constraints | Layer 3 CRS | Instantiates and operationalizes Layer-2 concepts as renderer-neutral, typed, relative, frame-aware and provenance-bearing execution data. It does not own a competing taxonomy of calligraphic meaning. |
| Character/component planning, resolved transforms, generated paths, dense trajectories, absolute coordinates, simulated brush/ink state | Layer 3 runtime | Derived at execution. Keep outside source CWSR. Persist only as a separately identified execution artifact when audit/reproducibility requires it. |
| External font geometry and exemplar measurements | External reference/evidence layer | Optional comparison/evidence only. Never silently use as target calligraphic geometry or fallback rendering. |

The existing source-linked `median_points` and `geometry_path` material must not be consumed by the normal target-realization path. If retained for historical or comparative analysis, isolate it behind an explicitly opt-in reference-analysis adapter, with source/license/provenance labels.

## 1.2 Taxonomy capability, optional score fields and Layer-3 resolution

Layer-2 taxonomy coverage and Layer-2 score-instance requirements are deliberately different.

- **Taxonomies define the available notation language.** Layer-2 WORK/RHYTHM/PERFORMANCE taxonomies SHOULD provide reusable, typed concepts for the semantic distinctions that authors may need to express, including applicable character-, component- and stroke-level attributes. This includes human-usable relative-geometry vocabulary (position, direction, alignment, proportion, relative scale, containment, spacing, topology and negative-space/composition relations), traditional writing-grid concepts, structural attributes, and qualitative stroke-weight/brush intentions (such as slight/light, medium and heavy) where they have genuine notation-semantic meaning.
- **Score instances remain sparse and optional by default.** A taxonomy concept being available MUST NOT make its corresponding field mandatory in every CWSR score. A score records what is authored, evidenced, reviewed or intentionally specified for that work. Absence of an optional field is not a negative value, zero, false, or an instruction to use a universal neutral default.
- **Layer 3 resolves only what the selected realization needs.** The CRS planner MUST determine required inputs from the selected algorithm and named realization profile. It MAY resolve omitted values from explicit score information, verified character/component structure, declared profile configuration and documented deterministic algorithms. It MUST NOT silently modify the source CWSR score.
- **Resolution is conditional, not blanket completion.** Layer 3 SHOULD fill only justified dependencies. If a value cannot be safely derived, it remains unresolved, is represented by explicit alternatives, prompts for a profile/user decision, or blocks/limits rendering according to the declared execution policy. Optional fields that are not needed by the selected realization path remain absent.
- **Scope and inheritance are explicit.** A concept may apply at character, component or stroke scope as defined by its semantics. A score may specify it at one scope and omit it at another. Layer 3 MAY derive an effective scoped value only under declared inheritance rules and MUST preserve the source scope and derivation.
- **Semantic concepts and executable geometry remain distinct.** Layer 2 may express notation concepts and relationships in a human-usable symbolic or qualitative form, including relative position, proportion, scale, alignment, grid reference, topology, composition and brush intention. Layer 3 owns their execution-level instantiation: coordinate-frame instances/transforms, numeric anchors and coordinates, numeric constraint values, solved placements/proportions, geometric paths, trajectories and physical simulation parameters. Layer 3 operationalizes Layer-2 concept references without creating a competing semantic taxonomy.

### 1.3 Layer-2 relative-geometry notation and Layer-3 execution

The ownership boundary is semantic versus executable, not “geometry belongs entirely to Layer 3”.

Layer 2 owns reusable calligraphic knowledge and human-usable notation concepts for spatial relationships. Its WORK taxonomy and supporting notation vocabulary MAY describe relative placement (for example left/right, above/below, inside/overlap/adjacent), direction, alignment, relative size and scale, proportions, spacing, enclosure, negative space, topology and composition. Such concepts may be referenced or selectively authored in a CWSR score. Their availability does not make them mandatory in every score.

Layer 2 also owns the semantic definitions of traditional writing/practice grids. At minimum, the specification must preserve the distinctions among:
- **九宫格 (Jiugongge):** a 3×3, nine-cell practice/reference grid.
- **米字格 (Mizige):** a square reference grid with central horizontal and vertical lines and diagonals.
- **田字格 (Tianzige):** a square divided into four regions by central horizontal and vertical lines.

These are distinct human-use concepts, not interchangeable names for a generic computational grid. A grid concept may be referenced by notation without requiring every score to specify numeric grid coordinates. A computational refinement/sampling grid is an implementation setting and MUST NOT redefine a traditional practice grid.

Layer 3 owns the execution representation and numerical realization of these semantics: selected coordinate frames, frame transforms, numeric anchors, normalized coordinates, solver constraints, resolved numeric proportions/placements, generated paths and trajectories. A Layer-2 relative relation may map to one or more Layer-3 constraints; the mapping must preserve its source concept, scope and provenance. Layer 3 may derive an execution value only when required by the selected algorithm/profile and justified by the available evidence or declared configuration.

The same boundary applies to character/component scale and brush behavior:
- Layer 2 may define or record a human-readable relative scale/size relationship or qualitative brush intention.
- Layer 3 determines the numeric transform, geometric dimensions or simulated physical parameters needed for a particular execution.
- A qualitative brush intention is not a measured force, angle, speed, brush diameter or ink-deposition value.

Layer 2 must not be reduced to a list of character identities and stroke names while all spatial knowledge is pushed into Layer 3. Conversely, Layer 2 must not be forced to contain renderer-specific coordinates or a complete geometric blueprint. The two layers cooperate through explicit references and traceable mappings.
 
For every value used to complete an omitted score field, retain its epistemic status and provenance: `AUTHORED`, `REVIEWED`, `PROFILE_CONFIGURED`, `ALGORITHM_INFERRED` or `UNRESOLVED`. A profile default is not an authored fact; algorithmic plausibility is not review. A qualitative pressure/weight intention is not a calibrated physical quantity such as brush force, brush diameter, rendered stroke width or ink deposition. Static images alone do not establish historical brush dynamics or artist-specific intent.

**Validation consequence:** schemas and validators MUST distinguish malformed supplied values from legitimately absent optional fields. Any future schema tightening must preserve optionality unless a field is demonstrably essential to the score's notation semantics. The authoritative Li Bai CWSR score MUST NOT be populated merely to satisfy optional realization fields; experiments use separate candidates.

## 2. Coordinate-frame contract

### 2.1 Frame types

A geometry item MUST declare the frame in which its values are expressed.

| Frame | Meaning | Parent |
|---|---|---|
| `CHARACTER` | Logical normalized writing cell for one character | Character plan root |
| `COMPONENT` | Local coordinate system for a verified structural component/region | Character or parent component |
| `STROKE` | Optional local system for a stroke or compound-stroke segment | Component or character |
| `GRID` | Optional writing-grid/reference coordinate system | Character or page/layout context |

A `GRID` frame is Layer-3's execution-level reference to a selected Layer-2 grid concept; it is not itself the semantic definition of that grid and is not a glyph template. Traditional grid types (including 九宫格, 米字格 and 田字格) retain their distinct Layer-2 definitions. A computational refinement grid is a separate implementation setting, not a redefinition of a traditional grid.

### 2.2 Canonical character frame

The default character frame is:

- origin at upper-left;
- +x points right;
- +y points down;
- normalized coordinate domain [0,1] × [0,1];
- units are dimensionless normalized units;
- the frame describes the logical writing cell; geometry may occupy only part of it or extend beyond it when explicitly allowed.

The convention MUST be recorded, not assumed from array ordering. Implementations MUST reject or explicitly convert incompatible axis/handedness conventions.

### 2.3 Frame declaration

Conceptual fields:

| Field | Required | Meaning |
|---|---:|---|
| `frame_id` | yes | Stable ID unique within the plan/score namespace |
| `frame_type` | yes | CHARACTER / COMPONENT / STROKE / GRID |
| `parent_frame_id` | except root | Parent frame |
| `origin` | yes | Origin definition or anchor reference |
| `axis_convention` | yes | Axis directions and handedness |
| `units` | yes | normalized, grid-unit, or explicitly declared physical unit |
| `domain` | yes | Valid coordinate bounds or unbounded declaration |
| `transform_to_parent` | except root | Local-to-parent transform |
| `provenance` | yes | Source/status of frame and transform |

A component frame SHOULD be attached to a verified component region or named anchors. If the component region is not established, its frame and transform remain unresolved; do not invent a bounding box from an unverified decomposition.

### 2.4 Transform mathematics

Use a single documented convention. Proposed convention: column vectors and homogeneous 3×3 affine matrices in 2D.

For local point p in frame F, its parent-frame point is:

`p_parent = T_parent_from_F · p_F`

For nested frames F0 → F1 → … → Character:

`T_character_from_F0 = T_character_from_Fn · … · T_F2_from_F1 · T_F1_from_F0`

The multiplication order MUST be implemented and tested consistently. Translation, rotation, reflection (if allowed), and scale must be explicit. Reflection SHOULD be prohibited for ordinary calligraphy realization unless a named transformation explicitly permits it.

**Scale rule:** normalized character geometry is mapped to the target character cell exactly once. Component/stroke transforms are local transforms; they must not reapply the character-cell scale. Runtime must distinguish normalized coordinates from output pixel/device coordinates.

### 2.5 Frame invariants

- A frame ID resolves to exactly one frame declaration in the relevant scope.
- Parent references are acyclic; all non-root frames have a valid parent.
- Transform composition is deterministic and dimensionally valid.
- Units and axis conventions are compatible or explicitly converted.
- Changing target cell dimensions while preserving normalized inputs changes only the final mapping scale/translation, not normalized shape.
- Component-local geometry follows its component transform; unrelated sibling transforms do not mutate it.

## 3. Relative-geometry constraint model

CRS geometry describes relationships and construction constraints, not a stored finished glyph path.

### 3.1 Geometry object identity

Every constrained object MUST have a stable `object_id` and a declared kind, such as `character_region`, `component_region`, `stroke`, `stroke_segment`, `anchor`, `junction`, `gap_region` or `grid_reference`. Object identity MUST link to the source CRS/CWSR event where applicable.

### 3.2 Constraint record

Conceptual fields:

| Field | Required | Meaning |
|---|---:|---|
| `constraint_id` | yes | Stable unique identifier |
| `kind` | yes | Typed relation/measurement/shape/topology constraint |
| `subject_ref` | yes | Object or anchor being constrained |
| `relation` | yes | Typed relation/operator |
| `object_ref` | when binary | Related object/anchor |
| `value` | when applicable | Scalar, vector, interval, ratio, region or typed value |
| `frame_ref` | yes | Coordinate frame for value |
| `scope` | yes | Character/component/stroke/page/layout scope |
| `strength` | yes | HARD / SOFT / BOUNDED / ADVISORY |
| `tolerance` | when applicable | Explicit tolerance and units |
| `status` | yes | Epistemic status from §5 |
| `provenance_refs` | yes | One or more provenance records; may be empty only for explicitly unresolved items |
| `alternative_group_id` | optional | Links competing interpretations |
| `notes` | optional | Human-readable rationale/limitations |

The contract MUST NOT rely on unlabelled positional arrays where element meaning, units, frame or ordering cannot be recovered.

### 3.3 Constraint vocabulary

The Layer-3 execution vocabulary should operationalize, not replace, Layer-2 notation concepts. A constraint may reference a Layer-2 semantic concept where one exists; numeric values, coordinate frames, solver strength and execution tolerances are CRS-level data. The initial execution vocabulary should cover:

1. **Anchors and landmarks:** top/bottom/left/right extent, centre, component corners, stroke start/end, turning point, junction, crossing, extremum.
2. **Relative placement:** left/right/above/below/inside/overlap/adjacent/near, with optional offset, interval or tolerance.
3. **Proportion and extent:** width, height, length, distance, spacing, relative scale, bounding interval, ratio.
4. **Direction and orientation:** direction vector, angular interval, tangent/normal relation, relation to frame axis.
5. **Shape tendencies:** straight/curved tendency, bend/turn landmark, curvature interval, monotonicity, tangent continuity, permitted control region. These are construction constraints, not sampled font polylines.
6. **Topology and interaction:** starts_at, ends_at, joins, crosses_over, crosses_under, touches, separates_from, continues_into, shares_junction, remains_disconnected.
7. **Order and continuity:** global stroke order, component-local order, geometric continuity, sequence dependency, compound-stroke transition.
8. **Negative space and composition:** gap width, enclosure/opening, region occupancy, alignment, balance and whitespace relationships.

Vocabulary expansion requires semantic definitions, units/frame behavior, validation rules and tests. Avoid adding a relation merely because it is convenient for one example character.

### 3.4 Hard, soft and bounded constraints

- **HARD:** must be satisfied. Conflict or impossibility is a planning error; never silently relax.
- **SOFT:** preference to optimize. The solver may trade off soft constraints only under a named objective/profile and must report residuals.
- **BOUNDED:** value must remain within an explicit interval/tolerance; outside range is invalid.
- **ADVISORY:** informs construction but does not constrain solver feasibility; it must remain visible in diagnostics and provenance.

A solver MUST distinguish infeasible, underdetermined, conflicting and merely low-confidence cases. It MUST NOT silently convert hard constraints to soft constraints.

### 3.5 Topology before path geometry

Joins, crossings, shared junctions, separation and continuity are semantic/topological relations. They must be represented independently of final coordinates. A crossing relation must distinguish over/under ordering when that information is authored or otherwise supported; if not, retain it as unresolved rather than guessing.

The plan must preserve both:
- whole-character/global event sequence; and
- component-local sequence.

A geometric dependency order used internally by a solver must not overwrite the notation's original sequence.

## 4. Character Realization Plan (CRP) intermediate representation

The CRP is a Layer-3 execution representation, not a new notation layer or taxonomy. It references CWSR/CRS identifiers and preserves traceability.

### 4.1 Design properties

The CRP MUST be:
- typed and versioned;
- immutable within each planning stage (a later stage emits a new derived value);
- deterministic for identical inputs, profile/algorithm versions and seed;
- source-traceable down to notation event and constraint;
- explicit about evidence, configured assumptions, inference and unresolved items;
- independent of renderer-specific path encodings.

### 4.2 Top-level plan

Conceptual structure:

```text
CharacterRealizationPlan
  plan_id
  contract_version
  source_refs
  execution_profile_ref
  character: CharacterPlan
  components: ComponentPlan[]
  strokes: StrokePlan[]
  relation_graph: RelationGraph
  uncertainty_set: UncertaintySet
  provenance_graph: ProvenanceGraph
  diagnostics: Diagnostic[]
  planning_metadata
```

### 4.3 CharacterPlan

Required conceptual fields:

- `character_event_ref`: exact CRS/CWSR character event identity.
- `character_identity`: character/text identity as supplied by source; not inferred from a font glyph.
- `script_style_ref`: selected notation/style context.
- `target_cell_ref`: layout target and its frame.
- `character_frame_ref`: canonical character frame.
- `composition_mode`: VERIFIED_COMPONENTS, WHOLE_CHARACTER, or UNRESOLVED.
- `component_root_refs`: verified component roots, if available.
- `global_stroke_sequence`: ordered source event references.
- `inherited_context_refs`: scoped WORK/RHYTHM/PERFORMANCE values with source scope preserved.
- `constraint_refs`: applicable character-level constraints.
- `status` and `diagnostics`.

The planner must not force component decomposition. WHOLE_CHARACTER is a legitimate mode when decomposition is unsupported or unverified, provided the available constraints support the requested operation.

### 4.4 ComponentPlan

Each component plan contains:

- `component_event_ref` / stable component identity;
- `evidence_status` and decomposition provenance;
- `parent_component_ref` and child component references;
- `local_frame_ref` and transform to parent;
- `region_constraints` (not a copied glyph outline);
- `component_relations` to siblings/character;
- `member_stroke_refs`;
- `component_local_order`;
- `status` and diagnostics.

Component membership and component regions must be evidence-labelled. A resolver may return no decomposition. The planner must then choose explicit whole-character mode or return unresolved according to caller policy.

### 4.5 StrokePlan

Each stroke plan contains:

- `source_stroke_event_ref` and original event ID;
- `semantic_stroke_type_ref` (Layer-2 taxonomy concept);
- `global_sequence_index`;
- optional `component_ref` and `component_local_index`;
- optional `compound_group_ref` and segment index;
- `frame_ref` and applicable geometry constraint references;
- `start_anchor_ref`, `end_anchor_ref`, and junction/crossing refs;
- `dependency_refs`;
- `constructor_family_ref` (Layer-3 algorithm registry, not a notation concept);
- scoped WORK/RHYTHM/PERFORMANCE context references;
- `status`, uncertainty and diagnostics.

A stroke constructor must receive the complete relevant CharacterPlan and ComponentPlan context, not only a flat source stroke node. The selected constructor family is implementation metadata and must not redefine the semantic stroke type.

### 4.6 RelationGraph

Represent relationships as typed directed or undirected edges with stable IDs, endpoints, scope, frame (when spatial), evidence/status, and provenance.

Required edge families:
- containment/component hierarchy;
- relative placement and alignment;
- global and component-local ordering;
- joins/shared junctions/continuations;
- crossings with optional over-under ordering;
- separation/non-contact;
- compound-stroke segment continuity;
- dependencies for planning/construction.

The graph must preserve relations that are not reducible to a simple stroke list. Cycles are allowed only where the relation semantics permit them; ordering/dependency cycles must be diagnosed.

### 4.7 UncertaintySet and Diagnostic

An uncertainty item records:
- affected object/constraint;
- uncertainty kind (missing evidence, competing interpretation, unsupported feature, solver ambiguity, conflicting constraints);
- alternatives, if any;
- confidence/evidence grade where meaningful;
- what decision or evidence would resolve it;
- whether it blocks full or partial rendering.

A diagnostic records stable code, severity, stage, affected refs, concise explanation and remediation. Do not hide unresolved inputs in warning logs alone.

### 4.8 ProvenanceGraph

Every plan item must trace to one or more of:
- source notation event/field;
- CRS geometry constraint;
- reviewed evidence record;
- named profile parameter;
- named/versioned algorithm output.

Record source identifier/location, source version/checksum when available, retrieval date where relevant, license/attribution, transformation history and evidence limitations. Profile configuration is not authored evidence. Algorithm output is not review. Static image evidence cannot be promoted into measured brush dynamics.

## 5. Epistemic status model

Use one primary status per value/constraint:

| Status | Meaning |
|---|---|
| `AUTHORED` | Explicitly supplied in the CRS score by an identified author/process |
| `REVIEWED` | Explicitly reviewed/accepted, with reviewer and review record |
| `PROFILE_CONFIGURED` | Supplied by a named, versioned realization profile |
| `ALGORITHM_INFERRED` | Derived by a named/versioned algorithm from declared inputs |
| `UNRESOLVED` | Required value/relation is not known or supported |

Competing interpretations are represented by an `alternative_group_id` and multiple alternative records, each with its own primary status and provenance; ALTERNATIVE is not itself an epistemic status.

Status changes must be auditable. A configured or inferred value must never be relabelled AUTHORED or REVIEWED simply because it looks plausible. Confidence values, if used, require a defined scale and calibration; otherwise use qualitative evidence grades and explicit rationale.

### 5.1 Brush-performance evidence boundary

A static image may support observations of visible shape, placement, width and relative form, subject to image quality and source reliability. It does not by itself establish physical pressure, speed, brush angle, contact/lift timing or ink deposition. Such values remain UNRESOLVED unless directly evidenced or explicitly supplied as PROFILE_CONFIGURED simulation assumptions. Reports must distinguish simulated behavior from historical fact.

## 6. Planning pipeline contract

The planner is a first-class stage between CRS validation and stroke construction.

1. **Validate and bind:** verify hierarchy, IDs, source references, profile compatibility, event sequence, frame references, component membership and provenance.
2. **Choose composition mode:** use verified exact-character component decomposition only when evidence supports it. Otherwise use explicit WHOLE_CHARACTER or return UNRESOLVED according to policy.
3. **Build relation graph:** preserve topology, component structure, global order and local order.
4. **Instantiate frames:** build character/component/stroke frames and validate transforms.
5. **Solve constraints:** satisfy hard constraints, then optimize soft constraints under named solver/objective; report residuals and conflicts.
6. **Plan dependencies:** determine construction dependencies without rewriting source sequence.
7. **Emit StrokePlans:** bind semantic stroke identities to supported constructor families using script/style/profile context.
8. **Validate composition:** bounds, proportions, component relationships, spacing, topology, continuity and negative-space constraints.
9. **Return plan and diagnostics:** full or partial result only under explicit caller policy; all omitted/inferred/unresolved items remain visible.

## 7. Stage interfaces

These are conceptual responsibilities; names are not yet committed Python APIs.

| Stage | Input | Output | Must not do |
|---|---|---|---|
| CRS validator/binder | CRS score, profile, source refs | Validated bound score + diagnostics | Fill unknown values silently |
| Component resolver | Character identity, evidence sources, decomposition policy | Verified tree or explicit no-decomposition result | Guess a component tree |
| Character planner | Bound character, frames, constraints, component result, scoped notation context | CRP | Flatten structure to a stroke loop |
| Constraint/frame solver | Frames, relation graph, constraints, solver profile | Resolved transforms/constraint residuals + diagnostics | Relax hard constraints silently |
| Stroke constructor registry | Semantic stroke type, script/style, profile | Constructor family/version or unsupported result | Treat implementation names as Layer-2 taxonomy |
| Geometric constructor | StrokePlan + CharacterPlan/ComponentPlan + constraints | Renderer-neutral geometric path model | Read font medians as target geometry |
| Gesture planner | Geometry + RHYTHM/PERFORMANCE + explicit profile | Time-indexed gesture plan with status/provenance | Claim unsupported historical physical facts |
| Brush/material simulator | Gesture plan + named brush/paper/ink model | Simulated deposits/marks | Change notation semantics |
| Renderer | Simulation result | SVG and raster output + traceability | Add semantic assumptions or font fallback |

## 8. Determinism, failure and output rules

- Missing relative geometry MUST NOT trigger a font-glyph fallback.
- Unverified component decomposition MUST NOT enter component-aware mode silently.
- Conflicting hard constraints MUST produce a non-success result.
- Underdetermined constraints MUST be reported; any profile-based completion is PROFILE_CONFIGURED or ALGORITHM_INFERRED and traceable.
- Unsupported stroke/compound forms MUST return explicit unsupported diagnostics.
- Partial rendering is allowed only when requested by policy and must identify omitted/unresolved content.
- Record profile, solver, constructor, gesture, physics and renderer names/versions; configuration; random seed (if any); numeric precision; dependency versions.
- Keep source CRS immutable. Generated absolute coordinates and trajectories belong to a separate execution artifact/report.
- SVG and PNG/JPEG outputs should link each rendered stroke to its source event and plan item.

## 9. Phase 1 review checklist and acceptance criteria

Phase 1 is ready for user review when the following can be decided without implementation assumptions:

- [x] Approve or amend the canonical character-frame convention.
- [x] Approve transform convention and the “character scale exactly once” rule.
- [x] Approve frame types and parent/child semantics.
- [x] Approve the initial geometry-constraint vocabulary and hard/soft/bounded/advisory semantics.
- [x] Approve the Layer-2 ownership of human-usable relative-geometry, position/proportion/scale, spatial/topological and traditional-grid concepts, distinct from Layer-3 numeric/executable instantiation.
- [x] Approve topology and ordering as first-class relations.
- [x] Approve epistemic statuses and alternative-group model.
- [x] Approve CharacterPlan, ComponentPlan, StrokePlan, RelationGraph, UncertaintySet and ProvenanceGraph responsibilities.
- [x] Approve WHOLE_CHARACTER as an explicit composition mode when verified component decomposition is unavailable; it is not a silent or automatic fallback and does not authorize invented internal geometry.
- [x] Approve the no-font-geometry-fallback guarantee.
- [x] Approve deterministic execution and source-event traceability requirements.

### 9.1 Review assessment — recommendations, not user approval

A documentation-level review finds the Phase 1 contract internally coherent in its main architecture: Layer-2 notation semantics are distinct from Layer-3 executable geometry; score optionality is preserved; coordinate frames and transforms are explicit; topology is represented before path construction; provenance and unresolved states are first-class; and font geometry is excluded from normal target realization. The existing acceptance checklist is therefore suitable as a review agenda, but it is not yet closed. All checkboxes remain unchecked until the user explicitly accepts or amends them.

Recommended dispositions for the checklist:

1. **Canonical character frame — accept with one boundary clarification.** Keep the upper-left origin, +x right, +y down and normalized [0,1] × [0,1] convention. Clarify that this is the logical writing-cell reference domain, not an unconditional clipping boundary: any permitted overhang must be explicit, measurable in the declared frame and visible in diagnostics.
2. **Transform convention and single-scale rule — accept.** Column vectors and the stated parent-from-child composition are coherent. Tests must later verify multiplication order and that character-cell scaling is applied exactly once.
3. **Frame types and hierarchy — accept with GRID anchoring clarified.** CHARACTER, COMPONENT, STROKE and GRID are adequate initial frame types. A GRID frame must identify the Layer-2 grid concept it instantiates and the character/page/layout context that anchors it; the parent-frame relationship must be unambiguous.
4. **Constraint vocabulary and strengths — accept as an initial execution vocabulary.** HARD, SOFT, BOUNDED and ADVISORY are distinguishable. Layer-3 relation/operator names are execution mechanics, not a competing Layer-2 semantic taxonomy.
5. **Layer-2 ownership of human-usable spatial notation — accept.** The semantic/executable boundary and the three traditional grid distinctions are explicit. A future constraint record or equivalent mapping must retain an optional reference to the originating Layer-2 notation concept whenever one exists; this closes the traceability path from taxonomy concept to CRS constraint.
6. **Topology and ordering — accept.** Preserve topology independently of coordinates and preserve source/global order separately from solver dependency order.
7. **Epistemic statuses and alternative groups — accept.** Alternative interpretations remain grouped alternatives, not a sixth epistemic status. Status transitions require reviewable provenance.
8. **CRP responsibilities — accept at conceptual level.** The named plan components have distinct responsibilities. Their serialized fields and APIs remain appropriately deferred.
9. **WHOLE_CHARACTER mode — accept only as an explicit mode.** It is not an automatic fallback that invents a decomposition. It may proceed only from supported whole-character constraints/profile inputs; otherwise the result remains unresolved or explicitly partial under caller policy.
10. **No-font-geometry-fallback guarantee — accept.** Reference geometry remains isolated from target construction.
11. **Determinism and source-event traceability — accept as contract requirements.** Exact numeric tolerances and persistence formats remain later design decisions.

### 9.2 Items to settle before Phase 1 is declared closed

These are specification clarifications, not implementation tasks:

- **Writing-cell overflow:** state how geometry outside [0,1] is represented, permitted and diagnosed, without changing the canonical normalized frame.
- **GRID frame anchoring:** state how a selected Layer-2 grid concept is bound to a character or page/layout frame, including how its transform and scope are traced.
- **Layer-2-to-CRS concept mapping:** include an optional semantic-concept reference (or an equivalently explicit mapping record) in the conceptual constraint model, so a Layer-2 relation is not reduced to an untraceable Layer-3 operator.
- **Evidence threshold for component decomposition:** define what counts as verified exact-character structure and how conflicting or incomplete sources are represented. A generic radical/component dictionary must not automatically be treated as a verified decomposition for a particular written form.
- **Whole-character sufficiency:** state which supported inputs allow WHOLE_CHARACTER planning to proceed and when it must remain unresolved. Selecting the mode alone does not supply geometry.

The first three items affect the layer boundary and traceability and should be resolved before any schema/API design. The latter two should be resolved before planner behavior is implemented. No implementation assumptions are needed to make these decisions.

### 9.3 Deferred decisions reviewed

The items in §10 remain properly deferred: concrete JSON Schema fields/version, Python APIs, solver/objective, script-specific numeric tolerances, stroke-family algorithms, physical brush/material models, artist-specific profiles and execution-artifact persistence. They should not be pulled into Phase 1 merely to make the conceptual contract appear complete. They do not prevent review of the architecture, but the contract clarifications in §9.2 should be settled before implementation planning is approved.

**Review status:** recommendations recorded for user disposition. This review does not mark any acceptance item as approved and does not authorize Phase 2 or any other implementation.

### 9.1 Phase 1 technical review (2026-12-27)

**Review disposition:** The contract is coherent enough for focused user review, but it is not yet implementation-ready. The checklist above remains intentionally unchecked. The following points should be resolved or explicitly accepted before Phase 1 is frozen and before any schema/API design is authorized.

**Sound design decisions**

- The Layer-2 semantic-vocabulary / Layer-3 executable-instantiation boundary is internally consistent with the sparse-score policy and should be retained.
- The canonical character frame (+x right, +y down, upper-left origin, normalized [0,1] × [0,1]) is a suitable default provided every frame declares its convention and conversions are explicit.
- The column-vector homogeneous-transform convention and single application of target-cell scaling are precise enough as mathematical design choices. A later implementation must include composition-order and scale-invariance tests.
- Keeping topology, global event order and component-local order distinct is necessary; the no-font-geometry-fallback rule and explicit unresolved/partial-result behavior are also appropriate safeguards.
- The epistemic statuses distinguish authored, reviewed, configured and inferred information. They should not be collapsed or treated as confidence scores.

**Open design issues to resolve**

1. **Page/layout frame semantics (blocking).** GRID may have a character or page/layout context as parent, and constraint scope includes page/layout, but the declared frame types do not define PAGE or LAYOUT frames. Specify whether page/layout are frame types, external coordinate contexts, or references represented through a separate layout object. Define how a grid attached to page/layout relates to a character frame and how transforms are composed.
2. **Layer-2 concept references versus CRS constraints (blocking).** The contract says CRS constraints operationalize Layer-2 concepts, but the conceptual constraint record does not yet define a typed field for the source taxonomy concept/reference. Add or specify the binding that preserves the exact Layer-2 concept ID, version, scope and mapping rule, without making the Layer-3 constraint vocabulary a competing semantic taxonomy.
3. **Relation and value typing (blocking before schema).** The initial vocabulary lists relations, but does not yet define canonical operand types, directionality, inverse/symmetry rules, units, interval endpoint semantics, or which relations require values versus a second object. Define these at the contract level before choosing JSON field names. This is particularly important for near, overlap, inside, crosses_over, spacing, proportion and negative-space constraints.
4. **Scope and inheritance (blocking before planner implementation).** The document requires explicit scope and preserved inheritance, but does not yet specify precedence when work/page/line/character/component/stroke values coexist, whether inheritance is permitted for each concept family, or how conflicts are represented. Define a generic policy and leave concept-specific inheritance opt-in; absence must never imply inheritance by default.
5. **Alternatives and review lifecycle (blocking before schema).** alternative_group_id and multiple alternative records are named, but the contract does not yet define group identity, candidate selection/rejection, whether alternatives can be mutually dependent, or how a reviewed decision supersedes earlier candidates while preserving audit history. Specify the minimum lifecycle and provenance requirements.
6. **Whole-character mode limits (clarification needed).** WHOLE_CHARACTER avoids fabricated component decomposition, but it does not itself supply geometry. State the minimum supported evidence/constraints required for a constructor to produce a whole-character plan, and when the correct result is unresolved or unsupported rather than a guessed shape.
7. **Provenance completeness and source identity (clarification needed).** Define how source event references, taxonomy versions, evidence locations/checksums and algorithm/profile versions are made stable across revisions. Clarify whether an explicitly authored constraint can cite its source score field directly as provenance, and how provenance is retained when a derived value combines multiple inputs.

**Recommended disposition of the current checklist**

- Retain the canonical frame, transform convention, frame types, constraint vocabulary, topology/order, epistemic status, CRP responsibilities, whole-character mode, no-font-fallback, determinism and traceability as explicit review decisions.
- Treat checklist items as proposed requirements, not approved requirements, until the user expressly accepts or amends them.
- Resolve items 1–5 above in a focused Phase 1.1 contract pass. Item 6–7 can be resolved in the same pass or explicitly carried as pre-implementation acceptance conditions.
- After those decisions, revise the checklist and deferred-decision section. Only then prepare a path-by-path implementation proposal for separate approval.

This review is a design assessment, not user acceptance. No checklist item is marked approved by this review, and no implementation is authorized.
### 9.4 Phase 1.1 contract resolutions — accepted normative clarifications (2026-12-27)

**Disposition:** The user explicitly accepted these seven resolutions together with all 11 Phase 1 acceptance criteria on 2026-12-27. They are accepted conceptual-contract requirements. Acceptance authorizes preparation of the implementation proposal below; it does not by itself authorize code or data changes. They deliberately avoid binding the design to JSON field names beyond illustrative conceptual labels, concrete APIs, solver selection or numeric profile values.

#### 9.4.1 Coordinate contexts, page/layout frames and GRID anchoring

Adopt a distinction between **coordinate frames** and **non-spatial scope**:

- WORK is a semantic scope, not a coordinate frame. It can carry notation context but cannot be the parent of a geometric transform.
- PAGE, LAYOUT, LINE, CHARACTER, COMPONENT, STROKE and GRID are the initial frame types. PAGE represents the page coordinate context; LAYOUT represents the logical composition area within a page; LINE represents a line placement region; CHARACTER remains the canonical normalized writing cell. COMPONENT and STROKE remain local frames.
- The ordinary spatial hierarchy is PAGE → LAYOUT → LINE → CHARACTER → COMPONENT → STROKE, with a frame allowed to omit intermediate levels only when its direct parent and transform are explicitly declared. GRID is an auxiliary frame anchored to exactly one declared CHARACTER, LINE, LAYOUT or PAGE frame; it is not inserted ambiguously into the ordinary parent chain.
- A character target-cell placement is represented by its transform into its containing layout/line context. The canonical character frame remains upper-left origin, +x right, +y down, normalized [0,1] × [0,1]. Page dimensions, margins and device coordinates do not alter that canonical convention.
- A character-local traditional grid is transformed through its character anchor. A page/layout-level grid is transformed through its declared page/layout anchor; relating it to a character requires an explicit transform or anchor mapping. Never assume that a page-level grid is character-local or that two grids share an origin.
- A grid frame MUST reference the exact Layer-2 grid concept and version, its anchor frame, scope and transform provenance. 九宫格, 米字格 and 田字格 remain distinct semantic concepts. A computational refinement grid remains an implementation setting, not a traditional grid concept.
- PAGE/LAYOUT/LINE are coordinate contexts only; they do not create new Layer-2 notation taxonomies. A missing parent transform is unresolved, not identity by default.

This resolves the page/layout mismatch without changing the canonical character frame or requiring every score to contain page geometry.

#### 9.4.2 Explicit Layer-2 concept binding

A CRS constraint MAY carry one or more **semantic bindings** to Layer-2 notation concepts. Each binding must identify, conceptually:

1. the taxonomy namespace/domain;
2. the exact concept ID;
3. the taxonomy version (or immutable revision);
4. the source score event/field and the scope at which it was authored, when applicable;
5. the mapping-rule ID and version that operationalizes the concept as this CRS relation/measurement;
6. the binding status and provenance.

A CRS constraint's executable kind/relation is not a replacement for the Layer-2 concept. A constraint may have no semantic binding when it is purely an execution-level construction requirement; absence of a binding must not be filled with a guessed taxonomy concept. One Layer-2 concept may map to multiple CRS constraints, and one CRS constraint may combine multiple semantic bindings; in the latter case all source bindings and the mapping operation must be retained. The mapping is explicit and versioned, not inferred from matching labels.

#### 9.4.3 Relation operands, directionality and value semantics

Every relation/operator in the CRS execution vocabulary must have a contract definition before schema design. The definition must specify operand kinds/cardinality, directionality, symmetry or inverse, frame requirements, value type, units, interval endpoint semantics, tolerance behavior and invalid combinations. Use the following general rules:

- **Object relations** name their subject and, when binary, their object. Directed relations preserve subject/object order. Symmetric relations are canonicalized or explicitly marked symmetric; they must not acquire accidental direction from serialization order.
- **Metric relations** carry a typed value with an explicit unit and frame. A numeric value without unit/frame is invalid. Ratios are dimensionless; distances and offsets use declared frame units; angles declare their angular unit.
- **Intervals** declare lower and upper bounds and whether each endpoint is inclusive. Reversed bounds are invalid. An omitted bound means unbounded only when the relation definition explicitly permits it; omission never means zero.
- **Tolerance** is distinct from the target value and must use compatible units/frame. Tolerance cannot silently widen a HARD constraint beyond its declared bound.
- **Topological relations** do not require fabricated coordinates. inside is directed (container/contained); overlap is symmetric and requires defined regions; near requires a declared metric threshold or remains qualitative/advisory; crosses_over and crosses_under are directed interaction relations requiring two intersecting stroke/object references and an evidenced or explicitly configured over/under order. Plain crosses may preserve intersection without asserting over/under.
- **Spacing** identifies the two objects/regions being separated and a distance or interval in a named frame. **Proportion** identifies numerator and denominator measures/objects and a dimensionless ratio or interval. **Negative-space** constraints identify a gap/region object or a well-defined pair/boundary set; a label such as “balanced” alone is advisory unless a defined measurable criterion is supplied.
- **Containment, adjacency, touching and crossing** remain distinct. Contact is not inferred from proximity; overlap is not inferred from bounding-box overlap unless the declared relation explicitly defines that approximation.
- Inverse pairs must be declared (for example left-of/right-of and above/below). Symmetry and inverse behavior must not be guessed from English names. Contradictory duplicate constraints are diagnosed, not silently reconciled.

The relation catalogue remains an initial vocabulary, not an assertion that every relation is already fully specified or implemented. A relation lacking its definition is unavailable for schema/API commitment and execution.

#### 9.4.4 Scope resolution and inheritance

Use the semantic scope chain WORK → PAGE → LINE → CHARACTER → COMPONENT → STROKE where those scopes exist. This is an applicability hierarchy, not an instruction to propagate every value downward.

- No concept inherits by default. Absence at a child scope means “not specified here”, not “inherit”, “clear”, zero, false or neutral.
- Each Layer-2 concept or mapping rule that permits inheritance must declare its allowed source/target scopes, direction, merge behavior and any exclusions. Inheritance is opt-in and concept-specific.
- Where inheritance is permitted, the nearest applicable ancestor value is the default candidate only if the concept's declared policy says so. The planner retains the original source scope and records the derived target scope, policy/version and provenance.
- A more specific authored/reviewed value does not silently erase a broader value. If both apply and the concept policy does not define override/merge behavior, report a scope conflict. Multiple values at the same scope are a conflict unless explicitly grouped as alternatives or combined by a declared aggregation rule.
- PROFILE_CONFIGURED and ALGORITHM_INFERRED values are not promoted to AUTHORED/REVIEWED. Profile inheritance is separately declared and cannot masquerade as score-scope inheritance.
- Scope resolution must preserve all candidate values and the resolution decision in the plan/provenance graph.

#### 9.4.5 Alternative and review lifecycle

An alternative group represents competing interpretations of the same decision point, not a confidence score or an epistemic status. Its conceptual contract includes a stable group ID, target subject/decision, group revision, candidate records, dependency references, decision state and audit history.

- Each candidate has a stable candidate ID, its own value/constraint, status and provenance. Candidate identity is not reused for a materially changed interpretation; a revision or replacement is recorded.
- Candidate states distinguish at least PROPOSED, SELECTED, REJECTED and SUPERSEDED. These lifecycle states are separate from the five epistemic statuses.
- At most one candidate is the active selected candidate for a single-choice group. A group explicitly declared multi-select may select more than one compatible candidate. Zero selected candidates means unresolved; multiple selected candidates in a single-choice group is invalid.
- Selection/rejection records who or what made the decision, when, the rationale, review reference and the candidate/group revision. Algorithmic ranking alone does not constitute human review.
- A reviewed decision supersedes earlier candidates without deleting them. The prior candidate and decision record remain auditable; the new selection points to the superseded decision/candidate.
- Candidate dependencies must be explicit. Dependency cycles are invalid unless a future, separately specified group-level joint-selection contract explicitly supports them. Incompatible selected dependencies produce a conflict, not an arbitrary winner.
- Alternatives are resolved only under an explicit caller policy. If no candidate is selected, the planner retains the ambiguity and returns unresolved or an allowed partial result.

#### 9.4.6 WHOLE_CHARACTER planning sufficiency and limits

WHOLE_CHARACTER means the planner does not rely on a verified component decomposition. It does not mean that character identity alone is sufficient to invent a shape or that a font outline may be substituted.

A whole-character plan may proceed only when all of the following hold:

1. the exact source character event and identity are known;
2. the target character frame/cell and its placement context are declared or explicitly supplied by the execution profile;
3. at least one supported, versioned whole-character construction method is available for the requested script/style and output purpose;
4. that method's declared minimum inputs are present as authored/reviewed evidence, explicit profile configuration or traceable algorithmic derivations;
5. required global form constraints, stroke/event order and any required topology/negative-space conditions are sufficiently determined for that method;
6. no unresolved conflict in a HARD constraint or required alternative prevents construction.

If the method requires a whole-character boundary, landmarks, relative proportions or other geometric inputs, those must be supplied or justifiably derived; character code point, generic dictionary decomposition, style label or target cell alone is not enough. The selected method must state what it can construct and what it cannot claim.

When the conditions are not met, return UNRESOLVED or UNSUPPORTED with explicit missing-input diagnostics. A caller may request a partial result only if the method can identify which content is supported and the output clearly marks omitted/unresolved regions. WHOLE_CHARACTER must never trigger hidden component guessing, font-geometry fallback or fabricated historical brush dynamics.

#### 9.4.7 Stable provenance and multi-input derivation

Provenance references must resolve to immutable or revision-pinned records. Conceptually distinguish:

- **Source identity:** repository/source namespace, stable source object/event ID, source revision/version, and a field/path locator where applicable.
- **Taxonomy identity:** taxonomy namespace, concept ID and immutable taxonomy revision/version.
- **Evidence identity:** source URI or archive identifier, retrieval/access date when relevant, exact page/region/time/record locator, content checksum when available, license/attribution and evidence limitations.
- **Profile identity:** profile namespace/ID, immutable version, parameter key and configuration checksum or equivalent revision identity.
- **Algorithm identity:** algorithm/constructor name, immutable version or source revision, configuration, and deterministic seed/environment details when relevant.
- **Review identity:** reviewer/process identity, decision record, timestamp, rationale and the exact candidate/value revision reviewed.

An explicitly authored CRS constraint may cite its source score event and field directly as provenance; the score-field locator is the primary source reference, not an empty provenance placeholder. The author/process identity and source revision must still be retained.

A derived value that depends on multiple inputs must reference all contributing parents and the derivation activity (algorithm/mapping/profile version). The provenance graph must distinguish input entities from the activity that generated the output; it must not collapse multiple parents into a single vague citation. Transformation history, evidence limitations and any omitted/filtered inputs are retained. Checksums are required when available, but their absence is recorded rather than replaced with invented hashes. Retrieval dates are metadata, not substitutes for stable source identity.

#### 9.4.8 Phase 1.1 closure boundary

These resolutions make the conceptual contract sufficiently explicit to prepare a schema/API implementation. The user accepted the Phase 1 acceptance checklist and these resolutions on 2026-12-27. Serialization names, JSON Schema version, Python APIs, solver, numeric tolerances, constructor algorithms, physical brush/material models and persistence format remain implementation choices to be proposed and reviewed.

Before implementation begins, the selected first-slice relation catalogue must be fully defined and the user must separately approve the path-by-path implementation proposal. Acceptance of the conceptual contract does not authorize code, schema, taxonomy, score, fixture, test or generated-artifact changes.

### 9.5 Phase 2 implementation proposal — for separate authorization

**Proposal status:** Prepared after user acceptance of Phase 1/1.1; not yet authorized for implementation.  
**Target branch:** `research/three-layer-agi` only.  
**Protected assets:** `master`, the authoritative Li Bai CWSR v1.2.1 source score, the existing Li Bai CRS v0.3.0 fixture and all existing source scores remain unchanged unless a later, explicit approval names a separate candidate or migration.

#### 9.5.1 Repository baseline and implementation strategy

The current branch already contains the following CRS foundation, verified during this proposal review:

- `layer3_implementation/crs/schemas/crs-core.schema.json` — current CRS Core schema, declaring schema version `0.3.0`.
- `layer3_implementation/crs/compiler/cwsr_v1_2_1.py` — deterministic CWSR v1.2.1 compiler; preserves source hierarchy, taxonomy concept references and realization tasks.
- `layer3_implementation/crs/validation.py` — structural, reference, dependency and JSON Schema validation.
- `layer3_implementation/crs/resolvers/layout.py` and `components.py` — current layout and exact-glyph component resolution.
- `layer3_implementation/crs/realization/geometry.py`, `layout.py`, `character.py`, `line.py`, `page.py`, `work.py` — current geometry and output-layout realization.
- Existing regression coverage includes `tests/test_crs_compiler.py`, `tests/test_crs_layout_resolution.py`, `tests/test_crs_component_resolution.py`, `tests/test_crs_simulation.py` and related CRS agent tests.

The recommended architecture inserts a **Character Realization Plan (CRP) planning stage** between compilation/resolution and geometric realization. The compiler remains responsible for faithfully translating the source score into a typed source hierarchy and realization requirements. The planner resolves only supported dependencies into an immutable, traceable plan. The existing realization pipeline consumes a validated plan in a later integration stage. This avoids turning the CWSR compiler into a geometry solver and avoids creating a second compiler.

#### 9.5.2 Proposed implementation phases and exact paths

**Phase A — Baseline lock and contract test inventory**

No production code changes in this phase.

- Inspect and run the current CRS-focused tests before edits: `tests/test_crs_compiler.py`, `tests/test_crs_layout_resolution.py`, `tests/test_crs_component_resolution.py`, `tests/test_crs_simulation.py`, `tests/test_crs_agents.py`, and the CWSR v1.2.1 relation/renderer tests.
- Record current schema/fixture versions, Li Bai simulation summary, current unresolved/partial behavior, and any pre-existing failures.
- Confirm that the authoritative Layer-2 score and CRS fixture are clean baselines. Tests must load them read-only and compare their content/digests before and after execution.
- Do not interpret a pre-existing failure as a regression; record it separately.

**Phase B — Typed CRP contract primitives and schema**

Proposed production paths:

- Add `layer3_implementation/crs/planning/__init__.py`.
- Add `layer3_implementation/crs/planning/frames.py` for frame declarations, parent/anchor rules, transform composition and coordinate-domain checks.
- Add `layer3_implementation/crs/planning/relations.py` for relation definitions, operand cardinality/types, direction/inverse/symmetry, units, intervals, tolerance and validation.
- Add `layer3_implementation/crs/planning/constraints.py` for typed CRS constraints and optional Layer-2 semantic bindings.
- Add `layer3_implementation/crs/planning/alternatives.py` for alternative-group/candidate lifecycle and selection validation.
- Add `layer3_implementation/crs/planning/provenance.py` for immutable source identities and multi-parent derivation activities.
- Add `layer3_implementation/crs/planning/models.py` for the typed plan envelope, CharacterPlan, ComponentPlan, StrokePlan, RelationGraph, UncertaintySet and diagnostics.
- Add a versioned schema file `layer3_implementation/crs/schemas/crs-core-v0.4.0.schema.json` for the accepted contract. Do not build a v0.3.0 compatibility layer, dual-version validator, migration adapter or compatibility tests in this stage. The existing v0.3.0 schema and fixtures may remain untouched as historical repository artifacts, but they are not a supported target for the new CRP contract. The v0.4.0 schema is the sole contract being designed here; activation/consumer wiring is handled in the later validation/integration phase.

The v0.4.0 schema defines coordinate frames and anchors, semantic bindings, typed relations/constraints, epistemic status, alternatives, provenance and plan references. It rejects malformed supplied values while preserving omission of optional score-authored constraints. The committed schema is the new contract definition; Phase B closure still requires focused contract tests and CI validation. The primitives enforce local invariants (including frame-graph acyclicity, alternative dependency acyclicity and pinned provenance references). Full cross-object reference consistency, transform-chain validation and plan/source integrity checks remain for the CRS validation integration in Phase E.

**Phase C — Compiler mapping and source traceability**

Modify:

- `layer3_implementation/crs/compiler/cwsr_v1_2_1.py`

Responsibilities:

- Preserve exact source event IDs and JSON-pointer/field locations for all mapped concepts and constraints.
- Preserve taxonomy namespace/domain, exact concept ID and taxonomy revision/version; do not put taxonomy IDs into evidence/source-reference fields.
- Add versioned mapping-rule identity for semantic concept → CRS constraint mappings.
- Represent page/layout/line/character/component/stroke scopes without fabricating absent geometry.
- Keep WORK as semantic scope, not a geometric coordinate frame.
- Preserve source order and component-local order independently from solver dependency order.
- Keep the compiler deterministic and non-mutating. No blanket defaults are inserted into the Layer-2 score.

The Phase-C compiler exposes a separate `compile_cwsr_score_to_crp_mapping` output rather than changing the legacy v0.3.0 CRS instance shape. The first mapping slice creates revision-pinned semantic-binding records for explicit WORK, RHYTHM and PERFORMANCE concept references, including stroke type IDs, annotation IDs, relation IDs and performance event IDs where present. Each record retains the exact source JSON Pointer, source object pointer, source scope, domain taxonomy version, mapping-rule ID/version and deterministic source traversal order. It also emits the structural scope index (WORK/PAGE/LAYOUT/LINE/CHARACTER/COMPONENT/STROKE); LAYOUT records point to the actual `layout` object and retain the owning structural scope rather than inventing a layout event ID. It does not turn an untyped concept annotation into a geometric relation or executable constraint: `executable_constraints` remains empty until a specific concept-to-relation mapping has fully defined operand semantics, direction, units and value interpretation and is backed by an approved taxonomy definition. The existing `compile_cwsr_score` output and v0.3.0 fixture parity remain unchanged.

The current CWSR taxonomy does not yet provide reviewed, fully specified mappings for every semantic concept to the CRS relation vocabulary. Therefore this Phase-C source-binding slice is complete and tested, but the broader concept-to-executable-constraint catalogue remains an explicit open item; no relation meaning is inferred from an ID suffix or free-form value.

**Phase D — Scope, component and alternative resolution**

Modify:

- `layer3_implementation/crs/resolvers/layout.py`
- `layer3_implementation/crs/resolvers/components.py`
- Add or extend the planning modules from Phase B.

The current layout resolver uses a broad origin-precedence merge (`explicit`, `inherited`, `composer_default`, `layer3_resolved`). This must be replaced or wrapped with concept-specific, opt-in inheritance policies. Absence must not trigger inheritance unless the relevant concept/mapping declares allowed source/target scopes and merge behavior. Unspecified conflicts must remain diagnostics, not be resolved by a universal precedence table.

Component resolution must preserve the exact-glyph evidence threshold. A generic component dictionary or unreviewed candidate must not become a verified decomposition. The planner must support an explicit WHOLE_CHARACTER mode only when its method-specific minimum inputs and global constraints are satisfied; otherwise return unresolved/unsupported or an explicitly bounded partial result.

Alternative resolution must preserve candidates, decision revisions, dependencies and review audit history. No arbitrary selection is allowed.

**Phase E — Validation and realization integration**

Modify:

- `layer3_implementation/crs/validation.py`
- `layer3_implementation/crs/realization/geometry.py`
- `layer3_implementation/crs/realization/layout.py`
- `layer3_implementation/crs/realization/character.py`
- `layer3_implementation/crs/realization/work.py`
- `layer3_implementation/crs/realization/simulator.py` only where an explicit plan-consumption boundary is required.

Validation must check schema conformance plus cross-object invariants: frame-parent acyclicity, valid GRID anchor, transform compatibility, unique IDs, semantic binding resolution, relation operand types/units, interval bounds, alternative selection rules, provenance parent resolution, plan/source traceability and dependency acyclicity.

Realization integration must consume the validated CRP, not independently repeat semantic inference. Numeric coordinate realization remains in Layer 3. Character-cell scaling is applied exactly once. The normal target path must not consume copied font geometry, source `median_points` or `geometry_path` as target glyph geometry. Any reference-only use remains opt-in and separately labelled.

**Phase F — Tests, isolated candidate and acceptance evidence**

Add:

- `tests/test_crs_planning_frames.py`
- `tests/test_crs_planning_relations.py`
- `tests/test_crs_planning_alternatives.py`
- `tests/test_crs_planning_provenance.py`
- `tests/test_crs_whole_character.py`
- `tests/test_crs_schema_v0_4.py`
- `tests/test_crs_plan_integration.py`

Extend existing compiler, layout, component and simulation tests where their current behavior is intentionally changed. Keep test fixtures minimal and synthetic for contract edge cases; use real calligraphy examples only for end-to-end validation.

After the contract tests pass, generate a **separate candidate** from the authoritative Li Bai CWSR v1.2.1 source. Do not overwrite the authoritative score or current CRS fixture. Compare the candidate against the baseline, validate all provenance and unresolved states, and report any changes in rendering/simulation coverage. A partial output is acceptable only when every omitted/unresolved part is explicit.

#### 9.5.3 Required test and validation matrix

| Area | Required positive tests | Required negative/regression tests |
|---|---|---|
| Frames/transforms | PAGE→LAYOUT→LINE→CHARACTER composition; component/stroke transforms; character-local and page/layout GRID anchors | missing/ambiguous parent; invalid anchor; cycle; incompatible units/axes; double character scaling |
| Relations | directed/inverse and symmetric relations; metric units; intervals; spacing/proportion/negative-space | missing operand/value/unit; invalid endpoint/bounds; unsupported relation; accidental direction; overlap/contact confusion |
| Semantic binding | exact Layer-2 domain/concept/revision and mapping-rule trace | unknown concept/revision; missing mapping provenance; taxonomy ID misused as evidence ref |
| Scope | explicitly permitted inheritance and retained source scope | no inheritance by default; scope conflict; same-scope duplicate conflict; no implicit zero/false/neutral |
| Alternatives | selection, rejection, supersession and compatible multi-select | multiple selections in single-choice group; unresolved group; dependency conflict/cycle; missing review history |
| WHOLE_CHARACTER | supported method with all declared minimum inputs | character identity/style/target cell alone; missing geometry; unverified decomposition; hidden font fallback |
| Provenance | source-field identity and multi-parent derived output | missing parent/activity; mutable/unpinned identity; fabricated checksum; loss of evidence limitation |
| Determinism | identical inputs/profile/algorithm produce identical plan and digest | unstable ordering, hidden environment input, nondeterministic alternative selection |
| Regression | current compiler and Li Bai fixture remain readable; existing partial behavior remains explicit | source score mutation; fixture mutation; changed baseline output without an explained approved change |

Validation commands should be selected from the repository's actual test configuration during Phase A. At minimum, run the focused CRS/CWSR test modules above, then the complete repository test suite. Record Python/runtime versions and exact command output. Do not claim tests pass until they have actually run in the implementation environment.

#### 9.5.4 Risks and mitigations

1. **Schema/version breakage:** current CRS Core is v0.3.0. Mitigation: introduce a separately versioned v0.4.0 contract and keep v0.3.0 validation intact during the initial slice; no fixture migration without explicit review.
2. **Over-generalized relation model:** relation semantics can become vague or contradictory. Mitigation: implement only relations whose operands, direction, units, interval and validation rules are fully specified; reject or leave other relations advisory/unavailable.
3. **Accidental score densification:** planner defaults could be written back into CWSR. Mitigation: immutable source input, separate CRP output, mutation/digest tests and no score rewrite.
4. **Inheritance behavior changes:** existing tests expect broad parent layout inheritance. Mitigation: replace behavior only after concept-specific policy tests are added; explicitly revise affected tests and explain changed semantics.
5. **False component certainty:** generic decomposition may be mistaken for exact written-form structure. Mitigation: retain exact-glyph verification and source evidence requirements; default to unresolved/WHOLE_CHARACTER only under sufficiency rules.
6. **Provenance loss across compiler/planner/renderer:** derived coordinates may lose source lineage. Mitigation: multi-parent provenance graph and end-to-end assertions from output back to source event, taxonomy concept and mapping/algorithm version.
7. **Font geometry leakage:** reference geometry may silently become target geometry. Mitigation: explicit boundary tests and a separate opt-in reference adapter; no font download or bundled font assets.
8. **Li Bai fixture contamination:** candidate experiments could overwrite authoritative data. Mitigation: candidate-only output path, baseline digest checks and explicit diff before any promotion.

#### 9.5.5 Change exclusions

The first implementation slice MUST NOT:

- modify `master`;
- overwrite the authoritative Li Bai CWSR v1.2.1 score or existing CRS fixture;
- make optional Layer-2 spatial fields mandatory;
- move Layer-2 semantic taxonomies into Layer 3 or create duplicate semantic taxonomies;
- add numeric geometric measurements to Layer-2 scores merely to satisfy the planner;
- download, bundle or rely on font files for target geometry;
- add physical brush-force/speed/angle claims from static images;
- alter unrelated Layer-1 research/agent workflows, RSL, PDF renderer or generated artifacts unless a separately approved dependency is demonstrated.

#### 9.5.6 Approval gate

The user has accepted the Phase 1 and Phase 1.1 conceptual requirements and subsequently approved the Phase 2 implementation proposal. Phase B is authorized within the listed paths and exclusions. This does not authorize Phase C, D, E or F to begin before Phase B is reviewed and closed. Any additional paths, fixture migration or scope expansion require separate approval.

## 10. Deferred decisions

The following are deliberately not fixed in Phase 1. Items that affect semantic correctness or serialization must be resolved before schema/API design; implementation-specific choices may remain deferred:
- final JSON Schema field names, required/optional details and version number;
- concrete Python class/module names and public APIs;
- exact solver algorithm and optimization objective;
- numeric tolerances for particular scripts/styles;
- specific constructor algorithms for individual stroke families;
- brush, ink and paper physical models;
- a particular artist's geometry/performance profile;
- whether and how execution artifacts are persisted.

These require focused follow-up design and user approval. No sample constraint in this document should be copied as factual geometry for a particular character.

## 11. Change-control statement

This document is a design proposal for Phase 1 review only. It does not authorize implementation, schema migration, taxonomy changes, CWSR/CRS score edits, fixture changes, simulator/renderer changes or generated images. No source code or data artifacts are changed by this specification. Implementation phases require separate scope approval. Work remains on `research/three-layer-agi`; `master` remains untouched.
