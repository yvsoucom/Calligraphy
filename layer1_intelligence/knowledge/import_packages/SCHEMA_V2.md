# Trusted Layer-1 import package schema v2

Copyright (c) 2025-2026 Lican Huang  
SPDX-License-Identifier: MIT

## Version and package envelope

Set `schema_version` to `2.0.0`. The package retains the v1 envelope:
`batch_id`, `imported_by`, `sources`, `documents`, `characters`,
`character_forms`, `component_registry_entries`, `decompositions`, and
`claims`. The package must declare every referenced source and document.
Existing v1 packages remain readable and are not silently rewritten.

## Decomposition record

Each decomposition record requires:

- `record_id`: stable identifier in the originating source/document.
- `glyph`: one Unicode code point for the character being described.
- `script_profile`, `method`, and `raw_expression`.
- `source_id` and `document_key`: the assertion's source and exact package document.
- `tree`: non-empty recursive node array.
- `evidence`: one or more evidence objects.

The persistent identity is `(source_id, resolved document_id, record_id)`.
The record payload hash includes the full normalized record, including its raw
expression, tree, script scope, method, and evidence. Same identity/same hash is
idempotently skipped. Same identity/different hash is rejected as a conflict.
A different source or a different document version creates a distinct assertion.
No uniqueness constraint is imposed on `glyph`.

## Recursive tree nodes

Every node has `node_type` equal to `component`, `operator`, or `unknown`.

- Component: `glyph` (one code point); optional `role`, `position`,
  `raw_token`, `metadata`.
- Operator: `operator_glyph` from the IDS operator set; at least two recursive
  `children`; optional `raw_token`, `metadata`.
- Unknown: optional `raw_token`, `metadata`, and recursive `children`.
  Unknowns are retained rather than guessed or discarded.

All nodes may carry `sequence`, `role`, `position`, `raw_token`, and
`metadata`. Child order is meaningful. The importer stores the raw expression
and recursive tree; it does not derive stroke order, brush trajectory, or numeric
geometry from the decomposition.

## Evidence

Each evidence object requires `relation` (`supports`, `contradicts`, or
`context`), `evidence_text`, and `locator`. Optional `source_id` and
`document_key` override the decomposition's source/document for that evidence.
Evidence rows retain their resolved `document_id`. Contradictory evidence is
preserved, not reconciled by the importer.

## Review and provenance

Source licensing and rights fields remain mandatory as in v1. Imported records
remain `candidate`; claims remain `unreviewed`. Import does not approve,
promote, or alter Layer-2 taxonomies or notation instances. Preview is read-only.
Database application and publication require a separate manual workflow dispatch
with the explicit confirmation string `APPLY_AND_PUBLISH`.
