# Layer 2 — Notation

Layer 2 contains the notation-system definition, authored notation instances, and formally registered notation releases. It is the human-readable and machine-readable interchange layer between Layer-1 intelligence and Layer-3 interpretation.

## Three subdirectories

- `notation_system/` — the abstract notation system: symbols, vocabulary, grammar, structural rules, constraints, and versioned specification. The current canonical definition is `notation_system/notation.json`.
- `notation_instance/` — concrete authored or source notation data: character libraries, examples, notation instances, raw/source scores, symbolic scores, and preserved legacy Shu Dao artifacts. Derived renderings are associated with their source score but are not notation-system definitions.
- `registered_notation/` — formally registered, reviewed, and released versions of notation systems. A registered release is an immutable/versioned adoption record, distinct from an editable working specification and from a score authored with that specification.

## Current organization

```text
layer2_notation/
├── notation_system/
│   ├── README.md
│   └── notation.json
├── notation_instance/
│   ├── README.md
│   ├── character_library/
│   ├── examples/
│   ├── instances/
│   ├── raw_score/
│   ├── scores/
│   └── shu_dao_score/       # preserved legacy data; migration is pending
└── registered_notation/
    └── README.md
```

## Source references and provenance

Layer 2 does not maintain duplicated per-instance reference-image folders. Original source images, manuscripts, rubbings, acquisition records, and rights metadata belong in Layer 1's shared knowledge/reference corpus. A Layer-2 score instance links to those sources through provenance metadata (stable source ID, role, repository-relative path or public URL, rights/license, retrieval date, and checksum when available).

This separation prevents copies from drifting and keeps the responsibilities distinct: Layer 1 maintains evidence and authoring knowledge; Layer 2 records the notation instance and which evidence supports it.

## Lifecycle

1. Layer 1 researches and develops a notation-system specification and maintains source evidence.
2. The working specification is maintained in `notation_system/`.
3. Concrete works are authored as notation instances in `notation_instance/`, each identifying the notation-system version and relevant Layer-1 source records.
4. A reviewed and validated specification may be registered in `registered_notation/`. Registration must not silently rewrite existing notation instances.
5. Layer 3 interprets a notation instance using its declared system version and relevant implementation knowledge.

The root `README.md` and `__init__.py` remain at the package root. Existing score and legacy data are preserved during the ongoing structural migration.
