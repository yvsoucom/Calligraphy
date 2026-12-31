Copyright (c) 2025–2026 Lican Huang. SPDX-License-Identifier: MIT. See the repository-root LICENSE file for code and project-authored documentation. Third-party-derived records retain their own source and rights metadata.

# Character WORK component registries

This directory stores reusable component inventories owned by the Layer-2 character WORK taxonomy. It is separate from the canonical 5×3 concept partitions and does not by itself define character-specific decompositions.

- `kaishu/`, `xingshu/`, `caoshu/`, `lishu/`, and `zhuanshu/` contain script-specific candidate component registries. Their IDs remain script-local; do not merge records solely because their glyphs or names match.
- `gf0014/` contains the GF 0014—2009 standard-specific 514-entry component inventory. It is not a sixth calligraphy script. IDs `GF0014.COMP.0001` through `GF0014.COMP.0514` preserve the standard's numbered inventory rows.

## Evidence and identity policy

- Registry membership identifies a reusable component candidate; it does not prove that the component occurs in a particular character.
- Keep standard component identities separate from script-specific calligraphic forms and allographs.
- Cross-script links such as same identity, positional form, historical form or derivation require explicit evidence and review. Glyph equality alone is insufficient.
- Preserve repeated glyph strings as separate records when their source sequence IDs differ.
- GF0014's 484 Unicode forms and 30 IDS expressions remain transcription candidates. Every row requires source visual review; IDS strings are not automatically parsed or reconstructed.
- The GF0014 source-document redistribution status remains unverified, and the cited third-party transcription's license is not stated. A project-approved Layer-2 derived-data policy requires attribution and records legal review as not assessed; it is not legal clearance and does not make the data MIT-licensed.
