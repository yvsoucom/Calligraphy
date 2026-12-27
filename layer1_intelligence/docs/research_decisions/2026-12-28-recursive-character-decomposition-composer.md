<!-- Copyright (c) 2025-2026 Lican Huang. SPDX-License-Identifier: MIT. -->

# Recursive character decomposition and composer integration

Date: 2026-12-28  
Branch: `research/three-layer-agi`

## Design

CWSR distinguishes **独体字** (independent/single-component characters) from **合体字** (compound characters). A compound character is a recursive ordered component tree, not a flat list. The WORK taxonomy names the concepts; JSON Schema constrains the tree; each score instance binds it to an exact glyph and script/source profile.

## Composer behavior

The composer now defaults to recursive lookup in the reviewed exact-scope component corpus. It:
- emits reviewed independent characters as independent leaves;
- decomposes reviewed compound characters when recorded child positions map unambiguously to an IDS operator;
- recursively looks up child glyphs using the same script and compatible glyph-form profile;
- preserves missing child records as unresolved leaves;
- does not promote candidate records;
- gives explicit caller-supplied component trees precedence;
- supports `auto_decompose_components=False`.

The initial automatic operator map is deliberately conservative: left/right → `⿰`, top/bottom → `⿱`, left/middle/right → `⿲`, top/middle/bottom → `⿳`. Other positional patterns remain unresolved until an explicit, evidence-backed mapping is reviewed.

## Example

For the reviewed record 明 = 日 + 月, the composer emits 明 → 日 (left) + 月 (right). It recursively classifies 月 as an independent character and leaves 日 unresolved because the current reviewed corpus has no exact-scope 日 record. 床 remains a candidate; top-left/lower-right does not map to the initial operator table, so no tree is emitted or promoted.

## Validation boundaries

Added `character_form_type` and child `position` to the v1.2.1 component-tree schema and semantic checks for independent/compound consistency and the four directly mapped operator positions. Added regression tests for recursive decomposition, unresolved children, independent characters, candidate non-promotion, and disabling automatic decomposition.

No stroke ownership, stroke partition, metric geometry, brush execution, Li Bai source score/candidate, Layer 3, or CRS gate changed.

## Existing CI baseline

The previous GitHub Actions run passed the dedicated Layer-2 and Layer-1 validation stages, then failed the full suite because two assertions still expected 166 WORK concepts while the current manifest contained 172. This patch adds one compound-character concept and updates those assertions to 173. GitHub Actions run 52161735146 completed successfully on commit 1d1c8c1c11828aa5f486030f1842cf2bbee0008e. Both the dedicated CWSR v1.2.1 schema/semantic conformance stage and the complete unittest suite passed. The run is available at https://github.com/yvsoucom/Calligraphy/actions/runs/52161735146.
