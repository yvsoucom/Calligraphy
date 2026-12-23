Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Compositional resolver implementation record — 2026-12-23

**Repository:** `yvsoucom/Calligraphy`  
**Branch:** `research/three-layer-agi`  
**Scope:** Reusable Layer-1 compositional resolver, precedence graph, and audit/acceptance regression tests.

## User-approved design

The resolver is general-purpose and contains no Li Bai/poem-specific logic. It keeps three distinct claims separate:

1. **Decomposition evidence:** establishes which components belong to the target character and their explicit spatial positions.
2. **Internal stroke-order evidence:** establishes the order within a component. The resolver does not synthesize or invent these sequences.
3. **Cross-component ordering evidence:** establishes precedence relations between components, including general left-to-right/top-to-bottom rules and separately sourced exceptions.

For a verified four-quadrant decomposition, the general relations are upper-left before lower-left, upper-right before lower-right, upper-left before upper-right, and lower-left before lower-right. This is a partial order; both 1-2-3-4 and 1-3-2-4 remain possible unless additional applicable evidence resolves the tie. The resolver preserves this ambiguity rather than imposing a total order.

Evidence applicability is checked against script profile, character form and (when requested) jurisdiction. Each edge retains its rule ID and evidence reference. Special-rule edges are explicit and sourced; conflicts/cycles are surfaced. Results remain `rule_derived`, not `source_verified`.

## Implementation

- Added `layer1_intelligence/notation_authoring/compositional_resolver.py`.
- Added `layer1_intelligence/notation_authoring/tests/test_compositional_resolver.py`.
- Exposed evidence validation/applicability, precedence-graph construction, bounded topological-order enumeration, audit, explicit acceptance, and a composer usability gate.
- Composer usability requires a unique order, no validation errors, an approved audit, and explicit acceptance. Ambiguous, rejected, unaudited, or conflicting results are not usable.
- A precedence claim carrying an unsupported evidence type is rejected rather than silently ignored.

## Regression coverage

The new tests cover:
- four-quadrant partial order and its two valid topological orders;
- a sourced tie-break yielding a unique order;
- separate audit and acceptance gates;
- rejection of ambiguous or audit-rejected results;
- exact decomposition evidence requirements;
- script/form/jurisdiction mismatch;
- explicit special-rule edges and cycle detection;
- wrong evidence claim type;
- absence of Li Bai-specific logic;
- no inferred component-internal stroke sequence.

## Commits

- Resolver module: `5819093463b9a65c2a3d769e37fcc6e4e1ddff28`
- Initial regression tests: `e813ff53b3c7e1eddb379b61dc00a4381a7a9dbe`
- Claim-type validation correction: `d8729ab04c5e8d154ba72181dc3629672e9a5040`

## Validation status and boundaries

GitHub Actions run `51289044877` (“Calligraphy test suite”, run 1518) was observed in progress after the test commit. A passing result is not yet established in this record. No local test execution is claimed.

This implementation does not yet integrate compositional results into the general composer or alter CWSR schema v1.2.1. Integration remains gated on a schema-compatible way to preserve decomposition, edge-level provenance, audit and acceptance metadata. No Li Bai canonical score or PDF was generated. The `master` branch was not targeted.
