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


## Trusted-data package import

Curated source-backed material can be imported with:

```bash
python -m layer1_intelligence.knowledge.trusted_data_import path/to/trusted-package.json
```

The importer is deliberately stricter than web-discovery ingestion. A package uses schema version `1.0.0` and contains `imported_by`, `sources`, `documents` and `claims` arrays. Every source must carry an explicit source-level trust assessment (`status: "trusted"`, assessment basis, assessor and ISO-8601 assessment time). Each claim must cite at least one document excerpt and an exact page/section/record locator. Documents retain retrieval time, URL, optional SHA-256, excerpt, locator and metadata such as edition, jurisdiction, language and access terms.

Example shape (illustrative only; not a real source or factual claim):

```json
{
  "schema_version": "1.0.0",
  "batch_id": "example-import-001",
  "imported_by": "curator-id",
  "sources": [{
    "source_id": "example-standard",
    "title": "Example Official Standard",
    "url": "https://example.org/standard",
    "publisher": "Example Standards Body",
    "source_type": "official_standard",
    "license": "unknown",
    "rights_status": "unknown",
    "trust_assessment": {
      "status": "trusted",
      "basis": "Issued by the responsible standards institution.",
      "assessed_by": "curator-id",
      "assessed_at": "2026-12-28T00:00:00Z",
      "scope": {"jurisdiction": "specified jurisdiction", "script": "specified script"}
    }
  }],
  "documents": [{
    "document_key": "standard-page-12",
    "source_id": "example-standard",
    "url": "https://example.org/standard/page/12",
    "title": "Standard, page 12",
    "retrieved_at": "2026-12-28T00:00:00Z",
    "content_sha256": null,
    "excerpt": "Exact bounded excerpt used as evidence.",
    "locator": "p. 12, section 3",
    "metadata": {"edition": "edition/version"}
  }],
  "claims": [{
    "record_id": "claim-001",
    "subject_type": "character",
    "subject_id": "明",
    "predicate": "WORK:standard_form",
    "claim_text": "A narrowly scoped factual claim.",
    "evidence": [{
      "document_key": "standard-page-12",
      "relation": "supports",
      "evidence_text": "The exact passage supporting the claim.",
      "locator": "p. 12, table 2, row 4"
    }]
  }]
}
```

The source trust assessment means the source has been assessed as reliable **within its declared scope**; it does not mean every claim extracted from it is automatically true. All imported claims are inserted with status `unreviewed`. A separate claim-level review with rationale and reviewer is required before approval. Rights clearance is independent of trust: do not infer reuse permission from institutional authority or a trusted-source label. The importer does not create or modify Layer-2 taxonomy or score instances.

Imports are transactional and content-hash idempotent. Repeating an identical package returns `already_imported`; a reused batch ID with changed content is rejected. The additive SQLite migration creates source-assessment and import-batch/record tables. The shared database binary is updated only when the importer or database initializer is actually run against that checkout's tracked database; this code change alone does not fabricate or insert source records.


### First imported trusted-source package

The first committed package is `import_packages/gf0023_2020_trusted_subset_v1.json`. It imports the 15 existing Kaishu character rows marked `primary_feature_transcribed` from the local GF 0023-2020 transcription. The four rows marked `unverified_pending_source_row_extraction` are deliberately excluded. The 15 imported claims remain unreviewed because the repository metadata still requires individual row-level verification against the official PDF. The source is trusted only for its official identity and declared Mainland China standardized regular-script scope; the database records rights as unknown and does not claim redistribution permission. The initial import added one source, one source-document record, 15 claims and 15 evidence records to the tracked SQLite database.
