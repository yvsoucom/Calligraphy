# CWSR v1.2.1 component-tree validator and composer integration

Date: 2026-12-28
Branch: `research/three-layer-agi`

## Scope

Integrate the Layer-2 component-tree and measured-geometry extension into the semantic validator and general-purpose CWSR composer. This is not a Li Bai score regeneration and does not change Layer 3.

## Schema addition

A component-tree node may now contain its own `geometry` object using the existing relative-geometry contract. This makes bounding boxes component-local. A box requires its exemplar-bound measurement context as previously defined. Character-level geometry remains available for observations about the whole character.

## Semantic validator

The validator now checks:

- component tree root glyph equals the enclosing character occurrence glyph;
- component-tree script profile equals score metadata script profile;
- tree node IDs are globally unique within the score;
- optional node component IDs resolve to declared character component records;
- non-leaf nodes have an IDS operator, leaves do not declare one, and binary/ternary operators have the appropriate operand count;
- optional operand order is contiguous, one-based and follows child order;
- a node marked `verified_exact_glyph` has source or provenance references;
- component-local measured geometry has a measurement context with matching script profile and source/provenance, and the measured box remains inside the normalized character cell.

JSON Schema remains responsible for the local field types, allowed operators, required fields and bounding-box/context shape. The semantic validator enforces relationships that require the enclosing character or score context.

## General composer

`AuthoringRequest.component_trees` accepts explicit IDS trees keyed by character occurrence ID (preferred) or glyph. Occurrence-specific input takes precedence over a glyph template. The composer:

1. checks the tree script profile against the selected authoring script;
2. checks root glyph against the target character occurrence;
3. namespaces node IDs per occurrence, allowing a reusable glyph template without duplicate score-local IDs;
4. attaches the explicit tree and reports attached occurrences and unmatched request keys;
5. passes the composed score through the normal JSON Schema and semantic validation gates.

The composer does not infer a tree from the legacy pictorial decomposition candidate dataset, flat component hints, character text, or stroke sequence. It does not infer or generate component geometry. The caller must supply the tree and any measurements with their evidence and provenance.

## Tests added

`tests/test_cwsr_v1_2_1_component_tree.py` covers:

- explicit CNS11643 地 tree authoring with 土/也 and a sourced exemplar-bound component box;
- repeated glyph templates and occurrence-specific node-ID namespacing;
- root-glyph mismatch;
- missing source/provenance on verified nodes;
- measured boxes outside the normalized cell;
- measurement script mismatch;
- operand-order validation.

## Safety and scope boundaries

- The CNS11643 地 record is used as a test fixture only; this integration does not automatically add 地 or any other component tree to a production score.
- Existing flat candidate decomposition remains a candidate and is not promoted.
- No stroke-to-component membership is inferred or relaxed. Existing CRS fail-closed requirements remain unchanged.
- No authoritative Li Bai v1.2.1 score, candidate score, reviewed evidence corpus, renderer, or Layer 3 file is modified.

## Validation status

The implementation and regression tests have been committed to the research branch. A shallow repository clone was attempted from the available container, but outbound DNS resolution for github.com failed (Could not resolve host). Therefore the new and existing Python tests could not be executed in this session. GitHub re-fetch and structural checks confirmed the committed files are present, but this is not a substitute for runtime test execution. No end-to-end test pass is claimed.
