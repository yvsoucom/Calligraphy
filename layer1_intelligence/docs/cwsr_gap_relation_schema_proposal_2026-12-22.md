Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# CWSR Inter-Character and Inter-Line Gap Relations — Design Decision

**Date:** 2026-12-22  
**Repository:** `yvsoucom/Calligraphy`  
**Branch:** `research/three-layer-agi`  
**Status:** Recommended schema enhancement; design proposal, not yet implemented.  
**Baseline:** `master` remains untouched.

## 1. Decision

Yes. CWSR should support first-class relations between adjacent character occurrences and between adjacent lines. These relations are necessary for faithful notation of calligraphic spacing, visual continuity, rhythm, pauses and transitions.

Do not modify the existing CWSR v1.2.0 schema in place. Existing v1.2.0 scores must remain reproducible against the exact schema and taxonomy versions with which they were authored. Introduce the capability in a new forward-only schema version after the relation model, taxonomy concepts, semantic validation, composer and renderers are coordinated. The proposed target is **CWSR v1.2.1**, subject to the normal schema-versioning review.

## 2. Important finding: concepts exist; relation carriers do not

The current manifest-loaded taxonomy already contains relevant concepts:

### WORK — spatial/visible organization

- `cwsr.work.line.feature.inter_character_spacing`: relative intervals and local spacing patterns, scoped to a line.
- `cwsr.work.line.relation.spacing`: a spacing relation within line scope.
- `cwsr.work.page.relation.column_spacing`: spacing relation between columns/lines at page scope.
- `cwsr.work.page.feature.white_space_network` and `cwsr.work.page.relation.blank_space`: page-level blank-space organization.

### RHYTHM — temporal organization

- `cwsr.rhythm.line.rhythm.pause_grouping`: phrase-like grouping, pauses and continuation.
- `cwsr.rhythm.character.rhythm.pause_and_release`: local hesitation, pause, release and continuation.
- `cwsr.rhythm.short_pause` and `cwsr.rhythm.long_pause`: temporal holds, distinct from structural spacing.
- `cwsr.rhythm.page.rhythm.pause_areas`: visual areas where blank space creates a pause.
- The taxonomy also includes action-transition timing concepts.

The gap is therefore not simply a missing vocabulary item. CWSR v1.2.0 has no typed relation carrier that identifies the two structural endpoints of a spacing or pause relation. Its annotations attach to one scope node; they cannot formally say “the gap between character occurrence A and character occurrence B” or “the pause between line A and line B”. The PDF renderer cannot reliably reconstruct that relation from sibling order alone.

All cited concepts are currently marked PROPOSED in the draft taxonomy. Their inclusion here does not claim expert approval.

## 3. Keep three semantics separate

A single generic “gap” would conflate distinct facts. The model must keep these categories separate:

### 3.1 WORK spatial relation

Describes the visible spatial interval or compositional relation between two structural occurrences.

Examples:
- Character A and character B have close, normal, expanded or irregular spacing.
- Line A and line B have a measured or qualitative column interval.
- The relation is measured from an image/reference or authored as a layout intention.

Possible carrier locations:
- `line.work_relations[]` for relations between character occurrences belonging to that line.
- `page.work_relations[]` for relations between lines belonging to that page.

A relation should reference both endpoints explicitly. Its value may be qualitative or quantitative; quantitative values must identify units and measurement frame/reference. Do not infer millimetres, normalized distances or exact positions from a qualitative label.

### 3.2 RHYTHM temporal relation

Describes a temporal pause, duration, continuation or transition between two writing units.

Examples:
- A short pause after one character and before the next.
- A longer pause between two lines.
- Continuous transition with no separately authored pause.
- Unknown/unmeasured temporal interval.

Possible carrier locations:
- `line.rhythm.relations[]` for transitions between character occurrences in that line.
- `page.rhythm.relations[]` for transitions between lines on that page.

A temporal relation should include explicit endpoint IDs, the RHYTHM concept ID, optional time/duration and unit, and temporal role (intended, prescribed, observed, measured, realized or unknown). A visual interval must never be converted automatically into elapsed time.

### 3.3 PERFORMANCE transition

An embodied action may be associated with a transition, but it remains a separate performance event. It should reference the relevant structural targets and carry its own actor, action concept, sequence and evidence. Do not use a performance event as a substitute for a spatial or temporal relation.

## 4. Proposed relation-record shape

The following is a conceptual shape, not an accepted schema fragment:

```json
{
  "relation_id": "gap-char-01-02",
  "from_id": "line-1-char-1",
  "to_id": "line-1-char-2",
  "concept_id": "cwsr.work.line.relation.spacing",
  "value": {
    "classification": "expanded",
    "measurement": null,
    "unit": null,
    "reference_frame": "line-local"
  },
  "epistemic_status": "observed",
  "source_refs": [],
  "provenance_refs": []
}
```

For a temporal relation, use a RHYTHM relation record with `temporal_role` and optional `time` (start, duration/end, unit and clock reference). Do not copy the WORK spatial value into the RHYTHM record.

The final schema may choose a shared structural relation definition with domain-specific payloads, or separate WORK and RHYTHM definitions. It must not create an untyped free-form relation object.

## 5. Required semantic validation

The v1.2.1 validator should check at least:

1. Relation IDs are globally unique under the score's ID policy.
2. Both endpoint IDs resolve to structural nodes in the same parent scope.
3. Endpoint types match the carrier: character-to-character under a line, or line-to-line under a page.
4. Endpoints are distinct and their declared order is preserved.
5. A relation is not silently inferred merely because two siblings are adjacent.
6. Concept IDs belong to the expected domain and are approved for the relation's scope/status policy.
7. Spatial relations cannot carry temporal-only fields as if they were physical distances; temporal relations cannot use visual measurements as elapsed time.
8. Numeric measurements include units and a declared reference frame.
9. Provenance and source references resolve and retain epistemic status.
10. Missing, unknown, unmeasured, and explicitly absent relations remain distinguishable.
11. Multiple relations between the same endpoints are allowed only when their domain/type semantics make them non-duplicative (for example, one spatial relation and one temporal relation).
12. Relation inheritance/override behavior is explicit; the renderer must not invent child-level values from parent summaries.

## 6. PDF and composer consequences

The human-readable PDF should place relation marks **between** the two endpoint occurrences, not attach the gap symbol to one character as though it were that character's intrinsic property.

- View A: page overview may show line-to-line spacing relations and page-level whitespace.
- View B: line score places character-to-character spacing and temporal pause markers between the relevant character cells.
- View C: character-detail rows may show incoming/outgoing relation references, but must not duplicate a pairwise relation as an intrinsic character annotation.
- The legend must distinguish spatial spacing symbols from temporal rest/pause symbols.
- When a relation is absent or unknown, the renderer must not draw a zero-width gap or a rest symbol by default.

The general composer should author relation records only when supplied by the user, derived from source-supported observation, or created as explicitly labelled editorial intention. It must not infer a gap from font metrics or character adjacency.

## 7. Migration and compatibility

- Keep CWSR v1.2.0 immutable and continue rendering it without first-class relation records.
- Add optional relation arrays only in the new version; define a migration adapter from v1.2.0 that does not fabricate relations.
- Preserve existing annotation-level spacing/pause concepts during migration. Convert them to endpoint relations only when source data actually identifies both endpoints.
- Update the JSON Schema, semantic validator, taxonomy manifests/concepts as needed, general composer, scenario fixtures, PDF compiler, layout specification and tests together.
- Keep Layer 3 geometry/trajectory realization separate. A spatial relation may be observed from a reference image or prescribed as a layout intention, but it does not become physical brush geometry.

## 8. Required tests before accepting the new version

- Adjacent character spacing relation renders between the correct character pair.
- Adjacent line spacing relation renders between the correct line pair and respects declared writing direction.
- Temporal pause relation renders separately from spatial spacing, including when one exists without the other.
- Same endpoint pair can carry distinct WORK and RHYTHM relations without collision.
- Invalid cross-parent, cross-type, self-referential, duplicate-ID and unresolved-endpoint relations fail validation.
- Unknown/unmeasured relation values remain unknown and are not rendered as zero.
- Legacy v1.2.0 scores remain unchanged and continue to validate/render under v1.2.0.
- PDF output and canonical JSON agree on relation endpoints, scope, units and epistemic status.

## 9. Scope of this change

This record establishes the recommendation and design direction only. No v1.2.0 schema, taxonomy, score fixture, composer, validator or renderer code is changed by this discussion. Implementation should begin only after the relation-record contract is reviewed and accepted.
