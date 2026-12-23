Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# CWSR Layer-1 Taxonomy and Symbol Knowledge Architecture

**Status:** Proposed directory architecture; documentation baseline only  
**Branch:** `research/three-layer-agi`  
**Date:** 2026-12-22

## 1. Purpose and architectural boundary

Layer 1 needs a structured, hierarchical knowledge workspace for researching, classifying, defining, reviewing and authoring notation taxonomies and reusable symbol concepts. This is the **knowledge-engineering and authoring source** for notation-system development.

Keep the three-layer boundary explicit:

- **Layer 1:** research evidence, conceptual taxonomies, semantic definitions, cross-domain relations, candidate symbols, review decisions, source mappings and authoring knowledge.
- **Layer 2:** released/versioned normative notation-system specifications, canonical machine-readable symbol registries and concrete notation instances/scores.
- **Layer 3:** interpreters, engines, simulations, physical brush/trajectory models and output renderers.

Therefore, Layer 1 may maintain the richer research and authoring hierarchy requested here, but it must not become a second competing production registry. When a taxonomy release is approved, its versioned normative specification is published to Layer 2 with a traceable source link back to the Layer-1 research record.

## 2. Proposed directory hierarchy

The following is a target structure, not a claim that all directories or files already exist:

```text
layer1_intelligence/
└── notation_system_develop/
    ├── README.md
    ├── taxonomy/
    │   ├── README.md
    │   ├── shared/
    │   │   ├── concepts/
    │   │   ├── classification_rules/
    │   │   ├── cross_domain_relations/
    │   │   ├── aliases_and_legacy_mappings/
    │   │   └── evidence_and_review/
    │   └── cwsr/
    │       ├── README.md
    │       ├── work/
    │       │   ├── concepts/
    │       │   ├── symbols/
    │       │   ├── structures/
    │       │   ├── attributes/
    │       │   ├── script_profiles/
    │       │   ├── exemplars/
    │       │   └── source_mappings/
    │       ├── rhythm/
    │       │   ├── concepts/
    │       │   ├── symbols/
    │       │   ├── temporal_models/
    │       │   ├── patterns/
    │       │   └── source_mappings/
    │       └── performance/
    │           ├── concepts/
    │           ├── symbols/
    │           ├── actions/
    │           ├── gestures/
    │           ├── tools_and_materials/
    │           ├── phases_and_context/
    │           └── source_mappings/
    └── reviews/
        ├── pending/
        ├── accepted/
        └── rejected_or_deferred/
```

The hierarchy is intentionally semantic and domain-oriented. Do not create a separate top-level tree for every script if the record is a shared concept. Put reusable script-specific realizations under WORK/script_profiles or exemplars and link them to shared concepts. Add subdirectories only when actual content volume and distinct maintenance needs justify them.

## 3. Taxonomy, concept and symbol are different record types

Do not use the words *taxonomy*, *concept* and *symbol* interchangeably:

- **Taxonomy** organizes concepts into typed categories and relationships.
- **Concept record** defines the meaning, scope, inclusion/exclusion criteria, evidence and review status of an idea.
- **Symbol definition** specifies a reusable notation token: its stable ID, display label, semantics, syntax/type, constraints and version.
- **Occurrence** is one use of a symbol in a particular score. Occurrences belong to Layer-2 notation instances, not to the reusable Layer-1 symbol catalogue.
- **Cross-domain relation** records how two independently defined concepts relate, without merging their meanings.

A Layer-1 candidate symbol is not automatically a released Layer-2 canonical symbol. It must pass review and be assigned to one owning domain before release.

## 4. One semantic owner, explicit cross-domain links

A concept may be relevant to more than one CWSR domain. That does **not** mean the same symbol definition should be copied into multiple domain registries.

Use these rules:

1. Give each reusable symbol definition one owning domain.
2. Where another domain describes a different facet of the same real-world event, create a separate typed concept/symbol in that domain.
3. Link the records through an explicit relation with direction and meaning, such as `produces_visible_result`, `observable_as`, `realizes`, `constrains`, or `is_evidence_for`.
4. Do not infer a physical action solely from a visual trace. Mark the relation as possible, typical, source-supported or directly witnessed as appropriate.
5. If one label is used ambiguously for an action and an appearance, preserve the source wording and split the semantics into distinct records; do not overload one canonical ID.

### Example: brush actions and visible WORK features

| Traditional term | PERFORMANCE facet | WORK facet | Relationship |
|---|---|---|---|
| 藏锋 | Concealed/contained brush entry or initiation method | Observable stroke-start appearance, if the witness supports that description | PERFORMANCE action may produce or correlate with a WORK feature |
| 露锋 | Exposed brush entry method | Observable exposed/pointed stroke-start appearance | PERFORMANCE action may produce or correlate with a WORK feature |
| 中锋 | Brush-orientation/execution method | Resulting contour/line appearance, only where separately described | Performance-to-work relation; not identity |
| 侧锋 | Brush-orientation/execution method | Resulting edge, contour or width characteristics, if observed | Performance-to-work relation; not identity |
| 回锋 | Brush return/finishing action | Observable terminal shape or trace | Action may produce a terminal feature |
| 出锋 | Brush exit/release/finishing action | Observable terminal shape or taper | Action may produce a terminal feature |
| 提按 | Physical lifting/pressing or pressure modulation | Observable width/weight variation, when present | Action and appearance are separately recorded |
| 转锋 | Physical brush turning/reorientation action | Observable corner, curve or directional transition | Action and graphic result are separately recorded |

The WORK record must describe what can be seen or formally represented in the written work. The PERFORMANCE record describes the brush action or embodied method. A rubbing, photograph or finished character image may support a visible WORK observation without proving the exact historical brush movement.

This same rule applies to ink: visible labels such as 浓、淡、润、燥、枯、飞白 may describe WORK appearance, while ink loading, water ratio, brush preparation and handling are PERFORMANCE/material-process records. Do not infer the process from appearance without evidence.

## 5. Suggested cross-domain relation record

A relation record should be independently addressable and versioned. Illustrative JSON shape (not a production schema):

```json
{
  "relation_id": "cwsr.relation.performance_to_work.hidden_entry_001",
  "source_concept_id": "cwsr.performance.action.brush_entry.concealed",
  "target_concept_id": "cwsr.work.feature.stroke_start.concealed_appearance",
  "relation_type": "may_produce_visible_result",
  "direction": "source_to_target",
  "evidence_status": "candidate_requires_witness_review",
  "conditions": [],
  "source_refs": [],
  "notes": "Do not infer the action from the visible feature alone."
}
```

The ID is illustrative and must not be registered until the concept definitions and naming rules are reviewed. Relation records belong in `taxonomy/shared/cross_domain_relations/`, not duplicated under both domain symbol directories.

## 6. Candidate symbol record fields

A Layer-1 candidate symbol/concept record should, as applicable, include:

- stable candidate ID and proposed canonical ID;
- owning domain (`work`, `rhythm`, or `performance`);
- record kind (`concept`, `symbol_definition`, `attribute`, `structure`, `action`, or `relation`);
- preferred label, language/script, synonyms and source wording;
- definition, scope, inclusion/exclusion criteria and examples;
- parent/child taxonomy relations;
- related concept IDs and typed cross-domain relations;
- script/style/exemplar applicability;
- evidence citations and source-witness identifiers;
- confidence/evidence status and review status;
- legacy IDs/aliases and migration disposition;
- version, author/editor, review history and change rationale.

Do not force structural records, event types, validation states or epistemic states into the reusable symbol catalogue merely because they occur in a score. Classify them by their actual semantic type.

## 7. Domain contents

### WORK

Organize observable and compositional properties of the written work: stroke forms, stroke order/sequence as represented in the work, character/component structure, visible connections, line/page composition, graphic attributes, script profiles and witness-aligned exemplars. Keep the five practical script profiles—楷书、行书、草书、隶书、篆书—distinct. Large seal and small seal remain distinguishable within 篆书.

### RHYTHM

Organize temporal and sequential properties: duration, interval, pace, grouping, repetition, accentuation, continuity, pause and temporal patterns. Keep rhythm concepts distinct from the physical action that realizes them and from a static visual trace that may suggest them.

### PERFORMANCE

Organize the embodied artistic event: brush actions and gestures, movement, pressure, orientation, entry/exit/turning, tool and material handling, preparation, phases, transitions, pauses, context and presentation. It is broader than a list of stroke techniques.

## 8. Relationship to current repository locations

- Existing Layer-2 candidate files under `layer2_notation/notation_system/taxonomy/` are source material to audit and map; do not copy them wholesale into a second registry.
- Existing Layer-1 `notation_authoring/` remains responsible for authoring concrete notation instances and human-readable score representations. It consumes released notation-system definitions; it does not independently redefine them.
- The existing WORK research document remains a research report. It can be linked from this hierarchy or later reorganized after a path audit.
- The current 59-symbol production registry, score pins, schemas, renderers and validators remain unchanged until a complete cross-domain inventory and migration plan have been reviewed and tested.

## 9. Migration and implementation sequence

1. Approve this hierarchy and clarify the Layer-1 research source / Layer-2 released-spec boundary.
2. Inventory existing Layer-1 knowledge, Layer-2 taxonomy files and all current symbol consumers.
3. Create only the README/index files and directories needed for the approved structure; avoid empty speculative folders if the repository convention does not track them.
4. Classify existing records by semantic type and owning domain, preserving original IDs and source records.
5. Create cross-domain relation records for concepts that have both process and observable facets.
6. Build complete WORK, RHYTHM and PERFORMANCE candidate inventories and a legacy alias/disposition map.
7. Review and test the Layer-2 release schema, symbol registry, score references, renderer aliases and validators as one coordinated migration.
8. Publish approved, versioned canonical specifications to Layer 2. Keep Layer 1 research history and rationale.

## 10. Non-actions in this proposal

This document does not create directories, move existing taxonomy files, rename IDs, alter production registries or migrate scores. It defines the target architecture for review. All implementation must remain on `research/three-layer-agi`; `master` remains untouched.
