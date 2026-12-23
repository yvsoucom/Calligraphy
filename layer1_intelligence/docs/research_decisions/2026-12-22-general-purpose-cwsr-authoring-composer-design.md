Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# General-Purpose CWSR Authoring Composer — Architecture Decision

**Date:** 2026-12-22  
**Status:** Accepted architectural direction; implementation pending  
**Branch:** `research/three-layer-agi`

## 1. Decision

CWSR authoring must be a general-purpose notation composer, not a set of poem-specific or exemplar-specific generators.

The Li Bai `静夜思` three-scenario generator is a fixture/example used to test the CWSR v1.2.0 schema and semantic validator. It is not the general authoring engine and must not become the architectural pattern for future authoring.

The intended analogy is musical composition: a composer receives a musical idea and constraints, consults musical knowledge and conventions, and composes a score. Likewise, the calligraphy authoring system receives a user's text and selected script/style, consults Layer-1 calligraphy knowledge, and composes a CWSR notation instance.

## 2. Desired user-facing authoring inputs

The general authoring entry point should accept at least:

- **Text/work content:** poem, prose, inscription, or other written content. Preserve user-provided line breaks and punctuation; do not silently normalize or editorially re-lineate the text.
- **Script:** one of the available script profiles (楷书、行书、草书、隶书、篆书), or an explicitly named other profile when supported.
- **Style/exemplar:** an optional calligrapher, school, source witness, or style profile. Script and style are separate choices: selecting 楷书 does not identify a particular 楷书 style.
- **Composition preferences:** page/line arrangement, character spacing, density, size, orientation and other supported WORK-domain intentions.
- **Rhythm preferences:** optional pacing, grouping, pause, accent and cadence intentions.
- **Performance preferences:** optional preparation, movement, brush-handling, writing, review or presentation intentions.
- **Knowledge/source constraints:** preferred knowledge sources or exemplars, evidence requirements, and whether unresolved aspects may remain unspecified.

The interface may offer defaults, but every default must be explicit, inspectable and overridable. Omitted user choices must not be represented as historical facts.

## 3. General authoring pipeline

1. **Parse the request.** Create a work model from the supplied text, preserving line breaks, punctuation, language and text variant. Assign stable IDs to work/page/line/character nodes.
2. **Resolve script and style.** Load the selected script profile and, if provided, the distinct style/exemplar knowledge. Do not collapse script identity and individual style into one field.
3. **Retrieve applicable knowledge.** Query Layer-1 knowledge records, taxonomy concepts, script profiles, component/character studies, source-witness annotations and other reviewed resources. Retrieval must be constrained by script, style, scope, source, evidence and review status.
4. **Compose notation.** Construct the WORK hierarchy and attach knowledge-supported annotations at the proper scope. Where reliable character/stroke knowledge exists, compose ordered semantic stroke plans. Where it does not, retain a character-level instance and record the gap; do not fabricate stroke sequences.
5. **Compose optional dimensions.** Add RHYTHM and PERFORMANCE annotations only when supplied by the user or supported/explicitly authored as intentions. They remain independent peer domains, not implicit consequences of WORK.
6. **Resolve taxonomy concepts.** Select canonical IDs from the manifest-loaded taxonomy. Enforce domain ownership, scope, status and version pins. Do not hard-code a second concept registry or generate IDs from string prefixes.
7. **Track epistemic status and provenance.** Distinguish user-authored intent, source-observed facts, source-supported knowledge, expert-reviewed knowledge, inference and unknown/unresolved values. Preserve source IDs, locations, rights, retrieval details and checksums when available.
8. **Validate and review.** Run JSON Schema and semantic validation. Produce a knowledge-coverage report and unresolved-items list for human review. A score with unresolved detail can still be a valid partial notation instance if the schema and semantic rules allow it.
9. **Serialize the canonical Layer-2 instance.** Store the selected notation-system/schema/taxonomy versions and provenance. PDF/SVG is a derived human-readable view rendered from the canonical JSON, not a separate source of truth.

## 4. Layer boundaries

- **Layer 1 — Knowledge and authoring:** owns source research, evidence, script/style profiles, reusable character/component knowledge, composition conventions, retrieval, notation composition and human review.
- **Layer 2 — Notation instance:** stores the authored CWSR score: text structure, selected script/style context, knowledge-supported WORK annotations, optional RHYTHM/PERFORMANCE annotations, unresolved states and provenance.
- **Layer 3 — Interpretation and realization:** interprets the score and supplies implementation-specific geometry, trajectories, rendering and physical/simulated realization. It must not silently write unverified execution details back into Layer 2.

## 5. Current code audit (2026-12-22)

The current repository does not yet contain this general-purpose v1.2.0 authoring composer.

| Code | Current role | Audit finding |
|---|---|---|
| `libai_jingyesi_v12_scenarios.py` | Three Li Bai v1.2.0 fixtures | Hard-codes poem text/lineation, score IDs, Kaishu profile, three scenarios, concept choices and annotations. It is a test fixture generator, not general authoring. |
| `cwsr_instance_authoring.py` | Archived v1.0.0 migration candidate builder/validator | Uses the old `systems[].characters[]` input shape, emits schema version 1.0.0, and contains fields/contracts not accepted by the active v1.2.0 schema. It must not be presented as the current authoring engine. |
| `score_authoring.py` | Legacy Shu Dao-format authoring | Tied to a fixed Shu Dao reference example and legacy output format; not the CWSR v1.2.0 composer. |
| `raw_score_gen/raw_score_generate.py` and `rawscoregen.py` | Image extraction / orchestration utilities | Experimental extraction, not a text-and-knowledge-driven notation composer. Extracted stroke candidates require review and cannot be treated as validated knowledge automatically. |
| `taxonomy_loader.py` | Manifest-driven taxonomy loader | Useful reusable foundation: loads WORK/RHYTHM/PERFORMANCE concept partitions and script-profile resources. It is not a knowledge retrieval or score composition engine. |
| `score_semantic_validator.py` | v1.2.0 semantic validator | Useful reusable validation boundary; validates concepts, domains, scopes, statuses, pins, IDs, targets and provenance references. It does not compose scores. |

The current Li Bai generator also sets `script_profile` to `kaishu` in its base-score function and has no general input interface for user text, script, style/exemplar, layout or knowledge constraints. Its three scenarios are hard-coded authoring functions. This is appropriate for regression fixtures but not for the general composer.

## 6. Implementation plan

Create a reusable, data-driven authoring package rather than extending the Li Bai fixture with more poem-specific branches. Proposed separation:

- `request_model.py`: validated authoring request (text, script, style/exemplar, composition, rhythm, performance and source constraints).
- `text_structure.py`: deterministic parsing into work/page/line/character nodes, preserving source text.
- `knowledge_retriever.py`: retrieval over taxonomy and Layer-1 knowledge records with script/style/scope/evidence filters.
- `knowledge_resolver.py`: resolves character, component and stroke knowledge; reports ambiguity and coverage rather than guessing.
- `score_composer.py`: builds the generic CWSR v1.2.0 document from request plus resolved knowledge.
- `taxonomy_resolver.py`: uses the manifest loader to resolve concept IDs, domain, scope and governance status.
- `provenance.py`: attaches source/evidence/provenance records.
- `authoring_pipeline.py`: orchestrates parse → retrieve → resolve → compose → validate → serialize.
- `cli.py`: general command-line entry point accepting a request JSON or user-supplied text/script/style arguments.
- `tests/`: generic tests using Li Bai and other text fixtures to demonstrate that the same engine handles different texts, scripts and styles.

The precise package names may change during implementation, but the separation of responsibilities and general-purpose contract should remain.

## 7. Acceptance criteria

The general authoring engine is not complete until:

1. It accepts arbitrary user-provided text rather than embedding a poem in source code.
2. It accepts script and style/exemplar as separate inputs.
3. The same pipeline can generate instances for different texts without source-code edits.
4. Changing script/style changes knowledge retrieval and applicable realization rules, not merely a metadata label.
5. It uses Layer-1 knowledge and the active taxonomy manifests rather than a second handwritten concept registry.
6. It creates the most detailed score justified by available knowledge and clearly reports gaps/uncertainty.
7. It preserves provenance and epistemic status at the authored claim level.
8. It creates a CWSR v1.2.0 instance that passes schema and semantic validation.
9. RHYTHM and PERFORMANCE remain optional, independent domains.
10. The Li Bai quiet-studio, rhythm-authored and full-performance cases become regression fixtures that exercise the general engine, not separate production authoring implementations.

## 8. Migration and preservation

- Keep the three current Li Bai JSON instances as regression examples.
- Keep `libai_jingyesi_v12_scenarios.py` explicitly labeled as an example/fixture generator; do not mistake it for the general engine.
- Keep the v1.0.0 authoring module only for archived migration-candidate handling until its historical role is no longer needed.
- Do not revive the archived v1.0 schema or the standalone legacy symbol registry.
- Do not delete legacy tools during this refactor until their callers and historical outputs have been audited.
- Keep all changes on `research/three-layer-agi`; leave `master` untouched.

## 9. Decision summary

**The next authoring milestone is a general CWSR v1.2.0 composer driven by user text + script + style/exemplar + Layer-1 knowledge.** The Li Bai three-scenario generator remains test data. No production general composer is claimed to exist as of this audit.


## 10. First implementation (2026-12-22)

Implemented on `research/three-layer-agi`:

- `layer1_intelligence/notation_authoring/general_cwsr_composer.py` — reusable request model, explicit line-preserving text parser, Layer-1 JSON knowledge candidate retrieval, CWSR score composition, taxonomy pinning, semantic validation, coverage report and CLI.
- `layer1_intelligence/notation_authoring/tests/test_general_cwsr_composer.py` — tests for arbitrary text, different script/style inputs, punctuation/blank-line preservation, schema and semantic validation, conservative retrieval, and invalid script rejection.
- `libai_jingyesi_v12_scenarios.py` now delegates shared score structure, text parsing, taxonomy pins and provenance to the general composer. The three scenario-specific RHYTHM/PERFORMANCE annotations remain fixtures.
- The notation-authoring README documents the entry point, request format, command line, current coverage behavior and limitations.

### Deliberate first-version boundary

The first implementation composes a valid character-level score and reports matching Layer-1 JSON records as review candidates. It does **not** automatically promote retrieved records into ordered stroke plans. Existing knowledge files have heterogeneous formats and review states; importing stroke candidates without a verified resolver could turn uncertain data into authoritative notation. The coverage report marks candidates for review and lists unmatched glyphs. Stroke-plan composition remains a next milestone after explicit source/evidence/status adapters and human review are implemented.

Style and exemplar are distinct from script and are retained as authored work-information attributes. Composition preferences are retained as page-level authored attributes; canonical WORK annotations can also be supplied. RHYTHM and PERFORMANCE are accepted only as explicit v1.2.0 objects and are not inferred from text.

### Verification status

The code and tests have been committed to the research branch. A GitHub Actions run is required before claiming the new test and full repository suite pass. The composer uses draft validation by default because current taxonomy concepts remain PROPOSED; `--approved-only` is available to enforce approved-only taxonomy governance. No changes target `master`.


### Retrieval refinement

The composer now reads `layer1_intelligence/knowledge/script_reference_catalog.json` for the selected script and reports its institutional reference works. When a supplied style name matches a catalogued artist, the corresponding style reference is separately reported. These are contextual references only: the catalog explicitly warns that style-level sources do not validate character-specific stroke order. Character-level JSON matches remain review candidates, not automatically imported stroke plans. The coverage report distinguishes script references, style references, matched glyph records, unmatched glyphs and the reason stroke plans were not composed.

The composer now runs both the active CWSR v1.2.0 JSON Schema validator and the semantic validator before returning a score.
