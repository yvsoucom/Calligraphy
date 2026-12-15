<!-- Copyright (c) 2025-2026 Lican Huang. Licensed under the MIT License. -->

# Notation Authoring Reference Sources

This directory holds source material used by Layer 1 notation-authoring agents. It separates general calligraphic knowledge from individual historical exemplars.

## Organization

- `standard_stroke_knowledge.json`: cross-script stroke-family index, compound stroke forms, regional stroke-feature models, source-backed stroke-order rules, character-level evidence policy, and script adaptation guidance.
- `character_stroke_sequences_gf0023_2020.json`: character-specific Kaishu primary-feature sequence codes transcribed from GF 0023-2020, with provenance and explicit pending records.
- `sources.json`: source register with scope and limitations.
- `wang_xizhi/kuai_xue_shi_qing/`: source image and metadata for the 快雪時晴帖 exemplar. The image itself is pending re-upload into the repository because the current turn's attachment was not available as a retrievable file payload.

## Evidence policy

1. General stroke and character knowledge is a reference baseline, not a transcript of a particular historical work.
2. Standard/regular-script stroke order is not automatically the actual order in 行書 or 草書.
3. Each exemplar records its own visible forms, joins, abbreviations, and plausible sequences.
4. Separate direct observation, knowledge-based inference, secondary-source report, and unresolved ambiguity.
5. Do not infer exact pressure, speed, brush angle, or pen lifts from a static image unless supported by additional evidence.
6. Record source URL, access date, license/attribution where known, confidence, and review status.
7. Keep Mainland GF 0023-2020 and Taiwan MOE regular-script guidance separate; their scopes and character forms differ.
8. Use general rules to guide retrieval and explain order, not to fabricate character-specific sequences. Retrieve a source that explicitly covers the exact character form.
9. GF 0023-2020 covers 8,105 common standardized characters; the Taiwan MOE learning program states it contains animations for 6,063 characters and documents accepted variants.

## Status

The reference framework is **IMPLEMENTED** as a structured starting point. It is not a complete expert-validated dictionary of every character or script.
