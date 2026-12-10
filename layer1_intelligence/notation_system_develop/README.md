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
    "layer1_intelligence/knowledge/script_reference_catalog.json"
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
- [OPEN] Concrete web-search and page-reading adapters.
- [OPEN] Scholarly and museum-source adapters, document/PDF/image ingestion, OCR/transcription, and source licensing checks.
- [OPEN] LLM/reasoning-agent orchestration for question decomposition, evidence synthesis, alternative comparison, and code review.
- [OPEN] Automated schema, regression, cross-script, and rendering validation.
- [OPEN] Versioned notation-spec publishing and a proposal dashboard/CLI.

## Existing symbolic score development

- `score_symbolic/` contains compact-symbol mappings and PDF score-layout/rendering helpers.
- These helpers are exploratory implementation, not the canonical notation specification.
- Adopted notation definitions belong in `layer2_notation/`; authored scores and instances remain there as well.
