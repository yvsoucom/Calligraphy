Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Kaishu Stroke Types and Reusable Character Components

**Date:** 2026-12-12  
**Status:** Design direction accepted; implementation pending  
**Scope:** Layer 1 knowledge model and Layer 2 notation design

## Objective

Represent Chinese characters compositionally. Instead of authoring each character as an unrelated list or drawing, define a reusable Kaishu stroke vocabulary, compose recurring character components from stroke instances, and compose characters from components plus any standalone strokes.

## Conceptual hierarchy

```text
Kaishu script
  └── Stroke-type registry
        ├── stroke families and variants
        └── traditional brush/ink semantics
  └── Component registry
        ├── component definition
        └── ordered references to stroke instances
  └── Character composition
        ├── component references
        ├── standalone stroke instances
        └── character-specific order and structure
```

Examples:
- 明 = 日 + 月
- 休 = 亻 + 木

These examples illustrate compositional reuse. Component segmentation can vary by pedagogical or analytical purpose, so the data model should allow documented alternatives rather than enforcing one universal decomposition.

## 1. Kaishu stroke-type registry

Begin with the Kaishu-specific forms of the principal families: 横、竖、撇、捺、点、提、折、钩 and compound strokes. Record variants only when supported by reliable teaching references or the selected model tradition.

A stroke-type record should describe:
- stable ID and Chinese name;
- script applicability (楷书 initially);
- definition and distinguishing characteristics;
- recognized variants and aliases;
- applicable 起笔、行笔、收笔 concepts;
- optional traditional brush-method vocabulary, such as 藏锋、露锋、中锋、侧锋、回锋、出锋、转锋;
- qualitative pressure and ink vocabulary where evidence supports it;
- source, evidence category, confidence and status.

The registry defines a vocabulary. It does not prescribe that every stroke instance use every brush method or pressure/ink quality.

## 2. Reusable component registry

A component is a reusable structured unit made from ordered stroke instances. A component record should include:
- stable component ID, Chinese label and aliases;
- script applicability;
- ordered stroke-instance references;
- conventional role or structural description where known;
- source and evidence status;
- alternative decomposition links where needed.

Do not reduce a component to an image or geometric outline. Its Layer-2 identity is its symbolic composition and calligraphic knowledge. Coordinates, grids, bounding boxes and paths belong to Layer 3.

## 3. Character composition

A character record should reference:
- one or more reusable components;
- standalone stroke instances not represented by a selected component decomposition;
- the complete character-specific stroke order;
- structural relations (for example, left-right or top-bottom);
- evidence and any unresolved alternatives.

The complete character sequence must remain explicit and verifiable. Component reuse must not obscure the character's actual order. If a standard order source gives a whole-character sequence, retain that sequence separately and validate the mapping from component-local strokes to whole-character stroke indices.

## 4. Layer responsibilities

| Layer | Responsibility |
|---|---|
| Layer 1 | Research and validate stroke types, component decompositions, stroke order, teaching conventions and model-specific evidence. |
| Layer 2 | Human-readable symbols and references for stroke types, components, character composition, order, structure, rhythm and qualitative brush/ink cues. |
| Layer 3 | Geometry, paths, positioning, trajectories, physical brush/pressure models, timing and rendering. |

## 5. Evidence rules

Distinguish standard teaching knowledge, direct source observation, editorial decomposition, simulation inference and unknown information. A general teaching description is not proof that a particular historical calligrapher used that method on a particular stroke. Preserve competing decompositions or model variants when sources differ.

## 6. Implementation plan

1. Create the Kaishu stroke-type registry.
2. Define the component schema and stable IDs.
3. Select recurring components used by the current 《静夜思》 score.
4. Decompose the poem's 17 unique characters into components and standalone strokes.
5. Verify full-character stroke counts and order against GF 0023—2020 and inspect any table diagrams that use split notation.
6. Select a named Kaishu model before adding model-specific brush-method annotations.
7. Update the score to reference stroke/component IDs and add automated validation.

## Current status

This document records an accepted design direction. It does not claim that the registries, decompositions or updated score have already been implemented or validated.
