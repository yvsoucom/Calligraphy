# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.

# CRS v0.3.0 legacy archive

This directory preserves the former CRS v0.3.0 implementation as it existed
before the direct v0.4.0 transition. Its contract used a CWSR-derived
`source_hierarchy` plus `realization_graph`, and its simulator could consume
source `median_points`. It is retained for historical audit and is not part of
the active v0.4.0 import or render path.

Archived content includes compiler, realization simulator, validator,
agent/resolver modules, v0.3.0 schema/profile, and prior CRS fixtures. The old
GitHub Actions workflow and tests are separately retained outside active
workflow/test discovery.
