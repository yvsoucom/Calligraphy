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


## Local SQLite knowledge store

Layer 1 has an editable SQLite working database at
`data/layer1_intelligence/knowledge.sqlite3`. The database file itself is
version-controlled in this repository together with its schema code, tests and
documentation. Commit database updates so the shared project knowledge remains
reproducible across checkouts. SQLite transient `-wal` and `-shm` sidecar files
are not committed; close/checkpoint the database before committing it.

Initialize from the repository root:

```bash
python -m layer1_intelligence.knowledge.knowledge_store init
```

Human additions are supported from the command line:

```bash
python -m layer1_intelligence.knowledge.knowledge_store add-character 明 --script-profile kaishu --language zh-Hans
python -m layer1_intelligence.knowledge.knowledge_store add-source --source-id example-dictionary --title "Example Dictionary" --url "https://example.org/dictionary"
python -m layer1_intelligence.knowledge.knowledge_store add-claim --subject-type character --subject-id 明 --predicate decomposition --text "Candidate decomposition to review" --created-by human
```

The Python API supports component records, character-form assessments,
decomposition candidates, source-specific evidence and human review decisions.
Claims require supporting evidence before approval; decompositions require
supporting source evidence and an explicit reviewer/rationale.

Character-form web research stores each research run (including
`search_unavailable`), source metadata, inspected excerpts, query context and
search-result candidates. Search hits remain unreviewed and are never
automatically promoted into Layer 2. The schema includes sources, source
documents, characters, components, character-form assessments, decompositions,
decomposition evidence, research runs/candidates, claims/evidence, review
decisions and revision history. The tracked database is the shared project copy; commit reviewed updates to keep it synchronized.
The Li Bai GitHub Actions regeneration workflow also checkpoints and validates this tracked database after research ingestion, then commits the database binary together with its generated score and coverage report. It stages only those declared outputs and fails closed if any unrelated workspace file is modified; SQLite WAL/SHM sidecars are never published.


## Composer retrieval order: shared SQLite first

The general CWSR composer queries `data/layer1_intelligence/knowledge.sqlite3` before file-based Layer-1 character knowledge and before generating external research requests. The SQLite read is strictly read-only and exact-glyph/script scoped. Its report separates approved claims and decompositions from unreviewed claims and candidate decompositions, retaining evidence/source locators.

SQLite retrieval is context for subsequent knowledge-gap analysis; it does not automatically mutate a score, approve a claim, infer unsupported stroke plans, or export anything to Layer 2. File-based reviewed knowledge and existing exact-scope resolver rules remain in force. External research is planned only after the reviewed local-knowledge coverage analysis identifies remaining WORK, RHYTHM or PERFORMANCE gaps. External hits and excerpts remain unreviewed.

The composer accepts an optional `knowledge_database_path` for isolated tests or an explicitly selected database. The default is the tracked repository database. A missing/unreadable database is reported in the coverage output and does not prevent the established file-based workflow from running.


### Gap-driven research order

Approved SQLite claims with supporting source evidence are added to local coverage analysis as **partial evidence only**. The database stores individual claims, not a declaration that an entire task/domain is complete; therefore a single approved claim cannot close a WORK, RHYTHM or PERFORMANCE gap or be applied to the score. Unreviewed claims and candidate decompositions remain separate retrieval context. Character-form web research runs only after this coverage analysis and is restricted to exact glyphs that still have uncovered WORK/character tasks. If no such gaps remain, the character-form search is skipped.
