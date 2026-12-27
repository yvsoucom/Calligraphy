<!-- Copyright (c) 2025-2026 Lican Huang. SPDX-License-Identifier: MIT. See the repository-root LICENSE file. -->

# CRS Relative-Geometry Contract and Character Realization Plan IR

**Date:** 2026-12-27  
**Status:** Phase 1 design specification — revised for user review; implementation not authorized  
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

- [ ] Approve or amend the canonical character-frame convention.
- [ ] Approve transform convention and the “character scale exactly once” rule.
- [ ] Approve frame types and parent/child semantics.
- [ ] Approve the initial geometry-constraint vocabulary and hard/soft/bounded/advisory semantics.
- [ ] Approve the Layer-2 ownership of human-usable relative-geometry, position/proportion/scale, spatial/topological and traditional-grid concepts, distinct from Layer-3 numeric/executable instantiation.
- [ ] Approve topology and ordering as first-class relations.
- [ ] Approve epistemic statuses and alternative-group model.
- [ ] Approve CharacterPlan, ComponentPlan, StrokePlan, RelationGraph, UncertaintySet and ProvenanceGraph responsibilities.
- [ ] Approve WHOLE_CHARACTER as an explicit composition mode when verified component decomposition is unavailable; it is not a silent or automatic fallback and does not authorize invented internal geometry.
- [ ] Approve the no-font-geometry-fallback guarantee.
- [ ] Approve deterministic execution and source-event traceability requirements.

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
