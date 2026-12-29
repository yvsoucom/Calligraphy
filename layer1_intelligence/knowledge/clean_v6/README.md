# Clean-v6 Layer-1 database rebuild

This workstream creates an isolated SQLite database from the standalone v6 DDL and the four original import packages listed in `import_packages/clean_v6_manifest.json`.

## Safety boundary

- The tracked `data/layer1_intelligence/knowledge.sqlite3` is not copied, migrated, overwritten, or replaced.
- No historical schema migration function is replayed. The new database is initialized directly from `schema/knowledge-v6.sql` and records schema version 6.
- All source and source-document records begin with `review_status='candidate'`. Package-supplied `trust_assessment` data is retained as unreviewed provenance only; it does not create rows in `source_assessments`.
- Claims remain `unreviewed`; the three GF0014 OCR decomposition records remain candidates with their original method and evidence.
- The 256 GF0013 character-form assessments retain their explicit reviewer and narrowly scoped `verified` status. This does not promote their source or document.
- Source-specific character notes and package declarations are preserved in import provenance rather than overwritten on the shared character identity.

## Commands

Read-only source file inventory and byte-level hashes:

```bash
python -m layer1_intelligence.knowledge.clean_v6_rebuild --preflight \
  --report /tmp/clean-v6-source-audit.json
```

Build and validate a separate database (the target must not already exist):

```bash
python -m layer1_intelligence.knowledge.clean_v6_rebuild \
  --database /tmp/knowledge_clean_v6.sqlite3 \
  --report /tmp/clean-v6-build-report.json
```

The build stops before database creation if a package-recorded source PDF SHA-256 does not match the actual tracked file. It then checks expected record counts, candidate-first lifecycle, import provenance, SQLite integrity, foreign keys, and the SHA-256 of the production database before and after the build.

The CI workflow runs the unit/integration tests, preflight audit, and isolated build. A validated clean database is uploaded as a workflow artifact for inspection. It is not committed over the production database and is not merged to `master`.
