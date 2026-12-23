Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Calligraphy Discussion Log — 2026-12-22

## Topic

Retaining `libai_jingyesi_v12_scenarios.py` as regression fixtures and integrating it with general notation authoring through Shu Dao mode.

## Decision

Keep `libai_jingyesi_v12_scenarios.py`. Do not delete it or turn it into a second authoring engine.

Its role is to provide stable, reproducible scenario inputs and regression expectations. The scenarios can be supplied to the general authoring pipeline using a Shu Dao input mode. General authoring should then generate the coordinated Layer-2 score instances for the scenario.

## Why retain the scenario module?

The scenario module preserves known test cases and expected properties across refactoring and improvements to notation authoring. It supports regression testing of:

- Source content and character sequence (for the Li Bai `静夜思` example).
- Task requirements and calligraphy/script constraints.
- Required coverage across score scopes, such as stroke, character, line, page, and whole work.
- Cross-module consistency among WORK, RHYTHM, and PERFORMANCE.
- Stable structural and semantic properties of generated instances.

The fixture should hold scenario definitions and expected assertions, not duplicate the general authoring logic or become a separate notation system. Where historical/generated outputs are retained for comparison, they should be clearly identified as regression baselines rather than authoritative new outputs.

## Proposed workflow

1. Load a scenario from `libai_jingyesi_v12_scenarios.py`.
2. Pass it to Layer-1 general notation authoring with `Shu Dao` selected as the input/domain mode.
3. General authoring interprets the scenario against the reusable CWSR notation system.
4. Author three coordinated Layer-2 notation instances:
   - **WORK** — script/work structure, strokes, characters, lines, pages, and composition (章法).
   - **RHYTHM** — timing, intervals, continuity, and rhythmic organization.
   - **PERFORMANCE** — execution/performance instructions, gestures, and performance characteristics.
5. Layer 3 selects suitable interpreters/engines, interprets the coordinated instances, and produces execution/rendering outputs.
6. Regression tests compare generated instances and execution results against fixture expectations.
7. Evaluation/feedback can inform later Layer-1 notation-system engineering and instance-authoring improvements.

## Architecture clarification

CWSR (Shu Dao) is one reusable notation system with three domain modules: WORK, RHYTHM, and PERFORMANCE. These are not three independent notation systems. A particular Li Bai `静夜思` task produces three coordinated score instances under those modules.

The five scripts (楷书、行书、草书、隶书、篆书) are WORK script profiles, not peer modules alongside RHYTHM and PERFORMANCE. Stroke, character, line, page, and whole-work are shared scope levels.

This follows the established three-layer separation:

- **Layer 1:** general coordination, notation-system engineering, and general/specific notation-instance authoring.
- **Layer 2:** reusable notation systems/specifications and task-specific notation instances.
- **Layer 3:** reusable interpretation/implementation capabilities and task-specific interpretation/execution.

The workflow remains: Select/Develop notation system → Author instance(s) → Select implementation → Execute → Evaluate → Revise, with feedback across the layers.

## Implementation guidance

- Retain `libai_jingyesi_v12_scenarios.py` as a fixture source.
- Add or use a Shu Dao input adapter/mode in the general authoring entry point; avoid embedding authoring logic in the fixture module.
- Generate WORK, RHYTHM, and PERFORMANCE instances from the same scenario through one coordinated authoring operation, with shared scenario/work identity and explicit cross-references.
- Keep each generated instance separately identifiable and validatable, while preserving their common provenance.
- Tests should verify that all three instances are generated, that their shared identifiers and references agree, and that each module covers its own required semantics.
- Do not confuse the three score instances with three independent notation systems.
- Keep `master` untouched; this discussion belongs on `research/three-layer-agi`.

## Status

Architectural decision and proposed workflow recorded. This log does not claim that the Shu Dao adapter or three-instance generation has already been implemented or tested.



## CWSR v1.2.1 implementation and Layer-2 legacy consolidation — 2026-12-22

The user approved implementing CWSR v1.2.1 as the incremental version, retiring v1.2.0 as an active target, updating current authoring/rendering/tests/docs, and moving unused Layer-2 notation-instance files to a legacy directory.

Implementation added the v1.2.1 schema with explicit WORK spatial relations between sibling characters/lines and RHYTHM temporal relations between sibling characters/lines. The semantic validator checks IDs, endpoint scope/type/order, concept domain/scope/status, units/reference frames and provenance. The composer accepts explicit relation inputs only; the PDF renderer displays relation records. Three Li Bai 《静夜思》 scenarios were copied to a v1.2.1 active directory without inventing relations. Scenario/PDF tests and CI references were updated.

Layer-2 archive paths:
- `notation_instance/legacy/shu_dao_score/`
- `notation_instance/legacy/cwsr_v1_2_0_scenarios/`
- `notation_instance/legacy/obsolete_score_drafts/`
- `notation_instance/legacy/exemplar_scores_draft_v0.1.0/`

The v1.2.0 score schema was moved to `notation_system/schemas/legacy/`. The active Layer-2 instance examples are the v1.2.1 Li Bai scenarios; reusable `performance_scenarios/` remains active. The legacy README records why each archive was moved. Taxonomy relation concepts remain PROPOSED and require normal evidence/review; no expert approval is implied. `master` remains untouched.

Detailed record: `layer1_intelligence/docs/cwsr_v12_1_implementation_and_layer2_legacy_consolidation_2026-12-22.md`. GitHub Actions verification is pending; do not report success until completed.


## Hierarchical knowledge-analysis authoring for CWSR instances — 2026-12-22

The user identified that the current instance scores are too simple. Authoring must not merely fill isolated fields or record local facts. It must call domain-knowledge analysis at each level of the artwork hierarchy:

**Whole artwork → Page → Line → Character → Stroke (optional)**

Required analysis operations:
- Whole-artwork analysis authors the whole-artwork part.
- Page analysis is performed for every page and authors that page's part in whole-work context.
- Line analysis is performed for every line and authors that line's part in page/work context.
- Character analysis is performed for every character occurrence and authors that character's part in line/page/work context.
- Stroke analysis is optional and is performed for selected strokes/characters when required by the task, source evidence, or realization fidelity.

Crucially, each level's analysis must consider all three coordinated CWSR domains—not only local WORK facts:
- **WORK:** written content and structure, script, composition/layout, and applicable stroke/character/line/page organization.
- **RHYTHM:** grouping, continuity, pace, duration, pauses, transitions, emphasis, and applicable temporal relations.
- **PERFORMANCE:** brush actions/gestures, movement quality, pressure/energy, expressive emphasis, transitions, and performance instructions.

Lower-level analyses must use enclosing context and contribute back to it. Page analysis relates to whole-work composition; line analysis to page/work organization; character analysis to line/page/work structure and expression; optional stroke analysis to the character's structure and execution. The authoring system must distinguish inherited context/constraints, local analysis, explicit cross-level relations, and derived observations. It must not copy parent descriptions mechanically into children.

Proposed process: establish source/provenance and evidence limits; analyze the whole work; analyze each page, line, and character in context; optionally analyze strokes; reconcile cross-level relations and contradictions; validate the coordinated domain content; preserve evidence, provenance, uncertainty, and status. Use top-down contextual analysis plus bottom-up consistency checks. Do not invent historical brushwork, stroke geometry, timing, or performance details.

This is an authoring-depth requirement layered on the v1.2.1 direction, not a claim that the current schema already supports every dimension. Next step is to audit v1.2.1 schema, composer, validator, PDF renderer, and tests against this hierarchy and the three domains. Do not bump the schema version or claim implementation completion until that audit determines the smallest justified change.

Detailed design record: `layer1_intelligence/docs/cwsr_hierarchical_knowledge_analysis_authoring_2026-12-22.md`.

No code/schema/test implementation is claimed by this discussion. Active branch: `research/three-layer-agi`; `master` remains untouched.


## CWSR v1.2.1 hierarchical knowledge-analysis audit and authoring support — 2026-12-22

The user approved auditing and improving the authoring pipeline so each whole artwork, page, line, character, and optional stroke receives contextual knowledge analysis across WORK, RHYTHM, and PERFORMANCE.

Audit conclusion: the v1.2.1 schema already provides the three domain containers and scope information/evidence fields at whole-work, page, line, character, and stroke levels. The main deficiency was the composer: it primarily generated a shallow text hierarchy and a limited glyph-candidate report, without orchestrating per-scope analysis. A schema version bump was therefore not made.

Implemented:
- Added `layer1_intelligence/notation_authoring/hierarchical_knowledge_analysis.py`, which creates pending analysis tasks for the whole artwork, every actual page, every line, every character occurrence, and optional existing stroke occurrences.
- Each task requires WORK, RHYTHM and PERFORMANCE analysis; carries parent-context IDs; provides domain-specific guidance and score output targets; and includes Layer-1 knowledge-corpus source candidates.
- Candidate matching is not treated as proof. Tasks instruct the analyst to distinguish inherited context, local findings, cross-level relations and derived observations, and to mark unknown/unsupported/not-applicable/conflicting details instead of fabricating brushwork, geometry, timing or gestures.
- Integrated the planner into `general_cwsr_composer.py`; programmatic callers receive `coverage["analysis_plan"]`, and CLI authoring always writes an analysis sidecar (default `<score-name>.analysis.json`).
- Added `tests/test_hierarchical_knowledge_analysis.py` covering hierarchy enumeration, three-domain requirements, parent context, optional strokes, multipage task coverage and pending status.
- Corrected stale v1.2.0-active statements in `layer2_notation/notation_system/README.md`; v1.2.1 is the active target and v1.2.0 is retired.
- Detailed audit: `layer1_intelligence/docs/cwsr_v1_2_1_hierarchical_authoring_audit_2026-12-22.md`.

Important limits: this is an analysis-task planner, not a completed expert-analysis engine. Tasks remain pending until a human/AI analysis stage reviews evidence and writes supported findings into the canonical score's domain containers. The generic plain-text composer still creates one page; explicit pagination/page-layout authoring remains a follow-up. The semantic validator does not yet require completed analysis because forcing non-empty domain annotations could encourage fabricated values. CI verification is pending; do not claim tests pass until the Actions run completes.

All changes are on `research/three-layer-agi`; `master` remains untouched.


## External web knowledge discovery and continuous Layer-1 corpus growth — 2026-12-22

The user approved extending the hierarchical CWSR analysis-execution stage with a web-research fallback: when the Layer-1 project knowledge corpus has insufficient evidence for a particular task/domain/scope, the system should search the public web for relevant knowledge, qualify the evidence, and propose reusable records for the Layer-1 knowledge base so that the corpus grows over time.

The hierarchy and three-domain requirement remain unchanged: whole artwork → every page → every line → every character → optional stroke; at every scope, analyze WORK, RHYTHM and PERFORMANCE in enclosing context.

Agreed principles:
- Search local Layer-1 knowledge first; detect and describe the exact knowledge gap before web discovery.
- Search credible, domain-relevant sources, preferring institutional collections, museums, libraries, archives, universities, primary/digitized sources, peer-reviewed scholarship and reputable specialist references.
- Preserve claim-level provenance: source title/creator/institution, canonical URL and persistent IDs, publication/access dates, exact page/folio/record locator, extracted evidence, task/domain/scope relevance, language/translation, rights/license/access terms, local-file SHA-256 where applicable, review status and corroborating/conflicting sources.
- Keep discovered, extracted-unreviewed, reviewed, verified, conflicting, rejected and superseded knowledge distinct. A search result, snippet, candidate match or AI summary is not verified knowledge.
- Do not automatically promote web findings into verified Layer-1 knowledge. Add them as reviewable candidate records; apply explicit review/verification policy.
- Publicly viewable does not mean reusable. Verify item-level rights before downloading or committing images/scans/text. If reuse is not permitted, retain metadata, links and permitted concise evidence notes rather than protected files.
- Separate general script/stroke knowledge from claims about a particular historical work; distinguish direct visual observation, scholarly interpretation and inference.
- Never invent historical brushwork, pressure, speed, timing, trajectory, geometry or gestures. If evidence remains inadequate after search, preserve unknown/unsupported/conflicting status.
- Layer 1 handles retrieval, gap detection, web research, extraction, review, corpus curation and score authoring; Layer 2 holds traceable canonical notation instances; Layer 3 performs interpretation/realization and must label reconstructions as such rather than historical fact.

Proposed task flow: pending → local retrieval → gap detected → web discovery → evidence extracted → review required → analysis → validation → completed, with holding states such as unknown after search, conflicting evidence, blocked by rights and needs human review. Exact status/schema placement must be checked against v1.2.1 before any version bump.

Implementation sequence: audit/reuse current knowledge retrieval and verified-only mechanisms; define knowledge-gap/evidence-bundle contracts; implement local-first gap detection; add targeted web discovery and corroboration; extract provenance/rights-aware claims; add review/curation transitions; integrate qualified evidence into the hierarchical analysis executor; test no-evidence, weak/conflicting sources, rights restrictions, unknown-after-search and unsupported-performance safeguards; then expose evidence completeness in reports/PDF.

Detailed design record: `layer1_intelligence/docs/cwsr_web_knowledge_discovery_and_corpus_growth_2026-12-22.md`.

This is an approved design direction, not a claim that web discovery, automatic ingestion, review promotion or completed hierarchical analysis has already been implemented. Continue on `research/three-layer-agi`; `master` remains untouched.


## Local-first web knowledge discovery implementation — 2026-12-23

The user approved implementing the previously recorded web-research fallback and continuous Layer-1 knowledge-growth workflow.

Implemented on `research/three-layer-agi`:
- Added `layer1_intelligence/knowledge/knowledge_discovery.py` with reviewed-knowledge coverage assessment, task/domain-specific query generation, an injected web-search provider contract, candidate normalization, claim-level review records, corroboration requirements for verified claims, rights safeguards, and explicit unresolved-gap states.
- Local coverage counts only records marked reviewed/verified and matching the task domain and scope. Unreviewed planner candidates do not count as sufficient knowledge.
- Integrated coverage and web-discovery request generation into `general_cwsr_composer.py`. The composer analysis report now identifies uncovered WORK/RHYTHM/PERFORMANCE tasks and emits focused search requests for them.
- Added `tests/test_knowledge_discovery.py` covering gap detection, reviewed-vs-unreviewed evidence, query targeting, candidate provenance, URL filtering, provider errors, verification/corroboration, rights restrictions and unknown/conflicting outcomes.

The search provider is intentionally injected rather than tied to one vendor or API. Search results remain unreviewed candidates; snippets are not evidence claims. The module does not automatically download copyrighted material or promote records to trusted knowledge. Actual web retrieval, source-page inspection, evidence extraction, human review, and corpus curation remain distinct next steps. GitHub Actions verification is pending; do not claim tests pass until the workflow finishes.

All changes remain on `research/three-layer-agi`; `master` remains untouched.


## Web provider execution and CI follow-up — 2026-12-23

Continued implementation by reusing the existing Layer-1 Brave Search adapter and safe HTTP document reader. Added `execute_web_discovery()` to bridge CWSR task/domain search requests into the existing provider interfaces. Composer CLI now supports opt-in `--web-search` and bounded `--web-read-limit`; live Brave Search requires `BRAVE_SEARCH_API_KEY`. The existing public URL/redirect safety checks, timeout and byte limits remain in force.

Identical scope/domain/query requests are grouped and retain all target task IDs. Scope summaries (including character glyphs and line text) are included in targeted searches. Retrieved pages are recorded as `retrieved_unreviewed` excerpts; no facts are synthesized or verified, no sources are automatically promoted, and no files are downloaded.

Added tests for query grouping and injected provider/reader execution. In the previous full CI run, all eight initial discovery tests and all six hierarchical planner tests passed; three older tests failed because they referenced the pre-archive migration fixture path. The fixture exists at `layer2_notation/notation_instance/legacy/obsolete_score_drafts/`, so both affected test files have been corrected. Fresh CI verification remains pending.

All changes remain on `research/three-layer-agi`; `master` remains untouched.



## Continued implementation and first external knowledge expansion — 2026-12-23

The user said "continue" after the first local-first web discovery implementation. Continued on `research/three-layer-agi`; `master` remains untouched.

### Web execution bridge

- Reused existing Layer-1 `BraveWebSearch` and `HttpDocumentReader` adapters from `layer1_intelligence/notation_system_develop/source_adapters.py`.
- Added `execute_web_discovery()` to connect grouped CWSR search requests to the existing provider and reader.
- Added opt-in composer CLI flags `--web-search` and `--web-read-limit`; live Brave API access requires `BRAVE_SEARCH_API_KEY`.
- Query grouping preserves all target task IDs and includes scope content such as a character glyph or line text.
- Page retrieval is bounded by the existing safe HTTP reader and records only a 20-word preview, word count and SHA-256; no long page text or images are copied.
- Search candidates and retrieved text remain unreviewed. No claims are generated, verified or promoted automatically.

### Coverage precision

Added `coverage_level=framework_only` handling. General calligraphy theory remains available as context but cannot close a specific task/domain gap. Task evidence must be scoped to the actual target node. This avoids using general brush technique or rhythm descriptions as proof of a particular historical stroke's execution.

### First curated research set

Inspected and registered:
- Smithsonian National Museum of Asian Art / Freer Gallery object F1976.26 for the Duobao Pagoda Stele.
- National Palace Museum Taipei record 33063 for a separate Ming rubbing and inscription transcription.
- The Metropolitan Museum of Art's Dawn Delbanco essay on Chinese calligraphy.
- Columbia University's Asia for Educators calligraphy teaching material.

Added records to `layer1_intelligence/knowledge/sources/calligraphy/source_registry/sources.json` and `external_research/yan_zhenqing_duobao_pagoda_foundation_2026-12-23.json`. Object-specific records and general framework records have different scope and coverage status. No claims are made about undocumented historical pressure, angle, speed, timing or gestures.

### Tests and CI

Added tests for grouped queries, injected web provider/reader execution, compact retrieved previews, framework-only coverage semantics, and loading the curated evidence file. Corrected two stale test paths that still pointed to the former `notation_instance/instances/` location for a v1.0.0 migration draft now archived under `notation_instance/legacy/obsolete_score_drafts/`.

GitHub Actions run #1126 is associated with commit `ea3bba56bfbe971cb5b5741538dd72b10fc53ccb`; later documentation commit(s) may start a newer run. Do not claim the full suite passes until the latest run for the final branch head completes. Previous run #1111 failed because of the stale fixture paths; all eight earlier knowledge-discovery tests and six hierarchical planner tests passed in that run.

The composer still needs a claim-extraction/reasoning review stage and a controlled knowledge-promotion workflow. Web search and page retrieval are now wired, but API credentials must be configured by the repository owner to run live Brave searches.

### Query batching refinement — 2026-12-23

Search generation now batches related gaps by hierarchy scope and CWSR domain. It aggregates distinct line/character summaries into a single query and retains all target task IDs. This avoids issuing a separate external request for each character while preserving evidence-to-task traceability. Tests cover multiple glyphs in one grouped query.

### Evidence completeness and branch-safety check — 2026-12-23

Added an explicit `coverage_complete` gate. Reviewed evidence with `coverage_complete=false` is retained as partial evidence and cannot close a task/domain gap; framework-only records remain context. The initial Smithsonian and National Palace Museum records are marked partial, since object metadata alone does not complete whole-artwork WORK analysis.

The external research JSON is stored on `research/three-layer-agi`. Verified the `master` ref remains at baseline SHA `d1e8c283ad1093292acd5e8233282d528b81b682`; all intended project changes are on the research branch.
