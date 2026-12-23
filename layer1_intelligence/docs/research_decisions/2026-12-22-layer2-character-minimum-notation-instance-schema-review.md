Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Layer-2 Notation Instance Schema Review: Character as the Minimum Element

**Date:** 2026-12-22  
**Repository:** `yvsoucom/Calligraphy`  
**Branch:** `research/three-layer-agi`  
**Status:** Architecture review and recommended schema direction; production schema migration not performed.

## 1. Question reviewed

Revisit earlier discussions about the minimum element of a Layer-2 notation instance, especially the distinction between character-level notation and optional stroke-level structural information.

## 2. Conclusion

The **character is the minimum semantic/structural element of a calligraphy notation instance**. A stroke is not a mandatory minimum element.

A valid notation instance must be able to identify and order its character occurrences without supplying stroke decomposition, stroke count, stroke order, stroke subtype, geometry, or brush movement.

Stroke information is an optional refinement of a character's structural description. It may be supplied partially or completely when supported by knowledge and evidence. Its absence means "not supplied / not represented at this level", not "no strokes" and not an invalid instance.

## 3. Layer boundaries

- **Layer 1:** develops and maintains notation systems and domain knowledge; authors notation instances; produces human-readable score renderings.
- **Layer 2:** stores formal notation instances. Character identity is the minimum calligraphic content element. Structural detail, stroke detail, rhythm, and performance annotations are included only to the extent authored and available.
- **Layer 3:** interprets Layer-2 instances, resolves or infers missing realization details where appropriate, constructs implementation-level geometry/trajectories and produces actual calligraphy.

Layer 2 must not be required to encode every detail that Layer 3 needs to realize a work.

## 4. Recommended instance model

The canonical instance remains one CWSR score document with a hierarchical WORK representation and coordinated RHYTHM and PERFORMANCE domains.

### 4.1 Character identity — required

Each character occurrence must identify its glyph. A minimal character record is:

```json
{
  "glyph": "永"
}
```

The containing line/work provides occurrence order and context. A work can therefore be represented at character level without a stroke plan.

### 4.2 Character structure — optional

Structural analysis may be attached when available. It can describe character class, components, component relationships, relative arrangement, internal order, and evidence/verification status.

Illustrative shape:

```json
{
  "glyph": "永",
  "structure": {
    "analysis_status": "provisional",
    "components": [
      {
        "component_id": "c1",
        "symbol": "示例部件",
        "relation": "upper"
      }
    ]
  }
}
```

This is an illustrative data shape, not a canonical decomposition of 永. Component decomposition does not imply that stroke-level data is present or complete.

### 4.3 Stroke information — optional refinement

If stroke data is available, it may be represented in a canonical per-character `stroke_plan`. The plan should explicitly identify its coverage/status and contain ordered events only for the information actually supplied.

Supported knowledge granularity must remain distinct:
1. Stroke count known.
2. Stroke order known.
3. Primary stroke features transcribed.
4. Detailed stroke subtype verified.
5. Exemplar-specific realization observed/verified.

One level must not imply the next. Partial records must preserve unknown, pending, inferred, and verified states accurately. No geometry or physical brush trajectory is required in Layer 2.

A character without `stroke_plan` remains valid.

### 4.4 RHYTHM and PERFORMANCE — optional annotations

RHYTHM and PERFORMANCE remain first-class CWSR domains, but their annotations must not be mandatory on every character or stroke. They may be attached at whichever supported scope is meaningful: whole work, page, line, character, or stroke. Omission means unspecified/not represented, not zero duration or absence of performance.

The score's declared domains and instance content should be distinguished: CWSR supports all three domains, while an individual instance need not populate every domain at every level.

## 5. Recommended hierarchy

```text
CWSR notation instance
└── WORK
    └── Work / page / line organization (as applicable)
        └── Character occurrences (minimum content elements)
            ├── glyph identity                         REQUIRED
            ├── character structure                    OPTIONAL
            │   ├── classification
            │   ├── components and relations
            │   └── arrangement / internal order
            └── stroke plan                            OPTIONAL
                ├── stroke count
                ├── stroke sequence
                ├── primary stroke features
                ├── detailed stroke subtypes
                └── exemplar realization evidence

    RHYTHM annotations                                 OPTIONAL
    PERFORMANCE annotations                            OPTIONAL
```

The containing work/layout may have different organizational levels. Character is the minimum semantic element, not a requirement that every instance must use a line/page hierarchy with every level explicitly populated.

## 6. Review of current repository schemas

### 6.1 Canonical score schema

`layer2_notation/notation_system/schemas/cwsr-score.schema.json` is currently described as the authoritative machine-readable hierarchical CWSR score. Its character definition currently requires `glyph`, `rhythm`, `performance`, `notation_symbols`, and `stroke_plan`. The stroke plan in turn requires `stroke_events`.

This rejects the intended character-only or character-plus-structure instance. It should be revised in a coordinated schema migration so that:
- `glyph` remains required;
- `stroke_plan` is optional;
- `stroke_plan.stroke_events` is not required merely to declare a character;
- rhythm/performance annotations are optional at character scope;
- notation-symbol annotations are optional when the instance has no corresponding symbol occurrence;
- existing explicit stroke records continue to validate when supplied.

### 6.2 Forward-only v1.0.0 score schema

`cwsr-score-v1.0.0.schema.json` also requires the stroke plan and therefore does not resolve the minimum-element issue. A version-number change alone is not the solution.

### 6.3 Character notation record schema

`cwsr-character-notation-record.schema.json` currently requires both `structure` and `stroke_sequence`. This is a separate character knowledge/notation record contract, but it expresses the same overly strict assumption. It should be reviewed alongside the score schema. If the record is intended to support character identity with incomplete knowledge, its stroke sequence must be optional and its structure requirements should be limited to the record's actual purpose.

Do not confuse this reusable character record with the canonical whole-work score instance. Their responsibilities and references should be explicit.

## 7. Compatibility and migration requirements

Before changing the production schema:
1. Keep the existing renderer-compatible hierarchical score shape and canonical `stroke_plan.stroke_events` path for records that contain stroke details.
2. Remove the requirement that every character have a stroke plan.
3. Make character-level rhythm, performance, and notation-symbol annotations optional where absent.
4. Preserve source references, epistemic status, and partial-verification semantics for any supplied structural/stroke data.
5. Ensure a character-only instance validates.
6. Ensure a character-plus-component-structure instance without stroke events validates.
7. Ensure a character with a partial or fully verified stroke plan validates.
8. Ensure malformed stroke events still fail validation.
9. Verify renderer behavior when no stroke plan is supplied: it must not invent source-backed stroke information. Any Layer-3 realization or explicitly marked placeholder behavior must remain distinguishable from Layer-2 authored data.
10. Keep the three-domain CWSR taxonomy and the five script profiles unchanged by this schema correction.

Do not create a competing third score root schema. Evolve the canonical CWSR score contract in a versioned migration and test existing Li Bai / exemplar score consumers.

## 8. Relationship to previous decisions

This review preserves the earlier architecture decisions:
- Layer 2 stays simple and represents notation systems and notation instances.
- Layer 1 authors notation; Layer 2 stores instances; Layer 3 realizes them.
- The canonical CWSR score remains one schema family, not separate score schemas for different performance scenarios.
- WORK, RHYTHM and PERFORMANCE are coordinated domains within one CWSR system.
- Five scripts are WORK script profiles.
- New notation instances belong in independent packages under `layer2_notation/notation_instance/instances/`; the legacy Shu Dao archive remains separate.
- Machine-readable JSON is authoritative; PDFs are derived human-readable renderings when JSON is declared authoritative.

## 9. Scope and status

This document records the review and recommended direction. It does **not** modify either JSON Schema, any score instance, renderer, PDF, tests, taxonomy, or symbol registry. The production schema change should follow as a coordinated, tested migration after the design is accepted.
