# Claim-Level Knowledge Extraction and Review — Design and Status

**Status:** Initial claim/review primitives implemented; orchestration integration and source-location enrichment remain open.  
**Layer:** Layer 1 — `notation_system_develop`  
**Branch:** `research/three-layer-agi`

## Purpose

Convert already-retrieved source material into small, independently reviewable propositions for the three coordinated CWSR notation domains:

- **WORK:** work identity and organization, stroke/character/line/page/whole-work structure, spatial composition and structural relations.
- **RHYTHM:** intended, observed or prescribed temporal organization, including duration, pace, grouping, interval, accent, continuity, suspension and rest.
- **PERFORMANCE:** documented or prescribed actions in a writing session, including preparation, embodied movement, gesture, tool/material interaction, writing actions, transitions, expression and presentation.

The domains are peers. Claims may cross-reference one another, but a claim must have one primary domain.

## Epistemic claim classes

Do not conflate the nature of a claim with its evidence status:

1. `direct_observation` — a bounded description of what is directly visible or explicitly present in a primary source (for example, a depicted layout or a stated action). It does not automatically prove historical practice beyond that source.
2. `scholarly_interpretation` — an interpretation or argument attributed to a named scholar/source. Preserve the author's qualification and scope; do not restate it as an unqualified fact.
3. `pedagogical_principle` — an instruction, recommendation or teaching principle attributed to a teacher, manual or pedagogical source. It is not automatically a universal rule or a description of historical execution.

A source's own wording, an extractor's classification, and a reviewer’s acceptance are three separate things. Classification must not silently upgrade an interpretation or teaching recommendation into an observation.

## Evidence location requirements

Every claim must have one or more `EvidenceLocation` records containing:
- stable source ID, exact source URI and title;
- an exact quotation copied from the inspected source;
- paragraph, page, section, line range or another source-specific locator when available;
- access time and known license information;
- a locator note where the source format does not provide stable pagination.

Do not invent page numbers, paragraph indices, line numbers, quotations, bibliographic metadata or licenses. A URL alone is not an evidence location. For web sources without pagination, retain the exact quotation and a stable section/paragraph locator when the reader can substantiate it. For image, manuscript and PDF sources, record object/page/folio and image-region coordinates only when actually available.

## Claim lifecycle

`DISCOVERED SOURCE → INSPECTED SOURCE → PENDING CLAIM → HUMAN REVIEW → ACCEPTED KNOWLEDGE → VERSIONED CORPUS`

Review decisions are:
- `accepted`
- `rejected`
- `revision_requested`
- `deferred`

Extraction creates pending claims only. It never writes to the accepted corpus. Promotion is a separate operation and accepts only claims carrying an explicit accepted decision, reviewer identity and acceptance timestamp. Review and corpus stores are append-only JSONL event/record streams; corrections should create new review events or superseding claim versions rather than erase history.

## Contradiction analysis

Compare claims pairwise only after considering:
- primary domain and scope level;
- script, style/tradition, artist, historical period and geographic/cultural context;
- whether the claim describes intention, prescription, observation, interpretation or a Layer-3 realization;
- source type, date, method and evidential quality.

Candidate relation types are:
- `direct_conflict`
- `scope_difference`
- `historical_change`
- `terminology_difference`
- `methodological_difference`
- `apparent_conflict`

A difference is not automatically a contradiction. For example, a pedagogical rule for one school and an observation of a different master's work may both be valid within their scopes. Contradiction detection proposes relations; a reviewer determines whether the conflict is real, scoped, or resolved. Never collapse competing claims into one consensus statement without preserving the alternatives and their evidence.

## Layer-1 corpus boundaries

Accepted claims become reusable evidence-backed knowledge in Layer 1. They do not automatically become Layer-2 notation definitions or score content. A separate notation-change proposal and validation/adoption workflow is required before a claim changes canonical notation semantics. Layer 3 geometry, trajectories, pressure and physical brush realization remain separate and cannot be backfilled as historical evidence.

## Initial implementation

Implemented in `claim_knowledge.py`:
- typed `EvidenceLocation`, `KnowledgeClaim` and `ClaimRelation` records;
- controlled WORK/RHYTHM/PERFORMANCE domains and the three epistemic claim classes;
- a backend-injected `ClaimLevelKnowledgeAgent` that validates evidence-linked candidates;
- append-only `ClaimReviewQueue` submission and review events;
- `AcceptedKnowledgeCorpus` with an accepted-only promotion gate;
- optional contradiction comparison through an injected comparator; no keyword-overlap heuristic pretends to establish contradiction.

Tests are added in `tests/test_claim_knowledge.py` for evidence requirements, pending status, domain constraints and the review/promotion gate.

## Current orchestration integration

The claim agent is wired into `NotationResearchAgent` and exposed through `NotationSystemAgent`. A single synthesis response supplies claim candidates; the candidates are validated against source IDs inspected during that run and submitted to the configured JSONL review queue. The default synthesizer still returns no claims, so no factual claims are fabricated without a reasoning backend. Integration tests are added in `tests/test_claim_research_integration.py`.

## Open implementation work

1. Improve document readers to preserve page/paragraph/section boundaries and expose stable locators; PDF, IIIF/image and OCR readers need format-specific provenance.
2. Add a persistent contradiction queue and reviewer resolution workflow; the current comparator is an injected primitive, not yet connected to the research-run UI.
3. Add claim revision/supersession and duplicate-claim handling without destroying provenance.
4. Define the canonical accepted-corpus schema, indexing/retrieval API and migration path from existing evidence JSONL records.
5. Run the new and existing tests in a repository checkout/CI. Adding tests is not evidence that they have passed.
6. Add review UX and controlled promotion into the reusable Layer-1 knowledge store.

## Safeguards

- Search snippets are discovery leads, not claim evidence.
- A source page is evidence for what that page says or depicts, not automatically for universal calligraphy practice.
- Static images do not establish exact pressure, speed, brush angle, pen lifts or historical movement.
- Style-level evidence does not prove character-specific stroke order.
- Preserve conflicting interpretations and uncertainty.
- Unknown remains unknown; no unsupported claim is generated when no reasoning backend is configured.
- Record rights and license separately from factual reliability. Access does not imply permission to redistribute source images or full text.
