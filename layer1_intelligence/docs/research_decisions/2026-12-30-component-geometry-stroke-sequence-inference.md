<!-- Copyright (c) 2025-2026 Lican Huang. SPDX-License-Identifier: MIT. See the repository-root LICENSE file. -->

# Component Geometry as Evidence for Character Stroke-Sequence Inference

**Date:** 2026-12-30  
**Branch:** `research/three-layer-agi`  
**Status:** Research discussion and code review only; no implementation or schema change authorized by this note.

## 1. Research question

Can a character's known components, their relative geometry, and explicit spatial directives be combined to infer the character's stroke sequence?

**Short answer:** they can constrain and sometimes help resolve a sequence, but component identity and spatial arrangement alone do not generally determine a unique temporal order. Geometry is spatial evidence; stroke order is temporal/orthographic evidence. A reliable system must combine them without treating one as a substitute for the other.

## 2. Three distinct knowledge inputs

1. **Character/component structure:** an exact-glyph recursive component tree, including component occurrence identity, decomposition operator, positional allograph, and source/profile. A generic component inventory or an IDS candidate is not sufficient proof of the target glyph's exact decomposition.
2. **Relative geometry and directives:** left/right, above/below, enclosure, containment, overlap, adjacency, alignment, relative scale, spacing, negative space, anchors and grid relations. Layer 2 owns human-usable semantic concepts and authored relations; Layer 3 owns coordinate frames, numeric transforms, constraints and solved geometry.
3. **Stroke knowledge:** source-backed whole-character sequence, component-local stroke sequences, compound-stroke classification and any exact-glyph cross-component precedence constraints. Preserve the difference between standard printed-glyph order and a specific calligrapher's actual brush execution.

## 3. What geometry can and cannot infer

Geometry can:
- validate whether a proposed component tree and positional assignment are spatially plausible;
- associate stroke occurrences with component regions when that association is supported;
- identify candidate relations such as component adjacency, containment, intersection, shared boundaries and likely construction dependencies;
- reject impossible stroke-to-component partitions;
- contribute candidate precedence constraints when a documented writing rule or exact-glyph source explicitly connects a spatial relation to stroke order;
- narrow alternatives when combined with known local sequences and sourced whole-character order constraints.

Geometry alone cannot:
- establish the order in which spatially separate components were written;
- infer a universal left-to-right, top-to-bottom, inside-out or outside-in writing order;
- establish pen lifts, stroke grouping, brush direction, pressure, speed, timing or a historical artist's execution from a static glyph or font outline;
- turn an IDS operator into measured geometry. IDS decomposition is structural notation, not a coordinate blueprint.

Therefore, a geometry-derived ordering rule must be represented as a **candidate constraint with its own evidence and derivation**, not silently promoted to a fact. If multiple topological orders remain, return an ambiguous result. If evidence conflicts or forms a cycle, return unresolved with diagnostics.

## 4. Existing repository work reviewed

The branch already contains important foundations:

- `layer1_intelligence/docs/research_decisions/2026-12-27-crs-relative-geometry-contract-and-character-plan-ir.md` defines the Layer-2 semantic / Layer-3 executable-geometry boundary, coordinate frames, relative constraints and epistemic states.
- `layer1_intelligence/docs/research_decisions/2026-12-28-component-order-and-compound-stroke-web-research.md` distinguishes component-local sequence from cross-component order and formal compound-stroke forms from multiple independent strokes.
- `layer1_intelligence/docs/research_decisions/2026-12-28-recursive-character-decomposition-composer.md` establishes recursive exact-scope decomposition and conservative IDS-operator mapping.
- `layer1_intelligence/docs/research_decisions/2026-12-28-crs-v0.4.0-evidence-backed-character-stroke-enrichment.md` defines evidence-backed CRP enrichment and explicit unresolved states.
- `layer1_intelligence/notation_authoring/component_stroke_sequence_inference.py` already merges verified component-local stroke chains with sourced cross-component precedence constraints. It uses a topological sort and returns `unique`, `ambiguous` or `unresolved`.
- `tests/test_component_stroke_sequence_inference.py` covers sourced unique ordering, ambiguity without cross-component order evidence, rejection of unsourced constraints and cycles.
- `layer1_intelligence/knowledge/sources/calligraphy/reviewed/kaishu_component_stroke_evidence_v1.json` contains a small reviewed exact-scope evidence corpus; its own description says other glyphs remain unresolved.

The existing inference function does **not** derive cross-component order from geometric directives. It requires those constraints to be supplied explicitly with source references. This is a deliberate safety boundary, not evidence that geometry-based inference has already been implemented.

## 5. Review finding: a component-occurrence identity gap

The current inference implementation keys component sequences by component glyph and rejects duplicate leaf glyphs. This prevents ambiguity in the current simple representation, but it cannot represent repeated occurrences of the same component in one character (for example, two 木 occurrences in 林) as distinct spatial instances.

A future design should use stable **component occurrence IDs** (and parent occurrence IDs), while retaining the glyph/type identity separately. Stroke nodes should be keyed by component occurrence ID plus local stroke index, not by component glyph string alone. The decomposition tree must permit repeated glyph values when they are distinct occurrences. This is a review finding for a future implementation proposal, not an instruction to patch the current function immediately.

## 6. Proposed inference pipeline for a future design

1. Resolve the exact glyph, script, jurisdiction/standard profile and source form.
2. Build or retrieve an evidence-reviewed recursive component tree. Preserve unresolved leaves and alternatives; do not promote candidate decomposition.
3. Instantiate component occurrences and their authored/reviewed relative-geometry relations. Keep IDS structure distinct from measured or solved geometry.
4. Retrieve source-backed component-local stroke sequences and any exact-glyph whole-character sequence.
5. Map stroke occurrences to component occurrences only where supported. Preserve unmapped strokes and uncertain ownership explicitly.
6. Generate **candidate** cross-component precedence constraints from named, versioned rules. Each constraint must record its source, locator, applicability profile, derivation method, confidence/epistemic state and the geometry facts it used.
7. Combine only accepted constraints with component-local stroke chains. Run cycle detection and uniqueness analysis.
8. Return:
   - `unique` only when exactly one order is supported by the accepted constraints;
   - `ambiguous` when multiple valid orders remain;
   - `unresolved` when prerequisites are missing, evidence conflicts, or constraints cycle.
9. Compare the inferred sequence with an independently sourced whole-character sequence when available. Treat disagreement as a diagnostic requiring review, not as permission to rewrite either source.
10. Preserve claim-level provenance and distinguish `AUTHORED`, `SOURCED`, `REVIEWED`, `ALGORITHM_INFERRED`, `ALTERNATIVE` and `UNRESOLVED`.

## 7. Validation strategy

Start with a small set of reviewed examples that include:
- left-right and top-bottom compounds;
- enclosure and semi-enclosure;
- repeated components (林, 品 or similar);
- components whose spatial arrangement does not settle their writing order;
- compound strokes whose internal turns must remain one formal stroke occurrence;
- characters with conflicting or variant-specific decompositions.

Measure exact sequence accuracy only against an independent, cited standard or reviewed exact-glyph source. Also measure ambiguity calibration: the system should abstain when evidence does not determine a unique order. Do not use its own inferred sequence as the gold label.

## 8. Layer ownership and safeguards

- **Layer 1:** acquire and assess sources, extract claims, preserve locators/provenance, resolve evidence conflicts, and orchestrate review.
- **Layer 2:** own canonical character/component semantics, exact score-level structure references, stroke identities/sequences when authored or sourced, and human-usable relative-geometry directives.
- **Layer 3:** instantiate coordinate frames and numeric geometry, evaluate constraints, realize trajectories and render. It may operationalize semantic directives but must not invent missing calligraphic knowledge.
- Keep font-derived geometry clearly labelled as such; it is not brush-execution evidence.
- Do not infer brush dynamics or artist intent from static geometry.
- Do not modify the authoritative Li Bai score or existing reviewed records merely to make the inference pipeline complete.

## 9. Next review steps (not yet approved for implementation)

Audit the current CRS/CRP data contracts and compiler to identify where component occurrence IDs, geometric relations, provenance-bearing candidate constraints and inference diagnostics should connect. Then propose a minimal design and tests. Do not change code, schemas, canonical data, simulator or scores until the user reviews and approves that implementation scope.


## 10. Script-dependent independent characters and corpus organization

The follow-up discussion established that **独体字 (independent characters) do not have one universal written realization or stroke sequence**. Their forms and sequences can vary across Chinese calligraphic scripts (楷书、行书、草书、隶书、篆书), across calligraphic schools/profiles and historical standards, and between calligraphic writing and general writing (for example, print-oriented or ordinary handwriting conventions). A character that is independent in one context may also appear as a component in another glyph, where its form may be positionally transformed.

Therefore, Unicode character identity must not be conflated with a particular glyph form, decomposition, component allograph or stroke sequence. A sequence belongs to an exact written-form/profile scope, not to the Unicode code point alone. The same rule applies to compound characters and their components.

### Proposed separation of corpus knowledge

Retain the approved corpus package layout and its existing responsibilities:

- `entities/`: separately curated character identity records; do not duplicate the generated shard records here.
- `components/`: separately curated component identities and component-level knowledge; include non-standalone components such as 扌、氵、艹 as well as components that also occur as independent characters.
- `shards/`: generated complete Unicode character records, as already approved. These are identity/source-property records, not a place to store every script-specific glyph or inferred sequence.
- `indexes/` and `manifests/`: retain their approved index and source/generation-manifest roles.

For future review, consider adding distinct, profile-scoped resource areas rather than multiplying the base character record:

- `forms/{writing_context}/{script}/{profile}/`: exact glyph realizations and their source-specific visual/form metadata. The writing context distinguishes general writing from calligraphic practice; the script/profile fields distinguish script, school, region, period or standard when known.
- `decompositions/{writing_context}/{script}/{profile}/`: recursive exact-glyph component trees, including operator, component occurrence IDs, positional allographs, alternatives and unresolved nodes.
- `stroke_sequences/{writing_context}/{script}/{profile}/`: component-local and whole-character sequence records, each with source, standard/profile applicability, provenance and epistemic status.
- `indexes/`: add indexes for these profile-scoped records only when needed for reliable lookup; keep stable IDs and paths explicit.

These are **proposed logical subdirectories**, not an approved filesystem migration. The precise naming, schema boundaries and whether the resources should be sharded need a separate audit before implementation. Do not move or regenerate the existing 102,999-character corpus as part of this discussion.

### Reusable independent-character and component libraries

A scalable default-sequence proposal can draw on three separate knowledge resources:

1. **Independent-character reference sequences:** exact, source-backed examples indexed by written-form/profile. They provide reusable examples, but are not universal templates across scripts or writing contexts.
2. **Component library:** standalone and non-standalone components, including positional variants/allographs and component-local sequences. Component occurrence identity must remain separate from component glyph/type identity.
3. **Ordering-rule library:** explicit precedence rules with applicability conditions (writing context, script, profile/standard, region or period), evidence, version and review status. A geometric relation alone is not an ordering rule.

A future Layer-1 proposal generator may combine exact-glyph decomposition, component-local sequences, applicable ordering rules and geometry-supported candidate constraints. It must not simply concatenate component sequences or transfer a sequence from one script/profile to another without evidence. Whole-character reference sequences should be independent validation targets, not generated from the same rules being evaluated.

### Sequence status and safety boundary

Keep source-verified and reviewed sequences distinct from generated defaults. Suggested statuses include `SOURCE_VERIFIED`, `REVIEWED`, `DEFAULT_INFERRED`, `AMBIGUOUS` and `UNRESOLVED`. Every inferred default should record its input component records, exact glyph/profile, rule-set version, evidence and confidence/diagnostics. If multiple valid orders remain, retain ambiguity rather than selecting an arbitrary order.

Layer 1 owns acquisition, extraction, inference proposals and review orchestration. Layer 2 owns canonical accepted character/component identities and profile-scoped notation knowledge. Layer 3 consumes a selected sequence and realizes geometry/rendering; it must not invent missing orthographic or calligraphic knowledge.

This section records a research direction only. It does not authorize changes to corpus directories, schemas, importer, existing corpus data, sequence inference code or canonical records.

## 11. Proposed corpus directory split: 独体字 and components

The user proposed organizing the corpus with separate `dulizi/` and `components/` branches, each divided by script, and asked whether general writing should be included.

The proposed logical structure is:

```text
character_corpus/
├── dulizi/
│   ├── script/
│   │   ├── kaishu/
│   │   ├── xingshu/
│   │   ├── caoshu/
│   │   ├── lishu/
│   │   └── zhuanshu/
│   └── general_writing/
│       ├── standard_print/
│       └── handwriting/
└── components/
    ├── script/
    │   ├── kaishu/
    │   ├── xingshu/
    │   ├── caoshu/
    │   ├── lishu/
    │   └── zhuanshu/
    └── general_writing/
        ├── standard_print/
        └── handwriting/
```

### Organization semantics

- `dulizi/` contains independent-character reference records and their context-specific forms, decompositions and stroke-sequence knowledge.
- `components/` contains reusable component records, including non-independent components such as 扌、氵、艹, as well as components that also occur as independent characters.
- `script/` groups Chinese calligraphic script profiles. The directory names above are transliterations of 楷书、行书、草书、隶书、篆书.
- `general_writing/` is a separate writing context, not a sixth calligraphic script. Its subdirectories distinguish standard/printed forms from ordinary handwriting where the source supports that distinction.

The directory split is a proposed organizational model. It must not duplicate canonical character identity records or generated Unicode shards. Each script-specific record should refer back to the stable character/component identity and preserve exact-form provenance, decomposition scope, source, profile and sequence status. A component's identity is distinct from its script-specific realization or positional allograph.

This proposal does not yet settle whether forms, decompositions and stroke sequences should be nested inside each profile directory or maintained as separate indexed resource types. That detail requires a focused audit of current corpus schemas and importer consumers before filesystem changes.

### Approval boundary

This is a saved design discussion only. No directories, schemas, importer behavior, corpus records or inference code are changed or authorized by this note. Continue on `research/three-layer-agi`; leave `master` untouched.
