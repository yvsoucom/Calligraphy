Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# CWSR Unified Hierarchical Score Schema Review

**Review date:** 2026-12-22  
**Branch:** `research/three-layer-agi`  
**Status:** Schema review and design decision; implementation not changed

## User request

Review the previously discussed unified CWSR score schema, specifically the whole-work → page → line → character hierarchy, with stroke details optional, inspect the current new schema, and save the discussion.

## Prior decisions carried forward

The review preserves the following project decisions:

1. The canonical structural hierarchy is **whole work → page → line → character**.
2. A character occurrence is the minimum valid Layer-2 structural notation element. Its `glyph` identifies the written character; a score may represent the work without transcribing its strokes.
3. Stroke information is an optional refinement below character. When present, it may record source-backed stroke identity/order and verification state. Detailed geometry, trajectory, brush kinematics and realization remain Layer 3.
4. Page composition (章法) and line composition/flow (行气) are distinct scopes. Page owns page-wide layout and relationships among lines; line owns within-line sequence, spacing, flow and relationships among characters.
5. CWSR has three peer notation domains: WORK, RHYTHM and PERFORMANCE. These are semantic domains in one unified score, not separate score-schema families.
6. Rhythm may apply at whole-work, page, line, character or optional stroke scope. Work-intended rhythm must remain distinct from timing intended, observed or realized in a performance.
7. Performance is a parallel event structure associated with the work and, where applicable, page/line/character/stroke occurrences. Session-level events need not be forced under a character or stroke.
8. Layer 2 records what is authored, observed, sourced or explicitly left unspecified. Layer 3 may fill implementation details but must not silently rewrite Layer-2 notation or turn generated details into historical evidence.
9. The active architecture is forward-only. No legacy aliases, runtime legacy-ID resolution or new dependencies on archived formats. Keep `master` untouched and work only on this branch.

## Current files inspected

- `layer2_notation/notation_system/schemas/cwsr-score.schema.json`
- `layer2_notation/notation_system/schemas/cwsr-score-v1.0.0.schema.json`
- `layer2_notation/notation_system/schemas/cwsr-character-notation-record.schema.json`
- `layer2_notation/notation_system/ontology/CWSR_UNIFIED_SCORE_SCHEMA_REVIEW.md`
- `layer2_notation/notation_system/ontology/CWSR_UNIFIED_SCORE_SCHEMA_MIGRATION_MAP.md`
- `layer2_notation/notation_system/README.md`
- `layer2_notation/notation_instance/README.md`
- The current Li Bai v1.0.0 migration-draft instance and a five-script exemplar score.

## Findings in the current score schemas

### 1. The hierarchy is described but not enforced as one nested tree

Both score schemas expose overlapping structural entry points such as `systems[]`, `pages[]` and `lines[]`. The `page` definition does not define a nested `lines[]` collection, while the `line` definition contains `characters[]`. The optional `art_whole.page` is another page-shaped location. Consequently, the schemas do not enforce one canonical path:

```text
work
└── pages[]
    └── lines[]
        └── characters[]
            └── stroke_plan? 
                └── stroke_events[]
```

The current `systems[]` path also risks conflating a writing system / textual line with a compositional line. A score should not be able to express the same page or line independently in multiple collections that can drift out of sync.

### 2. Character is not actually the minimum valid record

The v1.0.0 schema requires each character to contain:
- `glyph`
- `rhythm`
- `performance`
- `notation_symbols`
- `stroke_plan`, including `stroke_events`

This makes stroke transcription and several annotation dimensions mandatory even though the agreed minimum is a character occurrence with a glyph. The earlier `cwsr-score.schema.json` has the same core requirement. A score with valid character sequence but no stroke transcription therefore cannot satisfy the intended minimal model.

### 3. Page and line semantics are under-specified

The page definition currently provides only page identifiers/index and optional rhythm/performance/symbol fields; it does not own lines or page-composition/layout content. The line definition has character sequence and rhythm/performance/symbol fields, but its structural role and distinction from page composition are not adequately expressed by the hierarchy.

### 4. Rhythm and performance are over-embedded

Requiring `rhythm`, `performance` and `notation_symbols` on every line and character couples all structural records to annotations that may be absent. It also blurs the distinction between:
- WORK structure;
- RHYTHM annotations that can target multiple scopes; and
- PERFORMANCE events that form a parallel session/event stream.

The three domains should remain coordinated but should not require placeholder objects on every structural node. An explicit annotation may target a scope; absence should remain absence, not be represented by invented content.

### 5. Stroke requirements mix structural minimum with optional evidence

A stroke plan may be useful and detailed, but it must not be required for a character to exist. When supplied, stroke events should preserve sequence and aspect-specific verification. Stroke count, primary-feature sequence, detailed subtype, component membership and exemplar-specific realization are separate claims; one must not be inferred from another.

### 6. Schema permissiveness weakens the contract

The schemas use `additionalProperties: true` broadly. This allows unreviewed parallel structures and misspelled fields to pass shape validation. The unified schema should explicitly define the canonical structural path and reject competing duplicate paths. Controlled extension points may be retained only where deliberately specified.

### 7. The current migration documents are not fully aligned with the latest decisions

The earlier unified-schema migration map recommends preserving multiple renderer-compatible structural forms and a compatibility window. Those recommendations are superseded by the later forward-only archive policy and the present hierarchy review. The active contract should have one canonical tree and no legacy runtime aliases or alternative root paths.

## Recommended unified schema structure

The recommended conceptual shape is:

```json
{
  "schema_id": "cwsr.calligraphy_score",
  "schema_version": "1.x",
  "score_id": "...",
  "score_version": "...",
  "work": {
    "work_id": "...",
    "title": "...",
    "text": "...",
    "notation_symbols": [],
    "pages": [
      {
        "page_id": "...",
        "page_index": 1,
        "composition": {},
        "notation_symbols": [],
        "lines": [
          {
            "line_id": "...",
            "line_index": 1,
            "text": "...",
            "composition": {},
            "notation_symbols": [],
            "characters": [
              {
                "character_id": "...",
                "character_index": 1,
                "glyph": "字",
                "structure": {},
                "notation_symbols": [],
                "stroke_plan": {
                  "stroke_events": []
                }
              }
            ]
          }
        ]
      }
    ]
  },
  "rhythm": {
    "annotations": []
  },
  "performance": {
    "sessions": [],
    "events": []
  },
  "provenance": []
}
```

This is an illustrative target shape, not a finalized schema or approval of every field name. The following rules are normative design recommendations:

- `work.pages[]` is the sole canonical page collection.
- `page.lines[]` is the sole canonical line collection.
- `line.characters[]` is the sole canonical character-occurrence collection.
- `character.glyph` is required; `character_id` and ordering fields should be stable and document-local where records are referenced.
- `character.structure` is optional. Component/topology descriptions are not mandatory for character identity.
- `character.stroke_plan` is optional. If present, its ordered `stroke_events[]` is the sole canonical stroke collection; do not duplicate it in a sibling `stroke_events` field.
- Work-level metadata and composition live at `work`; page-wide composition lives at `page`; within-line composition/flow lives at `line`; character-internal structure lives at `character`.
- Rhythm annotations live in the RHYTHM domain and target structural scope IDs using typed references. A minimal score may omit the rhythm section or have an explicitly empty annotation collection.
- Performance sessions/events live in the PERFORMANCE domain as a parallel structure. Events may target work/page/line/character/stroke scopes but are not required to be nested in them.
- Optional rhythm/performance annotations must not become required placeholder objects on every character or line.
- Use explicit status/provenance fields when a value is present but uncertain. Do not force unknown data into invented values merely to satisfy required fields.
- The JSON Schema validates local shape; a semantic validator should enforce document-wide ID uniqueness, typed reference resolution, scope correctness, sequence/text consistency and domain ownership.

## Required scope semantics

| Scope | Owns | Does not replace |
|---|---|---|
| Whole work | identity, complete text, overall organization, global compositional arc | page composition |
| Page | page format/orientation, reading/writing direction, margins, columns, white-space balance, relationships among lines | within-line flow |
| Line | ordered character occurrences, line direction, spacing, continuity, 行气 and inter-character relations | page-wide 章法 |
| Character | glyph occurrence and optional internal structure | mandatory stroke transcription |
| Stroke (optional) | source-backed stroke event/order and optional stroke-level notation | Layer-3 geometry/trajectory |

The hierarchy is structural. RHYTHM and PERFORMANCE are orthogonal annotation/event domains that can associate with these scopes.

## Migration and acceptance requirements

Before replacing or promoting the current schema:

1. Design one new versioned canonical schema with the nested structural path above; do not silently rewrite the existing v1.0.0 contract in place.
2. Update the character-minimum record schema so glyph-only character records are valid and stroke plans are optional.
3. Update the score authoring builder to emit the nested work/page/line/character tree.
4. Update the PDF renderer to traverse that same canonical tree. Do not keep multiple accepted root layouts as runtime compatibility paths.
5. Keep WORK/RHYTHM/PERFORMANCE taxonomies modular and concept-owned; remove any dependence on the retired standalone registry from the active path.
6. Migrate active examples deliberately. Keep Li Bai v0.8.0 and historical/legacy scores preserved as reference-only; do not auto-promote migration drafts.
7. Add schema and semantic-validator tests for:
   - minimum valid work with one page, one line and glyph-only character;
   - multiple pages and multiple lines per page;
   - page composition distinct from line flow;
   - optional character structure and optional stroke plan;
   - source-backed stroke sequence when supplied;
   - rhythm annotations targeting different hierarchy levels;
   - performance events with and without character association;
   - unresolved/unknown/unspecified states and provenance preservation;
   - rejection of duplicate parallel `systems[]`, root `pages[]` / `lines[]` or sibling duplicate stroke collections.
8. Add renderer tests proving machine JSON and human-readable score show the same page/line/character hierarchy, with stroke detail shown only when present.
9. Scan active code, schemas, tests and CI for old root layouts and legacy IDs. Archived files are excluded from active discovery and default validation.
10. Record actual test/CI outcomes; do not claim validation before running them.

## Conclusion

The current `cwsr-score-v1.0.0.schema.json` is a forward-only improvement in identifier/taxonomy handling, but it is **not yet the agreed unified hierarchical score schema**. It retains a split/ambiguous structural representation and requires stroke and annotation fields that should be optional. The next schema revision should establish one nested WORK tree—whole work → pages → lines → character occurrences—with optional stroke refinement, while RHYTHM and PERFORMANCE remain peer domains linked by typed scope references.

## Scope and changes

This review is documentation only. No schema, score instance, authoring code, renderer, PDF, taxonomy, validator, test or CI workflow was modified. No migration or schema validation is claimed. All work targets `research/three-layer-agi`; `master` remains untouched.
