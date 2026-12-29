# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.

# CRS implementation status

The active CRS implementation target is **v0.4.0**.

- Compiler, validator and deterministic typographic/layout preview: `v0_4_0/`.
- Core contract: `schemas/crs-core-v0.4.0.schema.json`.
- Shared planning primitives: `planning/`.
- The former v0.3.0 compiler, source-hierarchy validator, source-geometry simulator,
  old schema/profile, fixtures, agents and resolvers are archived under
  `legacy/v0.3.0/`. They are retained for historical audit only and are not
  imported by the active v0.4.0 workflow.
- The former v0.3.0 GitHub Actions workflow and tests are retained outside active
  discovery under `../../.github/workflows/legacy/` and `../../../legacy/tests/`.

The v0.4.0 preview does not synthesize stroke paths. It preserves unresolved
stroke units and reports them as such. See the workflow artifact report for
source, plan and renderer hashes and explicit limitations.


## CWSR source-score compatibility

The v0.4.0 compiler accepts CWSR score schema versions **1.2.1** and
**1.2.2**. Both versions share the whole-work → page → line → character →
stroke hierarchy consumed by this compiler. The compiler records a hash of
the exact source score and does not infer stroke geometry or brush trajectories
from either schema version.
