# Notation System Development

This package is the research, design, comparison, validation, optimization, and evolution center for the notation language. It should behave like a persistent research team: accept a question, discover sources, examine evidence, compare alternatives, propose changes, and track implementation and validation.

## Responsibilities

- Discover relevant knowledge from institutional catalogs, books, papers, museum collections, web search providers, user-supplied files, and other configured sources.
- Record source identity, URL, publisher, access time, evidence scope, licensing notes, and provenance.
- Separate directly observed evidence from interpretation, inference, opinion, and unknowns.
- Compare competing notation concepts and identify gaps, contradictions, and unsupported assumptions.
- Develop and optimize notation vocabularies, symbols, grammar, semantics, constraints, and validation criteria.
- Review implementation code for correctness, modularity, performance, maintainability, and test coverage; create reviewable code-improvement proposals.
- Preserve research questions, evidence, decisions, rejected alternatives, proposals, versions, and validation results.

## Research workflow

1. **Question** — formulate a concrete research or engineering question.
2. **Discover** — query multiple source providers, including the curated Layer-1 catalog and external web/search providers.
3. **Inspect** — retrieve and read source material; retain exact source identity and access metadata.
4. **Extract** — record bounded claims as observations, inferences, opinions, or unknowns. A source's general description must not be treated as proof of a specific character or stroke.
5. **Compare** — assess evidence across sources, scripts, historical periods, exemplars, and alternative notation designs.
6. **Propose** — create a notation change proposal or a separate code-optimization proposal, with rationale, evidence, risks, compatibility impact, and tests.
7. **Validate** — run schema, regression, cross-script, rendering, and expert-review checks as appropriate.
8. **Adopt** — only an explicitly reviewed and validated proposal may be promoted into a versioned canonical specification in Layer 2.

## Source-provider boundary

- `source_adapters.py` defines the `SearchProvider` and `DocumentReader` interfaces and includes a local JSON-catalog search adapter.
- External web search, institutional APIs, scholarly databases, local documents, and future connected services are integrated through providers implementing these interfaces.
- Network access, API credentials, licensing, rate limits, and provider-specific policies stay in adapters, not in the research core.
- Discovery is not validation. Search snippets are leads, not authoritative evidence; important claims must be checked against the source document or image.

## Initial Python interface

```python
from layer1_intelligence.notation_system_develop import discover_sources
from layer1_intelligence.notation_system_develop.source_adapters import LocalCatalogSearch

provider = LocalCatalogSearch(
    "layer1_intelligence/knowledge/catalogs/script_reference_catalog.json"
)
sources = discover_sources("Wang Xizhi running script", [provider])
for source in sources:
    print(source.title, source.uri, source.evidence_scope)
```

External providers can be added without changing the research workflow:

```python
class MyWebSearchProvider:
    def search(self, query):
        # Call a permitted search API, then return SourceRecord objects.
        ...
```

## Proposal and safety gates

- Notation changes and code changes are separate proposal types.
- Research agents may discover, analyze, draft, compare, and recommend; they must not silently rewrite the active notation standard.
- A notation proposal records its target system/version, evidence IDs, compatibility impact, and validation plan.
- Code optimization proposals record target paths, problem, expected benefit, risk, and required tests.
- `IMPLEMENTED` is not `VALIDATED`. Validation requires actual test or review results.
- Preserve the prior specification and decision history when a new version is adopted; do not overwrite historical score meaning.

## Current implementation status

- [IMPLEMENTED] Typed records for sources, evidence, notation-change proposals, and code-optimization proposals.
- [IMPLEMENTED] Provider interfaces and local catalog discovery.
- [IMPLEMENTED] De-duplicated multi-provider discovery and append-only JSONL evidence recording.
- [IMPLEMENTED] Explicit review/acceptance and implementation/validation gates.
- [IMPLEMENTED] Configurable Brave Search adapter using BRAVE_SEARCH_API_KEY; no credential is stored in the repository.
- [IMPLEMENTED] Bounded HTTP(S) HTML/plain-text reader with URL checks, redirect validation, timeouts, content-type checks, and byte limits.
- [IMPLEMENTED] Research planner, orchestration agent, evidence synthesizer interface, and notation proposal generator.
- [IMPLEMENTED] Read-only Python heuristic review and unified-diff patch drafting; no source file is changed by these tools.
- [IMPLEMENTED] CLI for local/web source search and research/evidence recording.
- [OPEN] Connect a production reasoning backend; the default synthesizer intentionally does not invent factual claims.
- [OPEN] Scholarly/museum APIs, PDF/image ingestion, OCR/transcription, and license-policy automation.
- [OPEN] Automated schema, regression, cross-script, rendering validation, and versioned notation-spec publishing.

## Web search and source reading

Set `BRAVE_SEARCH_API_KEY` in the shell environment, then run:

```bash
python -m layer1_intelligence.notation_system_develop.cli search "Wang Xizhi running script" --web
python -m layer1_intelligence.notation_system_develop.cli research "Compare running-script stroke rhythm in selected exemplars" --web
```

The CLI also searches the committed local five-script catalog when it exists. Research evidence is appended to `research_data/evidence.jsonl`. Web retrieval is bounded and rejects non-public destinations; it is not a guarantee that a source is trustworthy, licensed for reuse, or historically authoritative.

## Research agents and code proposals

`NotationResearchAgent` orchestrates provider discovery, bounded source reading, provenance-aware evidence recording, and synthesis. An application may inject a `ReasoningBackend`; without one, the default synthesis explicitly returns `NEEDS_REVIEW` and does not manufacture claims. `NotationProposalAgent` converts reviewed synthesis output into unaccepted proposals.

`review_python_file` performs limited AST heuristics. `create_patch_draft` creates a unified diff string only. Neither tool writes source files. Apply a patch only through a separately reviewed, explicit workflow, then run tests and record the actual results.

`IMPLEMENTED` means code exists; it does not mean the full workflow has been validated.

## Historical symbolic score renderer

The former `score_symbolic/` package was not notation-system development: it contained legacy display-symbol helpers and a PDF renderer. The actual implementation belongs to `layer1_intelligence/notation_authoring/rendering/pdf/legacy_symbolic/`. The old compatibility re-export package has been archived at `legacy/score_symbolic/` and is not an active import interface. The root `cwsr.py` pipeline imports the renderer from its current Layer-1 rendering location. Adopted notation definitions belong in `layer2_notation/`; authored scores and instances remain there as well.


## Unified agent route

Use `NotationSystemAgent` as the single entry point for the capabilities in this package. Submit one natural-language instruction; the router selects research, notation development, code review, or patch drafting. An application can inject a task-routing backend and a reasoning backend to provide model-driven planning and synthesis. Without those backends, deterministic conservative routing is used and synthesis remains explicitly marked for review.

Python interface:

```python
from layer1_intelligence.notation_system_develop.notation_system_agent import (
    AgentRequest, NotationSystemAgent,
)

agent = NotationSystemAgent()
result = agent.run(AgentRequest(
    instruction="Research rhythm notation for running script and propose improvements",
    task="auto",
    use_web=True,
    target_system="CWSR",
))
```

CLI interface:

```bash
export BRAVE_SEARCH_API_KEY="your-key"
python -m layer1_intelligence.notation_system_develop.cli agent \
  "Research Wang Xizhi running-script rhythm and propose notation improvements" \
  --task auto --web --target-system CWSR
```

For code review, provide `--target-path`; for a patch draft, also provide `--replacement-file`. Patch output is a diff for human review only. The agent does not write source files, accept notation proposals, or claim tests passed. All workflows return an execution plan and review-required status.


## Claim-level knowledge extraction and review

See [CLAIM_LEVEL_KNOWLEDGE_AGENT.md](CLAIM_LEVEL_KNOWLEDGE_AGENT.md) for the claim model and lifecycle. The implementation in `claim_knowledge.py` supports autonomous claim review using claim-specific source-trust assessments. Human review is an optional escalation, not a universal acceptance gate. The initial acceptance policy requires one verified high-trust source authoritative for the narrow claim scope, or corroboration from at least two independent medium-trust source groups. WORK, RHYTHM and PERFORMANCE are peer domains. Claim classes distinguish direct observations, scholarly interpretations and pedagogical principles.

The claim extraction path is wired into `NotationResearchAgent` and exposed through `NotationSystemAgent`; a single synthesis response supplies the claim candidates, which are validated against sources inspected in that run and submitted to the JSONL review queue. An optional `claim_review_backend` enables autonomous evidence review and records its decision, rationale and source assessments. Without that backend, claims remain pending; the default synthesizer still emits no claims. Document readers need richer page/paragraph locators, and contradiction orchestration plus accepted-corpus promotion UX remain follow-up work. Tests have been added but are not reported as executed or passing.


## Reusable trusted-source registry

`trusted_source_registry.py` provides an append-only, versioned registry for source identity, official URLs/domains, declared expertise and bounded authority scopes, verification evidence, independence groups and review dates. It is consulted by the autonomous claim reviewer when configured through `NotationSystemAgent`. Registry identity verification is distinct from the review backend's claim-specific assessment of relevance, entailment and authority. Stale, ambiguous, provisional, retired or unregistered sources cannot qualify for the high-trust identity gate. The default JSONL registry is intentionally empty; no institution is pre-approved. See [CLAIM_LEVEL_KNOWLEDGE_AGENT.md](CLAIM_LEVEL_KNOWLEDGE_AGENT.md). Tests are added but not yet executed.


The reviewer also rejects the registry identity gate when its source-category assessment conflicts with the matched profile. Profile categories are validated against the supported vocabulary.


## Automated trusted-source discovery

`trusted_source_discovery.py` discovers official identity and publication pages, reads them, and asks an injected verification backend to produce evidence-linked profile proposals. The `source-profile` task in `NotationSystemAgent` exposes this workflow. Search snippets are discovery leads only. Verified registration requires inspected excerpts for identity, official domain, publication and bounded authority scope, with corroboration across at least two hosts. Provisional/deferred/rejected profiles remain in a separate append-only proposal queue and are not promoted into the registry. Verification is evidence-qualified agent assessment, not cryptographic identity proof. See [CLAIM_LEVEL_KNOWLEDGE_AGENT.md](CLAIM_LEVEL_KNOWLEDGE_AGENT.md).


## Trusted-source identity verification backend

`trusted_source_discovery.py` implements evidence-led source-profile discovery and deterministic validation. A concrete OpenAI-compatible Chat Completions adapter is available in `openai_compatible_source_verifier.py` and is automatically selected by `NotationSystemAgent` when credentials and a model are configured.

Configure the runtime environment (never commit credentials):

```bash
export CALLIGRAPHY_VERIFIER_API_KEY='…'   # or OPENAI_API_KEY
export CALLIGRAPHY_VERIFIER_MODEL='…'     # or OPENAI_MODEL
export CALLIGRAPHY_VERIFIER_BASE_URL='https://api.openai.com/v1'  # optional
export BRAVE_SEARCH_API_KEY='…'           # required for live web discovery
```

Then submit a `source-profile` `AgentRequest` with a candidate, `use_web=True`, and a bounded `authority_scopes` list. The adapter sends inspected page text to the configured endpoint; check the provider's data-handling terms and only process material you are permitted to submit. The model proposes a decision; the discovery workflow independently checks source IDs, exact URIs/titles, excerpt presence, official-host consistency, required evidence roles and multi-host corroboration. A model response alone cannot bypass these checks. No API key or source text is logged by the adapter.

The adapter is OpenAI Chat Completions-compatible, not proof that the remote model is reliable. The repository does not contain credentials, and a live institutional pilot remains pending until a user-configured endpoint and search provider are available. Unit tests use a mocked HTTP response and make no network calls.

## Legacy symbolic PDF renderer

The former `score_symbolic/` directory contained symbol-drawing helpers and a human-readable legacy PDF renderer, not notation-system research logic. Its implementation now lives under `notation_authoring/rendering/pdf/legacy_symbolic/`. The old package path is retained only as a compatibility re-export. The current CWSR notation grammar and canonical PDF renderer are maintained separately.
