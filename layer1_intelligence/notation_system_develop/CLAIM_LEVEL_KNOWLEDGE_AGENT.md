Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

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

## Source trust and autonomous claim review

The primary reviewer is an autonomous evidence-review agent. Human review is an optional escalation path for ambiguous, disputed, high-impact or low-confidence cases; it is not a universal prerequisite for corpus acceptance.

Source trust is assessed **for each claim and within the source's demonstrated area of authority**, not assigned as a universal reputation score. Candidate source categories include:
- government archives and cultural-heritage institutions;
- universities and academic research units;
- peer-reviewed journals and scholarly publishers;
- museums, libraries and cataloguing institutions;
- recognized scholars and subject-matter experts;
- established calligraphers, teachers and practitioners;
- general websites, social media and unknown sources.

A famous institution is not automatically authoritative on every question. A museum collection record may be authoritative for object identity and provenance; a university study may be relevant to historical interpretation; a practitioner may be authoritative about their own documented method or teaching. The reviewer must explain why the source is qualified for the specific claim.

Every cited source receives a claim-specific `SourceTrustAssessment`: category, trust level, authority scope, rationale, verification basis, identity verification and (where possible) an independence group. A domain name or institutional label alone is not proof of identity, expertise, peer review or factual correctness. Preserve the source URL and exact passage so assessments can be audited. The autonomous reviewer also receives the inspected source pages, verifies that every evidence URI matches the inspected source and checks that the quoted passage can be located in the retrieved text (allowing whitespace normalization) before making a decision.

The initial deterministic acceptance gate is deliberately conservative:
- one verified high-trust source may support agent acceptance when it is directly authoritative for the claim's narrow scope;
- alternatively, at least two independent medium-trust source groups may corroborate a claim;
- low-trust or unverified sources alone cannot trigger automatic acceptance;
- the agent must assess every cited source, explain its decision and retain uncertainty/limitations.

These are minimum gates, not guarantees of truth. The agent must also check whether the exact passage entails the claim, whether the source is primary or secondary, whether the claim exceeds the source's scope, whether contrary evidence exists, and whether the sources are genuinely independent. A source may be highly reliable for one fact and irrelevant for another.

## Claim lifecycle

`DISCOVERED SOURCE → INSPECTED SOURCE → PENDING CLAIM → AGENT EVIDENCE REVIEW → AGENT DECISION → ACCEPTED LAYER-1 KNOWLEDGE`

Agent decisions are:
- `accepted`
- `rejected`
- `revision_requested`
- `deferred`

Human review may be requested as an escalation or audit step. It is not required for every claim. Accepted claims record reviewer identity, review method (agent or human), rationale, source-trust assessments and acceptance timestamp. Only explicitly accepted claims can be promoted into the reusable Layer-1 corpus. Review and corpus stores are append-only JSONL event/record streams; corrections should create new review events or superseding claim versions rather than erase history.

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


## Reusable Trusted Source Registry

The reusable source identity registry is implemented in `trusted_source_registry.py`. It is separate from claim-specific `SourceTrustAssessment` records:

- A registry profile records a stable source key, display identity, source category, explicitly verified official URLs/domains, expertise, bounded authority scopes, verification evidence, an independence group, identity-verification state, verification date, next review date and profile version.
- Profiles are stored as append-only JSONL events. A changed profile must use a higher version; prior versions remain available through the history API.
- Resolution matches only an explicitly registered official host or exact official URL. It does not infer trust from a domain suffix, search ranking, fame or institutional-sounding name. Ambiguous matches are not treated as verified.
- Profiles can be provisional, verified or retired. A verified profile becomes stale after its review-due date and must be reverified before it can support the high-trust identity gate.
- The registry establishes identity and documented institutional/expert context. The autonomous reviewer must still determine whether the source's actual authority scope, evidence and content support the specific claim. An institution's general reputation never grants blanket authority.
- When a registry is configured, a high-trust assessment can pass the deterministic identity gate only when the cited source resolves to a current verified registry profile. Two independent medium-trust source groups remain an alternative, subject to the reviewer checking genuine independence and claim-specific relevance.
- Registry trust does not imply copyright permission. Reuse rights and licensing remain separate metadata and decisions.

The default registry path used by `NotationSystemAgent` is `layer1_intelligence/notation_system_develop/research_data/trusted_sources.jsonl`. The registry is empty until profiles are explicitly verified and recorded; no institutions or experts are pre-certified by name.

Tests are present in `tests/test_trusted_source_registry.py` for official-domain resolution, stale profiles, append-only version history, high-trust review integration and the unregistered-source gate. They have not yet been executed in this environment.


Registry safeguard: the reviewer’s source category must agree with the category in the matched registry profile. A mismatch invalidates the registry identity match for the high-trust gate. The profile category is validated against the supported source-category vocabulary.


## Automated trusted-source discovery and profile verification

`trusted_source_discovery.py` adds an evidence-led discovery workflow, exposed through the `source-profile` task in `NotationSystemAgent`.

- Given a candidate name, category, expertise and proposed bounded authority scopes, the agent generates focused queries for official identity pages, publication records and category-specific evidence. Explicit queries may override these defaults.
- Configured search providers return discovery leads only. The agent reads candidate pages through the bounded public document reader; snippets are never accepted as verification evidence.
- An injected `TrustedSourceVerificationBackend` assesses the inspected pages and proposes a profile with role-labelled evidence: identity, official domain, publication, expertise and authority scope.
- Every evidence excerpt must match the text actually retrieved for that source ID and URI. Identity/domain evidence must come from the declared official host. A profile marked verified requires all four core evidence roles (identity, official domain, publication and authority scope) and corroboration across at least two distinct hosts.
- Only a proposal that passes those deterministic checks can be written as a verified registry profile. Provisional/deferred/rejected proposals are recorded in a separate append-only proposal queue and do not enter the trusted registry.
- Re-verification creates a higher profile version and a new review-due date. A verified result is an evidence-qualified agent assessment, not cryptographic proof or a guarantee that every future claim is true.

Use `AgentRequest(task="source-profile", trusted_source_candidate={...}, use_web=True)` with an injected `trusted_source_verification_backend`. `trusted_source_candidate` requires `display_name`, `category`, `expertise` and `authority_scopes`; discovery queries are generated automatically unless explicitly supplied. The default proposal queue is `research_data/trusted_source_proposals.jsonl`.

Tests are added in `tests/test_trusted_source_discovery.py` for automatic query generation, verified registration, provisional non-promotion, exact excerpt matching, required evidence roles and cross-host corroboration. They have not yet been executed.


## Configurable reasoning backend for trusted-source profiles

`openai_compatible_source_verifier.py` provides a concrete adapter for an OpenAI-compatible Chat Completions endpoint. It is automatically loaded by `NotationSystemAgent` when `CALLIGRAPHY_VERIFIER_API_KEY` (or `OPENAI_API_KEY`) and `CALLIGRAPHY_VERIFIER_MODEL` (or `OPENAI_MODEL`) are present. `CALLIGRAPHY_VERIFIER_BASE_URL` and `CALLIGRAPHY_VERIFIER_TIMEOUT` are optional. Live web discovery additionally requires the existing `BRAVE_SEARCH_API_KEY` configuration and `use_web=True`.

The adapter returns only a proposed JSON profile. The discovery workflow remains responsible for deterministic validation of inspected source IDs, exact metadata, verbatim excerpts, declared official hosts, required evidence roles and cross-host evidence. A model cannot promote a profile by itself. The adapter sends inspected page text to the configured API endpoint; operators must review provider data-handling terms and ensure they are permitted to submit the source material. Credentials must be supplied through runtime environment/secrets and never committed.

Automated tests cover environment loading, payload construction and JSON response parsing using a mocked transport. This does not constitute a live API test or an institutional verification. No production credentials are stored in the repository.
