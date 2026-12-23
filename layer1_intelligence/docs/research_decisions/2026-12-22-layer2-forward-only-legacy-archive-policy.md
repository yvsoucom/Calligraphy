Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Layer-2 Forward-Only Legacy Archive Policy

**Date:** 2026-12-22  
**Branch:** `research/three-layer-agi`  
**Status:** Accepted direction for migration planning; physical migration pending

## 1. Purpose

Separate the current CWSR architecture from superseded schemas, historical notation instances and scores. Legacy artifacts are preserved as research evidence and reference material, not maintained as alternative active contracts.

**Forward-only rule:** new implementations use only current approved schemas, current modular taxonomy/ontology, current validators and active-format notation instances. They do not depend on legacy schemas, score formats, IDs or registries.

## 2. Active and legacy boundary

- **Active normative:** current approved contracts and current canonical instances. Eligible for runtime, rendering, validation and CI.
- **Active draft:** current proposals under review. Clearly versioned and status-labelled; not silently promoted to normative status.
- **Legacy reference:** superseded schemas, historical scores/instances, retired scenarios, old registries/taxonomies, and generated outputs tied to retired formats. Read-only in intent; no future implementation dependency.
- **Migration evidence:** audits, mappings and conversion reports. Temporary research aids, never runtime compatibility infrastructure.

The modular WORK/RHYTHM/PERFORMANCE taxonomy direction remains active. The old flat taxonomy/registry and any superseded score schemas are legacy candidates. Existing five-script exemplar drafts must be classified individually rather than automatically archived.

## 3. Target directory organization

```text
layer2_notation/
├── notation_system/                 # active normative system
│   ├── schemas/                     # current approved schemas only
│   ├── taxonomy/                    # current modular domain taxonomy
│   ├── grammar/                     # current grammar, when needed
│   ├── ontology/                    # current normative ontology
│   └── validation/                  # active validators and conformance rules
├── notation_instance/
│   ├── instances/                   # active instances conforming to current schema
│   └── legacy/                      # historical instances; reference only
│       ├── scores/
│       │   ├── machine_readable/
│       │   ├── human_readable/
│       │   └── generated_outputs/
│       ├── shu_dao/
│       ├── performance_scenarios/
│       └── migration_drafts/
└── legacy/
    └── notation_system/             # superseded system artifacts
        ├── schemas/
        ├── grammars/
        ├── taxonomies/
        ├── symbol_registries/
        └── design_snapshots/
```

Create only directories needed by actual files. Do not move unrelated Layer-1 knowledge schemas or Layer-3 implementation schemas merely because they are schemas; classify by ownership and actual contract role.

## 4. Naming and documentation rules

- Names must state artifact type, domain/subject, instance or profile, and version/status where relevant.
- Avoid ambiguous names such as `score.json`, `schema.json`, `symbols.json`, `old/` and `backup/`.
- Distinguish canonical machine-readable source from derived human-readable PDF/Markdown/SVG.
- Each legacy directory must have a README that explains its scope, why its contents are retired, version coverage, provenance and the rule: **reference-only; no new runtime, build or test dependency**.
- Preserve original artifact content and provenance when archiving. Retain Git history. Any necessary filename clarification must be recorded in an index rather than silently rewriting historical content.

## 5. Dependency policy

1. New code, schemas, renderers, validators, CI workflows and active instances must not import, load, validate against or resolve IDs from legacy paths.
2. Active discovery, renderer inputs and default tests must exclude legacy directories.
3. One-off migration tools may read legacy artifacts explicitly and produce new active-format outputs. They must not mutate the source archive.
4. Do not introduce legacy aliases, runtime ID resolvers or backward-compatibility shims.
5. After migration, add an automated scan/check preventing active code from referencing legacy paths and retired registry IDs.

## 6. Migration sequence

1. Inventory all Layer-2 schemas, taxonomies, grammars, registries, instances, scores, PDFs/SVGs, scenarios, fixtures and consumers.
2. Classify every artifact as active normative, active draft, legacy reference or migration evidence. Resolve ambiguous items before moving them.
3. Finalize the forward-only active schema and modular domain taxonomy.
4. Migrate approved active instances, validators and human-score rendering together; preserve unresolved data and provenance.
5. Archive superseded schemas and historical scores/instances in the target legacy paths.
6. Update documentation, imports, manifests, renderer inputs, test fixtures and CI discovery.
7. Run active-only schema/instance validation, renderer regression tests and a repository-wide dependency scan.
8. Review the final directory tree and commit only on `research/three-layer-agi`.

## 7. Repository-specific classification cautions

The branch already documents the modular taxonomy as the forward direction and identifies the old flat `notation.json`, taxonomy and `symbols.json` as a legacy production path. The notation-instance README already treats Shu Dao as legacy and `instances/` as the active home.

The branch also contains Li Bai v0.8.0 machine/PDF artifacts, v1.0.0 migration drafts, five-script exemplar score drafts, performance scenario JSONs, multiple score schemas and historical fixtures. These require explicit classification. Do not assume every draft or exemplar is obsolete; only artifacts superseded by the accepted forward architecture should be archived.

## 8. Relationship to prior decisions

This policy preserves the constraints that:
- `master` remains untouched and all work occurs on `research/three-layer-agi`;
- historical research and the v0.8.0/master baseline remain recoverable;
- new CWSR does not use legacy IDs or the old registry;
- there is no backward compatibility, legacy aliasing or runtime legacy-ID resolution;
- Layer-1 authoring and PDF generation migrate together with the active Layer-2 contract;
- unresolved knowledge and evidence status are preserved rather than guessed;
- Layer 2 stores notation instances, while Layer 3 produces actual calligraphy realization outputs.

## 9. Change status

This document records the policy and target organization only. No files have been moved, renamed, deleted or rewritten; no runtime dependencies or CI behavior have changed. Physical migration requires the inventory and classification steps above.
