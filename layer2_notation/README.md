# Layer 2 — Notation

Layer 2 contains the notation-system definition, authored notation instances, and formally registered notation releases. It is the human-readable interchange layer between Layer-1 intelligence and Layer-3 interpretation.

## Three subdirectories

- `notation_system/` — the abstract notation system: symbols, vocabulary, grammar, structural rules, constraints, and versioned specification. The current canonical definition is `notation_system/notation.json`.
- `notation_instance/` — concrete authored or source notation data: character libraries, examples, notation instances, raw/source scores, symbolic scores, and Shu Dao score artifacts. Generated renderings are outputs associated with these instances, not notation-system definitions.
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
│   └── shu_dao_score/
└── registered_notation/
    └── README.md
```

The root `README.md` and `__init__.py` remain at the package root. Existing content is relocated without changing its meaning or data. Code and documentation references should use the new paths.

## Lifecycle

1. Layer 1 researches and develops a notation-system specification.
2. The working specification is maintained in `notation_system/`.
3. Concrete works are authored as notation instances in `notation_instance/`, each identifying the notation-system version it uses.
4. A reviewed and validated specification may be registered in `registered_notation/`. Registration must not silently rewrite existing notation instances.
5. Layer 3 interprets a notation instance using its declared system version and relevant domain knowledge.
