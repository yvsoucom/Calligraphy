Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Layer-1 Learning

This subsystem owns progressive learning curricula, exercise selection, learner progress, and the controlled routing of accepted RSL feedback into future learning priorities.

- `curricula/`: exercise definitions, curriculum schemas, progress examples, and evidence-gated exercise selection.
- `feedback/`: schema and exporter for converting Layer-3 RSL run results into review-pending Layer-1 feedback records.

The learning subsystem consumes Layer-1 knowledge and source-corpus evidence. It does not own or redefine the CWSR notation system, and it does not directly modify canonical Layer-2 notation instances. Only explicitly accepted feedback with reviewed signal mappings may affect curriculum priorities.
