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


## Transitional SQLite store — not the canonical knowledge model

The tracked database at `data/layer1_intelligence/knowledge.sqlite3` is retained as a legacy operational store during migration. It is not the target source of truth for the UNH/AGI-oriented knowledge architecture. Canonical reusable notation contracts belong in Layer 2 JSON Schemas and taxonomy JSON; concrete character, component, decomposition and score records belong in versioned JSON instances. Layer-1 source, document, claim, evidence, rights, review, import-provenance and revision records also need portable JSON contracts and instances, without being moved into Layer-2 taxonomies.

SQLite may temporarily serve as a disposable cache or derived index while existing code is refactored. Existing database contents must be preserved until a separately audited, lossless JSON export/import and parity check is completed. This architecture note does not migrate, delete, overwrite or reinitialize the tracked database. The current composer still has a legacy SQLite-first retrieval path; changing that runtime path is a separate migration task. SQLite transient `-wal` and `-shm` sidecar files are not committed; close/checkpoint the database before any explicitly approved database maintenance.

Initialize from the repository root:

```bash
python -m layer1_intelligence.knowledge.knowledge_store init
```

### Existing character knowledge JSON envelope (SQLite schema v5; transitional)

Schema v5 adds `character_knowledge_documents`, a one-current-document-per-glyph
store for versioned JSON character knowledge. Its JSON contract is
`schemas/character-knowledge-v1.0.0.schema.json`. The document can represent:

- character identity and Unicode identity;
- multiple language-scoped meanings/senses and readings;
- structural knowledge and references to normalized decomposition records;
- script-specific forms and observations;
- epistemic status, uncertainty, conflicts and limitations;
- references to relational claims, sources and evidence.

The JSON document is deliberately extensible. It is **not** a replacement for
relational tables: character identity, source/document records, claims and claim
evidence, component entities/forms, decomposition parts, review decisions and
revision history remain relational. JSON should refer to those records by ID
rather than copy their provenance or relationship data. A character knowledge
document must not be treated as verified merely because it is stored; its
`knowledge_status` is explicit (`unknown`, `candidate`,
`source_supported`, `reviewed`, or `validated`).

Python callers can use `upsert_character_knowledge(...)` and
`get_character_knowledge(...)`. The upsert requires an existing character,
validates the status and records before/after snapshots in
`knowledge_revisions`. It does not create semantic facts, approve claims,
or promote any data into Layer 2.

Schema v5 is an additive migration after v4. The v4 migration remains immutable
and is still applied first on a fresh/older database. Existing v4 tables and
legacy compatibility surfaces are retained; no character knowledge is
fabricated or bulk-populated by this migration.

### First source-backed character knowledge seed

The first seed is
`records/character_knowledge/libai_jingyesi_v1.0.0.json`. It covers the 17
distinct glyphs in the body of Li Bai's commonly circulated `静夜思` text
(the title-only glyphs `静` and `夜` are outside this initial bounded set).
Each glyph record has a modern Mandarin reading, a concise paraphrased
dictionary sense, Unicode identity, source reference, explicit epistemic
limitations and empty/unassessed decomposition and script-form fields.

The package records 17 individual 汉典 dictionary-entry sources, a Wikisource
textual compilation for variants, and a Hong Kong Education Bureau commentary
for poem-specific interpretation. In particular, it does not force a single
meaning for `床`: the EDB commentary records several proposed referents.
The compilation's `看月光` and `望山月` variants are retained as witness-level
variants, not claims about an autograph original. Modern Mandarin readings
are not presented as Tang-era phonological reconstructions.

Import the package with:

```bash
PYTHONPATH=. python -m layer1_intelligence.knowledge.import_character_knowledge_seed
```

The importer validates every JSON document against the character-knowledge
schema, registers source/document provenance, creates source-supported but
**unreviewed** claims, and stores each JSON document with a revision snapshot.
It is idempotent: rerunning it does not duplicate claims, source documents or
unchanged knowledge revisions. It does not approve claims or promote any
content to Layer 2. All source rights are recorded as unknown unless separately
cleared; definitions are paraphrased rather than copied.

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
decisions and revision history. Historically the tracked database served as the shared project copy. Under the JSON-native architecture decision, it is now a legacy transition artifact that must be preserved and audited, not treated as the canonical representation for new knowledge.
The existing Li Bai GitHub Actions regeneration workflow still checkpoints and validates this tracked database after research ingestion and commits the database binary with its generated score and coverage report. This is legacy runtime behavior that must be refactored to consume canonical JSON records before SQLite can be retired; this architecture note does not silently change that workflow. It stages only its declared outputs and never publishes SQLite WAL/SHM sidecars.


## Legacy composer retrieval behavior (SQLite-first; migration pending)

The current general CWSR composer still queries `data/layer1_intelligence/knowledge.sqlite3` before file-based Layer-1 character knowledge and before generating external research requests. This is a legacy implementation detail, not the target architecture. The SQLite read is strictly read-only and exact-glyph/script scoped. Its report separates approved claims and decompositions from unreviewed claims and candidate decompositions, retaining evidence/source locators. A future JSON-first retrieval path must preserve these distinctions and provenance.

SQLite retrieval is context for subsequent knowledge-gap analysis; it does not automatically mutate a score, approve a claim, infer unsupported stroke plans, or export anything to Layer 2. File-based reviewed knowledge and existing exact-scope resolver rules remain in force. External research is planned only after the reviewed local-knowledge coverage analysis identifies remaining WORK, RHYTHM or PERFORMANCE gaps. External hits and excerpts remain unreviewed.

The composer accepts an optional `knowledge_database_path` for isolated tests or an explicitly selected database. The default is the tracked repository database. A missing/unreadable database is reported in the coverage output and does not prevent the established file-based workflow from running.


### Gap-driven research order

Claims currently retrieved from SQLite, when approved and supported by source evidence, are added to local coverage analysis as **partial evidence only**. The database stores individual claims, not a declaration that an entire task/domain is complete; therefore a single approved claim cannot close a WORK, RHYTHM or PERFORMANCE gap or be applied to the score. Unreviewed claims and candidate decompositions remain separate retrieval context. Character-form web research runs only after this coverage analysis and is restricted to exact glyphs that still have uncovered WORK/character tasks. If no such gaps remain, the character-form search is skipped.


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

Imports are transactional and content-hash idempotent. Repeating an identical package returns `already_imported`; a reused batch ID with changed content is rejected. The additive SQLite migration creates source-assessment and import-batch/record tables. The legacy database binary is updated only when the importer or database initializer is actually run against that checkout's tracked database; this code change alone does not fabricate or insert source records. This import path must be replaced by a JSON-native, lossless and provenance-preserving workflow before SQLite retirement.


### First imported trusted-source package

The first committed package is `import_packages/gf0023_2020_trusted_subset_v1.json`. It imports the 15 existing Kaishu character rows marked `primary_feature_transcribed` from the local GF 0023-2020 transcription. The four rows marked `unverified_pending_source_row_extraction` are deliberately excluded. The 15 imported claims remain unreviewed because the repository metadata still requires individual row-level verification against the official PDF. The source is trusted only for its official identity and declared Mainland China standardized regular-script scope; the database records rights as unknown and does not claim redistribution permission. The initial import added one source, one source-document record, 15 claims and 15 evidence records to the tracked SQLite database.


## Character-form and script-scoped component registry import

The trusted importer also accepts `characters`, `character_forms`, and `component_registry_entries` arrays. Character-form assessments are exact-glyph and source-scoped. Component registry entries are keyed by their script-specific registry ID and retain the glyph, script profile, role, candidate/review status, source document and original registry record. This avoids collapsing the same component glyph across different calligraphic scripts and permits multi-codepoint composite candidates.

The first package `import_packages/gf0013_independent_and_component_registries_v1.json` contains:

- The complete 256-character positive list from GF 0013—2009, imported as character records and exact-glyph `independent / verified` assessments for the modern common standardized simplified-Chinese scope. Each glyph has a claim and Appendix A / section 6 evidence locator. Absence from the list is not used to classify any character as compound.
- All 394 existing script-specific Layer-2 registry entries as Layer-1 component inventory records: Kaishu 100, Xingshu 73, Caoshu 73, Lishu 72, and Zhuanshu 76. Their original candidate statuses and registry provenance are preserved. Registry membership does not establish that a component belongs to a particular character.
- The GF 0014—2009 aggregate scope claim: 3,500 modern common characters, 514 components in 441 groups, and 311 common character-forming components. The 514 individual rows are now imported separately by `import_packages/gf0014_component_inventory_514_candidates_v1.json`; all remain `candidate`. The existing script registries remain a separate project inventory, not a substitute for the GF 0014 table.

The Layer-1 database stores script-specific registry identities separately from the older global `components` table. Imported component candidates do not automatically become verified character decompositions or modify Layer-2 registries. Traditional-character and regional variants require their own exact-glyph evidence; do not copy the simplified GF 0013 classification to them.


## GF 0011/GF 0012 row extraction

The reproducible OCR candidate generator and human-verification gates are documented in
`sources/documents/GF0011_GF0012_EXTRACTION.md`. Run
`python -m layer1_intelligence.knowledge.extract_gf_standard_ocr --standard gf0011`
or `--standard gf0012` from the repository root. OCR output is an unreviewed
intermediate only: it does not write to SQLite, create trusted claims, or replace
page-by-page human transcription and independent review. The two standards'
radical catalogue and character-to-radical assignment records must remain distinct.


### GF 0014 structured component knowledge

The curated package `import_packages/gf0014_structural_knowledge_v1.json` records source-backed but unreviewed structural claims from GF 0014—2009. It covers the component and character-structure definitions, decomposition principles and constraints, component grouping, and named positional categories (head/top, base/bottom, left, right, enclosure, center, waist and corner). It also includes three OCR-derived candidate decompositions (分, 相 and 朋). These candidates are explicitly marked as unverified OCR transcriptions and are not approved facts.

The companion package `import_packages/gf0014_component_inventory_514_candidates_v1.json` contains all 514 component-table rows (441 groups): 484 Unicode forms and 30 IDS-form descriptions. Each row has a stable ID based on the standard's sequence number, group number, main/variant role, component name, character-forming flag, and a row locator. All 514 records are imported with `registry_status='candidate'` and `review_required=true`; they are not approved components or character decompositions. The transcription is cross-referenced to an external structured transcription that reports reconciliation of two transcriptions against a facsimile. That external repository does not state a license, so its provenance is retained and no reuse permission is inferred. The repository has not independently rechecked every row against the official PDF. Correct errors through a new reviewed package/database revision; do not silently overwrite the source transcription.

Trusted packages may optionally include a `decompositions` array. Each record must reference a character declared in the package, an existing package source/document, ordered one-code-point component glyphs, an extraction method, evidence text and an exact locator. The importer creates the character decomposition with `status='candidate'`, records supporting evidence and creates/reuses component entities. It never approves a decomposition or promotes it to Layer 2. Package-level idempotency and transaction rollback apply to decomposition records as well.

GF 0014 supplies qualitative structural and positional relations; it does not supply universal numeric proportions or coordinates. Do not convert labels such as left/right/top/bottom into invented width ratios, bounding boxes or trajectories. Numeric geometry and per-exemplar measurements belong to a separate, image-grounded Layer-3 process. Character structure, component identity, stroke order, radical indexing, historical rationale and brush performance remain distinct knowledge dimensions.

The former all-four-standard OCR regeneration workflow has been removed. Existing TXT/HTML conversions are retained as provenance artifacts. Run OCR only when a specific source page lacks usable embedded text or when a targeted visual recheck is needed; do not regenerate all four standards as a routine step.


## Trusted decomposition package schema v2

The importer accepts legacy package schema `1.0.0` and recursive schema `2.0.0`.
New resource packages should use v2. Each decomposition is identified by the
three-part identity `(source_id, document_id, record_id)`; the local document ID
is resolved from the package's `document_key`. Multiple records for one glyph
are valid, including records from the same source/document. See
`import_packages/SCHEMA_V2.md` for the normative field and tree definitions.

The schema-v6 migration adds a decomposition-record identity map and a nullable
`document_id` on decomposition evidence. Identical record identity plus identical
payload is skipped; the same identity with changed payload is a conflict. A new
source or a new document version is a separate assertion and is retained as a
separate candidate. Recursive IDS operators and unresolved nodes are retained;
no decomposition is inferred from component inventory. All imported decompositions
remain candidates and are never promoted automatically to Layer 2.

Use `python -m layer1_intelligence.knowledge.trusted_data_import PACKAGE.json
--database PATH --preview` for read-only preview against an existing schema-v6
database. Preview does not initialize or migrate the database. Routine CI tests
never migrate, import into, or publish the tracked SQLite database. Production
database application is a separately dispatched workflow and is not run by
ordinary pushes or pull requests.


### Validation commands

Run the importer and Layer-1 regression tests without touching the tracked production
database:

```bash
PYTHONPATH=. python -m unittest layer1_intelligence.notation_authoring.tests.test_trusted_data_import -v
PYTHONPATH=. python -m unittest discover -s layer1_intelligence/notation_authoring/tests -v
```

The GitHub Actions test workflow runs the complete test suites with read-only
repository permissions. It does not initialize, migrate, import into, or publish
the tracked SQLite database.
