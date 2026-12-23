Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Taxonomy-Mapping Recommendation, Evidence Ranking and Multi-Stage Review

**Date:** 2026-12-23  
**Repository:** `yvsoucom/Calligraphy`  
**Branch:** `research/three-layer-agi`  
**Status:** Approved development specification; implementation pending.

## 1. Objective

The general CWSR composer should select the strongest applicable, accepted knowledge for an instance while preserving evidence provenance and uncertainty. The next development milestone is the taxonomy-mapping recommendation and review stage, followed by unit and end-to-end integration regression tests.

## 2. Evidence ranking is claim-specific

Rank sources from higher to lower trust only within the authority scope relevant to the particular claim. Do not assign a universal trust score to an institution or person. A museum catalogue may be authoritative for object identity and provenance but not for exact brush pressure or stroke timing. A calligrapher may be authoritative about their own documented teaching method but not automatically about historical practice.

Ranking dimensions should include:

- verified source identity and registry status;
- source category and demonstrated authority for the claim's subject;
- directness and exactness of the evidence passage;
- completeness of provenance and stable evidence locator;
- independent corroboration (not repeated copies of one source);
- applicability to the script, style, artist, period, work and target scope;
- currency where the claim is time-sensitive;
- rights/licensing status, tracked separately from factual reliability.

High rank prioritizes evidence; it does not establish that the evidence entails the claim. Lower-ranked sources remain available as corroboration and counter-evidence. Conflicts must be preserved.

## 3. Multi-stage review

1. Discover Layer-1 accepted knowledge and fill gaps with external research when necessary.
2. Rank candidate evidence within its claim-specific authority scope.
3. Retrieve taxonomy concepts only for the exact CWSR domain and scope.
4. Recommend one or more canonical mappings, including alternatives and a valid no-mapping outcome.
5. Audit source identity, URI, exact quotation/location, authority, direct support and limitations.
6. Audit independence, corroboration, contradiction and differences in scope, terminology, period, method or epistemic status.
7. Audit applicability and granularity. Never invent stroke subtypes, historical brush actions, geometry, pressure, speed or timing.
8. Record an agent decision: accepted, rejected, revision_requested or deferred. Escalate ambiguous, disputed, high-impact or low-confidence cases to a human when needed.
9. Keep taxonomy acceptance explicit and separate from source ranking and agent recommendation.
10. Select applicable accepted findings for the Layer-2 instance and run CWSR v1.2.1 schema and semantic validation.

## 4. Audit trail

Persist finding/target IDs, domain/scope, candidates and alternatives, source references, exact evidence locations, claim-specific source trust, authority scope, independence group, semantic mapping assessment, entailment assessment, contradiction/applicability/granularity checks, limitations, reviewer/agent identity, decision, timestamps and explicit acceptance events. Prefer append-only events or versioned records.

## 5. Layer boundaries

- **Layer 1:** evidence discovery, ranking, knowledge review, taxonomy recommendations, audits, and accepted reusable knowledge.
- **Layer 2:** canonical taxonomy/schema and the generated notation-instance score, including provenance to accepted findings/mappings.
- **Layer 3:** execution of the selected Layer-2 instance; no silent notation substitution or unsupported historical inference.

The generic composer remains scenario-independent and pinned to CWSR v1.2.1. Do not add Li Bai-specific scenario logic to the general mapping/review pipeline.

## 6. Implementation and regression sequence

1. Extend the existing taxonomy mapping stage and integrate it with the trusted-source registry and claim-level review lifecycle.
2. Make the composer select the highest-ranked *applicable accepted* findings, not merely the highest-ranked sources.
3. Unit-test ranking, authority mismatch, evidence quotation/entailment, source independence, contradiction, applicability/granularity, explicit acceptance and fail-closed behavior.
4. Add end-to-end tests for source discovery/review → taxonomy recommendation/audit → explicit acceptance → accepted knowledge selection → CWSR v1.2.1 instance generation → schema and semantic validation.
5. Include negative tests where a highly ranked source does not support a claim, evidence conflicts, or no taxonomy mapping is justified.

No implementation completion is claimed in this specification. The preceding baseline CI run `51266884086` passed on the branch before this task. Keep `master` untouched.
