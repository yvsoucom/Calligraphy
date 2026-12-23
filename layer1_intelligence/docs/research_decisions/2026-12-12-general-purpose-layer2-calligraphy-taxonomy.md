Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# General-Purpose Layer 2 Calligraphy Taxonomy

**Date:** 2026-12-12  
**Status:** Accepted architecture direction; implementation pending  
**Scope:** `layer2_notation/`

## Decision

Layer 2 will provide a reusable calligraphy notation system capable of expressing arbitrary Chinese text, rather than a vocabulary limited to the current Li Bai 《静夜思》 example. The poem is a test instance, not the boundary of the system.

## Architecture

### A. Shared notation framework

Define stable identifier conventions, metadata, evidence/provenance fields, versioning, validation states, grammar and symbol-legend conventions. These shared rules make notation instances interoperable.

### B. Script-specific stroke taxonomies

For each script, register principal stroke families, conventional subtypes, variants and compound strokes. Each entry should carry:

- stable ID, Chinese name, glyph/symbol and aliases;
- definition and distinguishing features;
- script and, where necessary, model/tradition applicability;
- evidence/source and validation status;
- links to parent family and related variants.

The initial Kaishu registry is a starter inventory. It must be expanded and source-checked; it is not yet exhaustive.

### C. Brush-performance vocabulary

Maintain separate controlled vocabularies for 起笔、行笔、收笔, 藏锋、露锋、中锋、侧锋、回锋、出锋、转锋, qualitative 提按/轻重, ink qualities, rhythm and expressive emphasis. These terms describe performance semantics. Do not assign them automatically to every stroke or invent numeric physical values.

### D. Reusable component taxonomy

Register reusable components/structural units with stable IDs, names, aliases, variants, script/model applicability, evidence and validation state. A component may also be a standalone complete character. Contextual variants must be representable rather than flattened into one supposedly universal shape.

### E. Character composition and registration

Represent a character using ordered stroke instances, reusable components and standalone strokes. Store the decomposition type (e.g. dictionary/radical, pedagogical, model-specific), source and confidence. Allow multiple valid decompositions. Support registering a new or previously unseen character/component without changing the meaning of existing IDs.

### F. Notation instances

A text/work instance references the shared stroke, component, grammar and symbol registries. It contains the actual character sequence and work-specific performance/composition annotations. It must not duplicate or redefine the taxonomy. It can represent poems, prose, names and arbitrary user input.

## Coverage principle

A finite inventory of reusable patterns cannot be assumed to exhaust every character or every calligraphic realization. The system therefore uses an extensible registry and an explicit unknown/unregistered pathway. A missing entry is registered and reviewed; it is not guessed. Character decomposition and stroke order are validated independently of component membership.

## Layer boundary

Layer 2 contains semantic notation: stroke categories, components, order, brush terminology, qualitative pressure/ink/rhythm, character structure, line flow and page/work composition. It excludes coordinates, grids, vector paths, bounding boxes, pixels, numeric force and physical brush trajectories. Such realization details belong to Layer 3.

## Script strategy

The common framework may be shared, but stroke families and component forms remain script-aware. Kaishu is the first complete target. Xingshu, Caoshu, Lishu and Zhuanshu should be added as distinct script-specific taxonomies, with explicit mappings only where equivalence is justified.

## Implementation plan

1. Specify common taxonomy metadata, ID conventions and schemas.
2. Expand Kaishu stroke families into sourced subtypes and compound forms.
3. Expand the component inventory with aliases and contextual variants.
4. Define arbitrary-character registration and composition records.
5. Formalize symbol grammar across stroke, character, line, page and whole-work levels.
6. Add automated schema, reference, script-compatibility and provenance tests.
7. Validate against 《静夜思》 plus unrelated texts containing unseen characters.
8. Extend to the other four scripts without treating Kaishu forms as universal.

## Current implementation status

The existing files

- `kaishu_stroke_type_registry_v1.0.json`
- `kaishu_component_registry_v1.0.json`
- `libai_jingyesi_kaishu_component_decomposition_v1.0.json`

are starter assets. They do not yet constitute a complete taxonomy or prove arbitrary-text coverage. No claim of exhaustive stroke/component coverage is made by this decision.
