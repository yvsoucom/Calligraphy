Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Layer 1 Architecture and Code Audit — 2026-12-19

**Repository:** `yvsoucom/Calligraphy`  
**Branch:** `research/three-layer-agi`  
**Audited branch head before this report:** `c2c12a5ecf1598881500224a0bea5a559f90ee7a`  
**Scope:** all 105 tracked Layer-1 file entries were inventoried; key Python modules, JSON records/schemas, README files, tests, import references, and directory relationships were inspected. This was a static GitHub-source audit. Python tests and runtime workflows were not executed.

## Executive assessment

The three-layer architecture is conceptually sound, but Layer 1 has accumulated several generations of code and data whose boundaries do not yet match the intended architecture. The primary structural problem is that reusable knowledge, source corpora, feedback, and curricula are nested under `notation_authoring/`, while another knowledge foundation sits under `notation_system_develop/knowledge/`. There are effectively several parallel homes for knowledge.

Do not perform a large one-shot directory move. First define a canonical Layer-1 information architecture, then migrate in small steps with import/path updates and tests. Preserve legacy formats and assets until consumers have been migrated.

## 1. Existing Layer-1 inventory

- `agents/`: currently contains the legacy `gen_score_agent.py` AI-artist/performance-parameter generator.
- `dialogue/`: SQLite dialogue and knowledge persistence, JSONL import/export, CLI, schema, and snapshot.
- `docs/`: roadmap, human-learning analogy, dialogue log, and dated research decisions.
- `knowledge/`: dialogue knowledge extractor/retriever plus a five-script institutional source catalog and one reference image.
- `notation_system_develop/`: source discovery, evidence records, research orchestration, notation/code proposals, conservative routing, Kaishu foundation knowledge, and exploratory symbolic-score tools.
- `notation_authoring/`: score authoring, legacy score JSON generation, image extraction, reference-source corpora, knowledge records, feedback schema/exporter, and curriculum tools/data.

## 2. Findings by severity

### Critical — functional defects

**L1-01. Character library loader points to a nonexistent path.**  
File: `notation_authoring/score_json/characterLibrary.py`.  
The loader constructs `layer2_notation/character_library/`; the tracked library is under `layer2_notation/notation_instance/character_library/`. It also ignores its `base_dir` argument and uses the default category `Kaishu` while the directory name is lowercase `kaishu`. As a result, existing character templates are not found by the current loader under the repository layout.

**L1-02. Legacy score generator can fabricate semantic annotations.**  
File: `notation_authoring/score_json/generate_score.py`.  
When a template is absent or fields are missing, the generator supplies claims such as a default structural description, character size, vertical line direction, rhythm beats, gesture, interval rhythm, and stroke-action descriptions. These are not marked as inferred/default values in a provenance-aware way. This conflicts with the project's evidence policy and can turn missing knowledge into apparent calligraphy facts. Missing template data should remain explicitly unknown/untranscribed unless a named rule and evidence source justify the default.

**L1-03. Hint value is accidentally a tuple.**  
The expression assigning `hint_template` has a trailing comma, making the value a one-element tuple. The output therefore does not preserve the expected hint object shape. Add a focused regression test before repairing the legacy generator.

### High — stale paths and architecture boundaries

**L1-04. Curriculum references the pre-merge catalogue path.**  
File: `notation_authoring/curricula/kaishu_jingyesi_foundation_v0.1.json`.  
Its `exemplar_catalogue` value still points to `notation_authoring/reference_resources/kaishu_exemplar_catalogue.json`, although the catalogue is now at `notation_authoring/reference_source/kaishu_exemplar_catalogue.json`. This audit pass corrects that pointer.

**L1-05. Knowledge has three overlapping homes.**  
Current homes include `layer1_intelligence/knowledge/`, `notation_system_develop/knowledge/`, and `notation_authoring/knowledge_records/`. These represent different kinds of knowledge (catalogs, foundational knowledge, structured claims) but the directory boundaries imply separate ownership. A single Layer-1 knowledge area with typed subdirectories would make the data lifecycle clearer.

**L1-06. Reference-source corpus is nested under notation authoring.**  
`notation_authoring/reference_source/` contains institutional catalogs, source manifests, source snapshots, source images, and rights/provenance metadata. These sources are reused by research and learning as well as authoring. Their long-term home should be a shared Layer-1 knowledge/source area, not an authoring-only package.

**L1-07. Curricula and RSL feedback are authoring subdirectories.**  
`curricula/` and `feedback_schema/` are learning and feedback-loop components. RSL feedback is produced by Layer 3 and interpreted/reviewed by Layer 1; it is not itself a notation authoring operation. Give learning and feedback a dedicated Layer-1 home.

**L1-08. AI artist score enrichment is placed in the wrong layer.**  
File: `layer1_intelligence/agents/gen_score_agent.py`.  
It assigns stochastic pressure curves, width, ink wetness, gesture trajectories, and step parameters to strokes. These are concrete performance/implementation parameters and belong conceptually in Layer 3 (performer profiles/performance realization), not the Layer-1 intelligence agent package. Existing callers include the legacy `cwsr.py` and `notation_authoring/rawscoregen.py`; migrate callers and preserve a compatibility entry point before moving it.

**L1-09. Layer-1 score-generation modules mix semantic authoring and rendering.**  
`score_authoring.py`, `score_symbol.py`, and `notation_system_develop/score_symbolic/` include PDF generation/layout behavior. Layer 1 should author semantic notation and metadata; Layer 3 should own PDF/SVG rendering engines. Layer 1 may invoke a renderer and store the resulting artifact with the Layer-2 notation instance, but should not own rendering implementation logic.

**L1-10. Legacy Shu Dao instance is used as a schema contract.**  
`score_authoring.py` loads a specific `shu_dao_score.json` instance to infer the legacy field structure. A concrete score instance is not a stable schema. Move the contract into a versioned JSON Schema under Layer 2 notation-system schemas, and have the authoring tool validate against that schema. Preserve the existing instance as an example/witness, not as the schema authority.

**L1-11. Image extractor is experimental perception, not notation authoring ground truth.**  
`raw_score_gen/raw_score_generate.py` uses thresholding, connected components, skeletonization, a 9×9 grid, and geometric heuristics to emit stroke candidates. Connected components are not necessarily individual written strokes; touching strokes can merge and disconnected parts can split. Component traversal order is not historical stroke order, and geometric slope heuristics are not reliable calligraphic classification. Keep outputs explicitly provisional and never promote them directly into canonical Layer-2 notation without evidence/review. Its location should ultimately reflect an experimental Layer-1 image-observation/acquisition tool, not a canonical score author.

### Medium — reliability, governance, and maintainability

**L1-12. Curriculum evidence gate is weaker than its data model suggests.**  
`select_next_exercise.py` reads `available_source_types` but does not use `verified_source_ids` to verify that the evidence inventory contains actual reviewed source records. It also treats `required_source_types` as an OR condition (any one listed type satisfies the requirement). Clarify whether each exercise requires all types or at least one, then encode that explicitly and test it. The `status` field is also not used as a hard eligibility gate; document whether it is descriptive or normative.

**L1-13. Feedback/curriculum integration has no dedicated tests.**  
The current tests cover dialogue storage, knowledge extraction/retrieval, and the research workflow. No dedicated tests were found for the RSL feedback exporter, curriculum signal integration, curriculum selection, or JSON Schema conformance. Add tests for pending/rejected/accepted records, unknown signals, duplicate feedback IDs, missing hashes, evidence requirements, and rights blockers.

**L1-14. Knowledge extraction is an English-cue heuristic.**  
`knowledge/extractor.py` identifies candidate statements using English phrases such as “should”, “means”, and “because”. It is not a semantic or Chinese-language extractor. Its documentation correctly calls it a deterministic baseline; keep that limitation prominent and do not describe it as general knowledge extraction.

**L1-15. Verified-only retrieval can still include dialogue.**  
`EvidenceRetriever.retrieve(..., verified_only=True)` filters unverified knowledge items, but dialogue can still be included unless `include_dialogue=False`. The README discloses this. The CLI's `--verified-only` wording should make this distinction unmistakable or default to excluding unverified dialogue.

**L1-16. SQLite connection lifetime is inconsistent.**  
`DialogueStore` defines a closing `_connection()` context manager, but multiple methods use `with self._connect() as c`. The sqlite3 connection context manager commits/rolls back but does not itself guarantee connection closure. Standardize on the closing context manager and test repeated operations/resource cleanup.

**L1-17. Repository-root handling in the unified agent is incomplete.**  
`NotationSystemAgent` resolves the local catalog and evidence-store paths relative to the process working directory, while `repository_root` is used for code review. Either resolve all repository-relative paths against the supplied root or explicitly document that callers must run from the repository root.

**L1-18. MIT header coverage is inconsistent.**  
Several Layer-1 Python modules (including dialogue store/CLI and knowledge extractor/retriever) do not carry the repository's standard copyright/license header. Normalize headers in a dedicated mechanical pass; do not mix licensing edits with behavioral changes.

**L1-19. Runtime evidence-store policy is ambiguous.**  
The research CLI defaults to writing `notation_system_develop/research_data/evidence.jsonl`, but this generated JSONL path is not covered by the current local-data ignore rules. Decide whether evidence is a deliberately versioned research artifact or private/runtime state. If it is runtime state, move it under `data/layer1_intelligence/` and ignore it; if it is research history, define curation and commit rules.

## 3. Recommended target organization

This is a proposed target, not a set of moves performed in this audit:

```text
layer1_intelligence/
├── agents/                 # Layer-1 orchestration and research agents only
├── dialogue/               # Conversation capture, persistence, retrieval
├── knowledge/
│   ├── catalogs/           # Cross-script and exemplar catalogues
│   ├── foundations/        # General and script-specific learning foundations
│   ├── records/            # Typed, evidence-linked knowledge records
│   ├── schemas/            # Knowledge-record schemas
│   ├── sources/            # Source manifests, source snapshots and assets
│   └── acquisition/        # Experimental image/document observation tools
├── notation_system_develop/
│   ├── research/           # Discovery, evidence, synthesis, proposals
│   └── symbolic_design/    # Exploratory notation-symbol design
├── notation_authoring/     # Semantic authoring and validation interfaces
├── learning/
│   ├── curricula/
│   └── feedback/
└── docs/
```

Keep Layer-2 notation definitions and notation instances in Layer 2. Keep concrete brush-performance profiles, pressure/ink/gesture execution, PDF/SVG renderers, and simulators in Layer 3. Shared cross-layer tests remain at repository root.

## 4. Migration sequence

1. Repair and test the character-library path, category normalization, and hint tuple defect.
2. Remove implicit semantic defaults from the legacy score generator; preserve unknown/untranscribed states and add tests.
3. Correct all stale catalogue/source paths and add a repository path-integrity test.
4. Consolidate `notation_system_develop/knowledge/` and `notation_authoring/knowledge_records/` into the canonical `knowledge/` structure; update all imports and references.
5. Move source manifests/assets to `knowledge/sources/` only after preserving IDs, source URLs, rights, hashes, and download scripts.
6. Move curricula and feedback into `learning/`; retain RSL's Layer-3-to-Layer-1 boundary and immutable reference/candidate hashes.
7. Move the legacy AI-artist performance parameter generator to Layer 3, updating `cwsr.py` and legacy callers or preserving a temporary compatibility wrapper.
8. Split PDF/SVG renderer implementation from Layer-1 score authoring and symbolic design.
9. Replace concrete-instance-as-schema dependencies with versioned Layer-2 JSON Schemas.
10. Normalize MIT headers, runtime data paths, tests, and documentation after behavioral migrations.

## 5. Changes made in this audit pass

- Corrected the curriculum's `exemplar_catalogue` path to the merged `reference_source/` directory.
- Removed a duplicate catalogue bullet from `reference_source/README.md`.
- Added this full audit report and appended a summary to `layer1_intelligence/docs/dialogue_log.md`.

No source assets, knowledge records, curriculum content, score instances, or legacy generators were deleted or relocated in this audit pass.

## 6. Validation and limitations

- Confirmed branch and tracked Layer-1 inventory from the Git tree.
- Inspected the relevant Python modules, schemas, curricula, source catalogues, tests, README instructions, and code-search references.
- Confirmed the stale catalogue path and updated it.
- No Python interpreter, local checkout, dependency environment, or test runner was available through the GitHub source inspection workflow. Therefore no test suite, CLI, score-generation, PDF, or image-extraction execution is claimed.
- This is a static architecture/code audit, not a runtime validation or expert calligraphy review.
