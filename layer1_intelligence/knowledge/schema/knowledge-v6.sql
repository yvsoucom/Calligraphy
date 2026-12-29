-- Standalone clean schema v6. This is the final v6 structure expressed directly;
-- it intentionally does not replay schema migrations v1-v6 or backfill legacy rows.
-- Copyright (c) 2025-2026 Lican Huang
-- SPDX-License-Identifier: MIT
CREATE TABLE IF NOT EXISTS schema_migrations(version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS sources(
      source_id TEXT PRIMARY KEY, title TEXT NOT NULL, url TEXT NOT NULL UNIQUE,
      publisher TEXT, source_type TEXT NOT NULL DEFAULT 'unspecified', license TEXT,
      rights_status TEXT NOT NULL DEFAULT 'unknown', rights_notes TEXT,
      review_status TEXT NOT NULL DEFAULT 'candidate' CHECK(review_status IN ('candidate','approved','rejected','needs_review')),
      reviewed_by TEXT, reviewed_at TEXT, review_rationale TEXT, metadata_json TEXT NOT NULL DEFAULT '{}',
      created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS source_documents(
      document_id INTEGER PRIMARY KEY, source_id TEXT NOT NULL REFERENCES sources(source_id),
      url TEXT NOT NULL, title TEXT, retrieved_at TEXT NOT NULL, content_sha256 TEXT,
      excerpt TEXT, locator TEXT, metadata_json TEXT NOT NULL DEFAULT '{}',
      review_status TEXT NOT NULL DEFAULT 'candidate' CHECK(review_status IN ('candidate','approved','rejected','needs_review')),
      reviewed_by TEXT, reviewed_at TEXT, review_rationale TEXT,
      UNIQUE(source_id,url,retrieved_at));
    CREATE TABLE IF NOT EXISTS characters(
      glyph TEXT PRIMARY KEY CHECK(length(glyph)=1), codepoint TEXT NOT NULL,
      script_profile TEXT, language TEXT, notes TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS components(
      component_id TEXT PRIMARY KEY, glyph TEXT NOT NULL UNIQUE CHECK(length(glyph)=1),
      description TEXT, metadata_json TEXT NOT NULL DEFAULT '{}',
      created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS character_form_assessments(
      assessment_id INTEGER PRIMARY KEY, glyph TEXT NOT NULL REFERENCES characters(glyph),
      character_form_type TEXT NOT NULL CHECK(character_form_type IN ('independent','compound')),
      evidence_status TEXT NOT NULL CHECK(evidence_status IN ('provisional','verified')),
      review_required INTEGER NOT NULL CHECK(review_required IN (0,1)),
      rationale TEXT NOT NULL, source_ids_json TEXT NOT NULL DEFAULT '[]',
      reviewer TEXT, created_at TEXT NOT NULL,
      taxonomy_concept_id TEXT REFERENCES notation_concept_refs(concept_id));
    CREATE TABLE IF NOT EXISTS character_decompositions(
      decomposition_id INTEGER PRIMARY KEY, glyph TEXT NOT NULL REFERENCES characters(glyph),
      script_profile TEXT NOT NULL,
      status TEXT NOT NULL CHECK(status IN ('candidate','approved','rejected','needs_review')),
      method TEXT NOT NULL, notes TEXT, parts_json TEXT NOT NULL,
      source_ids_json TEXT NOT NULL DEFAULT '[]', created_by TEXT, created_at TEXT NOT NULL,
      reviewed_by TEXT, reviewed_at TEXT, review_rationale TEXT,
      raw_expression TEXT, script_scope_json TEXT);
    CREATE TABLE IF NOT EXISTS decomposition_evidence(
      evidence_id INTEGER PRIMARY KEY, decomposition_id INTEGER NOT NULL REFERENCES character_decompositions(decomposition_id),
      source_id TEXT NOT NULL REFERENCES sources(source_id),
      document_id INTEGER REFERENCES source_documents(document_id),
      relation TEXT NOT NULL CHECK(relation IN ('supports','contradicts','context')),
      evidence_text TEXT NOT NULL, locator TEXT NOT NULL, created_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS research_runs(
      run_id INTEGER PRIMARY KEY, provider TEXT, status TEXT NOT NULL,
      started_at TEXT NOT NULL, finished_at TEXT NOT NULL, request_count INTEGER NOT NULL DEFAULT 0,
      candidate_count INTEGER NOT NULL DEFAULT 0, metadata_json TEXT NOT NULL DEFAULT '{}');
    CREATE TABLE IF NOT EXISTS research_candidates(
      candidate_row_id INTEGER PRIMARY KEY, run_id INTEGER NOT NULL REFERENCES research_runs(run_id),
      external_candidate_id TEXT, source_id TEXT NOT NULL REFERENCES sources(source_id),
      task_id TEXT, target_task_ids_json TEXT NOT NULL DEFAULT '[]', scope TEXT, node_id TEXT,
      domain TEXT, query_text TEXT, snippet TEXT,
      review_status TEXT NOT NULL DEFAULT 'discovered_unreviewed'
        CHECK(review_status IN ('discovered_unreviewed','reviewed','rejected')),
      candidate_json TEXT NOT NULL, created_at TEXT NOT NULL,
      UNIQUE(run_id,external_candidate_id,source_id));
    CREATE TABLE IF NOT EXISTS claims(
      claim_id INTEGER PRIMARY KEY, subject_type TEXT NOT NULL, subject_id TEXT NOT NULL,
      predicate TEXT NOT NULL, claim_text TEXT NOT NULL,
      status TEXT NOT NULL DEFAULT 'unreviewed'
        CHECK(status IN ('unreviewed','approved','rejected','needs_review')),
      created_by TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS claim_evidence(
      evidence_id INTEGER PRIMARY KEY, claim_id INTEGER NOT NULL REFERENCES claims(claim_id),
      source_id TEXT REFERENCES sources(source_id), document_id INTEGER REFERENCES source_documents(document_id),
      relation TEXT NOT NULL CHECK(relation IN ('supports','contradicts','context')),
      evidence_text TEXT NOT NULL, locator TEXT NOT NULL, created_at TEXT NOT NULL,
      CHECK(source_id IS NOT NULL OR document_id IS NOT NULL));
    CREATE TABLE IF NOT EXISTS review_decisions(
      decision_id INTEGER PRIMARY KEY, target_type TEXT NOT NULL CHECK(target_type IN ('claim','decomposition')),
      target_id INTEGER NOT NULL, decision TEXT NOT NULL CHECK(decision IN ('approve','reject','needs_review')),
      reviewer TEXT NOT NULL, rationale TEXT NOT NULL, decided_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS knowledge_revisions(
      revision_id INTEGER PRIMARY KEY, entity_type TEXT NOT NULL, entity_id TEXT NOT NULL,
      operation TEXT NOT NULL, actor TEXT, before_json TEXT, after_json TEXT, created_at TEXT NOT NULL);
    CREATE INDEX IF NOT EXISTS idx_research_candidates_status ON research_candidates(review_status);
    CREATE INDEX IF NOT EXISTS idx_research_candidates_node ON research_candidates(node_id);
    CREATE INDEX IF NOT EXISTS idx_claims_status ON claims(status);
    CREATE INDEX IF NOT EXISTS idx_decompositions_scope ON character_decompositions(glyph,script_profile);
    CREATE TABLE IF NOT EXISTS source_assessments(
      assessment_id INTEGER PRIMARY KEY, source_id TEXT NOT NULL REFERENCES sources(source_id),
      trust_status TEXT NOT NULL CHECK(trust_status IN ('trusted','provisional','rejected')),
      assessment_basis TEXT NOT NULL, assessed_by TEXT NOT NULL, assessed_at TEXT NOT NULL,
      scope_json TEXT NOT NULL DEFAULT '{}', metadata_json TEXT NOT NULL DEFAULT '{}');
    CREATE INDEX IF NOT EXISTS idx_source_assessments_source ON source_assessments(source_id,assessed_at);
    CREATE TABLE IF NOT EXISTS component_registry_entries(
      component_id TEXT PRIMARY KEY, glyph TEXT NOT NULL, script_profile TEXT NOT NULL,
      label TEXT, role TEXT, registry_status TEXT NOT NULL,
      source_id TEXT NOT NULL REFERENCES sources(source_id),
      document_id INTEGER NOT NULL REFERENCES source_documents(document_id),
      registry_version TEXT NOT NULL, metadata_json TEXT NOT NULL DEFAULT '{}',
      component_entity_id TEXT REFERENCES component_entities(component_entity_id),
      component_form_id TEXT REFERENCES component_forms(component_form_id),
      created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS notation_concept_refs(
      concept_id TEXT PRIMARY KEY, domain TEXT NOT NULL, taxonomy_file TEXT NOT NULL, taxonomy_status TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS component_entities(
      component_entity_id TEXT PRIMARY KEY, canonical_label TEXT NOT NULL, component_type TEXT NOT NULL DEFAULT 'component',
      taxonomy_concept_id TEXT REFERENCES notation_concept_refs(concept_id), source_id TEXT REFERENCES sources(source_id),
      identity_status TEXT NOT NULL CHECK(identity_status IN ('candidate','reviewed','approved','rejected','legacy_unreviewed')),
      metadata_json TEXT NOT NULL DEFAULT '{}', created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS component_forms(
      component_form_id TEXT PRIMARY KEY, component_entity_id TEXT NOT NULL REFERENCES component_entities(component_entity_id),
      glyph TEXT NOT NULL, script_profile TEXT, form_kind TEXT NOT NULL, form_status TEXT NOT NULL,
      metadata_json TEXT NOT NULL DEFAULT '{}', created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS character_decomposition_parts(
      part_id INTEGER PRIMARY KEY, decomposition_id INTEGER NOT NULL REFERENCES character_decompositions(decomposition_id) ON DELETE CASCADE,
      parent_part_id INTEGER REFERENCES character_decomposition_parts(part_id) ON DELETE CASCADE, sequence INTEGER NOT NULL,
      node_type TEXT NOT NULL CHECK(node_type IN ('component','operator','unknown')),
      component_entity_id TEXT REFERENCES component_entities(component_entity_id),
      component_form_id TEXT REFERENCES component_forms(component_form_id),
      source_registry_entry_id TEXT REFERENCES component_registry_entries(component_id),
      taxonomy_concept_id TEXT REFERENCES notation_concept_refs(concept_id),
      component_glyph TEXT, operator_glyph TEXT, role TEXT, position TEXT, raw_token TEXT,
      metadata_json TEXT NOT NULL DEFAULT '{}', UNIQUE(decomposition_id,parent_part_id,sequence));
    CREATE INDEX IF NOT EXISTS idx_decomposition_parts_parent ON character_decomposition_parts(decomposition_id,parent_part_id,sequence);
    CREATE TRIGGER IF NOT EXISTS trg_decomposition_part_parent_same_decomposition_insert
    BEFORE INSERT ON character_decomposition_parts
    WHEN NEW.parent_part_id IS NOT NULL AND NOT EXISTS (
      SELECT 1 FROM character_decomposition_parts p
      WHERE p.part_id=NEW.parent_part_id AND p.decomposition_id=NEW.decomposition_id)
    BEGIN SELECT RAISE(ABORT,'parent part must belong to the same decomposition'); END;
    CREATE TRIGGER IF NOT EXISTS trg_decomposition_part_parent_same_decomposition_update
    BEFORE UPDATE OF parent_part_id,decomposition_id ON character_decomposition_parts
    WHEN NEW.parent_part_id IS NOT NULL AND NOT EXISTS (
      SELECT 1 FROM character_decomposition_parts p
      WHERE p.part_id=NEW.parent_part_id AND p.decomposition_id=NEW.decomposition_id)
    BEGIN SELECT RAISE(ABORT,'parent part must belong to the same decomposition'); END;
    CREATE TRIGGER IF NOT EXISTS trg_decomposition_part_form_entity_match_insert
    BEFORE INSERT ON character_decomposition_parts
    WHEN NEW.component_form_id IS NOT NULL AND NEW.component_entity_id IS NOT NULL AND NOT EXISTS (
      SELECT 1 FROM component_forms f WHERE f.component_form_id=NEW.component_form_id
      AND f.component_entity_id=NEW.component_entity_id)
    BEGIN SELECT RAISE(ABORT,'component form must belong to the referenced component entity'); END;
    CREATE TRIGGER IF NOT EXISTS trg_decomposition_part_form_entity_match_update
    BEFORE UPDATE OF component_form_id,component_entity_id ON character_decomposition_parts
    WHEN NEW.component_form_id IS NOT NULL AND NEW.component_entity_id IS NOT NULL AND NOT EXISTS (
      SELECT 1 FROM component_forms f WHERE f.component_form_id=NEW.component_form_id
      AND f.component_entity_id=NEW.component_entity_id)
    BEGIN SELECT RAISE(ABORT,'component form must belong to the referenced component entity'); END;
    CREATE INDEX IF NOT EXISTS idx_component_entities_label ON component_entities(canonical_label);
    CREATE INDEX IF NOT EXISTS idx_component_forms_glyph ON component_forms(glyph,script_profile);
    CREATE INDEX IF NOT EXISTS idx_component_registry_glyph ON component_registry_entries(glyph,script_profile);
    

    CREATE TABLE IF NOT EXISTS character_knowledge_documents(
      glyph TEXT PRIMARY KEY REFERENCES characters(glyph) ON DELETE CASCADE,
      knowledge_schema_version TEXT NOT NULL,
      knowledge_status TEXT NOT NULL CHECK(knowledge_status IN ('unknown','candidate','source_supported','reviewed','validated')),
      knowledge_json TEXT NOT NULL,
      created_at TEXT NOT NULL,
      updated_at TEXT NOT NULL
    );
    CREATE INDEX IF NOT EXISTS idx_character_knowledge_status
      ON character_knowledge_documents(knowledge_status,glyph);

    CREATE TABLE IF NOT EXISTS import_batches(
      batch_id TEXT PRIMARY KEY,
      package_sha256 TEXT NOT NULL UNIQUE CHECK(length(package_sha256)=64),
      package_schema_version TEXT NOT NULL,
      importer_name TEXT NOT NULL,
      importer_version TEXT NOT NULL,
      imported_by TEXT NOT NULL,
      imported_at TEXT NOT NULL,
      counts_json TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS import_record_map(
      record_id INTEGER PRIMARY KEY,
      batch_id TEXT NOT NULL REFERENCES import_batches(batch_id),
      record_type TEXT NOT NULL CHECK(record_type IN ('source','document','claim','character','character_form','component_registry_entry')),
      external_namespace TEXT NOT NULL,
      external_record_id TEXT NOT NULL,
      local_record_id TEXT NOT NULL,
      source_id TEXT REFERENCES sources(source_id),
      document_id INTEGER REFERENCES source_documents(document_id),
      payload_sha256 TEXT NOT NULL CHECK(length(payload_sha256)=64),
      payload_json TEXT NOT NULL,
      created_at TEXT NOT NULL,
      UNIQUE(batch_id,record_type,external_namespace,external_record_id)
    );
    CREATE INDEX IF NOT EXISTS idx_import_record_map_external
      ON import_record_map(record_type,external_namespace,external_record_id);
    CREATE INDEX IF NOT EXISTS idx_import_record_map_local
      ON import_record_map(record_type,local_record_id);

    CREATE TRIGGER IF NOT EXISTS trg_import_record_map_target_insert
    BEFORE INSERT ON import_record_map
    WHEN NOT (
      (NEW.record_type='source' AND EXISTS(SELECT 1 FROM sources WHERE source_id=NEW.local_record_id)) OR
      (NEW.record_type='document' AND EXISTS(SELECT 1 FROM source_documents WHERE CAST(document_id AS TEXT)=NEW.local_record_id)) OR
      (NEW.record_type='claim' AND EXISTS(SELECT 1 FROM claims WHERE CAST(claim_id AS TEXT)=NEW.local_record_id)) OR
      (NEW.record_type='character' AND EXISTS(SELECT 1 FROM characters WHERE glyph=NEW.local_record_id)) OR
      (NEW.record_type='character_form' AND EXISTS(SELECT 1 FROM character_form_assessments WHERE CAST(assessment_id AS TEXT)=NEW.local_record_id)) OR
      (NEW.record_type='component_registry_entry' AND EXISTS(SELECT 1 FROM component_registry_entries WHERE component_id=NEW.local_record_id))
    )
    BEGIN SELECT RAISE(ABORT,'import mapping target does not exist or has wrong type'); END;
    CREATE TRIGGER IF NOT EXISTS trg_import_record_map_target_update
    BEFORE UPDATE OF record_type,local_record_id ON import_record_map
    WHEN NOT (
      (NEW.record_type='source' AND EXISTS(SELECT 1 FROM sources WHERE source_id=NEW.local_record_id)) OR
      (NEW.record_type='document' AND EXISTS(SELECT 1 FROM source_documents WHERE CAST(document_id AS TEXT)=NEW.local_record_id)) OR
      (NEW.record_type='claim' AND EXISTS(SELECT 1 FROM claims WHERE CAST(claim_id AS TEXT)=NEW.local_record_id)) OR
      (NEW.record_type='character' AND EXISTS(SELECT 1 FROM characters WHERE glyph=NEW.local_record_id)) OR
      (NEW.record_type='character_form' AND EXISTS(SELECT 1 FROM character_form_assessments WHERE CAST(assessment_id AS TEXT)=NEW.local_record_id)) OR
      (NEW.record_type='component_registry_entry' AND EXISTS(SELECT 1 FROM component_registry_entries WHERE component_id=NEW.local_record_id))
    )
    BEGIN SELECT RAISE(ABORT,'import mapping target does not exist or has wrong type'); END;

    CREATE TABLE IF NOT EXISTS import_decomposition_records(
      record_id INTEGER PRIMARY KEY,
      batch_id TEXT NOT NULL REFERENCES import_batches(batch_id),
      source_id TEXT NOT NULL REFERENCES sources(source_id),
      document_id INTEGER NOT NULL REFERENCES source_documents(document_id),
      external_record_id TEXT NOT NULL,
      decomposition_id INTEGER NOT NULL REFERENCES character_decompositions(decomposition_id),
      payload_sha256 TEXT NOT NULL CHECK(length(payload_sha256)=64),
      payload_json TEXT NOT NULL,
      created_at TEXT NOT NULL,
      UNIQUE(source_id,document_id,external_record_id)
    );
    CREATE INDEX IF NOT EXISTS idx_import_decomposition_records_local
      ON import_decomposition_records(decomposition_id);
