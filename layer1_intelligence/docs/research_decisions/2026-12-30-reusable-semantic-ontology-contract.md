# Reusable Semantic Concept and Ontology Contract — Design Proposal

**Date:** 2026-12-30  
**Branch:** `research/three-layer-agi`  
**Baseline commit:** `51bd128fbcc83c954038c9ccfc9130477ade3c1b`  
**Status:** APPROVED — PHASE 1 IMPLEMENTED; EVIDENCE-BASED SEMANTIC REVIEW AND CROSS-SCHEMA INTEGRATION IN PROGRESS

## 1. Purpose

Make each canonical taxonomy concept independently interpretable by another agent, repository, or notation system without requiring the originating project's local ID registry. An ID is a reference key, not a definition.

This is a reusable semantic contract for taxonomy concepts across CWSR WORK, RHYTHM and PERFORMANCE and future taxonomies. It is not a replacement for character identity, component entity, score occurrence, or event-instance schemas.

## 2. Contract: required and optional fields

| Field | Requirement | Meaning |
|---|---|---|
| `id` | Required | Stable local identifier. Preserve existing domain-qualified IDs; never treat the string itself as the concept meaning. |
| `name` | Required | Human-facing labels, language-tagged. |
| `semantic_definition` | Required | Standalone, language-tagged definition explaining what the concept denotes, its distinguishing characteristics, scope, and important exclusions/limitations. |
| `ontology` | Required | Structured semantic description validated by a reusable schema. |
| `domain` | Required in CWSR profile | CWSR domain assignment; the reusable core must allow other domain vocabularies. |
| `family` / `scope` | Required where applicable | Classification and applicability at stroke/character/line/page/whole-work levels. |
| `relations` | Required (may be empty) | Typed relations. Every relation must have an explicit predicate and a portable target description; local IDs may supplement but not replace target meaning. |
| `evidence` / `provenance` | Required | Sources, claim basis, attribution, and evidence locations. |
| `status` / `review` | Required | Epistemic/review state; a schema-valid concept is not automatically expert-approved. |
| `symbol` | Optional | Human-facing notation glyph/rendering. It is not a substitute for semantics. |

## 3. Reusable ontology model

The reusable core should be domain-neutral. CWSR-specific domain, family, scope, and script constraints belong in the CWSR profile schema that composes this core.

### 3.1 Semantic definition

Use a language-tagged object, not a single unlabelled string:

```json
{
  "semantic_definition": {
    "en": "A standalone definition in English.",
    "zh": "独立、完整的中文语义定义。"
  }
}
```

At least one language is required. Each provided language must express the same concept meaning, not merely repeat the label. During migration, existing `definition` values are source material only; they must be reviewed before becoming authoritative `semantic_definition` values.

### 3.2 Ontology object

Proposed common shape:

```json
{
  "ontology": {
    "kind": "quality",
    "vocabulary_uri": "https://example.org/ontology/",
    "term_uri": "https://example.org/ontology/example-term",
    "subject_area": {
      "en": "The semantic area to which this concept belongs."
    },
    "scope": ["character", "stroke"],
    "attributes": [
      {
        "key": "observable_property",
        "value_type": "string",
        "definition": {
          "en": "What this attribute means."
        },
        "constraints": []
      }
    ],
    "constraints": [
      {
        "kind": "exclusion",
        "statement": {
          "en": "What this concept must not be taken to imply."
        }
      }
    ],
    "relations": [
      {
        "predicate": {
          "term": "broader-than",
          "definition": {
            "en": "The source concept is broader than the target concept."
          }
        },
        "target": {
          "labels": {"en": "Target concept"},
          "semantic_definition": {
            "en": "A portable description of the target concept."
          },
          "uri": "https://example.org/ontology/target"
        },
        "local_target_id": "optional.local.id"
      }
    ]
  }
}
```

The example is structural only; it is not a calligraphy definition and must not be copied into a real concept as factual semantics.

### 3.3 Ontology kind vocabulary

The first reusable version should support these broad kinds: `class`, `relation`, `attribute`, `process`, `event`, `role`, `artifact`, `method`, `model`, and `other`. These are structural categories, not a claim that every concept already has a confidently known kind. An unresolved kind must be recorded as unresolved in the migration/review process, not guessed from the ID or label.

### 3.4 Portable relations

A relation cannot be portable if it contains only a local target ID. Each relation therefore needs:
- a predicate term and a human-readable predicate definition;
- a target label and standalone target semantic definition;
- a canonical URI when a trusted URI already exists;
- the local target ID as an optional local graph optimization.

Do not mint fake external URIs. If a target is unresolved or outside the known vocabulary, preserve it as unresolved with an explanatory description and review state. The relation predicate vocabulary itself should be governed and versioned.

## 4. Proposed JSON Schema composition

Create a reusable schema, tentatively `cwsr-semantic-concept.schema.json`, defining reusable `$defs` for `semanticDefinition`, `ontology`, `ontologyAttribute`, `ontologyConstraint`, and `semanticRelation`. The existing `cwsr-domain-taxonomy.schema.json` should compose these definitions for its concept records rather than reimplementing them.

The proposed top-level concept contract remains extensible for domain-specific additions, but the common semantic fields must be strictly validated. Recommended core constraints:

- `semantic_definition`: object with at least one BCP-47 language key and non-empty string values.
- `ontology.kind`: controlled broad-kind vocabulary.
- `ontology.scope`: non-empty array of scope identifiers, aligned with the CWSR scope axis in the CWSR profile.
- `ontology.attributes`, `constraints`, and `relations`: typed arrays, allowed to be empty when the concept genuinely has none.
- `term_uri` and relation target `uri`: optional absolute URIs; never generated merely to satisfy validation.
- Relation targets: require portable labels and semantic descriptions even when a local target ID is present.
- Evidence and review metadata: retained as separate epistemic information, never conflated with ontology meaning.

Do not impose an ontology vocabulary such as OWL or SKOS as a hard dependency in the first schema version. The data model should be mappable to RDF/OWL/SKOS later, without requiring every consumer to implement those standards to read a concept.

## 5. Mapping of the existing 248 concepts

The complete record-by-record mapping is in `taxonomy-semantic-migration-map.json` beside this document. It records, for every concept, its source file, local ID, domain, family/type, label, scope, current bilingual definition, current evidence/status/relations, and field-by-field migration action.

| Domain | Records | Existing definition to review | Ontology to author |
|---|---:|---|---|
| WORK | 179 | Map from `definition`; review quality and distinctions | Not yet populated |
| RHYTHM | 37 | Map from `definition`; review temporal semantics, units and non-musical meanings | Not yet populated |
| PERFORMANCE | 32 | Map from `definition`; review action/intention/measurement distinctions | Not yet populated |
| **Total** | **248** | **All require semantic review before promotion** | **No ontology values are fabricated** |

### Mapping rules

1. Preserve each current `id` as the local identifier.
2. Map current `definition.en/zh` to candidate `semantic_definition.en/zh`; do not automatically promote it without review.
3. Preserve `domain`, `family`, `scope`, `status`, `evidence`, and optional `symbol` in their corresponding contract areas.
4. Review existing `relations` and convert them to typed predicates with portable target descriptions. Empty relation arrays remain valid.
5. For Kaishu stroke-type concepts, preserve `script`, `type_kind`, `broader_concept_id`, `composition`, `review_status`, and evidence. The exact glyph, segmentation, and exemplar semantics remain subject to their existing evidence/review constraints.
6. Do not derive ontology kind, constraints, or relation meanings from a concept ID, English slug, Chinese label, symbol glyph, or family name alone.
7. A record may be structurally mapped but still semantically unresolved. Track these states separately.

## 6. Mapping review flags

The inventory flags are triage signals, not semantic judgments:
- `ZH_GENERIC_PLACEHOLDER`: Chinese definition contains a generic “meaning must be interpreted from context” placeholder.
- `EN_GENERIC_OR_SHORT`: English definition is absent, very short, or appears to be a generic placeholder.
- `SCRIPT_VARIANT_EVIDENCE_AND_COMPOSITION_REVIEW`: Kaishu stroke-type record needs its script-specific evidence, glyph, broader type and composition checked.
- `NO_TYPED_RELATIONS_YET`: current relation list is empty; this is not automatically an error, but semantic relations should be considered.

Every record still needs human/domain review even if no heuristic flag is present. A definition may be clear linguistically but lack sufficient evidence, or may need explicit disambiguation from a neighboring concept.

## 7. Important cross-domain distinctions to preserve

The ontology must preserve the project's established semantic boundaries:
- WORK describes observable written form and spatial organization; visible trace does not prove its unique physical cause.
- RHYTHM describes temporal organization; numeric duration/time values belong to score instances and require units. Do not assume every temporal concept is musical BPM.
- PERFORMANCE describes embodied actions, intentions, gestures and expressive performance; qualitative descriptions do not imply calibrated physical measurements.
- A visible WORK-side stroke appearance must not be used as proof of a PERFORMANCE-side brush action.
- A WORK-side spatial/visual relation must not be conflated with RHYTHM timing or PERFORMANCE movement.
- Character identity, glyph form, component analysis and language usage remain distinct from the CWSR concept ontology.

## 8. Migration sequence

1. Approve this common contract and controlled kind/predicate vocabularies.
2. Review the 248-record mapping and resolve ambiguous or duplicate concepts domain by domain.
3. Author semantic definitions from evidence; retain explicit unresolved states where evidence is insufficient.
4. Author ontology structures and portable relations; use existing evidence/provenance.
5. Create and validate the reusable schema and compose it into the domain taxonomy schema.
6. Migrate all records in one coordinated, versioned, forward-only change. Replace legacy `definition` with `semantic_definition` only when consumers, loaders, tests and docs are updated together. Do not leave two competing authoritative definition fields.
7. Update validators, loaders, tests, documentation and downstream consumers; run the full relevant test suite and CI before declaring completion.

## 9. Scope and status

This is a design and mapping deliverable only. No production schema, canonical taxonomy record, score instance, generated corpus, loader, validator, Composer, renderer or runtime code was changed. The migration inventory is a proposal derived from the branch's current records; its heuristic flags do not constitute expert semantic approval. No tests were run because no executable project behavior was changed.

A later implementation requires a separate explicit approval after this design and mapping are reviewed.


## 10. Implementation progress — 2026-12-30

The user approved implementation of the reusable semantic/entity/scope/name/relation/occurrence/binding contracts and repository-wide schema alignment.

### Phase 1 completed on `research/three-layer-agi`

- Added `schemas/cwsr-semantic-core.schema.json` with reusable definitions for language-tagged text, semantic concepts, ontology, attributes, constraints, portable typed relations, entity identity, name representations, structural scopes, occurrence references and Layer-2-to-Layer-3 implementation bindings.
- Added `schemas/cwsr-shared-structural-scopes.schema.json`.
- Extended `taxonomy/shared/scopes.json` to version 1.1.0 with multilingual labels, standalone structural definitions, parent-scope relationships, applicability across WORK/RHYTHM/PERFORMANCE, provisional status and repository-model evidence.
- Updated `schemas/cwsr-domain-taxonomy.schema.json` to require `semantic_definition`, `ontology` and explicit `semantic_review`; use the shared scope and semantic-core references; and validate relations using the portable typed relation contract. Legacy `definition` remains optional and explicitly deprecated during consumer migration.
- Structurally migrated all 248 concepts in the 12 manifest-declared taxonomy files. Existing IDs, domain, family, scope, evidence, status and presentation symbols were preserved. 147 existing definitions were retained as candidates only; 101 generic/short/placeholder definitions were not promoted and received an explicit unresolved notice. All 248 ontology kinds remain `unresolved`, all 248 require domain/evidence review, and zero are represented as expert-reviewed.
- Updated the record-level migration map with per-record migration results and aggregate counts.

### Integrity and limitations

All affected JSON files were fetched from the branch and parsed successfully as JSON; all 248 concept records were checked for the new semantic fields. This is not yet a full JSON Schema validation run: external-reference resolution, all taxonomy loaders/validators and downstream consumers still need integration testing. The legacy `definition` field is intentionally retained temporarily; consumers must be migrated before it can be removed. No semantic meanings were invented to satisfy required fields.

The remaining approved work includes composing entity/name/occurrence contracts into the active character, component, calligrapher, work, score and resource schemas; typing score concept references; integrating the CRS implementation binding; updating loaders/validators/consumers/tests; evidence-based review and completion of all 248 ontology entries; and full CI. Frozen/legacy schemas remain untouched. No tests or CI pass are claimed at this stage.


## 11. Entity ontology integration and validation — 2026-12-30

### Implemented beyond Phase 1

- The shared semantic core now requires an ontology object for entity identities, entity references and structural-scope classes. Ontology kind `individual` distinguishes a particular entity from a reusable `class`.
- Shared structural scopes v1.2.0 define five classes with multilingual definitions, ontology, applicability to all three CWSR domains and typed parent-scope relations.
- Canonical CJK character records emitted by the Layer-1 Unihan importer now contain an ontology-backed identity record, glyph representation, Unicode-codepoint attribute, source evidence and explicit separation of identity from language-specific reading/meaning/glyph variants.
- Component entity schema requires ontology-backed identity semantics.
- Six calligrapher records and nine work/source-witness records now have entity identity, names, ontology, evidence and review status. Work records include typed creator references and a qualified catalogue-attribution relation.
- Calligrapher and work schemas require entity semantics; catalogue names and work titles are typed multilingual representations.
- CWSR score schema, composer and semantic validator support portable concept references, shared scope definitions and entity references.
- CRS implementation vocabulary has its own schema and local/offline validation path; tests compare schema vocabularies with Python enums.

### Verified validation

GitHub Actions run 52645609082 passed:
- 28 CWSR schema and semantic conformance tests;
- 107 Layer-1 notation-authoring tests;
- 285 full-suite tests, 2 skipped;
- overall workflow conclusion: success.

Run: https://github.com/yvsoucom/Calligraphy/actions/runs/52645609082

### Important remaining work

This implementation has not yet semantically completed the 248 existing CWSR concepts. 147 existing definitions remain candidate-only, 101 definitions are explicitly unresolved, all 248 ontology kinds remain unresolved pending evidence-based domain review, and zero are expert-approved. The required fields and validation contracts are in place; semantic authorship and evidence review remain a distinct task.

The user also approved the level-first 5 × 3 CWSR schema architecture documented in `2026-12-30-cwsr-five-level-three-domain-schema-layout.md`: whole/page/line/character/stroke each own separate WORK/RHYTHM/PERFORMANCE schemas; shared contains only invariant primitives. The current `cwsr-semantic-core.schema.json` is an interim aggregation. It must be split into dedicated shared schemas for semantic core, structural scope, entity identity, name representation, typed relation, occurrence reference and evidence/provenance as part of a coordinated directory migration.

Before moving active schema files, complete the transitive `$ref` and consumer audit (schema IDs, loaders, validators, Composer, renderer, tests and CI), then update references atomically and provide crosswalks. Frozen/legacy schemas remain untouched. The repository-wide schema integration and all 15 level/domain schema families are not yet complete.
