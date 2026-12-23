Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# CWSR Hierarchical Analysis: External Knowledge Discovery and Corpus Growth

**Date:** 2026-12-22  
**Repository:** `yvsoucom/Calligraphy`  
**Branch:** `research/three-layer-agi`  
**Status:** Approved design direction; implementation not yet claimed.

## 1. User decision

The user approved extending the hierarchical CWSR analysis-execution stage so that it does not stop when the Layer-1 project knowledge corpus lacks sufficient evidence. The analysis process may search the public web for relevant knowledge, use credible findings in its analysis when properly qualified, and continuously expand the reusable Layer-1 knowledge base.

The target hierarchy remains:

**Whole artwork → every Page → every Line → every Character → optional Stroke**

At every scope, analyze all three coordinated CWSR domains:

- **WORK:** written artifact, script, structure, composition/layout, and stroke/character/line/page organization.
- **RHYTHM:** grouping, continuity, pace, duration, pauses, transitions, emphasis, and temporal relations.
- **PERFORMANCE:** brush actions/gestures, movement quality, pressure/energy, expressive emphasis, transitions, and performance instructions.

Lower-level analysis must inherit and test enclosing context, contribute local findings upward, and support cross-level consistency checks.

## 2. Knowledge discovery fallback

For each pending analysis task and each required domain:

1. Search the Layer-1 project corpus first.
2. Assess whether the retrieved evidence is sufficient for the exact work, calligrapher, script, period, page/glyph, and analysis claim.
3. If evidence is absent, weak, ambiguous, or contradictory, create a targeted web-research request from the task context and the specific knowledge gap.
4. Search authoritative and domain-relevant sources. Prefer, where applicable:
   - museum, library, archive, university, and cultural-heritage collection records;
   - digitized primary sources, inscriptions, rubbings, catalogues, scholarly editions, and institutional object records;
   - peer-reviewed scholarship and books from reputable academic publishers;
   - recognized calligraphy education/reference works for general technique and taxonomy;
   - specialist sources for historical terminology and performance practice.
5. Compare multiple sources when the claim is important, disputed, or not directly observable in a primary source.
6. Extract only claims supported by the retrieved material. Preserve source-specific wording/meaning and distinguish direct observation, scholarly interpretation, general domain knowledge, and inference.
7. Return the evidence bundle to the analysis task. The analysis stage may author supported findings, or explicitly mark the field unknown/unsupported/conflicting.
8. Propose reusable knowledge records for the Layer-1 corpus, so future tasks can retrieve the accumulated knowledge without repeating the same research.

Web search is a fallback and a corpus-growth mechanism, not permission to fill every empty field. If no adequate evidence is found, preserve the uncertainty.

## 3. Evidence status and trust boundaries

Do not treat a search result, snippet, candidate match, or AI-generated summary as verified knowledge. Keep these states distinct, for example:

- `discovered`: source/result found; not yet assessed.
- `extracted_unreviewed`: a candidate claim and evidence passage were extracted; not yet reviewed.
- `reviewed`: a reviewer assessed relevance, interpretation, and provenance.
- `verified`: evidence meets the project's defined verification criteria.
- `conflicting`: credible sources disagree or the evidence is internally inconsistent.
- `rejected`: source or claim is unsuitable, irrelevant, unreliable, or rights-incompatible.
- `superseded`: retained for audit history but replaced by better evidence.

Only records meeting the applicable verification policy should be treated as verified corpus knowledge. Analysis tasks may use unreviewed external candidates only with explicit qualification and must not silently upgrade their status.

## 4. Provenance and rights metadata

Every external source and extracted claim should retain enough metadata for independent checking and lawful reuse, including when available:

- stable source/record ID;
- title, creator/author, institution/publisher, and source type;
- canonical URL and any persistent identifier (DOI, catalogue ID, IIIF manifest/object ID);
- publication/creation date and access/retrieval date;
- relevant page, folio, image region, catalogue field, section, or quotation locator;
- concise extracted claim/evidence passage and the task/domain/scope it supports;
- source language and translation method where relevant;
- rights statement, license, access terms, and reuse restrictions;
- content checksum (e.g. SHA-256) for locally preserved files, where applicable;
- reviewer, review date, confidence/limitations, and links to corroborating or conflicting sources.

A public webpage is not automatically public domain or reusable. Do not download or commit protected images, scans, book chapters, or other copyrighted material merely because they are viewable online. Store links, metadata, short evidence notes, and permitted excerpts when reuse rights do not allow local copies. For images or digitized objects, verify the institution's item-level rights statement and the exact asset's terms before acquisition.

The existing Layer-1 canonical corpus convention remains relevant: organize by calligrapher/work or reusable subject taxonomy, and preserve source URLs, institutions, rights, retrieval dates, and hashes where applicable.

## 5. Avoiding false knowledge and overgeneralization

The discovery and analysis stages must distinguish:

- a general rule about a script or stroke category from a claim about one specific historical work;
- a modern teaching explanation from historical evidence;
- an observed visual feature from an inferred brush action;
- a calligrapher's documented practice from an assumed gesture;
- a source's interpretation from a directly observable feature;
- a plausible reconstruction from a verified historical fact.

For example, a scanned stele may support observations about visible character form and layout, but it does not necessarily reveal the original live brush pressure, speed, or movement. Those performance details must remain unknown or be labeled as a reconstruction unless independent evidence supports them.

Do not infer historical timing, pressure, trajectory, stroke geometry, or gestures from appearance alone. Layer 3 may later generate a plausible realization, but it must label that as an implementation/reconstruction rather than historical evidence.

## 6. Proposed architecture

Keep responsibilities separated:

- **Layer 1 — knowledge engineering and authoring:** local retrieval, gap detection, web-research orchestration, source/claim extraction, review status, corpus curation, hierarchical analysis, and score authoring.
- **Layer 2 — notation system and instances:** CWSR specifications and canonical WORK/RHYTHM/PERFORMANCE notation instances. External research findings enter the score only as traceable evidence-backed annotations, not as unstructured copied webpages.
- **Layer 3 — interpretation and realization:** interpreters, engines, geometry, trajectories, and rendered outputs. It must not convert speculative reconstruction into historical fact.

The analysis planner should expose a structured knowledge gap per task/domain. A discovery component should return source candidates and claim/evidence records. A review/curation component should promote or reject records under explicit policy. The analysis executor should consume both local corpus records and qualified discovery evidence, then write only supported findings into the canonical score.

Keep the existing task planner's pending status meaningful: planning, searching, extracting, reviewing, analyzing, and validating are separate workflow states. A task is not complete merely because web search returned results.

## 7. Suggested workflow states

A task may move through states such as:

`pending` → `local_retrieval` → `gap_detected` → `web_discovery` → `evidence_extracted` → `review_required` → `analysis` → `validation` → `completed`

Alternative terminal/holding states should include `unknown_after_search`, `conflicting_evidence`, `blocked_by_rights`, and `needs_human_review`.

The exact enum and schema placement should be designed against the existing v1.2.1 score schema and sidecar before implementation. Do not introduce a schema version bump without demonstrating that the existing structures cannot represent the required traceability.

## 8. Implementation sequence

1. Audit existing Layer-1 knowledge retrieval, extraction, provenance, and verified-only retrieval so the new discovery path reuses rather than duplicates them.
2. Define a knowledge-gap/evidence-bundle contract for each hierarchical task and each CWSR domain.
3. Implement local-first retrieval and explicit gap detection.
4. Add targeted web discovery with source ranking and multi-source corroboration rules.
5. Extract claim-level evidence with full provenance and rights metadata.
6. Add review/curation and status transitions; never auto-promote search output to verified.
7. Integrate qualified evidence into the hierarchical analysis executor and canonical score output.
8. Add tests for no-local-evidence fallback, weak/contradictory sources, provenance completeness, rights restrictions, unknown-after-search, and prevention of unsupported historical-performance claims.
9. Update PDF/coverage reporting to show evidence status and research gaps without presenting pending/unreviewed candidates as facts.

## 9. Boundaries and current status

This document records the approved design direction. It does **not** claim that web discovery, automatic corpus ingestion, review promotion, or completed hierarchical analysis has already been implemented.

Continue on `research/three-layer-agi`; keep `master` untouched. The canonical score JSON remains authoritative; research plans and discovery/evidence workflow records are supporting artifacts until findings are reviewed and written into the score with provenance.

## Implementation update — 2026-12-23

Implemented the first local-first discovery and provenance workflow:

- Added `layer1_intelligence/knowledge/knowledge_discovery.py`.
- Added domain/scope-level local coverage assessment. Only records explicitly marked `reviewed` or `verified` with matching WORK/RHYTHM/PERFORMANCE domain and scope count as coverage. Existing planner source candidates remain leads and do not suppress web research.
- Added targeted search-query generation for every uncovered task/domain, carrying task, scope, node and domain identity.
- Added an injected search-provider interface. Search results are normalized into candidate records with URL, title, creator/institution, persistent identifier, publication/access dates, locator, language, query/snippet, rights/license fields and explicit unreviewed/unverified status. The module intentionally does not hard-code a web API or credentials.
- Added claim-level review attachment, corroboration checks for verified claims, rights-block safeguards, and unresolved states for unknown-after-search, conflicting evidence, rights restrictions and unavailable search.
- Added a Layer-1 reviewed-record loader and integrated coverage plus web-discovery requests into the general CWSR composer analysis report.
- Added `tests/test_knowledge_discovery.py` for local coverage, domain-specific queries, candidate status, URL filtering, provider errors, corroboration, rights and unresolved-gap handling.

Important boundary: the composer currently generates research requests; a runtime search provider must execute them and return candidate metadata. Candidate collection is not equivalent to source reading, claim extraction, human review, or corpus promotion. No automatic promotion of search results is enabled. The current tests have been added but must be confirmed by GitHub Actions before claiming they pass.

## Web execution bridge — 2026-12-23

The composer can now optionally execute the targeted requests through the repository's existing Layer-1 web infrastructure:

- Reuses `layer1_intelligence/notation_system_develop/source_adapters.py` (`BraveWebSearch` and `HttpDocumentReader`) rather than introducing a second provider stack.
- `execute_web_discovery()` connects grouped domain/scope queries to the configured provider, normalizes the results, and retrieves a bounded number of public HTML/plain-text pages.
- Search requests for identical scope/domain/query contexts are grouped while retaining all target task IDs. Character and line summaries are included in query context when available.
- Search and page retrieval remain separate from evidence interpretation. Retrieved excerpts are explicitly marked `retrieved_unreviewed`; no claims are synthesized, no source is promoted, and no source files are downloaded.
- The composer exposes opt-in CLI flags: `--web-search` and `--web-read-limit`. Live Brave search requires `BRAVE_SEARCH_API_KEY`; without it, the sidecar records provider errors rather than pretending discovery succeeded.
- The existing HTTP reader's public-URL validation, redirect validation, timeout and byte limits are reused.

Example (from repository root):

```bash
export BRAVE_SEARCH_API_KEY="..."
python -m layer1_intelligence.notation_authoring.general_cwsr_composer \
  --request path/to/request.json \
  --output path/to/score.json \
  --web-search --web-read-limit 5
```

The generated analysis sidecar contains the search candidates and retrieved excerpts. These are leads for claim-level review, not accepted knowledge. A reasoning/review stage and a curated knowledge-promotion command are still required before they can cover analysis tasks.

### CI follow-up

The previous complete-suite run executed 134 tests; all eight hierarchical-knowledge and initial discovery tests passed, but three older tests errored because their expected v1.0.0 migration-draft path still pointed to `notation_instance/instances/`. The migration draft had already been archived under `notation_instance/legacy/obsolete_score_drafts/`. Both test files have now been updated to the actual archived path. A fresh workflow run is required to confirm the correction and the new web-execution tests.

## First curated external research set — 2026-12-23

Inspected and registered four institutional/university sources:

- Smithsonian National Museum of Asian Art, Freer Gallery of Art, object F1976.26: identifies Yan Zhenqing's Duobao Pagoda Stele, inscription dated 752, and the museum object as a 20th-century ink-on-paper rubbing.
- National Palace Museum, Taipei, collection record 33063: separately identifies a Ming-dynasty rubbing and supplies a transcription/colophon; its page distinguishes CC0 and CC BY 4.0 image renditions and provides attribution text.
- The Metropolitan Museum of Art, Dawn Delbanco's *Chinese Calligraphy* essay (2008): provides a broad framework for the five scripts, articulated kaishu strokes, brush flexibility, speed/pressure, balance and flow/rhythm.
- Columbia University's Asia for Educators calligraphy material: provides introductory pedagogy on brush handling, pressure/lift, speed, continuous movement and basic stroke order.

Added the source entries to `source_registry/sources.json` and created:
`external_research/yan_zhenqing_duobao_pagoda_foundation_2026-12-23.json`.

The records deliberately separate exact work metadata from broad principles. Smithsonian/NPM object facts are scoped to the Duobao Pagoda whole-work node. Met/Columbia principles are marked `coverage_level=framework_only`: they provide context but do not close a specific character/stroke evidence gap. In particular, educational exercises do not establish Yan Zhenqing's historical execution, and broad rhythm theory does not provide measured durations or pauses.

The knowledge coverage algorithm now retains framework-only records as `local_context_only_ids` while leaving the task/domain gap open. This prevents general technique references from being mistaken for exact evidence about a particular stroke or historical performance.

The execution bridge stores only a 20-word preview, word count and SHA-256 of retrieved page text, rather than copying long source passages into the repository. No images were downloaded or rights status inferred beyond the exact source-page terms.

### Search batching refinement

Search requests are grouped by hierarchy scope and CWSR domain. Distinct line/character summaries are aggregated into the same targeted query, while all target task IDs are preserved. This avoids a separate network request for every character without losing traceability. The query batching tests include distinct glyph contexts.

### Coverage completeness safeguard

Reviewed evidence is not automatically treated as a complete domain analysis. A record must explicitly declare `coverage_complete=true` to close a task/domain gap. Records with `coverage_level=framework_only` remain context; task-specific records with `coverage_complete=false` are exposed as partial evidence and keep the gap open. The initial Smithsonian/National Palace Museum object facts are partial whole-work evidence, not a complete WORK analysis.
