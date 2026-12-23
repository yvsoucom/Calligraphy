Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# CWSR schemas

- `cwsr-score-v1.2.1.schema.json` is the sole active canonical score schema.
- Domain taxonomy and character-record schemas remain shared contracts used by the CWSR system.
- Retired score schemas are preserved under `legacy/` for historical inspection only. In particular, v1.2.0 is no longer an active authoring, validation, or rendering target.

The v1.2.1 schema permits explicit WORK spatial relations between sibling characters or sibling lines, and explicit RHYTHM temporal relations between the same kinds of sibling occurrences. Semantic endpoint, scope, concept, uniqueness, unit, and provenance checks are enforced by the Layer-2 semantic validator.

Do not infer relations from sibling adjacency, layout metrics, font rendering, or visual whitespace. Unknown or absent relations are not zero-distance measurements or zero-duration pauses.
