Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Layer-1 Knowledge

This package owns reusable knowledge used by notation-system research and notation authoring. Keep knowledge records distinct from source materials and from Layer-2 notation instances.

## Organization

- `catalogs/`: curated discovery catalogues, including the script-reference catalogue.
- `foundations/`: reusable foundational knowledge packages. The initial beginner Kaishu baseline is under `foundations/kaishu/`.
- `records/`: bounded research outputs, knowledge records, studies and claim-level records with provenance, limitations and review state.
- `schemas/`: shared schemas for Layer-1 knowledge records.
- `sources/calligraphy/`: canonical source corpus, organized by calligrapher/work, with acquisition records, provenance, rights and source metadata.

## Boundaries

- A research synthesis or machine-generated learning output is a Layer-1 record, not an authoritative source and not a Layer-2 notation instance.
- Source-specific catalogues, foundations, schemas, acquisition artifacts and registry data remain under `sources/calligraphy/` when they define the structure of that source corpus. Do not duplicate them into generic knowledge directories.
- Only reviewed and validated notation changes may be promoted to canonical Layer-2 notation.
- Rights clearance is tracked separately from factual trustworthiness.
