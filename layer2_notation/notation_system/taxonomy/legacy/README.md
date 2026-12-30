Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Legacy taxonomy resources

This directory preserves historical taxonomy and symbol artifacts for reproducibility and legacy score export only.

- `taxonomy.json` — former monolithic provisional taxonomy.
- `symbols.json` — former standalone symbol registry; the pre-v1.2 symbolic PDF renderer reads this explicitly.
- `kaishu_stroke_type_registry_v1.0.json` — superseded initial Kaishu stroke-type vocabulary. The canonical current Kaishu stroke concepts are under `../stroke/work/stroke_types/kaishu.json`.
- `kaishu_component_registry_v1.0.json` — earlier Kaishu component candidate registry, retained for historical decomposition validation.

New v1.2.2 authoring and rendering must use the manifest-loaded WORK/RHYTHM/PERFORMANCE taxonomies. Do not add new consumers of these legacy files or treat their records as canonical. The legacy Kaishu component registry is referenced only by the historical validation path.
