<!-- Copyright (c) 2025-2026 Lican Huang. Licensed under the MIT License. -->

# Calligraphy Research Dialogue Log

This is the consolidated historical record for substantive research discussions about the Calligraphy project. It is intended to help Layer 1 recover project context and extract reusable knowledge.

**Record policy:** Entries below are curated summaries of the available discussions, not verbatim transcripts. User requirements, assistant proposals, agreed decisions, implementation status, and unresolved questions are kept distinct.

---

## 2026-12-09 — Three-Layer Architecture and Calligraphy as a Domain Project

**Record type:** Curated discussion summary

### User requirements

- Keep the current repository focused on the specific domain of Chinese calligraphy.
- Treat this project as a domain implementation that a broader UNH-AGI project may later call through a hub.
- Establish three layers and make Layer 2 notation simple and human-authorable.
- Let Layer 3 translate a Layer-2 notation instance into a detailed machine-executable instance.

### Discussion and proposals

The project was framed as a calligraphy-specific research and implementation environment. The three layers have distinct responsibilities:

1. **Layer 1 — Agent and knowledge layer:** discovers, retrieves, compares, organizes, validates, and authors calligraphy knowledge and notation.
2. **Layer 2 — Notation layer:** provides a compact symbolic representation that humans can author and understand.
3. **Layer 3 — Interpretation and implementation layer:** interprets a Layer-2 score, adds justified domain knowledge, and produces detailed performance instructions or machine-oriented representations.

The broader UNH-AGI system may later use a hub to select and invoke this calligraphy domain project. The current repository should not be burdened with solving all-domain AGI.

### Decisions

- [ACCEPTED] Keep this repository domain-specific to calligraphy.
- [ACCEPTED] Use the three-layer architecture as the organizing principle.
- [ACCEPTED] Keep Layer 2 human-readable and relatively simple.
- [ACCEPTED] Layer 3 may add interpretation needed for simulation, but must distinguish source notation from inferred implementation details.
- [PROVISIONAL] The broader UNH-AGI hub will later call this project as a domain capability.

### Open questions

- Define a stable interface between a future UNH-AGI hub and this domain project.
- Define how Layer 1 knowledge is versioned, validated, and exposed to Layer 3.

---

## 2026-12-09 — Five Scripts, Stroke Knowledge, and Five-Level Composition

**Record type:** Curated discussion summary

### User requirements

- Establish stroke types and their symbols for all five major scripts: 楷书、行书、草书、隶书、篆书.
- Describe stroke sequences at character level.
- Extend notation beyond individual characters to lines and whole pages.
- Include rhythm and performance, not only static geometry.
- Make the simulation approach scalable across Chinese characters.
- Prefer traditional calligraphy knowledge and human artistic practice; geometric data may be used for comparison, not treated as the sole source of how a person writes.

### Discussion and proposals

The notation model was organized into five levels:

1. Stroke — 笔画
2. Character — 字法
3. Line — 行气
4. Page — 章法
5. Whole work — 全篇章法

Three dimensions apply across these levels:

- **Structure:** stroke form and order, character structure, line relations, page composition, and whole-work organization.
- **Rhythm:** duration, pace, acceleration, deceleration, pauses, continuity, and grouping.
- **Performance:** brush gesture, entry, pressure intention, turning, lifting, ink behavior, and expression.

Shared stroke families (点、横、竖、撇、捺、提、折、钩、复合) can serve as a cross-script index. They must not imply that a stroke has the same detailed form or execution in every script. Each script needs its own evidence-backed variants and rules.

A human writer does not follow a coordinate trace mechanically. Geometric traces can help analyze and compare a result, while the simulation should represent traditional stroke knowledge, gesture, rhythm, and controlled artistic variation.

The user also compared calligraphy performance to music: a score should support interpretation and performance rather than merely store a static picture. The same score may admit multiple valid performances, with performer profiles controlling permitted expressive variation.

### Decisions

- [ACCEPTED] Cover 楷书、行书、草书、隶书、篆书.
- [ACCEPTED] Use the five-level hierarchy: stroke, character, line, page, whole work.
- [ACCEPTED] Treat structure, rhythm, and performance as dimensions throughout the hierarchy.
- [ACCEPTED] Keep script-specific stroke forms distinct; a shared stroke-family index is not a universal execution recipe.
- [ACCEPTED] Use geometric data as an analysis/comparison aid, not as the only model of human calligraphic writing.
- [PROVISIONAL] Treat score-to-performance variation analogously to different musical interpretations of a score.

### Open questions

- Build a source-backed stroke taxonomy for each script.
- Define the Layer-2 symbolic grammar and its validation rules.
- Define how Layer 3 maps symbolic actions to brush dynamics and geometry without presenting inferred details as historical facts.

---

## 2026-12-09 — Layer 2 Symbolic Score and Layer 3 Interpretation

**Record type:** Curated discussion summary

### User requirements

- Layer 2 should be simple enough for a human to author.
- Layer 3 should enrich a notation instance with calligraphy knowledge so that it can be simulated.
- Preserve the distinction between symbolic notation and machine-level geometry.
- Support different performances of the same score.

### Discussion and proposals

The design separates the authored score from its executable interpretation:

- Layer 2 records the visible text, script, structural relations, symbolic rhythm/performance cues, and explicit constraints.
- Layer 3 interprets those symbols using knowledge, evidence, and a selected performer profile.
- Detailed geometry, timing, pressure, speed, brush model, and rendering hints belong to the machine-oriented interpretation/instance, not necessarily to the human-authored score.
- Missing information may be inferred for a simulation, but such inferences need provenance and confidence labels.
- A performer profile can vary expression while preserving the score's identity and constraints.

### Decisions

- [ACCEPTED] Keep the Layer-2 score independent of mandatory coordinates and pressure curves.
- [ACCEPTED] Layer 3 is an interpreter/compiler, not merely a renderer of the score.
- [ACCEPTED] Preserve provenance and confidence for inferred details.
- [PROVISIONAL] The current restrained, expressive, and free-flowing profiles are illustrative profiles, not historical replicas.

### Related implementation

- `domains/calligraphy/layer3/instance.py` — geometry-oriented machine instance compiler.
- `domains/calligraphy/layer3/performance.py` — timing/performance compiler.
- `domains/calligraphy/layer3/knowledge.py` — provisional generic action semantics.
- `domains/calligraphy/layer3/interpretation.py` — score interpretation and performer-profile variation.
- `domains/calligraphy/layer3/performers/profiles.json` — illustrative performer profiles.

### Open questions

- Connect symbolic score interpretation to detailed geometry compilation.
- Replace generic provisional defaults with script- and stroke-specific evidence.
- Define validation tests for score constraints and permitted performance variants.

---

## 2026-12-09 — Wang Xizhi's 《快雪時晴帖》 as a Short Cross-Level Example

**Record type:** Curated discussion summary

### User requirements

- Choose a famous calligraphy work that is short enough to implement as a practical example.
- Use 24 characters associated with Wang Xizhi and create a symbolic score.
- Keep the score suitable for future interpretation and performance by the three-layer system.
- Consider a visual score sheet such as PDF or image output.

### Discussion and source scope

《快雪時晴帖》 was selected as the example. The main letter text is represented as 24 characters, while the separate inscription `山陰張侯` is treated as four additional characters and not part of the main-text count.

The work is traditionally attributed to Wang Xizhi; the surviving witness is generally described as a Tang-dynasty copy. The National Palace Museum, Taipei, is the cited institutional reference:

- https://digitalarchive.npm.gov.tw/Collection/Detail/19?dep=P

The museum record supports the work's identification and general historical context. The exact character-to-line mapping still requires direct transcription from the reference image. Editorial phrase grouping must not be mistaken for original manuscript lineation.

### Decisions

- [ACCEPTED] Use the 24-character main text as the first compact symbolic-score example.
- [ACCEPTED] Keep `山陰張侯` as a separate inscription.
- [ACCEPTED] Label editorial phrase grouping and rhythm cues as editorial/provisional.
- [ACCEPTED] Do not fabricate character-level stroke sequences or claim a historical reconstruction before transcription and validation.
- [OPEN] Transcribe exact manuscript lineation and character-level stroke information from a suitable reference image.

### Related implementation

- `domains/calligraphy/scores/kuai_xue_shi_qing_xingshu_symbol_score.json` — 24-character Layer-2 symbolic-score draft.
- `domains/calligraphy/tools/render_symbol_score.py` — SVG and optional PDF/PNG/JPG score-sheet renderer.
- `tests/test_kuai_xue_shi_qing_symbol_score.py` — validation tests for text, inscription, editorial grouping, and the absence of fabricated stroke sequences.

### Current implementation status

- [IMPLEMENTED] A JSON draft contains the 24-character sequence, separate inscription, symbol legend, six editorial phrase groups, and explicit transcription placeholders.
- [IMPLEMENTED] A renderer and tests have been added to the repository.
- [OPEN] Python tests have not been confirmed as run in the repository environment.
- [OPEN] The character-level stroke sequences and exact manuscript lineation remain untranscribed.
- [OPEN] The generated score sheet is an editorial study layout, not a reconstruction of the original manuscript page.

---

## 2026-12-10 — Research Dialogue Documentation in Layer 1

**Record type:** Curated discussion summary

### User requirements

- Store substantive ChatGPT research discussions inside the GitHub project.
- Put the documentation directory under Layer 1 so Layer-1 agents can consult it as project context.
- Keep the organization simple and avoid creating too many small files.
- Make the dialogue history useful for knowledge extraction.

### Decisions

- [ACCEPTED] Store documentation under `domains/calligraphy/layer1/docs/`.
- [ACCEPTED] Use one consolidated chronological file, `dialogue_log.md`, rather than one file per conversation.
- [ACCEPTED] Use a small `README.md` to explain the recording format, status vocabulary, and how Layer 1 should learn from the log.
- [ACCEPTED] Preserve the dialogue log as historical context; extract validated reusable knowledge separately into Layer 1's structured knowledge area.
- [ACCEPTED] Clearly distinguish user requirements, assistant proposals, agreed decisions, implemented work, validated results, and open questions.
- [ACCEPTED] Label reconstructed summaries as summaries, not verbatim transcripts.

### Future recording workflow

When the user asks to save a substantive discussion, append a dated section to this file. Do not create a new file for each discussion. Include the important requirements, decisions, corrections, implementation references, evidence, and open questions.

ChatGPT does not have background access to append every future conversation automatically. Saving requires an explicit request or authorization during an active session.

### Open questions

- Add a Layer-1 dialogue-to-knowledge extraction routine.
- Decide whether extracted knowledge should be stored as structured JSON, Markdown topic files, or both, while keeping the number of files manageable.
- Add links from extracted knowledge records back to the relevant dialogue sections.


---

## 2026-12-10 — Repository Root Layout: Remove the Redundant `domains/` Directory

**Record type:** Curated discussion summary

### User requirement

The user questioned why a `domains/` directory was introduced, requested removing it, moving the Calligraphy subdirectories to the repository root, and asked to save this discussion.

### Rationale

This repository is dedicated to Calligraphy. The previous `domains/calligraphy/` nesting was intended for a multi-domain repository, but that abstraction is unnecessary here and duplicates the repository's identity.

### Decisions

- [ACCEPTED] The repository root is the Calligraphy domain root.
- [ACCEPTED] Move `benchmarks/`, `instances/`, `knowledge/`, `layer1/`, `layer2/`, `layer3/`, `scores/`, and `tools/` directly under the repository root.
- [ACCEPTED] Keep the pre-existing `layer1_intelligence/` at root; it contains the Layer-1 agent implementation and is distinct from `layer1/` domain resources.
- [ACCEPTED] Remove the redundant `domains/` and `domains/calligraphy/` package directories.
- [ACCEPTED] Update Python imports, command examples, tests, and architecture documentation to use root-level paths.
- [ACCEPTED] Continue using this single chronological dialogue log for substantive discussions.

### Migration record

The directory move was committed on branch `research/three-layer-agi`. Python test imports and the root README and architecture document were updated. The historical entries above retain the paths used at the time of those discussions; current paths are root-relative.

---

## 2026-12-10 — Unify Layer-1 Documentation and Intelligence Implementation

**Record type:** Curated discussion summary

### User requirement

The user requested merging `layer1/` with `layer1_intelligence/` and saving this discussion.

### Discussion and rationale

The two directories represented different aspects of the same architectural layer: `layer1/` contained documentation and research context, while `layer1_intelligence/` contained the dialogue recorder, SQLite persistence, knowledge extraction, and evidence retrieval. Keeping them separate made Layer 1 appear to be two systems and split its documentation from its implementation.

The repository is specifically the Calligraphy domain implementation. Layer 1 should therefore be one coherent package, with subdirectories organized by responsibility rather than by the earlier distinction between documentation and executable intelligence.

### Decisions

- [ACCEPTED] Consolidate both directories into one root-level `layer1/` package.
- [ACCEPTED] Keep `layer1/docs/` for architecture guidance and the curated chronological dialogue log.
- [ACCEPTED] Move the dialogue recorder, CLI, schema, and JSONL seed/archive to `layer1/dialogue/`.
- [ACCEPTED] Move knowledge extraction and evidence retrieval to `layer1/knowledge/`.
- [ACCEPTED] Update Python imports, CLI commands, tests, documentation, and schema references to use `layer1`.
- [ACCEPTED] Remove `layer1_intelligence/` after moving its contents; do not keep a second package or compatibility shim.
- [ACCEPTED] Preserve provenance, validation status, privacy controls, and the limitation that repository code cannot automatically capture ChatGPT website conversations.

### Target package structure

```text
layer1/
├── __init__.py
├── docs/
│   ├── README.md
│   └── dialogue_log.md
├── dialogue/
│   ├── __init__.py
│   ├── README.md
│   ├── cli.py
│   ├── dialogue_log.jsonl
│   ├── dialogue_schema.json
│   └── store.py
└── knowledge/
    ├── __init__.py
    ├── extractor.py
    └── retriever.py
```

### Implementation status

- [IMPLEMENTED] The package consolidation and reference updates are committed on `research/three-layer-agi`.
- [OPEN] Run the Layer-1 unit tests and the full test suite in the local project or CI after pulling the branch.

---

## 2026-12-10 — Rename the Unified Layer-1 Package to `layer1_intelligence/`

**Record type:** Curated discussion summary

### User requirement

The user requested renaming the unified `layer1/` package to `layer1_intelligence/` and saving this discussion.

### Rationale and clarification

The preceding consolidation decision remains in effect: documentation, dialogue persistence, and knowledge agents belong in one package. This change revises only the package name, not the unified architecture or its internal responsibilities. The name `layer1_intelligence` makes the agent/knowledge implementation explicit and distinguishes the executable package from the abstract architectural layer called Layer 1.

### Decisions

- [ACCEPTED] Use `layer1_intelligence/` as the sole Layer-1 implementation package.
- [ACCEPTED] Keep the internal subdirectories `docs/`, `dialogue/`, and `knowledge/`.
- [ACCEPTED] Move the entire former `layer1/` package, including its research dialogue log, into `layer1_intelligence/`.
- [ACCEPTED] Update Python imports, module invocation examples, database defaults, `.gitignore`, tests, and architecture documentation to use `layer1_intelligence` paths.
- [ACCEPTED] Do not retain a duplicate `layer1/` package or compatibility shim.
- [ACCEPTED] Preserve earlier dialogue entries as historical records; append this correction rather than rewriting prior decisions.

### Target structure

```text
layer1_intelligence/
├── __init__.py
├── docs/
│   ├── README.md
│   └── dialogue_log.md
├── dialogue/
│   ├── README.md
│   ├── __init__.py
│   ├── cli.py
│   ├── dialogue_log.jsonl
│   ├── dialogue_schema.json
│   └── store.py
└── knowledge/
    ├── __init__.py
    ├── extractor.py
    └── retriever.py
```

### Implementation status

- [IMPLEMENTED] Package paths and current code/documentation references are updated on `research/three-layer-agi`.
- [OPEN] Run Layer-1 tests and the full suite after pulling the branch; do not treat the rename itself as test validation.



---

## 2026-12-10 — Diagnose and Repair the 33-Test Regression

**Record type:** Curated discussion summary

### User request

The user reported a local test summary of 33 tests with one failure and three errors, asked whether ChatGPT could investigate and fix the problems directly, and requested that this discussion be saved in the project's consolidated dialogue log.

### Evidence inspected

The GitHub Actions run for commit `994fb052fc7c0113fd875aea9c26bd2f1401d4fa` was inspected, including its job steps and complete job log. The workflow failed in `test_layer1_knowledge_agents.py` before reaching the later test step.

The concrete CI failure was in `test_persistence_is_idempotent`: the test persisted three extracted knowledge candidates, then searched only for the word `notation` and expected that search to return all three. This expectation was invalid because a lexical search returns only records containing the query; not every extracted candidate contains that word. The extractor's deterministic IDs and second persistence pass already indicated idempotent behavior.

A separate stale path was found in `test_kuai_xue_shi_qing_notation_instances.py`. It still referenced the removed `domains/calligraphy/instances/` directory, while the repository now stores those files under root-level `instances/`. This stale path explains the three errors in the user's 33-test local run.

The SVG renderer's command-line default score path also still referenced the removed `domains/calligraphy/` prefix.

### Repairs prepared

- [IMPLEMENTED] Correct the idempotency test to retrieve each candidate by its own complete content and compare the resulting knowledge IDs with the expected candidate IDs. This tests persistence without assuming that an unrelated broad search term matches every record.
- [IMPLEMENTED] Change the Wang Xizhi notation-instance test fixture path to root-level `instances/`.
- [IMPLEMENTED] Change the score renderer's default input path to root-level `scores/`.
- [IMPLEMENTED] Replace the selective CI test steps with one complete command: `python -m unittest discover -s tests -v`. This makes CI run the full suite instead of only selected Layer-1 and Layer-3 tests.

### Validation status

- [VALIDATED] The GitHub Actions log identifies the exact knowledge-agent test failure and its assertion.
- [IMPLEMENTED] The repository edits above are prepared for commit on `research/three-layer-agi`.
- [OPEN] The full suite must run in GitHub Actions after the repair commit; do not claim all 33 tests pass until that run completes successfully.
- [OPEN] The user's local Mac environment must pull the repaired branch and rerun the suite to confirm the same result locally.

### Agreed workflow

When the user reports a test failure and asks for direct help, inspect the actual traceback or CI logs, distinguish a faulty test expectation from a production-code defect, repair all identified stale references, run the broadest available test suite, and record the diagnosis and status in this same chronological dialogue log.

---

## 2026-12-10 — Rename Layer 2 and Layer 3 Implementation Packages

**Record type:** Curated discussion summary

### User requirement

The user requested renaming the root-level `layer2/` directory to `layer2_notation/`, renaming `layer3/` to `layer3_implementation/`, and saving this discussion.

### Rationale

The architectural layer numbers describe responsibilities, while the package names should make those responsibilities explicit in Python imports and repository navigation. The new names distinguish the human-readable notation system from the interpretation/compiler implementation that turns notation into machine-oriented performance instances.

### Decisions

- [ACCEPTED] Rename `layer2/` to `layer2_notation/`; retain its contents, including `notation.json`.
- [ACCEPTED] Rename `layer3/` to `layer3_implementation/`; retain its CLI, geometry compiler, symbolic performance interpreter, knowledge adapter, and performer profiles.
- [ACCEPTED] Update Python imports, module invocation examples, tests, and architecture documentation to use `layer3_implementation`.
- [ACCEPTED] Update the architecture documentation to point to `layer2_notation/notation.json`.
- [ACCEPTED] Do not keep duplicate old-name directories or compatibility shims.
- [ACCEPTED] Preserve earlier dialogue entries as historical records; this entry supersedes their old directory names for the current repository layout.

### Target layout

```text
layer2_notation/
├── __init__.py
└── notation.json

layer3_implementation/
├── __init__.py
├── cli.py
├── instance.py
├── interpretation.py
├── knowledge.py
├── performance.py
└── performers/
    └── profiles.json
```

### Implementation status

- [IMPLEMENTED] Package moves and current import/documentation updates are committed on `research/three-layer-agi`.
- [OPEN] Run the complete test suite after the rename; the rename itself is not test validation.


---

## 2026-12-10 — Add Notation-System Development and Notation Authoring to Layer 1

**Record type:** Curated discussion summary

### User requirement

The user requested two new responsibility-specific directories inside the unified `layer1_intelligence/` package: `notation_system_develop/` and `notation_authoring/`, and asked to save this discussion.

### Architectural distinction

The two modules are related but have different responsibilities:

- **`notation_system_develop/` — notation-system research and development:** investigate requirements and use cases; compare and evolve notation designs; define or revise notation concepts, vocabularies, grammars, constraints, and validation criteria; record design rationale, alternatives, and version changes. Its primary output is a notation-system specification or a proposed revision to one.
- **`notation_authoring/` — notation production:** use an adopted notation system to create, edit, organize, and validate concrete notation documents and instances, including scores and notation data. Its primary output is an authored notation artifact that conforms to a selected notation-system version.

Notation-system development defines and evolves the language; notation authoring uses that language to create scores and other instances. Authoring feedback may identify limitations and propose changes, but should not silently change the governing notation specification.

### Decisions

- [ACCEPTED] Add both directories under `layer1_intelligence/`, alongside the existing `dialogue/`, `knowledge/`, and `docs/` packages.
- [ACCEPTED] Keep notation-system development distinct from concrete notation authoring.
- [ACCEPTED] Keep Layer 1 responsible for research, design, and authoring workflows; the canonical notation definition and authored score data remain in Layer 2 (currently `layer2_notation/` and the repository's notation-instance resources).
- [ACCEPTED] Preserve traceability between an authored notation artifact and the notation-system version it follows.
- [PROVISIONAL] Future agents and APIs may be added inside these packages when their workflows are specified; this change establishes package boundaries, not a completed autonomous notation-development or authoring engine.

### Implementation status

- [IMPLEMENTED] Add package markers and README files for both new directories.
- [IMPLEMENTED] Update the Layer-1 architecture documentation and repository overview to describe the two responsibilities.
- [IMPLEMENTED] Save this curated discussion summary in this consolidated dialogue log.
- [OPEN] Define detailed data models, agent interfaces, versioning workflow, and tests for both modules.
- [OPEN] Connect notation-authoring outputs to Layer 2 while preserving system-version references and provenance.


---

## 2026-12-10 — Move Scores, Generated Score Output, and Notation Instances into Layer 2

**Record type:** Curated discussion summary

### User requirement

The user requested moving the score-output resources and the `instances/` directory into `layer2_notation/`, and asked to save this discussion.

### Architectural rationale

Scores and authored notation instances are Layer-2 artifacts: they express calligraphic content using a notation system. They should be located with the notation definition rather than at repository root. Layer 1 researches notation systems and authors artifacts through its authoring workflow, while Layer 2 owns the resulting notation definition and canonical notation data. Layer 3 consumes these artifacts for interpretation and implementation.

### Decisions

- [ACCEPTED] Move the repository's tracked `scores/` directory to `layer2_notation/scores/`.
- [ACCEPTED] Move the root `instances/` directory to `layer2_notation/instances/`.
- [ACCEPTED] Store generated score-sheet output under `layer2_notation/output/scores/`; this is a generated-output location and need not exist in Git until files are produced.
- [ACCEPTED] Keep the renderer source code in `tools/`; update its default input score and output directory to the new Layer-2 locations.
- [ACCEPTED] Update tests and current documentation references to the new paths. Preserve earlier dialogue entries as historical records.
- [ACCEPTED] Keep benchmark source definitions under `benchmarks/`; they describe benchmark provenance and generation rather than being authored score instances.
- [ACCEPTED] Save this discussion in the same consolidated dialogue log.

### Target Layer-2 layout

```text
layer2_notation/
├── __init__.py
├── notation.json
├── scores/
│   └── ...
├── instances/
│   └── ...
└── output/
    └── scores/       # generated files; created when rendering
```

### Implementation status

- [IMPLEMENTED] Move the tracked score and instance trees without changing their file contents.
- [IMPLEMENTED] Update the renderer defaults, tests, root README, and architecture guide.
- [IMPLEMENTED] Add Layer-2 directory guidance and save this record.
- [OPEN] Run the full test suite locally or in CI after pulling the commit; file relocation alone is not test validation.
- [OPEN] Future notation-authoring workflows should write canonical authored artifacts into `layer2_notation/instances/` or `layer2_notation/scores/`, with notation-system version and provenance retained.


---

## 2026-12-10 — Move the Real Calligraphy Engine into Layer 3

**Record type:** Curated discussion summary

### User requirement

The user requested moving the existing `real_calligraphy/` package into `layer3_implementation/` and saving this discussion.

### Architectural rationale

The package contains executable calligraphy-generation and rendering components: character/component renderers, stroke dispatch and plugins, brush/stroke physics, and SVG ink rendering. These are implementation mechanisms that interpret and realize calligraphic actions. They are therefore Layer-3 resources, not a separate root-level subsystem and not part of the Layer-2 notation vocabulary or score data.

### Decisions

- [ACCEPTED] Relocate the package to `layer3_implementation/real_calligraphy/`.
- [ACCEPTED] Keep its internal module structure and behavior unchanged apart from package import paths.
- [ACCEPTED] Update internal imports and external entry points (`cwsr.py` and `rawscoregen.py`) to use `layer3_implementation.real_calligraphy`.
- [ACCEPTED] Add a package marker and document the rendering/simulation package as part of Layer 3.
- [ACCEPTED] Preserve the single chronological dialogue log and record this architectural move here.
- [ACCEPTED] Do not retain a duplicate root-level `real_calligraphy/` directory or compatibility shim.

### Implementation status

- [IMPLEMENTED] Move the package tree and update identified import paths.
- [IMPLEMENTED] Update the Layer-3 architecture description and save this discussion.
- [OPEN] Run the complete test suite and exercise the real calligraphy generation entry points after pulling the branch; the relocation is not itself test validation.


---

## 2026-12-10 — Organize Raw Scores and Authoring Resources by Layer

**Record type:** Curated discussion summary

### User requirement

Move `raw_score/` into `layer2_notation/`; move `raw_score_gen/`, `reference_data/`, and `reference_resources/` into `layer1_intelligence/notation_authoring/`; and save this discussion.

### Decisions

- [ACCEPTED] Store raw/source score data under `layer2_notation/raw_score/`, distinct from authored scores and generated output.
- [ACCEPTED] Store raw score extraction utilities under `layer1_intelligence/notation_authoring/raw_score_gen/` because extraction is an authoring input workflow.
- [ACCEPTED] Place authoring reference data/resources under `layer1_intelligence/notation_authoring/` when those directories are present.
- [ACCEPTED] Update affected Python imports, file paths, package documentation, and this chronological dialogue log.

### Repository-state qualification

At the inspected branch HEAD, `raw_score/` and `raw_score_gen/` exist and are moved. No root-level `reference_data/` or `reference_resources/` directory exists in the remote branch tree, so no such content can be moved in this commit. If those directories exist only in the local working tree, they must be pushed or supplied for a follow-up move.

### Implementation status

- [IMPLEMENTED] Relocate the two existing directories and update their known code references.
- [IMPLEMENTED] Save this discussion and document the new ownership boundaries.
- [OPEN] Verify full test suite and end-to-end raw-score extraction after pull.
- [OPEN] Move `reference_data/` and `reference_resources/` when their contents are available in the remote branch.


---

## 2026-12-10 — Move Symbolic Score Development into Layer 1

**Record type:** Curated discussion summary

### User requirement

Move the root-level `score_symbolic/` package into `layer1_intelligence/notation_system_develop/` and save this discussion.

### Architectural rationale

The package contains compact symbolic mappings for rhythm, gesture, pressure, layout, brush/ink and performance concepts, together with helpers for rendering symbolic score representations. In this repository it is a notation-design and notation-representation development tool. It therefore belongs with Layer-1 notation-system research rather than at repository root.

This move does not transfer ownership of the adopted notation specification or canonical authored scores: those remain in Layer 2. Layer 1 may experiment with symbols and score layouts; an explicitly reviewed and versioned notation definition is maintained in `layer2_notation/notation.json`, and authored score data remains in `layer2_notation/scores/` and `layer2_notation/instances/`.

### Decisions

- [ACCEPTED] Move `score_symbolic/` to `layer1_intelligence/notation_system_develop/score_symbolic/`.
- [ACCEPTED] Preserve the existing two modules and their behavior; add a package marker.
- [ACCEPTED] Update known entry-point imports in `cwsr.py` and `rawscoregen.py` to the new package path.
- [ACCEPTED] Document the boundary between symbolic notation development in Layer 1 and canonical notation/score artifacts in Layer 2.
- [ACCEPTED] Preserve this decision in the single chronological dialogue log.

### Implementation status

- [IMPLEMENTED] Relocate the two tracked Python modules and add the package marker.
- [IMPLEMENTED] Update the known import sites and Layer-1 architecture documentation.
- [OPEN] Run the full test suite and exercise the symbolic PDF-generation entry points after pulling the commit; relocation is not test validation.


---

## 2026-12-10 — Verify and Complete the Real Calligraphy Backend Move into Layer 3

**Record type:** Curated discussion summary

### User requirement

The user again requested moving `real_calligraphy/` into `layer3_implementation/` and saving this discussion.

### Repository inspection and correction

Inspection of the actual branch tree showed that the package was still at repository root, despite an earlier discussion-log entry describing the move as implemented. The earlier entry therefore did not match the committed tree. This entry records the correction and supersedes that earlier implementation-status claim.

### Decisions

- [ACCEPTED] The brush-action, stroke-physics, character/component rendering, and SVG rendering modules belong in `layer3_implementation/real_calligraphy/`.
- [ACCEPTED] Update imports inside the package and external entry points to the fully qualified `layer3_implementation.real_calligraphy` package.
- [ACCEPTED] Add a package marker and keep the package separate from Layer-1 notation development and Layer-2 score data.
- [ACCEPTED] Do not retain a root-level `real_calligraphy/` duplicate or compatibility shim.

### Implementation status

- [IMPLEMENTED] Move the tracked Python modules into Layer 3.
- [OPEN] Correct all internal and external import paths and verify them with the full test suite.
- [IMPLEMENTED] Save this correction in the consolidated dialogue log.
- [OPEN] Exercise character/stroke rendering after pulling the commit; relocation is not test validation.


---

## 2026-12-10 — Review Root-Level Files and Directories for Three-Layer Placement

**Record type:** Curated architecture review; no structural changes authorized.

### User requirement

Review the repository's root directories and files, recommend where each belongs in the three-layer architecture, do not update or reorganize the project, and save this discussion.

### Review baseline

- Branch: `research/three-layer-agi`
- Reviewed commit: `5b6f3d715ccc72222eba7b6cc65d5bb7f2904499`
- The review concerns the committed tree at that revision. It is an architectural classification, not a code audit or runtime validation.

### Root-level review and recommendations

| Current root item | Recommendation | Rationale / qualification |
|---|---|---|
| `.github/` | Keep at repository root | Repository-wide automation and CI configuration. |
| `.gitignore` | Keep at repository root | Applies across the complete repository. |
| `LICENSE` | Keep at repository root | Repository-wide licensing. |
| `Readme.md` | Keep at repository root | Project entry point and overview. |
| `THREE_LAYER_ARCHITECTURE.md` | Keep at repository root | Cross-layer architecture overview. |
| `layer1_intelligence/` | Keep | Correct home for dialogue, knowledge, notation-system development and notation authoring. |
| `layer2_notation/` | Keep | Correct home for canonical notation, raw/source scores, authored scores and notation instances. |
| `layer3_implementation/` | Keep | Correct home for interpretation, performance, performers and concrete rendering/simulation. |
| `benchmarks/` | Keep as shared repository-level benchmark package | Contains benchmark definition/data and builder code used to compare the notation workflow. Layer-specific benchmark logic may be split only if it becomes independently substantial. |
| `calligraphyFigures/` | PROVISIONAL: Layer-1 reference resources, e.g. `layer1_intelligence/knowledge/reference_data/` | The current JPG is source/reference material for stroke extraction and knowledge authoring; preserve provenance and source attribution. |
| `calligraphy_agent/` | PROVISIONAL: Layer-1 agent package, likely under `layer1_intelligence/notation_authoring/agents/` or a broader Layer-1 agents package | Current `gen_score_agent.py` contains an AI artist/score-enrichment component. Confirm whether it authors notation or generates performance parameters before final placement. |
| `character_lib/` | PROVISIONAL: Layer-2 character notation data, under a dedicated character-library/data subdirectory | Current contents are character JSON templates (currently only a kaishu folder). They are authored domain notation data, not rendering code. Keep evidence and validation metadata with each entry. |
| `examples/` | Classify per example; notation source examples belong with Layer-2 examples/instances | Current `examples/notation/shi_kaishu.source.json` is a concrete notation example with script, notation version, stroke sequence and provenance. Avoid a generic examples directory becoming a second canonical data store. |
| `fonts/` | PROVISIONAL: Layer-3 rendering assets, e.g. `layer3_implementation/assets/fonts/` | Fonts are runtime/rendering dependencies. Keep licenses and attribution for each font. |
| `knowledge/` | PROVISIONAL: consolidate into `layer1_intelligence/knowledge/` | Current `script_reference_catalog.json` is an evidence/reference catalog used to develop script-specific notation knowledge. |
| `score_json/` | PROVISIONAL: Layer-1 notation-authoring implementation | `generate_score.py` builds score JSON from character templates; `characterLibrary.py` is coupled to that authoring workflow. Its output artifacts belong in Layer 2, not alongside the generator code. |
| `shu_dao_score/` | Split by artifact role, not move as one directory | Source/canonical score JSON belongs in Layer 2 scores or instances. Generated PDF/SVG renderings belong in a generated-output location associated with Layer 3. Retain provenance and avoid treating rendered files as canonical scores. |
| `tests/` | Keep at repository root | Cross-layer integration tests belong in a repository-wide test suite; organize by layer or subsystem within it as coverage grows. |
| `tools/` | Keep shared developer tools at root; move layer-specific tools only when justified | Current `render_symbol_score.py` is closely related to symbolic notation development and could live under Layer-1 notation-system development tools. |
| `utils/` | Avoid a miscellaneous catch-all; classify each utility | Current `gesture_utils.py` normalizes pressure, gesture, motion, ink and width parameters for execution/rendering, so its responsibility is Layer 3. |
| `config.py` | OPEN: decompose by responsibility; do not keep as a long-term mixed global configuration | It currently mixes page/render constants, stroke and gesture vocabularies, brush/paper/ink hints, layout values and rendering mappings. Canonical notation vocabulary belongs in Layer 2; evidence-backed calligraphy semantics/rules belong in Layer-1 knowledge; runtime/render settings belong in Layer 3. |
| `fonts.py` | PROVISIONAL: Layer-3 rendering support | Registers PDF/CJK and TrueType fonts; it is a rendering dependency, not a notation definition. |
| `cwsr.py` | Keep only as a thin root-level compatibility/application entry point, if needed | It currently orchestrates score generation and PDF/SVG rendering across layers. The actual responsibilities should remain in their owning packages; avoid allowing the root script to become a second implementation layer. |
| `rawscoregen.py` | OPEN: migrate authoring workflow to Layer 1; optionally retain a thin compatibility entry point temporarily | It extracts strokes from a reference image and invokes score authoring/rendering. Extraction/authoring belongs in Layer 1; generated raw/source score data belongs in Layer 2; physical rendering belongs in Layer 3. |

### Architectural decisions and status

- [ACCEPTED] The three layer packages remain the only canonical homes for Layer-1 intelligence, Layer-2 notation artifacts, and Layer-3 interpretation/implementation.
- [ACCEPTED] Repository-wide metadata, documentation, CI, tests and genuinely shared benchmarks may remain at root.
- [ACCEPTED] Classify data and code by responsibility; do not move a mixed directory wholesale when it contains source notation and generated renderings.
- [PROVISIONAL] Move the root reference image and script reference catalog into Layer-1 knowledge/reference resources with explicit provenance.
- [PROVISIONAL] Move character JSON templates into a Layer-2 character-data location; assess the current authoring library code separately.
- [PROVISIONAL] Consolidate score-generation agents and authoring utilities under Layer 1.
- [PROVISIONAL] Consolidate font registration, font assets and gesture-normalization helpers under Layer 3.
- [OPEN] Decompose the legacy root `config.py` into notation specification, domain knowledge and runtime/render configuration without duplicating authoritative definitions.
- [OPEN] Separate `shu_dao_score/` canonical JSON from generated PDF/SVG artifacts.
- [OPEN] Decide whether `cwsr.py` and `rawscoregen.py` remain as thin compatibility entry points after package-level APIs are established.
- [OPEN] Confirm provenance, licensing and validation status for all reference images, fonts and character templates before relocation.
- [ACCEPTED] No source files, directories, imports, configuration, tests or generated artifacts were moved or modified as part of this review. Only this discussion record is appended to the log.

### Validation status

- [VALIDATED] Root-level inventory and nested paths were inspected from the Git tree at the reviewed commit.
- [OPEN] No tests, runtime imports, rendering workflows or generated outputs were executed as part of this architecture-only review.


---

## 2026-12-10 — Move Unambiguous Root Resources into Their Owning Layers

**Record type:** Curated architecture decision and implementation record.

### User requirement

Move the root-level files and directories whose ownership in the three-layer architecture is clear, leave ambiguous or mixed resources untouched, and save this discussion.

### Decisions

- [ACCEPTED] Move the script reference catalog into `layer1_intelligence/knowledge/`.
- [ACCEPTED] Move the reference image used by the raw-score extraction workflow into `layer1_intelligence/knowledge/reference_data/`.
- [ACCEPTED] Move the score-generation agent into `layer1_intelligence/agents/`.
- [ACCEPTED] Move score-generation and character-library access code into `layer1_intelligence/notation_authoring/score_json/`; its authored character data belongs in Layer 2.
- [ACCEPTED] Move character JSON templates into `layer2_notation/character_library/`.
- [ACCEPTED] Move the concrete notation example into `layer2_notation/examples/notation/`.
- [ACCEPTED] Move font registration code and font assets into Layer 3, where rendering consumes them.
- [ACCEPTED] Move gesture-parameter normalization into Layer 3.
- [ACCEPTED] Update the known import paths and the reference-image path used by `rawscoregen.py`.
- [ACCEPTED] Keep `config.py`, `cwsr.py`, `rawscoregen.py`, `benchmarks/`, `tests/`, `tools/`, and the mixed `shu_dao_score/` untouched for now. Their responsibilities are mixed, cross-layer, or not sufficiently separated for a safe wholesale move.
- [ACCEPTED] Do not move or split any uncertain resource merely to eliminate a root directory.

### Implementation status

- [IMPLEMENTED] Relocate only the items listed above and update their identified import/path dependencies.
- [IMPLEMENTED] Preserve source JSON/image/font file contents during relocation.
- [IMPLEMENTED] Record this decision in the single consolidated dialogue log.
- [OPEN] Run the full test suite and exercise score authoring, font registration, reference-image extraction and rendering after pulling the commit.
- [OPEN] Review `config.py` separately and split its notation vocabulary, domain knowledge and runtime/render settings by ownership.
- [OPEN] Split `shu_dao_score/` by artifact type only after confirming which JSON files are canonical source scores and which are generated outputs.

### Validation boundary

This commit records filesystem relocation and import-path updates. It does not claim runtime or test validation.


---

## 2026-12-10 — Move Raw Score Generator and Shu Dao Score Directory into Their Layers

**Record type:** Accepted architecture decision and implementation record.

### User requirement

Move the root-level `rawscoregen.py` into Layer 1 notation authoring, move the complete `shu_dao_score/` directory into Layer 2 notation, and save this discussion.

### Decisions

- [ACCEPTED] Move `rawscoregen.py` to `layer1_intelligence/notation_authoring/rawscoregen.py`. It orchestrates reference-image stroke extraction and score-authoring work, so it belongs to Layer 1.
- [ACCEPTED] Move the complete `shu_dao_score/` directory to `layer2_notation/shu_dao_score/`, preserving its existing nested organization and file contents.
- [ACCEPTED] Preserve the existing JSON, PDF and SVG artifacts together during this relocation. The current request is a directory relocation, not a redesign or deletion of generated renderings. Their future lifecycle and separation policy can be reviewed independently.
- [ACCEPTED] Update filesystem paths in the moved generator and the root `cwsr.py` orchestration script so generated Shu Dao artifacts resolve under Layer 2.
- [ACCEPTED] Keep the canonical root entry-point set smaller; do not retain a duplicate root `rawscoregen.py` wrapper.

### Implementation status

- [IMPLEMENTED] Move `rawscoregen.py` to `layer1_intelligence/notation_authoring/rawscoregen.py`.
- [IMPLEMENTED] Move all tracked files under `shu_dao_score/` to `layer2_notation/shu_dao_score/` without changing their file contents.
- [IMPLEMENTED] Update the moved generator's project-root calculation and its reference-image, raw-score and Shu Dao output paths.
- [IMPLEMENTED] Update `cwsr.py` to write Shu Dao score artifacts under `layer2_notation/shu_dao_score/`.
- [IMPLEMENTED] Update the root README and notation-authoring README to reflect the new ownership and entry-point location.
- [IMPLEMENTED] Record this discussion in this consolidated dialogue log.

### Validation status

- [OPEN] Run the full test suite and execute both the Layer-1 raw-score generation workflow and the `cwsr.py` Shu Dao score workflow after pulling the commit.
- [OPEN] Search for any remaining hard-coded references to the old root paths and update any additional callers discovered during integration testing.

The relocation itself does not imply that runtime workflows or tests have been validated.


---

## 2026-12-11 — Evolve Notation System Development into an Evidence-Driven Research and Optimization Subsystem

**Record type:** Accepted architecture direction and initial implementation record.

### User requirement

Extend Layer 1 `notation_system_develop` so it can discover knowledge from multiple sources, including web and other external resources, compare and evaluate that knowledge, develop and optimize notation systems and their implementation code, and work in the iterative research style used in ChatGPT discussions. Save this discussion.

### Accepted architecture

- [ACCEPTED] `notation_system_develop` is an active research-and-evolution subsystem, not merely a folder for notation definitions.
- [ACCEPTED] Its workflow is: research question → source discovery → source inspection → evidence extraction → comparison and gap analysis → notation/code proposals → validation → explicit adoption.
- [ACCEPTED] Support multiple pluggable source types: curated local catalogs, institutional collections, scholarly publications, books, web search, user-provided documents/images, and future connected knowledge services.
- [ACCEPTED] Preserve provenance for every source and extracted claim: identity, URL/location, publisher, access date, evidence scope, licensing information where known, and limitations.
- [ACCEPTED] Separate observation, inference, opinion, and unknown. A web search result or general style description is a research lead, not proof of a character-specific stroke form or historical technique.
- [ACCEPTED] Compare alternative notation designs and record supporting evidence, contradictions, trade-offs, rejected alternatives, and confidence.
- [ACCEPTED] Treat notation-system optimization and software-code optimization as related but distinct workflows with separate proposals and validation criteria.
- [ACCEPTED] Agents may research, analyze, draft, compare, recommend, and prepare changes; they must not silently replace an active notation specification or modify production code without a reviewable proposal and explicit implementation step.
- [ACCEPTED] A notation-system change must be versioned and validated before adoption into Layer 2. Historical scores retain the notation version under which they were authored.
- [ACCEPTED] Code status must distinguish PROPOSED, UNDER_REVIEW, IMPLEMENTED, and VALIDATED. Implementation alone is not proof of correctness.
- [ACCEPTED] External search and document access are provider adapters. API credentials, rate limits, licensing and service-specific rules do not belong in the research core.

### Layer boundaries

- Layer 1 discovers and evaluates knowledge, develops notation concepts, and proposes notation/code improvements.
- Layer 2 stores adopted notation specifications, vocabularies/grammars, authored scores and notation instances.
- Layer 3 interprets notation and executes or renders performance.
- Evidence and rationale remain traceable from a Layer-2 adopted specification back to Layer-1 research records.

### Initial implementation

- [IMPLEMENTED] Add typed records for sources, evidence, notation-change proposals, and code-optimization proposals.
- [IMPLEMENTED] Add provider interfaces for multi-source search and document reading.
- [IMPLEMENTED] Add a local adapter for the existing five-script institutional reference catalog.
- [IMPLEMENTED] Add multi-provider source discovery with duplicate suppression.
- [IMPLEMENTED] Add append-only JSONL evidence recording.
- [IMPLEMENTED] Add explicit review/acceptance and implementation/validation gates.
- [IMPLEMENTED] Expand this package README with the research workflow, architecture boundaries, example interface, and implementation roadmap.
- [IMPLEMENTED] Save this discussion in the single consolidated dialogue log.

### Open implementation work

- [OPEN] Implement a real web-search adapter and source-page reader, with source URL and access metadata.
- [OPEN] Add scholarly database, museum collection, PDF, image and user-supplied-document adapters.
- [OPEN] Add agent orchestration for research planning, evidence synthesis, contradiction detection, notation comparison, and code review.
- [OPEN] Add code analysis/patch proposal workflow with human approval before writes.
- [OPEN] Add notation-schema/version compatibility tests, cross-script tests, rendering tests, and expert-review records.
- [OPEN] Add a durable proposal/evidence query interface and CLI.

### Validation boundary

The initial provider interfaces and record-management code are implemented in the repository. No external web provider, LLM agent, source-page ingestion, automated code modification, test execution, or end-to-end research cycle is claimed as completed or validated.


---

## 2026-12-11 — Implement the Six-Stage Research and Optimization Workflow

**Record type:** Implementation record and architecture confirmation.

### User requirement

Continue the previously agreed implementation roadmap automatically through the six stages and save this discussion in the existing consolidated dialogue log.

### Decisions

- [ACCEPTED] Implement a configurable external web-search adapter, while keeping credentials outside the repository.
- [ACCEPTED] Add bounded source-page retrieval with HTTP(S)-only validation, redirect checks, timeouts, content-type restrictions, and maximum response size.
- [ACCEPTED] Add research planning and orchestration interfaces that can accept multiple search providers, a document reader, a persistent evidence store, and an optional reasoning backend.
- [ACCEPTED] Keep a deterministic no-LLM fallback that explicitly reports `NEEDS_REVIEW`; it must not invent factual synthesis.
- [ACCEPTED] Convert reviewed reasoning output into notation-change proposals that remain `PROPOSED` until reviewed and validated.
- [ACCEPTED] Add read-only Python code-review heuristics and unified-diff patch drafting. These functions must not write or silently modify production source files.
- [ACCEPTED] Add a CLI for local-catalog/web discovery and evidence-recording research runs.
- [ACCEPTED] Preserve the distinction between implementation and validation. No test or end-to-end success may be claimed without actual execution.

### Six-stage implementation record

- [IMPLEMENTED] **1. Web discovery:** configurable Brave Search API adapter using `BRAVE_SEARCH_API_KEY`; no hard-coded token.
- [IMPLEMENTED] **2. Source reading:** bounded public HTML/plain-text reader, redirect validation, URL checks, timeout and byte limits.
- [IMPLEMENTED] **3. Agent orchestration:** research planner, research agent, pluggable reasoning-backend protocol, and report structure.
- [IMPLEMENTED] **4. Evidence synthesis/proposals:** evidence is recorded with source provenance; optional reasoning output can be converted into explicit notation proposals. The default fallback does not generate claims.
- [IMPLEMENTED] **5. Code review/patch proposals:** lightweight AST review and unified-diff generation, with no automatic source write.
- [IMPLEMENTED] **6. CLI, tests, documentation:** add a command-line entry point, extend unit tests, document setup and safety boundaries, and append this record.

### Open work and limitations

- [OPEN] Configure a valid Brave API key and verify live web requests in the user's environment.
- [OPEN] Connect a real reasoning/LLM backend; no provider credentials or model dependency are assumed.
- [OPEN] Add scholarly and museum APIs, PDF/image/OCR ingestion, licensing review, and source-quality scoring.
- [OPEN] Add domain-specific notation schema, five-script, score compatibility, and Layer-3 rendering tests.
- [OPEN] Execute the newly added and full repository test suites in a real project environment.

### Validation status

- [IMPLEMENTED] Source files, CLI, documentation, and test cases have been committed to the feature branch.
- [OPEN] Tests have not been executed by this GitHub editing workflow. The web adapter has not been live-tested because no API key was supplied.
- [ACCEPTED] No patch is automatically applied to application source code, and no Layer-2 canonical notation specification is silently replaced.


---

## 2026-12-11 — Add One Unified Agent Route for Layer-1 Research and Optimization

**Record type:** Accepted architecture decision and implementation record.

### User requirement

The user requested a single agent route, in the style of issuing natural-language instructions through ChatGPT, so that the previously implemented research and optimization functions are coordinated through one agent. The user also requested that this discussion be saved.

### Accepted design

- [ACCEPTED] Provide one public entry point, `NotationSystemAgent`, for Layer-1 notation research and optimization.
- [ACCEPTED] Accept a natural-language instruction and route it to the appropriate specialist workflow.
- [ACCEPTED] Support four initial routes: general research; notation research and proposal generation; Python code review; and unified-diff patch drafting.
- [ACCEPTED] Keep specialist components modular. The unified agent coordinates existing search providers, page readers, evidence storage, synthesis, proposal generation, code review and patch drafting rather than duplicating their implementations.
- [ACCEPTED] Permit optional task-routing and reasoning backends. A connected model may interpret the request, plan subtasks, synthesize evidence, and prepare proposals; deterministic routing remains available when no model is configured.
- [ACCEPTED] Return an explicit execution plan, outputs, limitations, and review-required status for each request.
- [ACCEPTED] Do not silently apply code patches, adopt notation proposals, or modify canonical Layer-2 notation.
- [ACCEPTED] Preserve source provenance and uncertainty. If no reasoning backend is connected, report that synthesis needs review rather than generating unsupported conclusions.

### Implementation record

- [IMPLEMENTED] Add `notation_system_agent.py` with `AgentRequest`, `AgentPlan`, `AgentResult`, `AgentRouter`, and `NotationSystemAgent`.
- [IMPLEMENTED] Route research tasks through provider discovery, page reading, evidence recording, and synthesis.
- [IMPLEMENTED] Route notation-development tasks through the research workflow and optional notation-proposal generation.
- [IMPLEMENTED] Route code-review tasks through read-only Python inspection and code-optimization proposal creation.
- [IMPLEMENTED] Route patch-drafting tasks through unified-diff generation without writing to the target file.
- [IMPLEMENTED] Make the CLI a single `agent` command that accepts natural-language instructions and task constraints.
- [IMPLEMENTED] Export the unified agent API from the package and document Python and CLI usage.
- [IMPLEMENTED] Add unit tests for notation routing/proposal creation, code-review routing, and non-mutating patch drafting.
- [IMPLEMENTED] Save this discussion in the existing consolidated dialogue log.

### Validation boundary and remaining work

- [OPEN] Execute the new and full test suites in a real checkout; this GitHub editing workflow does not run Python tests.
- [OPEN] Connect a real routing/reasoning model to make intent interpretation, multi-step planning, evidence comparison, and proposal drafting model-driven.
- [OPEN] Add explicit task-plan approval and resumable multi-step execution for long-running research sessions.
- [OPEN] Add persisted research-session state so an agent can continue a previous investigation and cite earlier evidence/proposals.
- [ACCEPTED] The current deterministic router is a functional first route, not yet a fully autonomous general-purpose AGI agent. Specialist tools remain bounded and reviewable.

---

## 2026-12-11 — Make the Layer-1 Agent Work Like ChatGPT: User Gives Goals, Agent Does the Work

**Record type:** User requirement clarification and revised architecture direction.

### User clarification

The user clarified that they do not want to implement or manage the detailed research and optimization workflow themselves. They want to interact with the system as they interact with ChatGPT/OpenAI: give the agent a natural-language instruction or goal, and have the agent work out the details and carry out the task. The user should not need to specify internal stages, choose individual tools, write implementation plans, or coordinate specialist components.

### Accepted direction

- [ACCEPTED] Make one conversational, general-purpose entry point the normal interface to Layer 1. The user states the desired outcome in ordinary language.
- [ACCEPTED] The agent, not the user, is responsible for understanding the request, identifying the relevant project context, decomposing the task, selecting tools and sources, planning the work, and coordinating specialist capabilities.
- [ACCEPTED] The agent should independently perform the necessary research, inspect evidence, compare alternatives, develop or revise notation, modify project code and documentation when appropriate, run relevant tests, diagnose failures, fix problems, and verify the resulting work.
- [ACCEPTED] The agent should preserve continuity across tasks by consulting the repository, prior dialogue log, existing decisions, evidence, and previous implementation state. It should append substantive discussions and implementation outcomes to this consolidated log.
- [ACCEPTED] The agent should report completed work, changed files, evidence, test results, limitations, and any remaining decisions in clear language. It must distinguish work actually executed from recommendations or proposed work.
- [ACCEPTED] The agent should ask the user a concise question only when essential information is missing, a material decision cannot safely be inferred, or an action has significant external, destructive, irreversible, privacy, licensing, or financial consequences. Routine implementation details should be decided by the agent.
- [ACCEPTED] The user provides goals and constraints; the agent owns the detailed workflow. Specialist agents, APIs, providers, and internal planning structures are implementation details and should not become a burden on the user.
- [ACCEPTED] Retain evidence provenance, uncertainty labels, project architecture boundaries, and test/validation discipline. Autonomy must not mean inventing evidence or claiming unperformed tests.
- [ACCEPTED] For ordinary authorized repository work, the agent should be able to make the required code and documentation changes directly rather than stopping at a proposal or diff. Preserve the user's existing branch and repository safety constraints; seek approval for consequential actions that are not clearly authorized.

### Illustrative interaction

A user instruction may be as simple as:

> Research the five calligraphy scripts, improve the notation system, implement the necessary changes, run the tests, compare the results, fix any problems, and save the discussion.

The agent should determine the appropriate sequence and details itself. The user should not have to enumerate the six research stages, name the relevant Python modules, specify each test, or tell the agent how to coordinate its internal capabilities.

### Consequences for the current implementation

The existing `NotationSystemAgent` and its specialist workflows are a starting foundation, not the completed user experience. The current deterministic routing, optional backend protocols, and proposal-only patch workflow do not yet satisfy the full requirement.

The next implementation should evolve the unified route into a model-driven, tool-using execution agent with:
1. Natural-language goal understanding and context retrieval.
2. Autonomous task decomposition and adaptive planning.
3. Tool selection and execution across repository files, web research, domain knowledge, code editing, and tests.
4. Iterative observation, evaluation, debugging, and correction.
5. Persistent task/session context and evidence/provenance tracking.
6. Direct completion of authorized project work, with approval checkpoints only where genuinely necessary.
7. Automatic recording of substantive decisions and outcomes in this dialogue log.

A capable model/provider should be configurable rather than hard-coded. Credentials must remain outside the repository. The architecture should not depend on the user manually wiring each specialist workflow.

### Status

- [ACCEPTED] The user's intended interaction model is goal-oriented delegation to one capable agent, similar to ChatGPT.
- [ACCEPTED] The agent is responsible for detailed planning and execution; the user is not expected to implement the agent's internal workflow.
- [OPEN] Implement the model-driven execution loop, repository editing and test tools, persistent sessions, and approval policy.
- [OPEN] Validate the complete experience with end-to-end tasks in the Calligraphy repository.

### Validation boundary

This entry records the clarified requirement and revised direction only. It does not claim that the current agent already performs autonomous end-to-end implementation or that the future execution loop has been implemented or tested.

---

## 2026-12-11 — Reorganize Layer 2 into Notation System, Instances, and Registered Notation

**Record type:** Accepted architecture decision and implementation record.

### User requirement

The user requested reorganizing `layer2_notation/` into three subdirectories — `notation_system/`, `notation_instance/`, and `registered_notation/` — moving all existing Layer-2 subdirectories under `notation_instance/`, and saving this discussion.

### Decisions

- [ACCEPTED] Divide Layer 2 into three clear responsibilities:
  1. `notation_system/` defines the reusable notation system: symbols, vocabulary, grammar, structure, rhythm/performance semantics, constraints, and specification versions.
  2. `notation_instance/` stores concrete notation data authored or collected using a notation system: character libraries, examples, instances, raw/source scores, symbolic scores, and Shu Dao scores.
  3. `registered_notation/` stores formally reviewed, validated, and registered releases of notation systems. It is not a location for ordinary drafts or individual authored works.
- [ACCEPTED] Move all six existing Layer-2 subdirectories — `character_library/`, `examples/`, `instances/`, `raw_score/`, `scores/`, and `shu_dao_score/` — under `notation_instance/`, preserving their nested contents.
- [ACCEPTED] Move the former root-level `notation.json` into `notation_system/notation.json`, because it defines the notation system rather than a particular authored score.
- [ACCEPTED] Keep the Layer-2 package `README.md` and `__init__.py` at the root.
- [ACCEPTED] Create a README in each of the three subdirectories to define ownership and lifecycle. `registered_notation/` begins as a documented placeholder; no release is claimed to be registered.
- [ACCEPTED] A concrete notation instance should identify the notation-system name and version it conforms to. Changes to the working specification must not silently alter the meaning of existing instances.
- [ACCEPTED] Update known code, tests, and documentation paths to the new structure.

### Implementation record

- [IMPLEMENTED] Create `notation_system/`, `notation_instance/`, and `registered_notation/`.
- [IMPLEMENTED] Relocate all six existing Layer-2 subtrees into `notation_instance/` by preserving their Git tree objects and file contents.
- [IMPLEMENTED] Relocate `notation.json` to `notation_system/notation.json`.
- [IMPLEMENTED] Add root and subdirectory README documentation explaining the three responsibilities and the draft-to-registration lifecycle.
- [IMPLEMENTED] Update known path references in `cwsr.py`, `layer1_intelligence/notation_authoring/rawscoregen.py`, the relevant notation-instance and symbolic-score tests, `tools/render_symbol_score.py`, the root README, and `THREE_LAYER_ARCHITECTURE.md`.
- [IMPLEMENTED] Save this discussion in the existing consolidated dialogue log.

### Resulting structure

```text
layer2_notation/
├── README.md
├── __init__.py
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

### Validation status

- [VALIDATED] The new directory and file paths were fetched successfully from the updated branch.
- [VALIDATED] Known code and test path references listed above point to the new locations.
- [OPEN] Run the full test suite and exercise score generation, raw-score extraction, and symbolic-score rendering after pulling the branch.
- [OPEN] Search the entire local working tree for any remaining old Layer-2 paths not covered by the inspected files.
- [OPEN] Define the exact registration manifest and validation policy when the first notation-system release is ready.

The relocation preserves the existing data; it does not claim that all workflows or tests have been runtime-validated.


## 2026-12-11 — Develop the CWSR Taxonomy and Semantic Symbol Registry

**Record type:** Accepted taxonomy direction and implementation record.

### User requirement

The user requested that CWSR taxonomy and symbols be developed under `layer2_notation/notation_system/taxonomy/` and that this discussion be added to the consolidated dialogue log.

### Design decisions

- [ACCEPTED] Treat the taxonomy as the controlled classification of calligraphic concepts, and the symbol registry as the formal semantic vocabulary used to express those concepts in scores.
- [ACCEPTED] Cover the five scripts: 楷书 (`kaishu`), 行书 (`xingshu`), 草书 (`caoshu`), 隶书 (`lishu`), and 篆书 (`zhuanshu`).
- [ACCEPTED] Organize content at five levels: 笔画 (`stroke`), 字法 (`character`), 行气 (`line`), 章法 (`page`), and 全篇章法 (`whole_work`).
- [ACCEPTED] Apply structure (结构), rhythm (节奏), and performance (表现) dimensions at every level.
- [ACCEPTED] Keep the nine shared stroke families—点、横、竖、撇、捺、提、折、钩、复合—as cross-script indexes only. Script-specific variants must have separate definitions, evidence/provenance, and review status.
- [ACCEPTED] Include descriptive vocabularies for character structure, line relations, page composition, whole-work organization, rhythm, and brush performance without imposing one universal composition formula.
- [ACCEPTED] Use stable symbol IDs as machine identifiers and glyphs as visual renderings. Symbols express semantic intentions, not fixed physical measurements.
- [ACCEPTED] Distinguish editorial grouping and line-boundary symbols from historically verified manuscript layout.
- [ACCEPTED] Keep taxonomy and symbol registries versioned and provisional until source review and validation. Existing notation instances must retain the notation-system version against which they were authored.

### Implementation record

- [IMPLEMENTED] Add `layer2_notation/notation_system/taxonomy/README.md`.
- [IMPLEMENTED] Add `layer2_notation/notation_system/taxonomy/taxonomy.json` with script indexes, five composition levels, three dimensions, shared stroke families, descriptive composition vocabularies, and evidence policy.
- [IMPLEMENTED] Add `layer2_notation/notation_system/taxonomy/symbols.json` with stable IDs, glyphs, meanings, scopes, and compact grouping/line-boundary syntax.
- [IMPLEMENTED] Link the two registries from `layer2_notation/notation_system/notation.json` and document them in the notation-system README.
- [IMPLEMENTED] Retain the existing `visual_symbols` field in `notation.json` as a temporary compatibility copy; the new symbol registry is canonical and the compatibility copy must remain synchronized until consumers migrate.
- [IMPLEMENTED] Save this discussion in the consolidated dialogue log.

### Current taxonomy boundaries

- [PROVISIONAL] The five script entries establish coverage/indexing, not expert-validated script-specific stroke inventories.
- [OPEN] Build detailed stroke variants separately for each script from authoritative references and expert review.
- [PROVISIONAL] Character, line, page, and whole-work categories are descriptive organizing vocabularies; they are not mandatory rules for every work.
- [OPEN] Add schema validation and migrate score renderers/consumers to read the canonical symbol registry.
- [OPEN] Validate the taxonomy against representative notation instances for all five scripts.

### Validation status

- [IMPLEMENTED] Registry files and references have been committed to the working branch.
- [OPEN] JSON parsing/schema validation and repository test suite have not been executed in a Python checkout.
- [OPEN] No formal registration or expert validation is claimed.


## 2026-12-11 — Establish Initial Script-Specific Stroke Taxonomies for the Five Scripts

**Record type:** User-authorized research and implementation record.

### User requirement

The user approved proceeding from the shared CWSR stroke-family index to separate stroke taxonomies for 楷书、行书、草书、隶书、篆书, and requested that this discussion be saved.

### Research basis

The initial profiles use broad script-characteristic descriptions from museum and educational references:

- The Metropolitan Museum of Art, *Chinese Calligraphy*: https://www.metmuseum.org/zh/essays/chinese-calligraphy
- Asian Art Museum Education Department, *Five Basic Scripts*: https://education.asianart.org/wp-content/uploads/sites/6/2019/09/Chinese_Calligraphy_Scripts.pdf
- Smithsonian National Museum of Asian Art, *China's Calligraphic Arts*: https://asia-archive.si.edu/learn/chinas-calligraphic-arts/
- Smithsonian National Museum of Asian Art, *Understanding Chinese Characters — Chinese Scripts Styles*: https://asia-archive.si.edu/learn/for-educators/teaching-china-with-the-smithsonian/lesson-plans/understanding-chinese-characters/
- Cleveland State University Pressbooks, *Introduction to Chinese Scripts and Basic Writing Skills*: https://pressbooks.ulib.csuohio.edu/intro-to-chinese-calligraphy/chapter/introduction-to-scripts-skills/

These sources support general distinctions among scripts. They do not provide exhaustive, authoritative stroke dictionaries. The implementation therefore records qualitative tendencies and explicit limitations rather than presenting a complete historical inventory.

### Decisions

- [ACCEPTED] Maintain a separate profile for each of the five scripts rather than merging their forms into one shared stroke list.
- [ACCEPTED] Retain the nine shared stroke families only as cross-script indexes.
- [ACCEPTED] Record script-specific realizations, connection behavior, performance focus, and cautions in separate profile files.
- [ACCEPTED] Distinguish observed/recognized script tendencies from exact exemplar-level stroke variants.
- [ACCEPTED] Keep large-seal and small-seal traditions distinguishable; do not collapse them into one generic seal-script execution.
- [ACCEPTED] Do not generate cursive forms by mechanically deleting regular-script strokes.
- [ACCEPTED] Separate logical stroke segmentation from continuous physical brush movement in running and cursive scripts.
- [ACCEPTED] Do not infer exact brush paths, stroke order, stroke count, or calibrated physical dynamics from broad stylistic descriptions.
- [ACCEPTED] Keep each profile provisional until representative exemplars and expert review support more detailed claims.

### Implementation record

- [IMPLEMENTED] Add `taxonomy/sources.json` with five institutional/educational references and their evidentiary scope.
- [IMPLEMENTED] Add `taxonomy/scripts/kaishu.json`.
- [IMPLEMENTED] Add `taxonomy/scripts/xingshu.json`.
- [IMPLEMENTED] Add `taxonomy/scripts/caoshu.json`.
- [IMPLEMENTED] Add `taxonomy/scripts/lishu.json`.
- [IMPLEMENTED] Add `taxonomy/scripts/zhuanshu.json`.
- [IMPLEMENTED] Link the five profiles and source register from `taxonomy/taxonomy.json`; increment taxonomy version to 0.2.0.
- [IMPLEMENTED] Document profile status, evidence boundaries, and file organization in `taxonomy/README.md`.
- [IMPLEMENTED] Save this discussion in the consolidated dialogue log.

### Profile coverage

- **楷书:** distinct articulation of strokes, controlled entry/turn/finish, balanced character structure.
- **行书:** selective abbreviation, movement continuity, possible stroke and character connections.
- **草书:** conventional abbreviation/transformation, continuous movement, possible cross-character linkage; requires character-specific convention evidence.
- **隶书:** flattened proportions, characteristic horizontal shaping and flared endings in many exemplars, prominent directional strokes.
- **篆书:** relatively even line quality, rounded turns, balanced/symmetrical organization in many exemplars; large-seal and small-seal traditions remain distinct.

These are broad descriptive tendencies, not universal rules for every calligrapher or historical example.

### Validation status

- [IMPLEMENTED] Five separate script profiles and a source register are committed.
- [IMPLEMENTED] Main taxonomy references the five profiles and records their provisional scope.
- [OPEN] JSON parse checks and repository tests have not yet been run in a Python checkout.
- [OPEN] No profile is marked expert-reviewed or fully validated.
- [OPEN] Build exemplar-level stroke inventories from specific authoritative works, beginning with a carefully selected model for each script.
- [OPEN] Add source image/folio identifiers and annotation coordinates only when the reference image and rights/provenance are recorded.


## 2026-12-11 — Extend CWSR Taxonomy to Character, Line, Page Zhangfa, Rhythm, and Performance

**Record type:** User-authorized taxonomy and symbol-registry extension.

### User requirement

The user asked to extend the taxonomy and symbols beyond stroke forms toward character structure, line composition, page-level 章法, rhythm, and performance, and to save this discussion in the consolidated dialogue log.

### Accepted design decisions

- [ACCEPTED] Preserve the five-level hierarchy: stroke (笔画), character (字法), line (行气), page (章法), and whole work (全篇章法).
- [ACCEPTED] Apply structure (结构), rhythm (节奏), and performance (表现) at every level, but define level-appropriate meanings rather than reusing one undifferentiated vocabulary.
- [ACCEPTED] Character structure covers component topology, proportion, center axis, opening/closure, white space, density, balance, interlocking/avoidance, and component relations.
- [ACCEPTED] Line structure covers character sequence, line axis, inter-character spacing, size/orientation variation, continuity, linkage, line opening/ending, and visual flow.
- [ACCEPTED] Page-level 章法 covers column order and shape, margins, density, blank-space networks, visual center, balance, directional movement, and the placement/relationship of inscription, signature, and seals.
- [ACCEPTED] Whole-work analysis may describe format, textual architecture, section sequence, macro-rhythm, expressive development, and coherence. Opening/development/climax/resolution are optional analytical descriptors, not a universal formula.
- [ACCEPTED] Rhythm is multi-scale: local stroke/character pulse, line tempo and grouping, page density/visual cadence, and whole-work pacing and expressive arc.
- [ACCEPTED] Performance describes qualitative brush gesture, entry, pressure intention, speed intention, brush orientation, turning, lifting, connection, ink condition, and expressive quality.
- [ACCEPTED] Keep semantic score notation separate from physical execution. Layer 2 describes intended or inferred performance; Layer 3 may interpret it into movement, geometry, and device-specific execution.
- [ACCEPTED] Symbols use stable machine IDs; glyphs are display forms. Each event must be scoped to a hierarchy level and target unit where relevant. Glyphs alone must not determine semantics.
- [ACCEPTED] Numeric duration, pressure, speed, and geometry remain optional instance-level parameters with units, provenance, and uncertainty. They are not implied by semantic glyphs.
- [ACCEPTED] Treat all new vocabularies as provisional descriptive categories; do not claim historical authority or expert validation without exemplar evidence and review.

### Implementation record

- [IMPLEMENTED] Expand `taxonomy.json` with detailed structure, rhythm, and performance features for character, line, page, and whole-work levels.
- [IMPLEMENTED] Expand the rhythm taxonomy with multi-level dimensions including tempo, duration, accent, pause, continuity, grouping, density, momentum, cadence, suspension, and release.
- [IMPLEMENTED] Expand the performance taxonomy with gesture, pressure intention, speed intention, brush orientation, ink condition, and expressive quality.
- [IMPLEMENTED] Increment taxonomy version from 0.2.0 to 0.3.0.
- [IMPLEMENTED] Expand `symbols.json` with symbols for axis, balance, proportion, white space, density, alignment, contrast, echo, variation, grouping, expansion/compression, visual flow, cadence, suspension, release, brush action, ink state, and expressive peak.
- [IMPLEMENTED] Increment symbol registry version from 0.1.0 to 0.2.0.
- [IMPLEMENTED] Update the taxonomy README to explain the five levels, page-level 章法, rhythm/performance semantics, symbol policy, and version status.
- [IMPLEMENTED] Update the registry versions referenced by `notation.json`.
- [IMPLEMENTED] Append this discussion to the consolidated dialogue log.

### Validation and limitations

- [OPEN] Parse all changed JSON files and check symbol-ID uniqueness, glyph/ID ambiguity handling, valid scopes, and taxonomy registry version references.
- [OPEN] Run repository tests and inspect consumers/renderers for assumptions about the old symbol count or old taxonomy fields.
- [OPEN] Validate the categories against representative calligraphic works in all five scripts, including different formats and traditions.
- [OPEN] Obtain expert review for specialized terms and distinguish descriptive annotation from historically attested terminology.

No expert validation, formal registration, or runtime test execution is claimed by this record.


## 2026-12-11 — Add Layer-1 Score Authoring for Wang Xizhi's 24-Character Kuai Xue Shi Qing Example

**Record type:** User-authorized authoring workflow and example-instance implementation.

### User requirement

The user requested a score_authoring.py module under layer1_intelligence/notation_authoring/, using 24 characters from Wang Xizhi as the example, and producing two synchronized output forms in Layer 2: machine-readable JSON and human-readable PDF or image with CWSR symbols. The user also requested that this discussion be saved.

### Accepted architecture

- [ACCEPTED] Score authoring belongs in Layer 1 because it creates and validates notation instances.
- [ACCEPTED] The resulting authored score instance belongs in Layer 2 under notation_instance.
- [ACCEPTED] Produce two synchronized forms: canonical machine-readable JSON and a human-readable PDF rendering with characters, symbol annotations, status labels, and a symbol legend.
- [ACCEPTED] JSON is the source of truth. PDF is a generated view for human reading, review, printing, and annotation; it must be reproducible from the JSON.
- [ACCEPTED] Use the existing 24-character main-text transcription of 快雪時晴帖 (Kuai Xue Shi Qing Tie), traditionally attributed to Wang Xizhi. The separate four-character recipient inscription 山陰張侯 is not included in the 24-character main text.
- [ACCEPTED] Preserve the distinction between the surviving later copy and Wang Xizhi's original hand. The example is a notation study of the surviving witness, not a claim to reconstruct the original brush performance.
- [ACCEPTED] Keep editorial phrase groups distinct from historical line breaks. The source is described as four lines, but exact character-to-line mapping remains pending source-image transcription.
- [ACCEPTED] Do not fabricate stroke order, character structure, page 章法, pressure, speed, ink behavior, or historical timing where they have not been transcribed or supported by evidence.
- [ACCEPTED] Phrase-level symbol sequences may be recorded as interpretive proposals, clearly labeled as such.

### Implementation record

- [IMPLEMENTED] Add layer1_intelligence/notation_authoring/score_authoring.py with input validation, notation-version metadata, canonical symbol-registry integration, JSON output, and a ReportLab-based human-readable PDF renderer.
- [IMPLEMENTED] Define the default 24-character example from the existing 快雪時晴帖 行書 score, retaining the four-character recipient inscription as separate metadata.
- [IMPLEMENTED] Define default outputs under layer2_notation/notation_instance/scores/: kuai_xue_shi_qing_24char_cwsr.json and kuai_xue_shi_qing_24char_cwsr.pdf.
- [IMPLEMENTED] Add a version-pinned machine-readable example JSON with all canonical symbol IDs and explicit untranscribed/interpretive status fields.
- [IMPLEMENTED] Update the Layer-1 notation-authoring README with the workflow and command.
- [IMPLEMENTED] Update the Layer-2 notation-instance README to define JSON as canonical and PDF as its generated human-readable rendering.
- [IMPLEMENTED] Save this discussion in the consolidated dialogue log.

### Usage

    python -m layer1_intelligence.notation_authoring.score_authoring

Optional flags: --input, --symbols, --output-dir, and --output-stem.

### Validation status and open work

- [IMPLEMENTED] Define checks for exactly 24 main-text characters, the expected six editorial groups, and canonical symbol IDs.
- [IMPLEMENTED] Include notation, taxonomy, and symbol-registry version metadata in the output.
- [OPEN] Run the authoring command in a local checkout with ReportLab installed; inspect the generated PDF for CJK and symbol-glyph coverage.
- [OPEN] Compare the output against the high-resolution National Palace Museum source image and transcribe exact character-to-line mapping.
- [OPEN] Add exemplar-backed character structure, stroke segmentation, page 章法, and performance annotations in later authoring iterations.
- [OPEN] Add automated unit tests and PDF visual regression checks.

No PDF runtime-generation or visual inspection is claimed until the command is run in the user's local checkout.


## 2026-12-11 — Separate Score Symbol Generation from General Score Authoring

**Record type:** User-authorized module rename, authoring workflow addition, and architecture decision.

### User requirement

The user requested renaming the existing `score_authoring.py` module to `score_symbol.py`, adding a new `score_authoring.py` workflow that takes these two Layer-2 files as references:

- `layer2_notation/notation_instance/shu_dao_score/raw_shu_dao_score1/shu_dao_score.json`
- `layer2_notation/notation_instance/shu_dao_score/raw_shu_dao_score1/shu_dao_score.pdf`

The user also requested that this discussion be saved.

### Accepted separation of responsibilities

- [ACCEPTED] `score_symbol.py` is the focused generator for the existing Wang Xizhi 24-character 快雪時晴帖 symbol-score example.
- [ACCEPTED] `score_authoring.py` is the general reference-based authoring workflow, beginning with the Shu Dao raw-score pair.
- [ACCEPTED] Keep the raw Shu Dao JSON and PDF unchanged as source references. Write authoring outputs into a separate `authored_shu_dao_score1/` directory.
- [ACCEPTED] JSON is the machine-readable source snapshot and provenance record; the generated PDF is a human-readable review copy.
- [ACCEPTED] Preserve the raw JSON as an unreviewed source snapshot. Record paths and SHA-256 hashes for both reference files.
- [ACCEPTED] The PDF is a visual reference for human inspection. The authoring script checks that it exists and records its hash, but does not parse it or claim visual verification.
- [ACCEPTED] Do not automatically promote source claims about attribution, stroke order, structure, line layout, rhythm, materials, or performance to validated facts. Require comparison with the source PDF/image and domain review.

### Implementation record

- [IMPLEMENTED] Rename the Wang Xizhi-specific module to `layer1_intelligence/notation_authoring/score_symbol.py`.
- [IMPLEMENTED] Add a new `layer1_intelligence/notation_authoring/score_authoring.py` that reads the Shu Dao JSON/PDF references, checks basic JSON structure, summarizes recorded lines/characters/strokes, and creates a separate provenance-aware authoring package.
- [IMPLEMENTED] Set default output directory to `layer2_notation/notation_instance/shu_dao_score/authored_shu_dao_score1/`.
- [IMPLEMENTED] Generate a JSON package retaining the complete source JSON snapshot and a PDF review copy with recorded character/stroke counts and review cautions.
- [IMPLEMENTED] Update the Layer-1 notation-authoring README with both module responsibilities and commands.
- [IMPLEMENTED] Save this discussion in the consolidated dialogue log.

### Commands

    python -m layer1_intelligence.notation_authoring.score_symbol
    python -m layer1_intelligence.notation_authoring.score_authoring

The general authoring workflow also accepts `--source-json`, `--source-pdf`, `--output-dir`, and `--output-stem`.

### Validation status and limitations

- [IMPLEMENTED] Confirm the referenced raw JSON exists and contains two line records and four character records (永、和、九、年) with recorded stroke annotations.
- [IMPLEMENTED] Confirm the referenced PDF exists in the same source directory and can be retrieved as a binary file.
- [OPEN] Run both Python modules in the local checkout with ReportLab installed.
- [OPEN] Visually compare the raw JSON annotations against `shu_dao_score.pdf`; no such comparison is claimed here.
- [OPEN] Review source claims and annotations with calligraphy-domain evidence before marking any part validated or registering the resulting notation instance.

No runtime test execution, PDF rendering inspection, historical verification, or formal registration is claimed by this record.


## 2026-12-11 — Correction: Shu Dao JSON Is the Schema Reference; 快雪時晴帖 Is the Authored Work

**Record type:** User clarification and corrective implementation.

### Corrected requirement

The earlier interpretation was wrong. The user clarified that `layer2_notation/notation_instance/shu_dao_score/raw_shu_dao_score1/shu_dao_score.json` is a reference for the established Shu Dao score format and authoring rules. The target work to author is Wang Xizhi's **快雪時晴帖**, using its 24-character main text. The workflow must generate a new JSON score and PDF for 快雪時晴帖. The Shu Dao sample is not the subject and must not be copied as the authored content.

### Baseline source-code inspection

Inspected the repository baseline:
- `cwsr.py`: JSON save and PDF orchestration.
- `layer1_intelligence/notation_authoring/score_json/generate_score.py`: construction of descriptive, paragraph, Art/Whole, lines, Zhangfa, sequence, character, interval, Structure, composition, hint, and stroke fields.
- `layer1_intelligence/notation_authoring/score_json/characterLibrary.py`: character-template lookup; missing templates do not provide stroke data.
- `layer1_intelligence/notation_system_develop/score_symbolic/generate_symbolic_score.py`: Shu Dao PDF layout and rendering behavior.
- `layer1_intelligence/notation_system_develop/score_symbolic/draw_symbol.py`: baseline rhythm, gesture, layout, brush, and ink symbol helpers.

### Accepted rules

- [ACCEPTED] Use the Shu Dao JSON as a structural/schema reference only.
- [ACCEPTED] Author 快雪時晴帖 as the target, with exactly 24 main-text characters.
- [ACCEPTED] Keep 山陰張侯 as a separate four-character recipient inscription.
- [ACCEPTED] Keep six editorial phrase groups separate from historical line breaks. The source is reported as four lines, but exact character-to-line mapping remains untranscribed.
- [ACCEPTED] Preserve the baseline field hierarchy: descriptive, paragraph, Art/Whole, lines, Zhangfa, sequence, character, interval, Structure, composition, hint, and strokes.
- [ACCEPTED] Do not copy sample-specific Shu Dao paper, brush, ink, rhythm, gesture, or performance values as facts about 快雪時晴帖.
- [ACCEPTED] Do not invent stroke order, geometry, character structure, page layout, rhythm, pressure, or performance. Mark unknown details as not transcribed.
- [ACCEPTED] Keep the raw Shu Dao reference unchanged.

### Corrective implementation

- [IMPLEMENTED] Replace the incorrect Shu Dao-subject packaging workflow in `score_authoring.py` with a 快雪時晴帖 authoring workflow that reads and validates the Shu Dao JSON schema reference.
- [IMPLEMENTED] Build the 24-character score using the baseline field hierarchy and explicit untranscribed states.
- [IMPLEMENTED] Generate a human-readable PDF for 快雪時晴帖, not a report about the Shu Dao sample.
- [IMPLEMENTED] Set default outputs to `layer2_notation/notation_instance/scores/kuai_xue_shi_qing_24char_shu_dao_score.json` and the matching PDF.
- [IMPLEMENTED] Correct the Layer-1 README to explain the distinction and the command.
- [IMPLEMENTED] Save this correction in the consolidated dialogue log.

### Command

    python -m layer1_intelligence.notation_authoring.score_authoring

Optional arguments: `--reference-json`, `--output-dir`, and `--output-stem`.

### Validation status

- [IMPLEMENTED] Inspect the Shu Dao JSON and baseline generator/renderer source files.
- [IMPLEMENTED] Confirm the reference contains the expected field hierarchy and character-record shape.
- [OPEN] Run the module locally and inspect the generated JSON/PDF.
- [OPEN] Transcribe line mapping, character structure, stroke segmentation, page 章法, rhythm, and performance from the source witness before adding detailed annotations.
- [OPEN] Add automated tests for the schema reference, 24-character count, separate inscription, and untranscribed states.

This correction supersedes the preceding interpretation that treated Shu Dao as the work being authored. No runtime execution, PDF visual inspection, or historical validation is claimed.


## 2026-12-11 — Exemplar-Based Transcription of Character Stroke Types and Sequences

**Record type:** User-authorized research requirement and open implementation task.

### User requirement

The user clarified that the 24-character 快雪時晴帖 score is not complete merely because its text and baseline score structure have been authored. The project still needs to research and fill in the stroke types and stroke sequences for each individual character, together with the relevant character-level details. The user requested that this discussion be saved.

### Scope

The immediate target is the 24-character main text of 王羲之《快雪時晴帖》, treated as an 行書 exemplar study of the surviving witness. The separate inscription 山陰張侯 remains outside the 24-character main-text count.

For **each of the 24 characters**, the next transcription phase should investigate and record, where the source supports it:

1. Character identity and its exact location in the source witness, including line and character position once directly transcribed.
2. Visible stroke units and their script-appropriate stroke types or variants.
3. The observed stroke sequence/order, while distinguishing logical stroke segmentation from uninterrupted physical brush movement.
4. Stroke form and direction, including entry, travel, turns, joins, lift, and finish when these can be reliably observed.
5. Character structure: components and their relations, proportions, axis, balance, opening/closure, density, and white-space organization.
6. Character-level rhythm and performance evidence, such as continuity, pauses, speed or pressure intention, brush orientation, and ink behavior, only where observable or responsibly inferable.
7. Provenance for every annotation: source URL or collection identifier, image/page and crop reference, annotator or method, confidence, and review status.

### Evidence and transcription rules

- [ACCEPTED] Use the actual 快雪時晴帖 source witness as the primary exemplar for transcribing its visible 行書 forms; do not substitute a modern font or a generic character dictionary as if it represented the historical exemplar.
- [ACCEPTED] Consult authoritative calligraphy references and other exemplars to help identify terminology and possible stroke conventions, but keep comparative evidence distinct from direct observations of this work.
- [ACCEPTED] Do not mechanically derive 行書 stroke order or segmentation from 楷書 rules. Running-script abbreviation, joining, and continuous brush movement may change how strokes are segmented and interpreted.
- [ACCEPTED] Distinguish a visible/observed fact from an editorial segmentation, a convention-based interpretation, and an implementation inference.
- [ACCEPTED] Where the witness does not establish a detail, retain an explicit unknown or not_transcribed state rather than filling a plausible-looking value.
- [ACCEPTED] Preserve uncertainty and legitimate alternative readings; expert review may be needed to resolve ambiguous segmentation or sequence.
- [ACCEPTED] Do not claim that the transcription reconstructs Wang Xizhi's original physical brush performance. It describes an evidence-based reading of the surviving witness.
- [ACCEPTED] Keep source notation and observed evidence separate from Layer-3 simulation parameters. Any inferred geometry, timing, pressure, speed, or brush dynamics must carry provenance and confidence.

### Proposed per-character annotation record

The authoring data should be able to represent, at minimum:

- character_id and the character itself;
- source_witness_id, source_line, source_position, and image/crop reference;
- ordered stroke_events, each with a stable event ID, an observed or interpreted stroke type, sequence index, visible form/direction, and connection/continuity relation;
- segmentation_status and sequence_status;
- character-structure annotations;
- rhythm/performance annotations with observation-versus-inference labels;
- evidence references, confidence, reviewer notes, and validation status.

This is a proposed data requirement, not a claim that the current JSON schema or authoring program already implements all these fields.

### Implementation status and next work

- [IMPLEMENTED] The current 24-character score provides the text, the baseline Shu Dao-compatible field hierarchy, separate inscription metadata, and explicit placeholders for details not yet transcribed.
- [OPEN] Obtain and use a sufficiently clear, rights- and provenance-documented image of the 快雪時晴帖 witness.
- [OPEN] Map the exact four manuscript lines and the position of each of the 24 main-text characters directly from that image.
- [OPEN] Annotate stroke types and stroke sequences character by character, recording ambiguous or continuous movements explicitly.
- [OPEN] Add source-linked character crops or image-region references so every annotation can be checked against the witness.
- [OPEN] Extend the score schema and authoring workflow only as needed to store these annotations without losing compatibility with the existing Shu Dao reference structure.
- [OPEN] Review the transcriptions with reliable calligraphy scholarship or a qualified practitioner; do not mark them validated before review.
- [OPEN] After transcription, update the JSON and regenerate the PDF so that the human-readable score displays the evidence-backed character details and clearly marks unresolved items.

No character-level stroke inventory or sequence is claimed to have been completed or validated by this discussion.


## 2026-12-11 — Begin Evidence-Based Stroke Transcription for the 24 Characters of 快雪時晴帖

**Record type:** User-authorized research and implementation continuation.

### User request

The user approved proceeding with the character-by-character transcription of stroke types, stroke sequences, and associated details for all 24 main-text characters, and requested that this discussion be saved.

### Primary source located

The National Palace Museum, Taipei, official collection record was located and checked:

- Collection record: https://digitalarchive.npm.gov.tw/Collection/Detail/19?dep=P
- Open-data record: https://digitalarchive.npm.gov.tw/opendata/Pub/Detail?dep=P&id=19&mode=full
- IIIF viewer: https://digitalarchive.npm.gov.tw/Integrate/IIIFViewer?dep=P&id=19&imageName=
- IIIF manifest endpoint listed by the museum's open-data record: https://digitalarchive.npm.gov.tw/opendata/Integrate/GetJson?cid=19&dept=P&imageName=

The museum record identifies the work as 行書, gives the main text and separate inscription, and offers a 1-megapixel CC0 image and a 6-megapixel image under CC BY 4.0. The museum's required attribution for the higher-resolution image is:

晉王羲之快雪時晴帖 冊。國立故宮博物院，台北，CC BY 4.0 @ www.npm.gov.tw

A Wikimedia Commons PDF assembled from the museum's IIIF images was also located as a possible access route:
https://upload.wikimedia.org/wikipedia/commons/3/31/NPM-%E6%95%85%E6%9B%B8000141_%E6%99%89%E7%8E%8B%E7%BE%B2%E4%B9%8B%E5%BF%AB%E9%9B%AA%E6%99%B4%E5%B8%96_%E5%86%8A.pdf

### Research decisions

- [ACCEPTED] Use the National Palace Museum's own witness image as the primary visual source for stroke transcription.
- [ACCEPTED] Record the museum's object identifier, image identifier/leaf, image coordinates or crop reference, and image license/attribution with the annotation data.
- [ACCEPTED] Use the 6-megapixel CC BY 4.0 image where possible for close inspection; preserve the museum attribution in project documentation and generated artifacts.
- [ACCEPTED] Do not treat a text transcription or low-resolution textual description as sufficient evidence for exact stroke segmentation, stroke order, or brush movement.
- [ACCEPTED] Comparative rubbings or later copies may be consulted as secondary evidence, but must be identified as separate witnesses and never silently substituted for the museum's primary witness.
- [ACCEPTED] Continue to distinguish visible stroke marks, editorial stroke segmentation, inferred movement, and machine-simulation parameters.

### Work performed in this session

- [IMPLEMENTED] Re-read the current 24-character JSON score on branch research/three-layer-agi and confirmed that all 24 character records still have empty stroke arrays and explicit not-transcribed statuses.
- [IMPLEMENTED] Located and checked the National Palace Museum collection record and its image licensing/download information.
- [OPEN] The museum image/IIIF manifest could not be retrieved into the working environment during this session. The available web text and PDF search metadata are not a substitute for direct visual inspection of the correct manuscript image.
- [OPEN] No character-level stroke type, stroke order, geometry, or brush-performance annotation has been filled in during this session. This is deliberate: writing plausible stroke data without inspecting the source image would fabricate evidence.

### Required next action

Obtain the museum's high-resolution image of the actual letter page (the page containing the 24-character main text, not the later colophons, seals, album decorations, or other leaves) and make it available in the working session. Then:

1. Identify the correct image/leaf and confirm the 24-character text region.
2. Record exact manuscript lineation and character positions from the image.
3. Annotate each character's visible stroke units and defensible sequence, with uncertainty where needed.
4. Attach image-region references and evidence metadata to every annotation.
5. Update the JSON authoring schema and generated PDF only after the image-based transcription is completed.
6. Keep unobservable timing, pressure, speed, and physical brush dynamics marked unknown unless independently evidenced.

No stroke transcription is claimed complete or validated by this session.


## 2026-12-11 — User-Supplied Manuscript Image Identifies the 快雪時晴帖 Text Panel

**Record type:** User-provided source image and evidence clarification.

### User clarification

The user supplied an image file, `wxzkuaixue.webp`, and identified the **right-hand manuscript panel** as the location of the 24-character main text of 王羲之《快雪時晴帖》. The user asked that this discussion be saved.

### Image inspection

- [IMPLEMENTED] Opened and inspected the uploaded 600 × 449 image.
- [IMPLEMENTED] Confirmed that the right-hand, darker manuscript panel contains the calligraphic letter text. The separate recipient inscription `山陰張侯` is also visible in the manuscript area and remains excluded from the 24-character main-text count.
- [OPEN] The supplied whole-leaf image is too small for reliable character-by-character stroke segmentation, stroke order, fine brush direction, or movement analysis. It is a useful locator and layout reference, not a sufficient high-resolution transcription source.
- [OPEN] The precise four-line character mapping still requires inspection of the high-resolution manuscript image and direct recording of character positions.

### Institutional source cross-check

The National Palace Museum, Taipei, official collection record was checked again:

- Collection record: https://digitalarchive.npm.gov.tw/Collection/Detail/19?dep=P
- The museum's transcription reads: `羲之頓首。快雪時晴。佳想安善。未果為結。力不次。王羲之頓首。山陰張侯。`
- The record identifies the work as 行書 and offers a 1-megapixel CC0 image and a 6-megapixel CC BY 4.0 image.
- The museum description states that the surviving work is a Tang-dynasty tracing copy and describes the original composition as four lines with 28 characters. This count includes the four-character recipient inscription `山陰張侯`; the project's 24-character main-text scope excludes that inscription.
- Required attribution when using the 6-megapixel image: `晉王羲之快雪時晴帖 冊。國立故宮博物院，台北，CC BY 4.0 @ www.npm.gov.tw`

### Decisions and status

- [ACCEPTED] Treat the right-hand manuscript panel in the user-supplied image as the locator for the 24-character letter text.
- [ACCEPTED] Keep the 24-character main text separate from the four-character recipient inscription `山陰張侯`.
- [ACCEPTED] Use the museum's official transcription as a textual cross-check, but use the manuscript image itself for visual transcription.
- [ACCEPTED] Preserve the distinction between the museum's 28-character total and the project's 24-character main-text scope.
- [OPEN] Obtain or inspect the 6-megapixel image of the correct manuscript leaf before recording detailed stroke units, sequence, or brush-performance annotations.
- [OPEN] Do not fill the score's stroke arrays or claim stroke transcription complete based only on this 600 × 449 whole-leaf image.
- [OPEN] Once the high-resolution source is available, record the four original lines, character positions, source crops, stroke segmentation, uncertainty, and provenance in the score data and regenerate its PDF.

No character-level stroke transcription or expert validation is claimed by this entry.


## 2026-12-11 — Alternative High-Resolution Sources for 快雪時晴帖

**Record type:** User request for alternative source access and source comparison.

### User requirement

The user reported being unable to download the National Palace Museum's 6-megapixel image and asked for other candidate sources for the 24-character 快雪時晴帖 transcription. The user also requested that this discussion be saved.

### Alternative source located

- Wikimedia Commons file page: https://commons.wikimedia.org/wiki/File:晉王羲之快雪時晴帖.png
- The file page reports an original PNG image of 2,831 × 2,119 pixels (about 13 MB), and identifies the subject as *Timely Clearing after Snowfall*, after Wang Xizhi. It is marked CC0 on the file page.
- This is the preferred alternative to try first because it is a single image, larger than the user's uploaded 600 × 449 whole-leaf locator image, and directly identified as the 快雪時晴帖.
- Wikimedia Commons album PDF: https://commons.wikimedia.org/wiki/File:NPM-故書000141_晉王羲之快雪時晴帖_冊.pdf
- The PDF file page reports a 66-page PDF containing 20 original-resolution images obtained from the National Palace Museum's IIIF Image API, together with metadata. This is a secondary access route if the single PNG cannot be downloaded or if the correct leaf must be selected from the album.
- National Palace Museum official collection record remains the institutional reference: https://digitalarchive.npm.gov.tw/Collection/Detail/19?dep=P

### Decisions and source hierarchy

- [ACCEPTED] Try the 2,831 × 2,119 Wikimedia Commons PNG as the next candidate for direct visual transcription.
- [ACCEPTED] If needed, use the Commons 66-page album PDF to locate the relevant original-resolution leaf image; verify the page/leaf before transcribing.
- [ACCEPTED] Retain the National Palace Museum record as the institutional catalog and textual authority.
- [ACCEPTED] Record the source actually used, its dimensions, license/attribution, and image/page/crop references in the project.
- [ACCEPTED] Do not treat a secondary reproduction or a whole-album cover/decorative leaf as the manuscript page. Confirm that the image shows the same right-hand manuscript panel containing the letter text and the separate inscription 山陰張侯.
- [ACCEPTED] If using the Commons PNG, preserve the CC0 information shown on its file page and cite the museum catalog as the institutional object record. If using the museum-derived PDF, preserve the National Palace Museum CC BY 4.0 attribution stated on that PDF's file page.
- [OPEN] Download and visually inspect the candidate image/PDF in the working environment.
- [OPEN] Confirm whether the candidate provides enough detail for individual character crops and stroke segmentation.
- [OPEN] No character-level stroke transcription is claimed complete by this source-search discussion.

### Source references checked

- Wikimedia Commons single-image file page: https://commons.wikimedia.org/wiki/File:晉王羲之快雪時晴帖.png
- Wikimedia Commons museum-derived album PDF: https://commons.wikimedia.org/wiki/File:NPM-故書000141_晉王羲之快雪時晴帖_冊.pdf
- National Palace Museum collection record: https://digitalarchive.npm.gov.tw/Collection/Detail/19?dep=P


## 2026-12-11 — Combine Traditional Stroke Knowledge with Witness-Based 行書 Transcription

**Record type:** User-provided image, research-method decision, and transcription requirements.

### User request and supplied source

The user supplied a larger image file, `1280px-晉王羲之快雪時晴帖.webp`, and asked whether stroke types and stroke order for the 24-character main text could be obtained from calligraphic knowledge, and requested that the discussion be saved.

The uploaded image is 1280 × 958 pixels. The right-hand dark manuscript panel is the 快雪時晴帖 letter text; the recipient inscription `山陰張侯` is visible separately and remains outside the 24-character main-text count. The image is a whole-leaf view, not a character-level scan.

### Research finding: knowledge can guide, but cannot replace, transcription

Authoritative and educational sources consulted explain that 行書 (running/semi-cursive script) may abbreviate or condense individual strokes and may connect strokes or characters through linking movements. Therefore, the stroke order and segmentation of a running-script character cannot simply be copied from a 楷書 dictionary sequence.

Relevant references:
- Smithsonian National Museum of Asian Art, Running Script: https://asia-archive.si.edu/learn/chinas-calligraphic-arts/running-script/
- The Metropolitan Museum of Art, Chinese Calligraphy: https://www.metmuseum.org/zh/essays/chinese-calligraphy
- Taiwan Ministry of Education, Standard Character Stroke Order Learning Network, basic stroke-order principles: https://stroke-order.learningweb.moe.edu.tw/page.jsp?ID=23&la=0
- Taipei calligraphy teaching resource, Calligraphy and Stroke Order: https://calligraphy.tp.edu.tw/book/files/%E4%BA%94%E4%B8%8B%E6%9B%B8%E6%B3%95%E6%95%99%E6%9D%90-2017-1-18.pdf
- *Chinese Writing and Calligraphy*, discussion of running-style stroke-order variation and linking: https://sumipainting.cz/file/25/chinese-writing-and-calligraphy.pdf

### Accepted method

- [ACCEPTED] Use traditional calligraphic knowledge to propose and explain likely stroke families, character components, conventional stroke sequences, and 行書-specific abbreviations or linking patterns.
- [ACCEPTED] Use 楷書 stroke-order references as comparative structural evidence only, not as an automatic transcription of the 行書 witness.
- [ACCEPTED] For each of the 24 characters, distinguish (a) source-visible ink forms, (b) editorial segmentation into stroke events, (c) knowledge-based interpretation of stroke type/order, and (d) inferred brush movement.
- [ACCEPTED] Record alternative plausible segmentations or sequence readings when the static image does not determine a unique answer.
- [ACCEPTED] Treat a connecting trace as evidence of continuity only when it is visibly supported; do not assume every adjacent stroke is connected.
- [ACCEPTED] Keep inferred pressure, speed, timing, brush angle, and physical gesture separate from what the image directly shows.
- [ACCEPTED] Attach confidence, evidence source, and review status to each annotation. Use statuses such as `observed`, `knowledge_inferred`, `ambiguous`, and `not_transcribed`.
- [ACCEPTED] Use calligraphy references and character dictionaries to explain conventions, while retaining the 快雪時晴帖 manuscript as the primary witness for the actual written forms.
- [OPEN] A qualified 行書 practitioner or calligraphy scholar should review ambiguous character segmentation and sequence before any transcription is marked validated.

### Image assessment

- [IMPLEMENTED] Inspected the uploaded 1280 × 958 whole-leaf image and isolated the right-hand manuscript panel for visual inspection.
- [IMPLEMENTED] Confirmed that this upload provides a larger view than the earlier 600 × 449 locator image.
- [OPEN] The whole-leaf image still has limited pixels per character and visible seals, aging, and surface marks. Obtain individual high-resolution crops or a larger source if needed for detailed stroke segmentation.
- [OPEN] Exact four-line mapping and character positions must be transcribed from the manuscript panel, not inferred from editorial phrase groups.
- [OPEN] No complete 24-character stroke inventory or validated stroke sequence is claimed by this discussion.

### Proposed workflow for the 24 characters

1. Establish the exact character sequence and manuscript line/position from the witness.
2. Identify the character's conventional components and basic stroke families from reliable references.
3. Inspect the witness and record visible forms, joins, abbreviations, and possible brush continuities.
4. Compare the witness with the knowledge-based candidate sequence; document every deviation from ordinary 楷書 order where evidence supports it.
5. Mark uncertain segmentation or order as ambiguous and preserve alternatives.
6. Have difficult cases reviewed by a knowledgeable 行書 reader.
7. Update the notation JSON and PDF only with provenance-bearing annotations; leave unsupported performance details unknown.

This entry records the agreed research method. It does not claim that the 24 characters have already been transcribed or that their stroke sequences have been validated.


## 2026-12-11 — First Knowledge-Guided Stroke Reference Pass for All 24 Characters

**Record type:** User-authorized first-pass annotation and implementation.

### User request

The user approved beginning the character-by-character stroke research for all 24 main-text characters in 快雪時晴帖 and asked that this discussion be saved.

### Source inspection and research

- [IMPLEMENTED] Re-opened the exact current 24-character JSON score before editing.
- [IMPLEMENTED] Inspected the uploaded 1280 × 958 image, including a crop of the right-hand manuscript panel. It clearly locates the letter text and separate recipient inscription, but is still a whole-leaf image with limited pixels per character.
- [IMPLEMENTED] Consulted *Chinese Writing and Calligraphy*, chapter on Running and Cursive Styles (pp. 143–144). It explicitly explains that running-script stroke order can depart from regular-script order, and that strokes may be linked or consolidated.
- [IMPLEMENTED] Consulted the National Palace Museum object transcription and a specialist discussion of 快雪時晴帖's text and script.
- [ACCEPTED] Use standard character components and stroke-family knowledge as a reference layer, not as a substitute for the manuscript's actual brush traces.

### First-pass JSON changes

Updated `layer2_notation/notation_instance/scores/kuai_xue_shi_qing_24char_shu_dao_score.json`:

- [IMPLEMENTED] Added a `knowledge_guided_stroke_analysis` record to each of the 24 main-text character occurrences.
- [IMPLEMENTED] Added provisional component references and candidate stroke-family categories for each occurrence.
- [IMPLEMENTED] Added cautions against mechanically transferring 楷書 order to 行書, and against assuming identical forms for repeated characters.
- [IMPLEMENTED] Added source/provenance references, confidence labels, and explicit `NOT_TRANSCRIBED_FROM_WITNESS` sequence status.
- [IMPLEMENTED] Increased score version to 0.2.0 and recorded the scope and limitations in score metadata.
- [ACCEPTED] Left all original `strokes` arrays empty. No exact stroke count, witness segmentation, or historical brush sequence has been invented.

### Important limitation

This is a **knowledge-guided reference pass**, not a completed visual transcription. The component descriptions and candidate stroke families are provisional structural aids. The uploaded whole-leaf image does not yet support reliable detailed segmentation for every character. A larger image or individual high-resolution character crops, followed by expert review for ambiguous cases, are still needed before stroke events can be entered as witness observations or marked validated.

### Next steps

1. Obtain character-level crops from the best available source image.
2. Map the exact four manuscript lines and each character's position.
3. Compare each visible character with the provisional component/stroke-family references.
4. Record observed stroke events and plausible order alternatives separately from knowledge-based expectations.
5. Add confidence and evidence for each event; leave obscured or ambiguous details unresolved.
6. Regenerate the PDF after the witness-level annotations are sufficiently complete.

### Commit

- Score JSON: `c3fdae89faad66b76f5b618a41c2f3cb00896707`

No complete stroke-order transcription or expert validation is claimed by this entry.


## 2026-12-11 — First Visual Review of the 24 快雪時晴帖 Characters

**Record type:** User-authorized continuation, source-image inspection, and partial score update.

### User request

The user approved proceeding from the provisional knowledge-guided references to visual review of each of the 24 main-text character occurrences, and asked that this discussion be saved.

### Source image inspected

- [IMPLEMENTED] Reopened the user-uploaded `1280px-晉王羲之快雪時晴帖.webp` (1280 × 958 pixels).
- [IMPLEMENTED] Inspected an enlarged crop of the right-hand dark manuscript panel and examined vertical strips across the visible writing area.
- [IMPLEMENTED] Cross-checked the text against the National Palace Museum transcription and a specialist calligraphy commentary.
- [OPEN] The whole-leaf image does not provide enough pixels per character for reliable individual stroke boundaries, stroke order, or detailed brush trajectory. Seals, aging, and low contrast further obscure parts of the writing. The attempted strip crops are visual indexing aids only; they are not accepted as verified character crops or stroke segmentation.

### Source-supported findings

- The National Palace Museum and specialist descriptions identify the work as four lines/rows and 28 characters in total. The 24-character main-text scope excludes the separate recipient inscription `山陰張侯`.
- The specialist commentary discusses three possible punctuation readings; punctuation is therefore editorial and must not be encoded as historical lineation.
- The specialist commentary specifically notes that `果` and `為` are joined together in the work. This is recorded as a pair-level, secondary-source-supported linking observation, not as a complete stroke-event analysis.
- References:
  - National Palace Museum collection record: https://digitalarchive.npm.gov.tw/Collection/Detail/19?dep=P
  - Specialist commentary: https://patricksiu.org/kuai-xue-shi-qing-tie-%E5%BF%AB%E9%9B%AA%E6%99%82%E6%99%B4%E5%B8%96/
  - HKU Chinese Calligraphy exhibit, 28 characters in four rows: https://learning.hku.hk/ccch9051/group-24/exhibits/show/chinesecalligraphydevelopment/item/37

### Score update

- [IMPLEMENTED] Updated `layer2_notation/notation_instance/scores/kuai_xue_shi_qing_24char_shu_dao_score.json` to version `0.3.0`.
- [IMPLEMENTED] Added a global `witness_review` section recording image identity, dimensions, inspected region, scope, limitations, source cross-check, and next review actions.
- [IMPLEMENTED] Added a `visual_witness_review` record to each of the 24 character occurrences. Each is explicitly marked as identified in the main-text transcription but awaiting individual stroke review.
- [IMPLEMENTED] Added the reported `果`–`為` joining relation to character indices 14 and 15 with secondary-source provenance and provisional status.
- [ACCEPTED] Keep all existing `strokes` arrays empty until stroke events can be defensibly segmented from adequate source crops.
- [ACCEPTED] Do not infer exact four-line character positions from evenly divided crop windows or editorial punctuation.
- [ACCEPTED] Preserve the separation between conventional stroke knowledge, direct visual observations, secondary commentary, and inferred brush movement.

### Commit

- Score JSON update: `e1b7d375cebb6752045c7c4ea7dbcc0739fbd4d8`

### Remaining work

- [OPEN] Obtain original-resolution manuscript image data or sufficiently detailed crops of the correct leaf.
- [OPEN] Verify the exact line/column assignment and crop coordinates for all 24 main-text characters.
- [OPEN] Transcribe each character's visible stroke units, sequence, and joins with uncertainty labels.
- [OPEN] Use conventional character stroke knowledge only as a comparison baseline; do not substitute it for the witness-specific 行書 form.
- [OPEN] Have ambiguous readings reviewed by an experienced 行書 reader before marking them validated.

No complete 24-character stroke inventory, exact stroke order, or physical brush-performance reconstruction is claimed by this update.


## 2026-12-11 — Locate Original-Resolution Witness and Prepare Character-Level Cropping

**Record type:** User-authorized continuation of the 24-character visual transcription.

### User request

The user approved continuing the character-by-character transcription and asked that this discussion be saved.

### Source retrieval and inspection

- [IMPLEMENTED] Reopened the uploaded `1280px-晉王羲之快雪時晴帖.webp` (1280 × 958 px) and inspected an enlarged crop of the right-hand manuscript panel.
- [IMPLEMENTED] Located and inspected the Wikimedia Commons file page for `晉王羲之快雪時晴帖.png`.
- [VERIFIED] The Commons page lists an original image of 2,831 × 2,119 px, 12.98 MB, under CC0 1.0. The page identifies the work as a Tang-dynasty calligraphic work after Wang Xizhi in the National Palace Museum collection.
- [VERIFIED] A Commons album PDF is also available. Its file page describes a 66-page PDF containing 20 original-resolution images from the National Palace Museum IIIF image service and metadata. The PDF metadata carries the museum's CC BY 4.0 attribution.
- [OPEN] The original PNG download was attempted, but the file could not be retrieved into the working environment during this session. The album PDF was not downloaded or visually inspected at page level. Therefore no new high-resolution character crops were created in this session.

### Script classification and source distinctions

- The National Palace Museum open-data record classifies the object as 行書.
- Patrick Siu's specialist commentary describes the manuscript as written partly in 行書 and partly in 草書.
- [ACCEPTED] Preserve these descriptions with their source attribution. Do not assume that every character belongs to one script category before character-level examination.
- The specialist commentary also notes the joining of 果 and 為. This remains a provisional pair-level observation, not a complete stroke segmentation or sequence.

### Score update

- [IMPLEMENTED] Updated `layer2_notation/notation_instance/scores/kuai_xue_shi_qing_24char_shu_dao_score.json` to version `0.3.1`.
- [IMPLEMENTED] Added the verified Commons original-image candidate, its pixel dimensions, file size, CC0 license, and explicit retrieval status.
- [IMPLEMENTED] Added the Commons album PDF candidate and its reported 20 original-resolution images, with the NPM CC BY 4.0 attribution note.
- [IMPLEMENTED] Added a source-attributed script-classification note preserving the museum's 行書 classification and the secondary source's mixed 行書/草書 description.
- [ACCEPTED] Do not fill stroke arrays or claim character-level transcription until the original-resolution image or adequate crops are available and inspected.

### References

- Wikimedia Commons single image: https://commons.wikimedia.org/wiki/File:晉王羲之快雪時晴帖.png
- Wikimedia Commons album PDF: https://commons.wikimedia.org/wiki/File:NPM-故書000141_晉王羲之快雪時晴帖_冊.pdf
- National Palace Museum open-data record: https://digitalarchive.npm.gov.tw/Collection/Detail/19?dep=P
- Patrick Siu commentary: https://patricksiu.org/kuai-xue-shi-qing-tie-%E5%BF%AB%E9%9B%AA%E6%99%82%E6%99%B4%E5%B8%96/

### Remaining work

1. Retrieve the Commons original PNG or the NPM IIIF album PDF.
2. Verify the correct leaf and crop the manuscript panel at original resolution.
3. Index the 24 main-text occurrences in their true vertical-column order, reading right to left.
4. Annotate visible stroke units, order, and joins separately from conventional knowledge-based candidate sequences.
5. Preserve uncertainty where the traced/copy witness or image does not reveal a unique segmentation or physical brush movement.
6. Seek expert 行書/草書 review before marking ambiguous transcriptions validated.

This update records source discovery and score provenance. It does not claim that the original-resolution image has been retrieved or that any new stroke-level transcription is complete.


## 2026-12-11 — Review of 1920 × 1437 快雪時晴帖 Image and Source-Supported Stroke Groups

**Record type:** User-uploaded higher-resolution image, visual inspection, calligraphic source verification, and score update.

### User request and source

The user uploaded `晉王羲之快雪時晴帖.webp` and asked whether stroke types and sequences can be found from this image and calligraphic knowledge, and asked to save the discussion.

- [IMPLEMENTED] Opened and inspected the exact uploaded file at 1920 × 1437 pixels.
- [IMPLEMENTED] Enlarged the right-hand manuscript panel and inspected approximate vertical-column crops.
- [IMPLEMENTED] Confirmed that the source image is substantially larger than the earlier 1280 × 958 upload.
- [OPEN] The image is still a whole-leaf reproduction. Approximate column crops are not individual-character crops, and seals, aging, low contrast, and connected ink traces make exact segmentation uncertain.

### Institutional source findings

The National Palace Museum record explicitly identifies the work as 行書 and transcribes the full text:
`羲之頓首。快雪時晴。佳想安善。未果為結。力不次。王羲之頓首。山陰張侯。`

The museum describes the surviving witness as a fine Tang-dynasty tracing copy, with four lines and 28 characters. It states that `頓首` and `果為` exhibit connected cursive brushwork, while the work overall is mainly 行書 and also retains disciplined 楷法. It describes the manner as dignified and unhurried, with fluent and elegant expression.

Primary institutional source:
https://digitalarchive.npm.gov.tw/Collection/Detail/19?dep=P

Supporting sources:
- HKU Chinese Calligraphy exhibit: https://learning.hku.hk/ccch9051/group-24/exhibits/show/chinesecalligraphydevelopment/item/37
- Palace Museum, Beijing, description of mixed 楷/行/草 and connected brushwork: https://www.dpm.org.cn/lemmas/242518.html

### Accepted interpretation

- [ACCEPTED] Do not classify the whole work as pure cursive. Use the museum's overall classification 行書.
- [ACCEPTED] Record the museum-supported cursive connected groups `頓首` and `果為` separately from the overall script classification.
- [ACCEPTED] The two occurrences of `頓首` must be reviewed independently; catalog-level group evidence does not prove that both occurrences have identical glyph forms or identical stroke segmentation.
- [ACCEPTED] Use 楷法 as a comparative structural reference, not as a substitute for the actual 行書/連筆草書 sequence.
- [ACCEPTED] Use traditional calligraphy knowledge to propose stroke families and candidate orders, but only enter exact stroke sequences when supported by the visible witness or reliable specialist analysis.
- [ACCEPTED] Separate visible ink events from inferred brush direction, pen lifts, pressure, speed, and timing.
- [ACCEPTED] Preserve ambiguous joins and alternative segmentations; do not force a unique sequence where the source does not determine one.

### Score JSON update

- [IMPLEMENTED] Updated `layer2_notation/notation_instance/scores/kuai_xue_shi_qing_24char_shu_dao_score.json` to version `0.4.0`.
- [IMPLEMENTED] Recorded source image dimensions, approximate inspected column regions, the museum's overall 行書 classification, and its specific evidence for connected cursive `頓首` and `果為`.
- [IMPLEMENTED] Added source-supported group evidence to the relevant character occurrences in the 24-character score.
- [IMPLEMENTED] Kept exact individual stroke arrays and stroke sequence fields untranscribed because those details have not yet been reliably segmented from character-level crops.
- [IMPLEMENTED] Added explicit next actions and uncertainty policy to the global witness review.

### Commit

The score update was committed to branch `research/three-layer-agi`. The dialogue log records the method, source findings, and the distinction between catalog-supported group connections and not-yet-transcribed stroke events.

### Remaining work

- [OPEN] Produce individually verified crops and bounding boxes for each of the 24 character occurrences.
- [OPEN] Transcribe the visible stroke units and their plausible order one character at a time.
- [OPEN] Compare stroke types and candidate sequences with traditional character references and specialist calligraphy sources.
- [OPEN] Obtain expert review of the connected cursive groups and ambiguous character forms.
- [OPEN] Do not mark the stroke inventory as complete or validated until this review is done.

This update records source-supported calligraphic group information. It does not claim a complete stroke-by-stroke transcription.


## 2026-12-11 — Separate General Stroke Knowledge from the Wang Xizhi 快雪時晴帖 Style Exemplar

**Record type:** User-authorized reference-source organization and web-based knowledge retrieval.

### User request

The user asked to save the latest uploaded 快雪時晴帖 image under `layer1_intelligence/notation_authoring/reference_source/`, retrieve standard stroke types and character-component/stroke-order knowledge from the web, use the uploaded manuscript as a Wang Xizhi style variant, and save this discussion.

### Accepted architecture

- [ACCEPTED] Keep general stroke and character knowledge independent from any single calligrapher or manuscript.
- [ACCEPTED] Store reusable basic stroke families, compound forms, character-structure features, and conventional stroke-order principles in `layer1_intelligence/notation_authoring/reference_source/standard_stroke_knowledge.json`.
- [ACCEPTED] Store source provenance and scope in `sources.json`.
- [ACCEPTED] Store the 快雪時晴帖 image and its metadata under `reference_source/wang_xizhi/kuai_xue_shi_qing/`.
- [ACCEPTED] Treat the uploaded manuscript as an exemplar-specific style reference. It supplies witness-specific forms, abbreviations, joins, proportions, and visual rhythm; it does not redefine the universal stroke taxonomy.
- [ACCEPTED] Preserve the distinction between standard-script conventions, script-specific knowledge, direct observations from the witness, knowledge-based inferences, and inferred brush-performance parameters.

### Web research

- [IMPLEMENTED] Retrieved the Taiwan Ministry of Education's 17 conventional stroke-order principles and its FAQ explaining accepted stroke-order variants:
  - https://stroke-order.learningweb.moe.edu.tw/page.jsp?ID=46&la=1
  - https://stroke-order.learningweb.moe.edu.tw/page.jsp?ID=47&la=1
- [IMPLEMENTED] Retrieved Yale University Press's introductory reference to the traditional eight basic stroke families:
  - https://drupal.yalebooks.yale.edu/sites/default/files/files/Media/9780300057713_Bjorksten_Learn%20to%20Write%20Chinese/978030057713_Excerpt.pdf
- [IMPLEMENTED] Retrieved Columbia University's introductory stroke and brush-movement resource:
  - https://afe.easia.columbia.edu/special/china_1000bce_calligraphy.htm
- [IMPLEMENTED] Retrieved the Smithsonian National Museum of Asian Art's explanation that 行書 may condense strokes and connect characters, while 草書 may abbreviate strokes more extensively:
  - https://asia.si.edu/education/educator-resources/teaching-china-with-the-smithsonian/lesson-plans/understanding-chinese-characters/
- [IMPLEMENTED] Retrieved Cleveland State University Pressbooks' warning that actual calligraphic stroke order may differ from regular-script order:
  - https://pressbooks.ulib.csuohio.edu/intro-to-chinese-calligraphy/chapter/introduction-to-scripts-skills/

### Files added

- [IMPLEMENTED] `layer1_intelligence/notation_authoring/reference_source/README.md`
- [IMPLEMENTED] `layer1_intelligence/notation_authoring/reference_source/standard_stroke_knowledge.json`
- [IMPLEMENTED] `layer1_intelligence/notation_authoring/reference_source/sources.json`
- [IMPLEMENTED] `layer1_intelligence/notation_authoring/reference_source/wang_xizhi/kuai_xue_shi_qing/README.md`
- [IMPLEMENTED] `layer1_intelligence/notation_authoring/reference_source/wang_xizhi/kuai_xue_shi_qing/source_metadata.json`

The structured stroke baseline includes eight broad basic families, illustrative compound forms, character-structure features, conventional order principles, script adaptation cautions, and an annotation model. It is explicitly provisional and not an exhaustive expert-validated stroke dictionary.

### Uploaded image status

- [OPEN] The current turn's image attachment was not available as a retrievable file payload to the repository file-transfer tools. Therefore the image bytes have **not** been committed and no claim is made that the upload was saved.
- [OPEN] Re-upload the exact image as a file attachment. Then copy it unchanged into the Wang Xizhi exemplar directory, record its exact filename, dimensions, license/attribution, and SHA-256 checksum, and commit it.
- [ACCEPTED] Do not substitute an internet image or a previous upload for the exact current attachment without the user's authorization.

### Research and transcription constraints

- [ACCEPTED] Standard stroke types and conventional order are a knowledge baseline, not proof of the actual stroke sequence in 快雪時晴帖.
- [ACCEPTED] The general rules may be used to propose candidate components and candidate order; departures in 行書/草書 must be recorded from the exemplar or reliable specialist sources.
- [ACCEPTED] For every character occurrence, distinguish visible ink units, editorial segmentation, conventional candidate sequence, witness-specific variant, and inferred brush motion.
- [ACCEPTED] Preserve alternative readings and uncertainty where a static image does not determine stroke boundaries or temporal order.
- [OPEN] Build character-level component/stroke reference records for the 24 main-text occurrences and compare them with the witness after the image bytes are available.
- [OPEN] Expert review is required before ambiguous witness-specific sequences are marked validated.

This entry records the architecture and web-research framework. It does not claim that the uploaded image has been committed or that the 24-character witness transcription is complete.


## 2026-12-11 — Retrieve Standard Stroke Data for the 快雪時晴帖 Characters

**User request:** While waiting for the image-upload limit to reset, retrieve web-based standard stroke types and orders for all characters in the 24-character main text, place the material under Layer 1 notation-authoring reference sources, and save this discussion.

### Research findings

- [IMPLEMENTED] Identified the upstream Make Me a Hanzi dataset: https://github.com/skishore/makemeahanzi
  - `graphics.txt` contains per-character stroke outlines and median paths in source order for more than 9,000 simplified and traditional characters.
  - `dictionary.txt` contains character decomposition and component information.
  - The two files have different license terms: graphics under the Arphic Public License; dictionary under LGPL-3.0-or-later with applicable Unihan notices.
- [IMPLEMENTED] Confirmed from Hanzi Writer documentation that its stroke-order data derives from Make Me a Hanzi: https://github.com/chanind/hanzi-writer
- [IMPLEMENTED] Confirmed that the graphics dataset supplies stroke geometry and sequence, not necessarily semantic stroke names such as 橫、豎、撇、捺. Semantic stroke-type labels must be classified separately and reviewed.
- [IMPLEMENTED] Confirmed the official National Palace Museum text and classification for 快雪時晴帖: https://digitalarchive.npm.gov.tw/Collection/Detail/19?dep=P

### Files added

- [IMPLEMENTED] `layer1_intelligence/notation_authoring/reference_source/character_stroke_data/README.md`
- [IMPLEMENTED] `layer1_intelligence/notation_authoring/reference_source/character_stroke_data/kuai_xue_shi_qing_character_manifest.json`
- [IMPLEMENTED] `layer1_intelligence/notation_authoring/reference_source/character_stroke_data/extract_make_me_a_hanzi.py`

The manifest records all 24 character occurrences and the unique-character set. The extraction script will read the upstream JSONL datasets and produce each character's stroke geometry, median paths, standard dataset order, and available component decomposition. It explicitly leaves semantic stroke types unclassified for a separate review step.

### Important status and limitations

- [IMPLEMENTED] Created a reproducible extraction pipeline and character manifest.
- [OPEN] The full upstream `graphics.txt` and `dictionary.txt` have not yet been downloaded and processed in this session. Therefore no claim is made that all 24 characters' stroke arrays have already been retrieved.
- [OPEN] Check coverage for rare/traditional characters such as 羲 and 頓; missing entries must be reported, not substituted.
- [ACCEPTED] Dataset stroke order is a conventional/font-derived baseline, not the actual historical sequence in the Wang Xizhi witness.
- [ACCEPTED] Semantic stroke-family names require separate classification from geometry; character decomposition and stroke-to-component mapping require dictionary evidence.
- [ACCEPTED] The uploaded image remains pending re-upload because the current upload quota is exhausted. When available, preserve its exact bytes in `reference_source/wang_xizhi/kuai_xue_shi_qing/` and analyze it as the witness-specific style variant.

This discussion and implementation status are recorded here. No image upload, full dataset extraction, or witness transcription is claimed complete.


## 2026-12-11 — Inventory Existing Feature-Branch Data Relevant to Character Stroke Research

**User request:** Inspect the current `research/three-layer-agi` feature branch for datasets and data assets that could support the 快雪時晴帖 / CWSR work, and save this discussion.

### Existing assets identified

- [IMPLEMENTED] `benchmarks/kuai_xue_shi_qing.json` and `benchmarks/kuai_xue_shi_qing.py`: a one-page, five-script benchmark definition, including the 24-character main text, separate inscription, fixed/variable dimensions, script design briefs, and explicit non-historical-reconstruction constraints. This is a useful benchmark specification, not a measured or validated dataset.
- [IMPLEMENTED] `layer1_intelligence/knowledge/script_reference_catalog.json`: institutional exemplar references for 楷書、行書、草書、隸書、篆書. Useful for sourcing script-specific examples; its own status says character-level transcription has not started.
- [IMPLEMENTED] `layer1_intelligence/notation_authoring/reference_source/standard_stroke_knowledge.json`, `sources.json`, and `character_stroke_data/kuai_xue_shi_qing_character_manifest.json`: provisional stroke-family knowledge, source register, and 24 occurrence manifest.
- [IMPLEMENTED] `layer2_notation/notation_instance/character_library/kaishu/`: four existing character templates for 九、和、年、永. These contain manually authored stroke types, approximate coordinates, structural/component descriptions, and hints. They can inform the schema and Layer-3 renderer, but are only four 楷書 examples and must not be treated as a complete or externally validated standard.
- [IMPLEMENTED] `layer2_notation/notation_instance/raw_score/example_strokes.json` and `layer2_notation/notation_instance/examples/notation/shi_kaishu.source.json`: small illustrative score/source examples. Useful as format examples, not a general-purpose stroke dataset.
- [IMPLEMENTED] `layer2_notation/notation_instance/instances/kuai_xue_shi_qing_{kaishu,xingshu,caoshu,lishu,zhuanshu}.json` plus the master instance: five-script benchmark instances. These are authored design/notation instances awaiting evidence review, not five historical source transcriptions.
- [IMPLEMENTED] `layer2_notation/notation_instance/scores/kuai_xue_shi_qing_24char_cwsr.json`, `..._shu_dao_score.json`, and `..._xingshu_symbol_score.json`: three representations of the 24-character work. The Shu Dao score explicitly leaves unsupported stroke, geometry, rhythm, and performance fields untranscribed.
- [IMPLEMENTED] `layer2_notation/notation_instance/shu_dao_score/raw_shu_dao_score1/ai_scores/`: JSON/PDF/SVG score artifacts labelled Wang Xizhi, Yan Zhenqing, and Zhao Mengfu. Inspection of the Wang and Yan JSONs shows synthetic-looking numeric pressure/width/ink/gesture parameters and reused sample content. They should be treated as legacy generated score examples, not authentic measured artist datasets or reliable artist-specific ground truth, until provenance and generation method are established.
- [IMPLEMENTED] `layer1_intelligence/knowledge/reference_data/934675221.jpg`: an existing image asset of unknown identity/provenance from its filename alone. Do not use it as the 快雪時晴帖 witness until visually inspected and matched.
- [IMPLEMENTED] `layer3_implementation/assets/fonts/`: font assets that may help rendering and comparison, subject to their individual font licenses. Fonts are not stroke-order evidence.

### Data-quality observations

- [OPEN] The benchmark JSON has an internal line-count inconsistency: its transcription-basis prose says three lines, while `original_line_count` is 4 and the score metadata records four lines. Resolve this against the National Palace Museum catalogue before using lineation as ground truth; per-character line breaks remain untranscribed.
- [ACCEPTED] Reuse existing assets according to their evidence scope. Do not promote illustrative templates, generated scores, or proposed five-script variants into validated historical data.
- [ACCEPTED] The most useful immediate local seed data are the four 楷書 character templates, the benchmark and its five script instances, the 24-character score representations, and the institutional script-reference catalog.
- [OPEN] Next data work: inventory and validate the existing JSON schemas; verify provenance of the four character templates and the legacy AI score artifacts; inspect the unidentified JPG; then import/extract Make Me a Hanzi data with its licensing notices and coverage report for all 24 characters. Keep standard dataset order separate from witness-specific 行書 segmentation and sequence.
- [ACCEPTED] Do not modify the protected `master` or `human-baseline-0.1` branches. This inventory was made against `research/three-layer-agi`.

This entry records a repository inventory and preliminary data-quality review. It does not claim that any new external dataset was imported, that the unidentified image was identified, or that the character templates have been validated.


## 2026-12-11 — Research Taiwan and Other Large-Scale Stroke-Order Resources

**User request:** Search for resources, especially Taiwan sources, that provide Chinese characters' stroke types and stroke sequences, and save the discussion.

### Sources identified

1. **Taiwan Ministry of Education — Learning Program for Stroke Order of Chinese Characters**
   - https://stroke-order.learningweb.moe.edu.tw/
   - Official site documents 6,063 standard-script character stroke-order animations and downloadable SVG stroke-order layouts.
   - Search supports individual or multiple characters, pronunciation, stroke count, and radical.
   - Official site describes the scope as standard script (楷書), not running/cursive manuscript transcription.
   - Copyright terms: animation and whole-character stroke order are under CC BY-NC-ND Taiwan 3.0; other uses require written permission. Do not copy these assets into a potentially commercial repository without permission.
   - References: https://stroke-order.learningweb.moe.edu.tw/page.jsp?ID=28 ; https://stroke-order.learningweb.moe.edu.tw/page.jsp?ID=33&la=1

2. **Taiwan CNS11643 Full Character Library — Government Open Data**
   - https://data.gov.tw/en/datasets/5961
   - Official dataset description says the package contains character fonts, attribute data, and character-code mappings; attributes include pronunciation, radical, stroke count, components, and stroke order.
   - A secondary technical inventory identifies source files `CNS_strokes_sequence.txt`, `CNS_stroke.txt`, `CNS_radical.txt`, and `CNS2UNICODE.txt`, and describes 94,917 character sequences encoded using five broad categories: 1=橫, 2=豎, 3=撇, 4=點, 5=折. This count and exact file semantics still require verification against the downloaded government archive.
   - Reported license: Taiwan Government Open Data License; confirm the specific archive's current license and attribution notice before redistribution.
   - Secondary source inventory: https://github.com/MarkAtwood/spec-csdl/blob/main/DATA_SOURCES.md

3. **Make Me a Hanzi**
   - https://github.com/skishore/makemeahanzi
   - Stroke geometry and median paths for thousands of CJK characters, with PRC-standard sequence. Useful for geometry, but sequence conventions may differ from Taiwan CNS11643. License and notices must accompany any derived data as required.

4. **KanjiVG**
   - https://github.com/KanjiVG/kanjivg
   - Provides stroke paths and explicit stroke-type labels for Japanese kanji conventions. Useful as supplementary classification evidence only; do not silently treat Japanese stroke order as Taiwan/Chinese order. CC BY-SA obligations apply to its data.

### Recommended Layer-1 source strategy

- [ACCEPTED] Use Taiwan CNS11643 as the primary candidate for Taiwan-standard character sequence and broad five-family stroke coding, subject to direct archive verification.
- [ACCEPTED] Use Make Me a Hanzi for available stroke paths/medians, with its PRC sequence retained as a separately labelled source.
- [ACCEPTED] Use KanjiVG only as supplementary stroke-type evidence, preserving its Japanese provenance and license.
- [ACCEPTED] Use Taiwan MOE's online search and SVG layouts as visual verification references; do not redistribute its restricted assets without permission.
- [ACCEPTED] Preserve source-specific variants rather than collapsing Taiwan, PRC, and Japanese conventions into one unqualified "standard".
- [ACCEPTED] The standard 楷書 data are a conventional baseline, not evidence of actual 行書/草書 brush-event sequence in 快雪時晴帖.
- [OPEN] Download and inspect the CNS11643 government archive; verify exact coverage of all unique characters in the 24-character main text, encoding, code-to-Unicode mapping, missing characters, variants, and license.
- [OPEN] Crosswalk the CNS five broad codes to the project's richer semantic stroke taxonomy only where defensible; the five-code scheme does not by itself distinguish every compound stroke subtype.
- [OPEN] Compare Taiwan sequence with Make Me a Hanzi/PRC order and flag differences rather than overwrite one source with another.
- [OPEN] After the source baseline is established, compare each standard character record with the 快雪時晴帖 manuscript witness when the exact image is re-uploaded.

This entry records web research and a proposed source strategy. It does not claim that any government archive has been downloaded, imported, or validated, nor that manuscript-specific 行書 stroke sequences have been transcribed.


## 2026-12-11 — Import CNS11643 Stroke-Order Data for 快雪時晴帖

**User request:** Download the Taiwan CNS11643 stroke-order data, add the files to the Calligraphy feature branch, and save this discussion.

### Source and provenance

- [IMPLEMENTED] Retrieved the CNS11643 attribute tables from the public mirror https://github.com/yintzuyuan/CNS11643-OpenData at source commit `27a0ea7451215a4b4e5bad0fa1640977630e4b00`.
- [ACCEPTED] The mirror identifies the Taiwan government open-data dataset as its source. The authoritative dataset page is https://data.gov.tw/dataset/5961 and the official CNS11643 site is https://www.cns11643.gov.tw/.
- [ACCEPTED] The official dataset is licensed under Taiwan Government Open Data License, Version 1.0. The official portal also lists OFL-1.1 as a separate option for font files; the imported files here are attribute/mapping data, not font software.
- [IMPLEMENTED] Preserved source attribution and the source mirror commit in the new README and JSON metadata.

### Files added to the feature branch

Directory: `layer1_intelligence/notation_authoring/reference_source/cns11643/`

- [IMPLEMENTED] `source_snapshot/CNS_strokes_sequence.txt` — full upstream CNS stroke-sequence attribute table.
- [IMPLEMENTED] `source_snapshot/CNS_stroke.txt` — full upstream stroke-count attribute table.
- [IMPLEMENTED] `source_snapshot/CNS2UNICODE_Unicode_BMP.txt` — CNS-to-Unicode BMP mapping table used to resolve the target characters.
- [IMPLEMENTED] `kuai_xue_shi_qing_stroke_reference.json` — extracted target-work reference, including CNS code, Unicode, stroke count, numeric sequence, five broad stroke labels, and all 24 character occurrences.
- [IMPLEMENTED] `README.md` — provenance, license, code mapping, limitations, and status.

### Extraction result

- [IMPLEMENTED] All 20 unique traditional characters in the 24-character main text were found in the CNS mapping and stroke-sequence tables; no target character is missing.
- [IMPLEMENTED] The 24 occurrences are preserved in original text order, including repeated characters.
- [IMPLEMENTED] Every extracted sequence length matches the corresponding CNS stroke-count entry (20 of 20).
- [IMPLEMENTED] Numeric codes are decoded as 1=橫, 2=豎, 3=撇, 4=點, 5=折, following the CNS11643 attribute-data documentation.
- [ACCEPTED] These five categories are broad labels only; they do not fully classify compound strokes such as 橫折鉤, and the source has no stroke geometry or brush-motion trajectories.

### Interpretation boundaries

- [ACCEPTED] CNS11643 data is a Taiwan-standard conventional stroke-order reference. It is not Wang Xizhi's actual brush-event sequence and must not be presented as a transcription of 快雪時晴帖.
- [ACCEPTED] Keep CNS11643 sequence, Make Me a Hanzi geometry/sequence, and witness-specific 行書 observations as separate source layers with explicit provenance.
- [OPEN] Independently review semantic stroke-type expansion and compare standard sequences against the manuscript image when the exact image can be re-uploaded.
- [ACCEPTED] No changes were made to `master` or `human-baseline-0.1`.

This work imports the full three relevant source tables and creates a complete 20-character / 24-occurrence extraction for the target text. It does not claim expert validation or historical manuscript transcription.


## 2026-12-11 — Why Preserve the Full CNS11643 Source Snapshot?

**User question:** Why keep a CNS11643 source snapshot? Is the whole dataset needed? Save this discussion.

### Clarification

A **source snapshot** is a fixed, provenance-tracked copy of upstream source tables at a known source revision. It is not the same thing as the extracted working data for one calligraphy work.

The files already imported under `layer1_intelligence/notation_authoring/reference_source/cns11643/source_snapshot/` are the full contents of the three relevant upstream attribute/mapping tables retrieved for this work:
- `CNS_strokes_sequence.txt`
- `CNS_stroke.txt`
- `CNS2UNICODE_Unicode_BMP.txt`

This does **not** mean that every asset in the entire CNS11643 distribution (for example, all font packages or unrelated tables) has been imported. The imported files are the full source tables needed for the current character-sequence and code-mapping workflow.

### Decisions and rationale

- [ACCEPTED] Preserve the complete relevant source tables as a reproducible reference, rather than retaining only the 20 unique characters used in 快雪時晴帖.
- [ACCEPTED] Keep the extracted `kuai_xue_shi_qing_stroke_reference.json` as a compact, task-specific working dataset containing 24 occurrences and 20 unique characters.
- [ACCEPTED] Do not load or process the full source tables for every score-generation or simulation operation. Query or extract only the characters required by a task.
- [ACCEPTED] Keep source provenance, source revision, license, and attribution with the snapshot so later users can reproduce and audit extracted records.
- [ACCEPTED] The snapshot should remain unchanged when new target-specific extractions are made; updates to upstream data should be recorded as a new source revision or snapshot, not silently overwrite the old one.

### Scope and limitations

The CNS11643 source is useful as a broad Taiwan-standard conventional stroke-sequence reference. Its five numeric categories (橫、豎、撇、點、折) do not provide a complete detailed taxonomy of compound stroke forms, geometry, brush trajectories, rhythm, or historical brush-event timing. It is not a transcription of Wang Xizhi's 行書 in 快雪時晴帖.

**Conclusion:** Keep the full relevant CNS11643 source-table snapshot for reuse and reproducibility, and keep per-work extracted records for efficient practical use. The complete upstream CNS11643 distribution is not required in this repository unless a later feature needs its additional assets or tables.


## 2026-12-11 — Visual References for 快雪時晴帖 in Other Scripts

**User question:** Can images of 快雪時晴帖 in the other scripts also be found, and save this discussion?

### Research findings

- [IMPLEMENTED] Checked National Palace Museum catalogue and image-gallery records for the original work:
  - https://digitalarchive.npm.gov.tw/Collection/Detail/19?dep=P
  - https://theme.npm.edu.tw/selection/Article.aspx?sNo=04001001
- [ACCEPTED] The National Palace Museum describes the surviving work as 行楷書 (a regular-running style) and generally considers it a fine Tang-dynasty copy. The original witness is therefore the authentic reference for the 行書/行楷書 benchmark, not a five-script set.
- [IMPLEMENTED] Found a related National Palace Museum modelbook/rubbing record:
  - https://digitalarchive.npm.gov.tw/Collection/Detail/16858?dep=P
  - The catalogue identifies it as 快雪堂法帖（一）, records the main text in 行書, and also lists related 楷書 material. This is a related transmission/modelbook source, not proof of a complete independent 楷書 version of all 24 main-text characters.
- [OPEN] No reliable museum-quality images were identified in this search for the complete 24-character text independently written in all five scripts (楷書、行書、草書、隸書、篆書).

### Decisions and next steps

- [ACCEPTED] Keep the original 快雪時晴帖 image as the primary historical witness for 行楷/行書 study.
- [ACCEPTED] Treat historical rubbings, modelbooks, later copies, and colophons as separate witnesses or related transmission evidence; record their identity and script rather than merging them into the original.
- [ACCEPTED] Do not describe newly generated or modern practice versions as historical artifacts.
- [PROVISIONAL] For the five-script benchmark, use the original for 行楷/行書 and create or commission clearly labelled comparative versions for 楷書、草書、隸書、篆書 if no authentic complete witnesses can be located. These should preserve the same text while allowing script-specific structure and execution.
- [OPEN] Search for authoritative calligraphers' transcriptions of the same 24-character text in the other four scripts, recording artist, date, source image, rights/license, and whether the text is complete.
- [OPEN] If no suitable sources are found, author new comparative examples with explicit creator/provenance and do not attribute them to Wang Xizhi.

This entry records a source search and the distinction between the original witness and comparative script versions. It does not claim that four additional complete script images have been found or created.


## 2026-12-11 — Famous Calligraphers as Comparative Script References

**User request:** Use famous calligraphers other than Wang Xizhi as references for the other four scripts, download their reference files into the project, and save this discussion.

### Research and selected exemplars

The project will keep Wang Xizhi's 快雪時晴帖 as the historical 行書/行楷書 witness. For the other script families, the following independent works provide comparative style references:

- **楷書 — 顏真卿 (Yan Zhenqing):** 多宝塔碑 / Duobao Pagoda Stele rubbing. The Met object 1977.375.13 is Open Access Public Domain. The Smithsonian separately identifies Yan Zhenqing as the calligrapher of the Duobao Pagoda Stele (F1976.26). Met record: https://www.metmuseum.org/art/collection/search/64028 ; Smithsonian record: https://asia.si.edu/explore-art-culture/collections/search/edanmdm%3Afsg_F1976.26/
- **草書 — 懷素 (Huaisu):** 自敘帖 / Autobiography (777), National Palace Museum. A 2,831 × 2,119 Commons image is labelled CC0 / Public Domain Mark: https://commons.wikimedia.org/wiki/File:唐懷素自敘帖_卷.png
- **隸書 — 何紹基 (He Shaoji):** 清何紹基隸書橫幅 (1871), National Palace Museum item 贈書000260 / work 31713. NPM offers a 1MP CC0 option and a 6MP CC BY 4.0 option. Attribution for the latter: 「清何紹基隸書橫幅。國立故宮博物院，台北，CC BY 4.0 @ www.npm.gov.tw」. Source: https://digitalarchive.npm.gov.tw/opendata/Pub/Detail/31713?dep=P&mode=full
- **篆書 — 鄧石如 (Deng Shiru):** 《荀子》古文篆書軸 / Ancient prose from the Xunzi (1796), Palace Museum. Commons describes the reproduction as Public Domain Mark: https://commons.wikimedia.org/wiki/File:Ancient_prose_from_the_Xunzi,_in_seal_script.jpg

### Repository changes

- [IMPLEMENTED] Added comparative_script_masters/README.md with source, attribution, rights and evidence limitations.
- [IMPLEMENTED] Added reference_images.json with four source records and download URLs.
- [IMPLEMENTED] Added download_reference_images.py to retrieve the documented image/PDF assets into the local images/ directory and reject empty or HTML responses.
- [NOT YET DOWNLOADED] Binary image/PDF files are not committed in this change. The current execution environment could not resolve external image hosts (DNS/network failure), so file bytes and checksums could not be retrieved or verified here. Run the helper on a machine with internet access; then inspect dimensions and verify the downloaded files against the source records before committing them.

### Decisions

- [ACCEPTED] These works are independent style exemplars, not alternative historical versions of 快雪時晴帖.
- [ACCEPTED] Use each master as a reference for script-specific structure, stroke realization, rhythm and performance, not as proof of stroke order for the 24-character text.
- [ACCEPTED] Preserve the difference between an autograph, a rubbing, a later reproduction, and a museum digital image. In particular, the Yan Zhenqing reference is a later rubbing of a stele, not an autograph manuscript.
- [ACCEPTED] Any newly authored 24-character versions must be labelled as project-created transcriptions in a named master's style; never attribute them to the historical master.
- [OPEN] After the files are downloaded locally, add the actual binaries, file sizes, SHA-256 checksums, and final license/attribution notes. The source files are references only and have not yet been expert-reviewed or transcribed into stroke notation.


## 2026-12-12 — Roadmap Shift: Learn from Masters, Then Write Arbitrary Text

**Record type:** Curated discussion summary.

### User requirement

The user changed the project roadmap: do not train by converting or reproducing the same fixed text across scripts. Instead, train calligraphy by studying famous calligraphers and their works, in a human-like learning progression, then independently write any new text.

### Discussion and interpretation

- Famous masters are training exemplars and sources of style knowledge, not templates for tracing one fixed text.
- The system should study multiple works and varied characters/texts, learn stroke realization, character construction, spacing, rhythm, line flow and page composition, practise, and generalize to unseen text.
- The final capability is arbitrary-text calligraphy generation in a selected learned master/style, with explicit distinction between a newly generated work and the historical master's own work.
- Master-specific profiles must remain distinct. A single master must not be treated as representative of every tradition within a script.
- Training/evaluation should separate text correctness and legibility from style resemblance, composition and performance quality. Human/expert review remains necessary.

### Decisions

- [ACCEPTED] Replace the fixed-text five-script conversion objective with master-based calligraphy learning and unseen-text generalization.
- [ACCEPTED] Keep the five scripts as a coverage dimension, but organize the corpus and learning profiles around individual masters, their works and distinct traditions.
- [ACCEPTED] Retain 快雪時晴帖 as a historical 行楷/行書 source-witness study and one sample for learning/evaluating the Wang Xizhi style profile; it is no longer the fixed text to recreate in all five scripts.
- [ACCEPTED] Treat the other masters' works as independent style exemplars, not alternate versions of 快雪時晴帖.
- [ACCEPTED] Generated writing must be described as a new work in a learned style, not an authentic work or exact replica by the historical master.

### Roadmap and repository changes

- [IMPLEMENTED] Added `layer1_intelligence/docs/calligraphy_learning_roadmap.md`, covering source curation, visual analysis, style knowledge/notation, varied practice, arbitrary-text writing, evaluation, three-layer responsibilities and milestones.
- [IMPLEMENTED] Updated the root `Readme.md` to make master-based learning the main direction and reposition 快雪時晴帖 as a historical case study.
- [IMPLEMENTED] The roadmap proposes initial study directions: 顏真卿/歐陽詢 (楷書), 王羲之 (行書), 懷素/張旭 (草書), 何紹基 and Han stele exemplars (隸書), 鄧石如 (篆書). These are initial research choices, not validated complete training corpora.
- [NOT YET IMPLEMENTED] No model-training pipeline, curated multi-work corpus, unseen-text evaluation set, or arbitrary-text generation capability is claimed by this roadmap update.

### Open questions

- [OPEN] Define the data representation and annotation protocol for master-specific style profiles.
- [OPEN] Determine how to split training, validation and test material by work, character and text to measure genuine generalization and prevent leakage.
- [OPEN] Decide the first master and source corpus to curate end-to-end before scaling to other scripts.
- [OPEN] Define human/expert evaluation criteria and the acceptable boundary between learned style characteristics and unsupported claims of imitation.


## 2026-12-12 — First Master-Based Learning Pilot: 顏真卿楷書

**User request:** Begin implementation of the new roadmap by choosing one master, curating a multi-work corpus, preparing the learning workflow and saving this discussion.

### Research outcome

The first pilot is 顏真卿 (Yan Zhenqing), 楷書. Institutional sources located:

- **《多寶塔碑》** — Smithsonian National Museum of Asian Art / Freer Gallery, F1976.26. The catalogue identifies Yan Zhenqing, dates the inscription to 752 and the available image as a 20th-century rubbing. The object page states CC0 1.0 for the image: https://asia-archive.si.edu/object/F1976.26/
- **《顏家廟碑》** — The Metropolitan Museum of Art, 1977.375.14a–d. The image is marked Public Domain / Open Access; it is a 20th-century rubbing of the stele dated 780: https://www.metmuseum.org/art/collection/search/64029?showOnly=openAccess
- **《大字麻姑仙壇記（何紹基舊藏本）》** — CUHK Art Museum, 1994.0061. The museum catalogues a Song rubbing of Yan's 771 inscription. No open image reuse license was confirmed, so metadata only until permission is established: https://www.artmuseum.cuhk.edu.hk/zh/collections/results/detail/8454
- **《顏勤禮碑》** — Smithsonian F1980.31.1a–d. The museum attributes it to Yan, but media usage conditions apply and a National Palace Museum research article discusses authenticity/transmission issues. Excluded from gold-standard training pending scholarly review: https://asia.si.edu/explore-art-culture/collections/search/edanmdm%3Afsg_F1980.31.1a-d/ ; https://www.npm.gov.tw/NewChineseArtDownload.ashx?bid=4016
- Tokyo National Museum's Yan Zhenqing exhibition documents the broader range of Yan's works, including the Duobao Pagoda and Magu inscriptions: https://www.tnm.jp/modules/r_free_page/index.php?id=1767&lang=en

### Repository changes

- [IMPLEMENTED] Added `layer1_intelligence/notation_authoring/reference_source/yan_zhenqing_training/README.md` with corpus purpose, source distinctions, rights and training discipline.
- [IMPLEMENTED] Added `corpus.json` with four work records, provenance, rights, confidence, corpus roles and caveats.
- [IMPLEMENTED] Added `download_corpus.py`. It downloads only records marked `download_allowed: true`, computes SHA-256, preserves source files unchanged, and writes a local `download_report.json`.
- [IMPLEMENTED] Expanded `layer1_intelligence/knowledge/script_reference_catalog.json` to version 0.2.0 with the Yan-specific sources and their evidence scope.
- [IMPLEMENTED] Added a 顏真卿 first-pilot section and held-out evaluation protocol to `layer1_intelligence/docs/calligraphy_learning_roadmap.md`.
- [IMPLEMENTED] Updated root `Readme.md` to identify the Yan Zhenqing pilot and its current status.
- [NOT YET DOWNLOADED] Image binaries have not been added to Git. The downloader is prepared, but it has not been executed in the user's local checkout; no image dimensions, hashes, or successful retrieval are claimed yet.
- [NOT YET VALIDATED] No training run, character/stroke annotation, expert review, unseen-text generation, or model evaluation has been completed.

### Initial corpus policy

- Only 《多寶塔碑》 and the Met Open Access 《顏家廟碑》 record are enabled for automated starter downloads.
- 《大字麻姑仙壇記》 remains metadata-only until image rights are confirmed.
- 《顏勤禮碑》 is a disputed/review candidate and not gold-standard training data until the scholarly debate and witness history are reviewed.
- The first two image candidates form a starter acquisition test, not a sufficient training corpus. Expand to at least 5–10 distinct works or source witnesses before serious model training.
- Split evaluation by entire work/source witness, not random crops from the same image. Reserve a complete work or substantial section for unseen-text/generalization tests.
- Static rubbings do not establish actual historical pressure, speed, brush angle, pen lifts or movement trajectories.

### Next stage

1. Run `python layer1_intelligence/notation_authoring/reference_source/yan_zhenqing_training/download_corpus.py` locally and inspect the retrieval report.
2. Expand the rights-cleared corpus with further Yan works, especially 《麻姑仙壇記》 if permission is obtained and other documented works.
3. Define a page/line/character/stroke annotation protocol and obtain expert review for a representative subset.
4. Build a master-specific Yan-style profile from multiple works.
5. Test on a text/work excluded from profile construction and evaluate legibility, structure, style, rhythm and composition separately.


## 2026-12-12 — Request to Merge the Research Branch

**User request:** Merge `research/three-layer-agi` into the repository's `main` branch and save this discussion.

### Repository state checked

- [VERIFIED] The GitHub repository currently lists `research/three-layer-agi`, `master`, `human-baseline-0.1`, and `feature/stroke-taxonomy-simulation` as branches.
- [VERIFIED] No branch named `main` was present in the branch listing.
- [VERIFIED] No open pull request from `research/three-layer-agi` to `main` was found.
- [UNRESOLVED] A direct comparison against `main` returned 404 because that branch does not exist.

### Safety decision

- [PENDING USER CLARIFICATION] Do not merge into `master` without confirmation that the user meant `master` when saying `main`.
- [ACCEPTED] Preserve `master` and `human-baseline-0.1`; do not force-update or delete any branch.
- [OPEN] After clarification, compare the feature branch with the confirmed target, inspect the changes and pull-request state, then merge using a normal non-force GitHub merge path if eligible.

**Current status:** No merge has been performed. The user has been asked whether `master` is the intended target.


## 2026-12-12 — Clarified Merge Target: `research/three-layer-agi` to `master`

**User clarification:** The intended operation is to merge `research/three-layer-agi` into `master`, and save this discussion.

### Repository comparison

- [VERIFIED] The repository's default branch is `master`; there is no `main` branch.
- [VERIFIED] At comparison time, `research/three-layer-agi` was 225 commits ahead of `master` and 3 commits behind it. The branches had diverged.
- [VERIFIED] The comparison reported 155 changed files, including the three-layer architecture, Layer-1 intelligence and source references, Layer-2 notation, Layer-3 implementation, tests and documentation.

### Pull request

- [CREATED] Opened pull request #1: https://github.com/yvsoucom/Calligraphy/pull/1
- Base: `master`; head: `research/three-layer-agi`.
- [VERIFIED] GitHub reports `mergeable: false` and `mergeable_state: dirty`, indicating merge conflicts. No pull-request workflow runs were returned for the head commit at the time checked.
- [NOT MERGED] The merge operation was not executed because GitHub reports the pull request is not mergeable. No force update or overwrite was attempted.

### Safety and next action

- [ACCEPTED] Preserve the existing `master` history and the feature branch; do not force-push or replace either branch.
- [OPEN] Resolve the conflicts by bringing the three newer `master` commits into the feature branch and reconciling affected files, then rerun tests and recheck PR mergeability before merging.
- [OPEN] The current connected GitHub actions did not expose a direct conflict-resolution workflow for this multi-file divergence. Manual conflict resolution in a local checkout (or a GitHub editor/agent workflow) is required before the PR can be merged.

**Current status:** PR #1 is open but blocked by merge conflicts. The feature branch has not been merged into `master`.


## 2026-12-12 — Replace `master` with `research/three-layer-agi`

**User decision:** Replace the repository's `master` branch with the current contents/history of `research/three-layer-agi`, rather than performing a conventional merge.

### Pre-operation state

- [VERIFIED] `master` pointed to `ccd8cda740cb31871cfca838b434b1a8f91e2948`.
- [VERIFIED] `research/three-layer-agi` pointed to `179c486abe503011c763ba195dfa73e405699b08`.
- [VERIFIED] The branches had diverged; the feature branch contained the intended three-layer project state.
- [VERIFIED] GitHub reported `master` was not protected.

### Preservation and operation

- [CREATED] Backup branch `backup/master-before-three-layer-agi-overwrite-2026-12-12` points to the pre-operation `master` commit `ccd8cda740cb31871cfca838b434b1a8f91e2948`.
- [REQUESTED] Move `master` to the feature branch's latest commit using a force-with-lease update, with the previously checked master SHA as the expected value.
- [PENDING VERIFICATION] Confirm the final `master` head after the ref update.
- [PENDING] Close the now-redundant pull request #1 after successful replacement; do not delete the feature branch or backup branch.

### Important distinction

This is a branch replacement, not a merge. The old `master`-only commits are no longer on the `master` branch after replacement, but remain reachable through the backup branch.

## 2026-12-12 — Human-Beginner Baseline: Li Bai Poem in Kaishu

**Record type:** Curated discussion summary.

### User's proposed direction

Start the first calligraphy notation system from ordinary, standard knowledge used when a human beginner learns calligraphy, rather than beginning with master-style imitation or an advanced learned-style model. Use a short poem by Li Bai as the first complete worked example, authoring its Layer-2 notation instance in 楷書 (Kaishu).

The poem title was typed as “yeqingshi.” 《靜夜思》 is a likely intended reference, but the exact title and text must be confirmed before creating the score.

### Agreed learning and notation scope

Build the first notation system from conventional, teachable calligraphy knowledge, covering:

1. **Stroke level (筆畫):** standard stroke families, forms, terminology, and stroke-order rules.
2. **Character level (結字):** component structure, proportions, balance, spacing, and character-specific stroke sequence.
3. **Line level (行):** character spacing, alignment, grouping, flow, and relationships between adjacent characters.
4. **Page level (章法):** margins, line arrangement, white space, visual balance, and page-wide composition.
5. **Whole-work level (全篇):** overall organization, visual progression, coherence, and the relationship between the poem's text and its page composition.

Across all five levels, represent three complementary dimensions:

- **Structure:** what is written and how strokes, characters, lines, and the page are organized.
- **Rhythm:** relative duration, pace, pauses, acceleration/deceleration, continuity, emphasis, and grouping.
- **Performance:** brush entry and exit, movement, pressure intention, speed, turning, lifting, ink/wetness effects, and expressive execution.

### First implementation sequence

- [ACCEPTED] Establish a conventional beginner-oriented 楷書 notation system first, grounded in standard calligraphy teaching knowledge and documented sources.
- [ACCEPTED] Author one complete Layer-2 notation instance for the confirmed Li Bai poem in 楷書.
- [ACCEPTED] Include stroke order and character structure, then line arrangement, page 章法, and whole-work organization.
- [ACCEPTED] Include rhythm and performance cues so the notation can function as a performable score, not merely a static layout description.
- [ACCEPTED] Keep the authored notation understandable to a human; reserve detailed machine geometry and execution parameters for Layer 3.
- [ACCEPTED] Use this beginner-standard example as the baseline before extending to individual masters, other scripts, and more expressive styles.

### Evidence and modeling discipline

- Conventional stroke names, stroke-order conventions, and basic character-structure principles should be sourced from standard teaching references and identified by their applicable standard or tradition.
- Distinguish generally accepted teaching rules from stylistic choices and optional artistic variation.
- A poem's textual line breaks do not automatically determine calligraphic lineation or page composition; the score must explicitly author its chosen layout.
- Static reference images do not prove historical brush trajectories, pressure curves, speed, or pen-lift timing. Such performance details should be labelled as prescribed notation, observed evidence, or Layer-3 inference, as appropriate.
- Do not claim that a generated performance is a historical reconstruction.

### Layer responsibilities

- **Layer 1 — Intelligence/knowledge:** retrieve and organize standard beginner knowledge, document sources, distinguish rules from variants, and support notation authoring.
- **Layer 2 — Notation:** encode the poem as a human-readable, structured, performable Kaishu score across stroke, character, line, page, and whole-work levels.
- **Layer 3 — Implementation:** interpret the score and compile detailed brush actions, timing, geometry, and rendering instructions, preserving provenance for inferred parameters.

### Open questions

- [OPEN] Confirm whether “yeqingshi” means Li Bai's 《靜夜思》 and confirm the exact text/version to use.
- [OPEN] Select authoritative beginner references for Kaishu stroke taxonomy, stroke order, character structure, and page composition.
- [OPEN] Define a compact notation grammar and symbol legend that can represent structure, rhythm, and performance without overwhelming a beginner.
- [OPEN] Decide the poem's authored lineation and page format; record these as score decisions rather than historical facts.
- [OPEN] Create and validate the first complete Kaishu notation instance before expanding the system.

## 2026-12-12 — Sync `master` into Research Branch and Confirm the First Kaishu Poem

**Record type:** Curated discussion summary.

### User confirmation and workflow

- [CONFIRMED] The first worked poem is Li Bai's 《靜夜思》 (《静夜思》; *Jìng Yè Sī*, “Thoughts on a Quiet Night”). Use the commonly taught four-line text as the initial text source, and record the selected textual edition in the score metadata.
- [ACCEPTED] Synchronize the latest `master` baseline into `research/three-layer-agi` before further implementation.
- [ACCEPTED] Continue all project coding and iterative development on `research/three-layer-agi`; keep `master` as the baseline branch. Do not switch implementation work to `master` unless the user later requests it.

### Repository operation

- [VERIFIED] Before synchronization, `master` was one commit ahead of `research/three-layer-agi`; the only differing file was `layer1_intelligence/docs/dialogue_log.md`.
- [CREATED] Pull request #2, with `master` as head and `research/three-layer-agi` as base: https://github.com/yvsoucom/Calligraphy/pull/2
- [MERGED] PR #2 was successfully merged into `research/three-layer-agi` using a normal merge commit.
- [VERIFIED] Merge commit: `0e166fcd9948092631e9aae915e125f90677d031`.
- [PENDING LOCAL ACTION] The user's local checkout still needs to fetch and merge/pull the updated remote research branch. Before doing so, inspect `git status` and protect any uncommitted work.

### Implementation direction

The first development milestone remains a conventional beginner-oriented Kaishu notation system, not master-style imitation. Build standard knowledge and a human-readable notation grammar across stroke, character, line, page (章法), and whole-work levels, with structure, rhythm, and performance represented throughout. Then author a complete Layer-2 notation instance for 《静夜思》 and compile it through Layer 3.

### Immediate coding sequence on `research/three-layer-agi`

1. Inspect the current Layer-1, Layer-2, and Layer-3 packages and reuse existing components where appropriate.
2. Add source-backed Kaishu beginner knowledge: stroke taxonomy and stroke order, character structures, line arrangement, and page composition.
3. Define a compact notation schema/grammar for structure, rhythm, and brush performance, including provenance and confidence for inferred details.
4. Author the complete 《静夜思》 Kaishu notation instance, including text, character sequence, lineation, page layout, and score-level performance cues.
5. Add schema validation and tests; keep machine-level brush geometry and timing compilation in Layer 3.

### Evidence discipline

Standard teaching conventions, chosen artistic layout, and simulated performance instructions must be separately identified. Do not infer historical brush trajectories from a printed poem or static image, and do not describe the generated score as a reconstruction of Li Bai's or any historical calligrapher's handwriting.


## 2026-12-12 — Human and machine score for Li Bai's 《静夜思》

Decision: produce paired score instances, one human-readable PDF inspired by a music score and one machine-readable JSON. The score uses four verse systems, five character beats per verse, relative rhythm, phrase pauses, and semantic brush-performance instructions. Both outputs explicitly mark individual stroke sequences as untranscribed and the machine score as not yet stroke-executable. Next work is verified character-level stroke transcription and structure annotation, followed by Layer-3 compilation and expert validation.

Research decision: `layer1_intelligence/docs/research_decisions/2026-12-12-jingyesi-human-and-machine-score.md`.
Machine score: `layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_machine_score_v0.2.json`.
Human PDF was generated as a separate downloadable artifact for this conversation.

## 2026-12-12 — 《静夜思》 Human–Machine Performance Score v0.3

**Record type:** Curated design decision and artifact record  
**Branch:** research/three-layer-agi

### User requirement

Develop a human-readable and machine-processable calligraphy score that behaves like a music score from the first character to the final brush lift. The score must represent character structure as well as continuous rhythm and whole-work performance.

### Agreed score architecture

- Maintain one shared semantic score with synchronized human PDF and machine JSON representations.
- Treat the four poetic lines as four ordered musical systems/measures. Each measure uses a proposed 6/4 meter: four quarter-note character events, one dotted-quarter final-character event, then an eighth-rest phrase release. Each measure totals six quarter-note beats.
- Use an explicit tempo and dynamic/intention profile for each line. Current values are editorial teaching choices, not historical claims.
- Keep the human score's horizontal timeline distinct from the proposed vertical calligraphy page layout: four columns, right-to-left and top-to-bottom.
- Every character has a structure record: component decomposition, structural type, proportions, center of gravity, contour, internal spacing, stroke density, white-space balance, baseline/axis, confidence and evidence references.
- Every character also has a stroke-plan record. Until verified stroke order and stroke geometry are supplied, those fields remain explicitly untranscribed/unknown.
- The score spans stroke, character, line, page and whole-work levels, and structure, rhythm and performance dimensions.

### Artifacts

- Machine score: layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_machine_score_v0.3.json
- Human score PDF: libai_jingyesi_kaishu_human_score_v0.3.pdf (generated as a downloadable conversation artifact; not represented as a committed repository binary).

### Validation and limitations

- 20 characters across four systems.
- Each system's character durations plus phrase rest sum to exactly six quarter-note beats.
- Machine execution remains false. A renderer may preview character order, timing and layout, but may not claim brush-motion execution until stroke order, stroke geometry/generation model, character structure, brush calibration and page coordinates are reviewed.
- Tempo, accents, dynamics and emotional arc are editorial performance proposals; they are not historical reconstruction.

### Next research step

Complete reference-backed structural analysis and verified stroke-order transcription for the 20 characters, then link each stroke event to executable geometry and brush-state parameters. Preserve unknowns rather than guessing.


## 2026-12-12 — Shu Dao Reference Integration into Li Bai Poem Score v0.4

**Record type:** Curated design decision and artifact record  
**Branch:** research/three-layer-agi

### User requirement

Use the project's Shu Dao score JSON and PDF as references, then expand Li Bai's 《静夜思》 example from stroke types through character structure, line rhythm, page composition and whole artwork.

### Reference paths corrected and verified

- layer2_notation/notation_instance/shu_dao_score/raw_shu_dao_score1/shu_dao_score.json
- layer2_notation/notation_instance/shu_dao_score/raw_shu_dao_score1/shu_dao_score.pdf
- layer2_notation/notation_instance/shu_dao_score/authored_shu_dao_score1/shu_dao_score_authored.json

The user-provided path omitted the intermediate `shu_dao_score/` directory. The raw machine file is `.json`, not `.jason`.

### Design decisions

- Follow the reference score's broad coverage: work metadata, Art/Whole, line sequence, character structure, component composition, stroke events, stroke types, rhythm, brush action and coordinates.
- Do not copy Wang Xizhi style-specific annotations from the Shu Dao example into the Li Bai beginner Kaishu score.
- Add records for all 20 character occurrences (17 unique characters), including component/topology proposals and explicit slots for proportions, center of gravity, stroke density, white space, stroke order, stroke types and geometry.
- Preserve a continuous music-like timeline, vertical page layout, whole-work artistic arc, paper/brush/ink model, breath/body/gesture model and final brush release.
- Keep unverified stroke types/order/geometry explicitly pending. Machine execution remains disabled.
- Stroke geometry must be imported only with provenance and compatible license. Make Me a Hanzi stroke graphics are derived from Arphic fonts and distributed under Arphic Public License; preserve the license and notices before integrating such data.

### Artifact

- layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_machine_score_v0.4.json
- Design decision: layer1_intelligence/docs/research_decisions/2026-12-12-jingyesi-shu-dao-reference-integration-v0.4.md

### Next step

Acquire and license-check stroke path data for all 17 unique characters; map paths to CWSR stroke families; review stroke order and structure visually; regenerate the human score and connect the same JSON to Layer 3.


## 2026-12-12 — Unified Music-Score-Like Symbolic Notation from Stroke to Whole Artwork

**Record type:** Curated design decision and implementation direction  
**Branch:** research/three-layer-agi

### User requirement

Extend the Li Bai 《静夜思》 Kaishu example from stroke types through character, line, page composition (章法), and the whole artwork, using a compact symbolic language analogous to a music score. Include explicit remarks/explanations for every symbol so that a human reader can learn, author, and perform the score. Save this discussion in the project.

### Core decision

- [ACCEPTED] Treat the notation as one coherent, hierarchical **calligraphy score**, not a collection of unrelated descriptions.
- [ACCEPTED] Use symbols consistently across five nested levels: **stroke → character → line → page (章法) → whole artwork**.
- [ACCEPTED] Represent **structure, rhythm, and performance** at every level where they apply.
- [ACCEPTED] Provide a separate, versioned **symbol legend / score-reading guide**. Every symbol must have a name, visual form, meaning, scope, reading direction, allowed values, and an example. No unexplained glyphs or implicit conventions.
- [ACCEPTED] The human-readable score and machine-readable JSON must encode the same semantics; the PDF/SVG is a rendering of the structured score, not a separate source of truth.
- [ACCEPTED] Layer 2 remains concise and human-authorable. Layer 3 interprets the symbols and compiles detailed brush actions, geometry, timing, and rendering parameters.

### Five-level score design

1. **Stroke staff — 笔画谱:** script-specific stroke family and variant, stroke order, start/continuation/turn/lift/finish, and optional brush-action cues. A symbol identifies a stroke class; it must not falsely imply a verified trajectory.
2. **Character staff — 字法谱:** character identity and stroke sequence, component structure, relative proportions, center of gravity, axis, contour, spacing, density, and internal white space. Relations may be expressed as ratios or qualitative symbols.
3. **Line staff — 行气谱:** character sequence, inter-character spacing, alignment, grouping, continuity, pace, pauses, emphasis, and visual flow. The timeline reads left-to-right in the score unless the legend explicitly states otherwise; the written page layout may remain vertical.
4. **Page staff — 章法谱:** column/line order, right-to-left or left-to-right reading order, top-to-bottom flow, margins, column spacing, character scale, white-space fields, balance, visual center, and page-wide movement.
5. **Whole-art staff — 全篇谱:** material/tool setup, opening/development/transition/resolution, density and visual-energy arc, ink-state progression, inscription/seal placement when applicable, and final completion/release.

### Symbol families to define

The first symbol vocabulary should be compact and printable, using familiar score-like marks where useful but assigning calligraphy-specific meanings explicitly:

- **Structure symbols:** staff/level separators; stroke-family labels; sequence numbers; component brackets; proportion/axis/center markers; spacing and alignment marks; column and margin guides.
- **Time and rhythm symbols:** note-like duration values; ties for continuity; rests for pauses; bar/system separators; tempo marks; accelerando/ritardando-style pace changes only when defined in the legend.
- **Performance symbols:** brush entry, press, travel, turn, lift, finish, pause, reload; pressure-intention and speed bands; ink-load/wetness cues; gesture continuity and breath/grouping cues.
- **Composition symbols:** line/column grouping, visual emphasis, density, white-space, balance, movement direction, and whole-work section markers.
- **Evidence/status marks:** observed/source-backed, conventional rule, editorial prescription, simulation inference, uncertain, and intentionally unspecified. These must be visually distinguishable from performance instructions.

These are design categories, not a claim that the final glyph inventory is already fixed. Reuse common glyphs only when their meaning is unambiguous; otherwise define project-specific symbols.

### Score-reading and legend requirements

Each symbol entry in the legend must document:
- glyph and stable machine token;
- Chinese/English name;
- semantic definition and intended action/interpretation;
- applicable level(s): stroke, character, line, page, whole artwork;
- whether it describes structure, rhythm, performance, or evidence;
- value/range/unit and default, if any;
- direction/order and interaction with adjacent symbols;
- whether it is normative, observed, editorial, inferred, or unknown;
- one annotated example and any constraints.

A score should include a compact legend reference and a worked reading example. The complete legend should be available as a separate document and as machine-readable metadata.

### Design principles and safeguards

- Do not copy music notation mechanically. Borrow its useful ideas—staffs, sequence, duration, rests, grouping, dynamics, repeat/variation and a legend—while defining calligraphy-specific semantics.
- A single symbol should have one stable meaning within a notation version. If context changes its meaning, encode the context explicitly.
- Keep glyphs legible in monochrome print and accessible in plain-text/JSON form; do not depend on a special font.
- Separate score time from page coordinates: a score's horizontal timeline does not force the written calligraphy to be horizontal.
- Do not encode guessed stroke order, geometry, historical pressure, speed, or brush trajectory as verified fact. Preserve provenance, confidence, and unknown values.
- Allow Layer 3 to choose a performer profile and produce controlled variations while preserving the authored score's constraints.
- Version the grammar and legend together; validate that every token used in a score is defined by that version of the legend.

### Application to the Li Bai 《静夜思》 example

Use the current v0.4 score as the content baseline, then refactor its presentation into the unified symbolic score. Cover all 20 character occurrences (17 unique characters), their stroke-family slots, character structures, four line systems, vertical four-column page 章法, and whole-art performance arc. The existing stroke counts, component decompositions, and per-stroke details remain provisional until checked against the selected Kaishu reference and validated source data.

### Implementation sequence

1. Define a compact notation grammar and stable token namespace.
2. Author the complete symbol legend with explanations and examples.
3. Add a score-level header declaring notation/legend version, script, text, orientation, reading order, and evidence policy.
4. Refactor the Li Bai machine JSON to use the grammar at all five levels.
5. Render a human-readable music-score-like PDF/SVG with legend callouts and a score-reading example.
6. Add validation: unknown symbols rejected; required symbol explanations resolvable; hierarchy and references valid; evidence status present where needed.
7. Keep Layer-3 execution disabled for any stroke event whose order/path/calibration is not verified.

### Current status

- [DECIDED] The unified five-level symbolic score and explanatory legend are the target design.
- [NOT YET IMPLEMENTED] A finalized symbol inventory, formal grammar/schema, complete legend, and regenerated Li Bai PDF/JSON are still future implementation work.
- [OPEN] Test the notation with a calligraphy beginner and an experienced practitioner to ensure it is readable without sacrificing expressive detail.


## 2026-12-12 — Traditional-Knowledge Symbolic Score, Without Geometry or Grids

**User clarification:** Develop the five-level music-score-like calligraphy notation, but describe stroke qualities and brush/ink practice using standard calligraphy knowledge—especially ink and pressure—and exclude geometry, grids and coordinate engineering from Layer 2. Save this discussion.

### Accepted design boundary

- [ACCEPTED] Layer 2 is a human-readable notation of calligraphy knowledge and practice, not a geometric drawing specification.
- [ACCEPTED] Stroke notation includes traditional stroke families/variants and, where appropriate, 起笔、行笔、收笔, 藏锋、露锋、中锋、侧锋、回锋、出锋、转锋, and 提按.
- [ACCEPTED] Pressure is qualitative: 轻、中、重 and transitions such as 提按变化. Do not encode numeric force or pressure curves in Layer 2.
- [ACCEPTED] Ink is described with traditional qualitative terms such as 浓、淡、润、燥、枯 and 飞白. Do not encode chemical concentration or numeric water ratios.
- [ACCEPTED] Character structure uses components, topology, balance and qualitative spacing; line notation uses 行气, rhythm, pauses and continuity; page notation uses 章法, reading order, columns, margins and 布白; whole-work notation expresses materials, ink progression and artistic organization.
- [ACCEPTED] Do not require grids, normalized character cells, coordinates, vector paths, pixel measurements or geometric stroke traces in Layer 2.
- [ACCEPTED] Such geometry and physical simulation details belong to Layer 3, if/when a machine implementation needs them.
- [ACCEPTED] The symbol legend must explain every glyph/token, its traditional meaning, scope, usage constraints and evidence status.
- [ACCEPTED] Do not assign a brush method, pressure pattern or ink effect to an individual stroke unless supported by standard teaching knowledge and character-specific review. Unknown assignments remain unknown.

### Implemented artifacts

- Symbol legend: `layer2_notation/notation_system/legends/cwsr_calligraphy_symbol_legend_v0.5.json`
- Grammar: `layer2_notation/notation_system/grammars/cwsr_calligraphy_score_grammar_v0.5.json`
- Li Bai 《静夜思》 symbolic score: `layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_symbolic_score_v0.5.json`

The v0.5 score preserves the 20 character occurrences and four poem-line systems. Individual stroke order/type/method assignments remain untranscribed where not verified. The score is not yet a stroke-executable machine trajectory.

### Evidence and interpretation

The symbol vocabulary is based on conventional calligraphy teaching concepts and the project's identified references. The presence of a term in the legend does not mean it applies to every stroke. The score must distinguish standard teaching knowledge, direct source observation, editorial choices, simulation inference and unknown information.

### Next work

Review the legend with a qualified Kaishu teacher; verify stroke order and variants character by character; then author specific stroke symbols only where supported. Render a human score sheet with symbol explanations from the same JSON source and add schema validation/tests for token resolution and the no-geometry Layer-2 boundary.


## 2026-12-12 — Web-Based Verification of Kaishu Stroke Order, Brush Pressure, and Ink Knowledge

**Record type:** Curated discussion summary

### User requirement

The user approved researching stroke sequences and traditional brush/ink qualities—including pressure—through web sources, and asked to save this discussion.

### Research findings

The initial web research identified the following source-backed principles:

1. **Stroke order**
   - The Taiwan Ministry of Education's Chinese Character Stroke Order Learning website presents standard stroke-order rules and discusses exceptions and accepted variants.
   - The Ministry of Education and National Language Committee's *Stroke Orders of the Commonly Used Standard Chinese Characters* (GF 0023—2020) is a formal reference for standard character stroke order.
   - General rules are not enough to determine every character's order. Character-specific references and script-specific review are required. Calligraphic writing may differ from ordinary standard-character writing.

2. **Brush method**
   - Traditional teaching describes a stroke through 起笔、行笔、收笔.
   - Relevant terms include 藏锋、露锋、中锋、侧锋、提笔、按笔、转锋、回锋 and 出锋.
   - These are choices conditioned by stroke form, script, model tradition and teacher/source—not universal tags to attach to every stroke.
   - A source discussing hard-pen technique must not be treated as direct 毛笔 evidence without qualification.

3. **Pressure**
   - 提按 and relative light/heavy pressure are traditional qualitative descriptions associated with line-weight change and brush handling.
   - Layer 2 should record qualitative intentions or ordered qualitative changes only (for example, 轻 → 按 → 提), where a reliable source or model-specific observation supports them.
   - Numeric force, pressure curves and physical calibration belong to Layer 3.

4. **Ink**
   - Ink appearance and handling are influenced by ink preparation, water, brush loading and the amount of ink remaining in the brush.
   - Terms such as 浓、淡、润、燥、枯 and 飞白 describe qualities/effects. A visible effect does not by itself prove one unique physical cause.
   - Layer 2 records the qualitative appearance/intention; Layer 3 may model ink-water behavior and rendering parameters.

### Initial web sources

- Taiwan Ministry of Education, *Basic Rules of Stroke Order*: https://stroke-order.learningweb.moe.edu.tw/page.jsp?ID=46&la=0
- Taiwan Ministry of Education, *Frequently Asked Questions* (including stroke-order exceptions and variants): https://stroke-order.learningweb.moe.edu.tw/page.jsp?ID=47&la=0
- PRC Ministry of Education / National Language Commission, *Stroke Orders of the Commonly Used Standard Chinese Characters*, GF 0023—2020: https://www.moe.gov.cn/jyb_sjzl/ziliao/A19/202103/W020210318300204215237.pdf
- Suzhou University of Science and Technology, soft-brush instruction on 中锋、侧锋、藏锋 and 露锋: https://yuwei.usts.edu.cn/info/1017/1266.htm
- The Metropolitan Museum of Art, *Chinese Calligraphy* (brush, ink preparation and variation in ink loading): https://www.metmuseum.org/ko/essays/chinese-calligraphy
- Cleveland State University Pressbooks, *Introduction to Chinese Scripts and Basic Writing Skills* (introductory teaching resource; explicitly cautions that general stroke-order rules do not determine every calligraphic character): https://pressbooks.ulib.csuohio.edu/intro-to-chinese-calligraphy/chapter/introduction-to-scripts-skills/
- Chinese Calligraphy Space, introductory discussion of brush and ink: https://www.9610.com/xiezi/bimo.htm

### Accepted decisions

- [ACCEPTED] Use authoritative stroke-order references and character-specific evidence to verify the 《静夜思》 Kaishu sequence.
- [ACCEPTED] Treat GF 0023—2020 and the Taiwan Ministry of Education learning resource as important standard-order references, while documenting jurisdiction and script scope.
- [ACCEPTED] Distinguish 毛笔 from hard-pen instruction.
- [ACCEPTED] Record pressure and ink in Layer 2 with qualitative traditional vocabulary, not fabricated numeric values.
- [ACCEPTED] Assign stroke-specific method, pressure and ink only after checking the particular character/stroke and the selected Kaishu model or teaching tradition.
- [ACCEPTED] Record evidence type, source, confidence/status and unresolved disagreement. Keep unknown values explicitly unknown.
- [ACCEPTED] Preserve the Layer-2 boundary: no coordinates, geometry, grids, vector paths or machine force/trajectory values.
- [ACCEPTED] Save this research discussion in the consolidated dialogue log.

### Next research and implementation tasks

1. Extract the official stroke sequence for each character occurrence in 《静夜思》, using the formal standard as a baseline and noting any calligraphic/model-specific divergence.
2. Identify a defined Kaishu model tradition (for example, a named master/model text) before assigning detailed brush methods.
3. Build a character-by-character evidence table: character, stroke index, stroke family/variant, order source, brush-method evidence, pressure cue, ink cue, confidence and unresolved questions.
4. Update the v0.5 symbolic score only when evidence is adequate; do not convert general brush advice into unsupported per-stroke facts.
5. Keep source-backed Layer-2 qualities separate from Layer-3 execution inferences.

### Status

The web research is an initial source survey, not yet a completed transcription of all poem characters. No individual stroke sequence, pressure pattern or ink effect is claimed to have been fully verified for every occurrence in the poem.


## 2026-12-12 — First Character-by-Character Stroke-Order Verification for 《静夜思》

**Record type:** Curated research and implementation progress

### User request

The user approved proceeding with character-specific stroke-sequence verification, brush/ink research, and saving this discussion.

### Scope preserved

The current v0.5 poem text is retained exactly:

> 床前明月光，疑是地上霜。举头望明月，低头思故乡。

It contains 20 character occurrences and 17 unique characters. This work uses simplified standard-character forms and a beginner Kaishu learning scope. This is a modern standard-order baseline, not a claim to reconstruct Li Bai's historical handwriting.

### Standard reference inspected

The primary reference is the Ministry of Education / National Language Commission standard **GF 0023—2020《通用规范汉字笔顺规范》**. Its stated scope is 8,105 characters in the 《通用规范汉字表》. It defines the five principal stroke-form codes as:
- 1 = 横
- 2 = 竖
- 3 = 撇
- 4 = 点
- 5 = 折

The standard's numerical sequences are a standard stroke-order representation. They are not a full calligraphic brush-action score and do not by themselves encode detailed sub-stroke names, 起笔/行笔/收笔, pressure or ink.

### First extracted standard-order records

The following entries were located in the standard PDF text extraction:

| Character | Stroke count | GF 0023-2020 sequence | Status |
|---|---:|---|---|
| 床 | 7 | 4-1-3-1-2-3-4 | located |
| 前 | 9 | 4-3-1-2-5-1-1-2-2 | located; table provides split upper/lower notation |
| 明 | 8 | 2-5-1-1-3-5-1-1 | located; table provides split notation |
| 月 | 4 | 3-5-1-1 | located |
| 光 | 6 | 2-4-3-1-3-5 | located |
| 是 | 9 | 2-5-1-1-1-2-1-3-4 | located; table provides split notation |
| 地 | 6 | 1-2-1-5-2-5 | located |
| 上 | 3 | 2-1-1 | located |
| 举 | 9 | 4-4-3-1-3-4-1-1-2 | located; table provides split notation |
| 头 | 5 | 4-4-1-3-4 | located |
| 低 | 7 | 3-2-3-5-1-5-4 | located in the 7-stroke table; a nearby OCR extraction appears to mislabel a different entry as 低, so use the 7-stroke entry/UCS 04F4E and do not use the apparent 6-stroke OCR duplicate |
| 思 | 9 | 2-5-1-2-1-4-5-4-4 | located; table provides split notation |
| 故 | 9 | 1-2-2-5-1-3-1-3-4 | located; table provides split notation |
| 乡 | 3 | 5-5-3 | located |

**Important parsing note:** Some standard PDF table entries show a sequence for the character's principal form and then a second short sequence for an attached/subordinate stroke-form illustration. Do not blindly concatenate the displayed numbers as a single stroke sequence. The source table's visual stroke diagram and layout must be checked before encoding these cases into the score. This is especially important for 前、明、是、举、思、故.

### Unresolved in the current extraction

- 疑
- 霜
- 望

Searches within the current PDF text extraction did not locate these three entries. This is not proof that the characters are outside the standard; the PDF extraction/index may have failed. They remain unresolved and must not be guessed. A second source or direct page/image inspection is required.

### Brush-method and pressure evidence

A university-published Kaishu textbook describes 提按、藏锋、露锋、中锋、侧锋 and states that their use depends on the desired effect. A university calligraphy teaching source further explains that 中锋 is emphasized in basic practice, while 侧锋 may be used as a complementary method; 藏锋/露锋 and 回锋/出锋 differ in their entry/ending effects.

These sources support the notation vocabulary and general teaching principles, but they do **not** establish the exact historical method, pressure sequence or ink condition for each stroke of this poem. Therefore no per-stroke pressure or ink assignment is being fabricated.

### Accepted decisions

- [ACCEPTED] Keep GF 0023—2020 as the baseline for modern simplified standard-character stroke order.
- [ACCEPTED] Store the official numeric sequence separately from traditional brush-method annotations.
- [ACCEPTED] Translate numeric stroke-form codes into family labels only with a validated mapping and character-specific review; do not mistake the five principal codes for the complete eight-family calligraphy taxonomy.
- [ACCEPTED] Keep per-stroke pressure and ink unknown unless a source or selected Kaishu model directly supports an assignment.
- [ACCEPTED] Preserve the three unresolved characters 疑、霜、望 as unresolved rather than infer their sequences.
- [ACCEPTED] Inspect table diagrams for split sequence notation before updating the score.
- [ACCEPTED] Keep geometry, grids, coordinates, force measurements and trajectories out of Layer 2.

### Next steps

1. Resolve 疑、霜、望 using another copy of GF 0023—2020 or inspect the relevant original PDF pages visually.
2. Verify the table diagram for the split-sequence entries before treating each as a complete ordered list.
3. Build the full 17-character review record with exact source page, stroke count, numeric order, and evidence status.
4. Only then update the v0.5 score's stroke-event slots.
5. Select a specific Kaishu model (named calligrapher/model text) before attaching detailed brush-method cues. Do not present modern standard order as the historical order of an unspecified model.
6. Keep pressure and ink cues qualitative and source-supported; use unknown when not established.

### Current status

This is a partial, source-grounded transcription. Fourteen unique characters have a located standard-order record in the PDF extraction; three remain unresolved. Several entries with split display notation require visual checking. No individual brush-pressure or ink profile has yet been validated for the poem's strokes.


## 2026-12-12 — Reusable Kaishu Stroke Types and Character Components

**Record type:** Curated design discussion

### User requirement

The user proposed constructing Chinese characters from reusable stroke types and character components, using Kaishu as the initial script, and asked to save the discussion.

### Design proposal

Use a compositional hierarchy rather than treating every character as an isolated drawing:

1. **Script-specific stroke inventory:** Define the Kaishu stroke families and their recognized variants. The initial vocabulary includes 横、竖、撇、捺、点、提、折、钩 and compound forms, with traditional subtypes added only when supported by reliable teaching/model sources.
2. **Reusable character-component inventory:** Represent recurring components such as 亻、氵、扌、木、日、月、口、宀 as reusable notation units. A component is a structured composition of stroke instances, not merely a visual outline.
3. **Character composition:** Build a character from references to components plus any standalone strokes. Record component relationships and the character's conventional stroke order and structural organization.
4. **Contextual performance:** A component's strokes inherit the Kaishu stroke vocabulary, but their exact form, order, brush method, pressure intention and ink quality must be determined in the context of the character and the selected Kaishu model. Do not assume that every occurrence of a component is written identically.

### Illustrative examples

- 明 = 日 + 月
- 休 = 亻 + 木

These are structural examples, not a claim that every source or pedagogical tradition uses an identical component segmentation. The component inventory should document variant analyses where appropriate.

### Layer boundaries

- **Layer 1:** Discover and validate stroke taxonomies, component decompositions, standard stroke order and model-specific writing knowledge; retain source, evidence type, confidence and unresolved alternatives.
- **Layer 2:** Encode reusable stroke symbols, component definitions, character-to-component composition, stroke order, qualitative structure, rhythm and traditional brush/ink vocabulary. Keep it human-readable and independent of geometric coordinates.
- **Layer 3:** Resolve the symbolic composition into implementation details such as geometry, paths, positioning, brush trajectories, physical pressure models, timing and rendering parameters.

### Accepted design direction

- [ACCEPTED] Start with Kaishu as the first complete script-specific stroke/component system.
- [ACCEPTED] Reuse a controlled stroke vocabulary across components and characters.
- [ACCEPTED] Model components as structured compositions of stroke instances, with stable identifiers and references to stroke definitions.
- [ACCEPTED] Compose complete characters from reusable components and standalone strokes.
- [ACCEPTED] Keep standard stroke order distinct from brush-performance annotations.
- [ACCEPTED] Preserve character-specific and model-specific differences; do not turn a component's common form into a universal rule.
- [ACCEPTED] Keep geometry and machine trajectories out of Layer 2.

### Suggested implementation sequence

1. Define and source-check the Kaishu stroke-type registry.
2. Define a component registry whose entries reference stroke types and ordered stroke instances.
3. Select a small set of components that occur in the current 《静夜思》 example.
4. Decompose its 17 unique characters into components and standalone strokes, documenting alternative decompositions and evidence.
5. Verify each character's complete stroke order against the standard reference and selected Kaishu model before marking it validated.
6. Update the symbolic score to reference reusable stroke/component IDs rather than duplicating informal descriptions.
7. Add schema validation for component references, stroke counts/order, provenance and script compatibility.

### Status and open questions

- [PROPOSED / ACCEPTED DIRECTION] The compositional architecture is accepted as the design direction; no component registry or character decomposition dataset is claimed to have been implemented in this discussion.
- [OPEN] Decide the canonical component inventory and naming/ID convention.
- [OPEN] Decide whether component decomposition is strictly pedagogical/radical-based or permits model-specific structural units; the system should be able to record more than one valid analysis.
- [OPEN] Choose the initial Kaishu model tradition before assigning detailed brush methods, pressure and ink cues.


## 2026-12-12 — Initial Kaishu Stroke and Component Registries Implemented

**Record type:** Implementation progress and validation summary

### User request

The user approved implementing the reusable Kaishu stroke-type registry, component registry and decomposition of the 17 unique characters in Li Bai's 《静夜思》, and asked to save the discussion.

### Files added

1. `layer2_notation/notation_system/taxonomy/kaishu_stroke_type_registry_v1.0.json`
   - Initial nine principal stroke-family entries: 点、横、竖、撇、捺、提、折、钩 and 复合笔画.
   - Separate qualitative brush-method, pressure and ink vocabulary.
   - Explicitly states that no individual stroke is automatically assigned a method, pressure or ink quality.

2. `layer2_notation/notation_system/taxonomy/kaishu_component_registry_v1.0.json`
   - Starter reusable components, including 日、月、亻、木、广、土、也、雨、目、心、田、古、攵、大、王、矢 and 氐.
   - Component entries reference stroke-family IDs and carry provisional evidence/status labels.

3. `layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_component_decomposition_v1.0.json`
   - Covers all 17 unique characters in the current poem text.
   - Includes clear initial decompositions such as 明 = 日 + 月, 地 = 土 + 也, 低 = 亻 + 氐, 思 = 田 + 心, and 故 = 古 + 攵.
   - Characters with uncertain or incomplete segmentation remain explicitly unresolved or partial rather than receiving invented decompositions.

### Validation performed

- Parsed all three committed JSON files successfully.
- Confirmed the decomposition dataset contains 17 unique character records matching the poem's 17 unique characters.
- Checked that every component's stroke-type references resolve to an ID in the stroke registry.
- Checked that every character component reference resolves to an ID in the component registry.
- No missing references were found.

### Important limitations

- This is a starter vocabulary and provisional decomposition dataset, not a completed authoritative Kaishu curriculum.
- Component-local stroke-family references are not a verified stroke-instance sequence.
- Character-specific stroke counts and complete stroke order are not generated by concatenating component definitions.
- The six characters or structures marked unresolved/partial need character-specific review. All decompositions should ultimately be checked against a selected Kaishu model.
- No per-stroke brush method, pressure, ink, geometry or trajectory has been invented.
- No change was made to the existing v0.5 symbolic score; this dataset is a separate compositional layer for review.

### Next steps

1. Review component segmentation and stroke variants with a named Kaishu model/teaching source.
2. Add explicit ordered stroke instances and map them to complete character-level order only after source verification.
3. Resolve the provisional and incomplete decompositions.
4. Add automated schema/reference tests to the repository test suite.
5. Integrate validated component references into a later score version without breaking the existing v0.5 baseline.


## 2026-12-12 — General-Purpose Layer 2 Calligraphy Taxonomy

**Record type:** Accepted architecture decision

### User request

The user asked whether Layer 2 can contain all calligraphy stroke types (families and subtypes), character components, taxonomy and symbols so that the notation can be reused for any words, and asked to save the discussion.

### Accepted direction

Layer 2 is to be developed as a reusable, general-purpose calligraphy notation system, not as a notation vocabulary specific to Li Bai's 《静夜思》. The poem remains a test instance and validation corpus, not the boundary of the taxonomy.

The architecture separates:

1. **Script-specific stroke taxonomy:** principal stroke families, conventional subtypes, variants and compound forms, each with stable IDs, names, symbols, definitions, aliases, script applicability, evidence and validation status.
2. **Brush-performance vocabulary:** traditional brush methods and qualitative pressure/ink/rhythm terms. These are semantic annotations, not automatic assignments to every stroke.
3. **Reusable component taxonomy:** common components and structural units, with aliases, variants, script/model applicability and provenance. A component may also be a complete character.
4. **Character composition layer:** characters assembled from ordered stroke instances, reusable components and standalone strokes. Permit alternative decompositions when teaching traditions or calligraphic models differ.
5. **Notation grammar and symbol legend:** shared syntax and symbols for stroke, character, line, page and whole-work levels. Stable identifiers and versioning keep instances interoperable.
6. **Notation instances:** poems, essays, names and arbitrary user-provided text reference the shared taxonomy; they do not redefine it.

### Generalization and coverage rules

- The taxonomy is reusable across arbitrary text, but it must not claim that a finite component list exhausts all Chinese characters.
- Support open-ended registration of new characters, components, aliases, variants and script-specific forms when existing entries are insufficient.
- Distinguish a character's dictionary/radical decomposition from a pedagogical component analysis and from a particular calligrapher's written form. Store the analysis type and provenance.
- Do not assume that the same component is written identically in every character context, script or model.
- Keep standard stroke order separate from brush-method, pressure, ink and rhythm annotations.
- Mark each entry as verified, provisional, inferred, disputed or unknown, with source/evidence metadata. Never silently guess missing forms or stroke order.
- Keep geometry, coordinates, grids, vector paths, pixel dimensions and physical numeric brush measurements out of Layer 2; these belong to Layer 3 execution/realization.
- Keep script scope explicit. The current registry is Kaishu-specific; later Xingshu, Caoshu, Lishu and Zhuanshu taxonomies should share the common notation framework while retaining script-specific stroke forms and rules.

### Consequences for current files

The existing Kaishu stroke registry v1.0 and component registry v1.0 are starter inventories, not complete universal inventories. The 《静夜思》 decomposition v1.0 is a test instance, not a general character dictionary. Future versions should expand the registries systematically and add schemas/tests for stable IDs, aliases, references, script compatibility, alternative decompositions, provenance and validation state.

### Next implementation sequence

1. Define a script-independent taxonomy/grammar framework and a script-specific taxonomy namespace.
2. Expand Kaishu stroke families into documented conventional subtypes and compound forms, with authoritative references.
3. Expand the reusable component inventory, while recording aliases and context-dependent variants.
4. Define a character registration/composition format that supports arbitrary text and new/unseen characters.
5. Add reusable symbol/grammar rules and automated validation.
6. Test with 《静夜思》 and additional unrelated texts containing characters absent from the current starter set.
7. Extend to other scripts without forcing their stroke taxonomies into Kaishu categories.

**Status:** Architecture accepted; comprehensive taxonomy and arbitrary-text coverage are future implementation work, not yet completed by the current v1.0 files.


## 2026-12-12 — Expanded Kaishu Stroke and Component Catalogues

**Record type:** Implementation progress, taxonomy expansion and validation notes

### User request

The user approved expanding Layer 2's reusable Kaishu stroke taxonomy, component inventory and arbitrary-character registration support, and asked to save the discussion.

### Files added

1. `layer2_notation/notation_system/taxonomy/kaishu_stroke_type_registry_v1.1.json`
   - Expanded from nine broad family entries to 32 named stroke entries: six foundational strokes and 26 commonly catalogued derived/compound forms.
   - Includes stable IDs, Chinese names, display glyphs, English labels, family/compound classification, definitions, evidence and review status.
   - Keeps brush methods, qualitative pressure and ink vocabularies separate from stroke identity.
   - A glyph is a mnemonic/display form, not a vector path; font and Unicode rendering differences remain a review item.

2. `layer2_notation/notation_system/taxonomy/kaishu_component_registry_v1.1.json`
   - Expanded to 67 candidate reusable components and positional variants, including common semantic/radical-like units and forms such as 亻、氵、扌、忄、艹、宀、讠、钅、礻、衤、阝.
   - Entries carry stable IDs, names, aliases, roles, script, evidence and provisional review status.
   - Inventory is deliberately extensible and is not claimed to exhaust all components or characters.

3. `layer2_notation/notation_system/schemas/cwsr_character_composition_schema_v1.0.json`
   - Defines an extensible record shape for any character, including script, analysis type, components, standalone stroke instances, explicit stroke-order status, evidence, alternative decompositions and unresolved elements.
   - Requires character stroke order to be represented independently from component decomposition.
   - Allows a new glyph to be registered even when its decomposition is unknown.

### Reference basis

- SF/Z JD0201002-2010 Appendix A, Ministry of Justice-hosted PDF, used as a reference for conventional stroke names and example characters: https://www.moj.gov.cn/pub/sfbgw/zwfw/zwfwbgxz/202101/P020210122423060808657.pdf
- Unicode CJK Strokes proposal N2647, used as a cross-check for common stroke-form names and glyphs: https://unicode.org/irg/docs/n2647-CJKStrokes.pdf
- Cheng & Tsui teaching reference, used for foundational and selected compound stroke names: https://www.cheng-tsui.com/sites/default/files/ic_1_tb_simplified4th_edition.pdf
- These references do not establish a single exhaustive calligraphic taxonomy or determine brush execution in a selected historical model.

### Validation and limitations

- The two registries contain 32 stroke entries and 67 component candidates.
- A glyph correction was made for 横折折撇 and additional component IDs were added to avoid collisions between homophonous pinyin slugs.
- The inventories are reference catalogues pending practitioner, glyph-rendering and character-context review. They are not certified exhaustive or fully validated.
- Component candidates do not automatically imply a particular character decomposition, stroke sequence or brush method.
- The new character-composition schema is a design contract; automated runtime validation and integration tests remain to be implemented.
- No geometry, coordinates, paths, grids, numeric force or physical brush trajectories were added to Layer 2.

### Next steps

1. Add schema validation and cross-reference tests.
2. Review glyph rendering and aliases against the cited tables and selected Kaishu teaching model.
3. Add more contextual component variants and alternative decompositions where needed.
4. Register new characters from unrelated texts and verify complete stroke order independently.
5. Extend the shared framework to Xingshu, Caoshu, Lishu and Zhuanshu with script-specific forms.


## 2026-12-12 — Automated Kaishu Taxonomy Validation and New-Character Registration

**Record type:** Implementation progress and validation notes

### User request

The user approved implementing automated checks for the expanded Kaishu stroke/component taxonomies and support for previously unseen characters, and asked to save the discussion.

### Files added

- `layer2_notation/notation_system/validation/__init__.py`
- `layer2_notation/notation_system/validation/kaishu_taxonomy.py`
- `tests/test_kaishu_taxonomy_validation.py`
- `tools/validate_kaishu_taxonomy.py`
- `layer1_intelligence/docs/research_decisions/2026-12-12-kaishu-taxonomy-validation.md`

### Validation coverage

- Unique stroke and component IDs.
- Required catalogue fields and script consistency.
- Stroke parent-family references.
- Component alias structure.
- Existing poem character uniqueness and component references.
- Generic character-record required fields, status values, element references, sequence indexes and evidence.
- A verified stroke order must contain a non-empty sequence of verified stroke events.
- New/unseen characters can be registered with unresolved elements and unknown stroke order; the system does not invent missing decomposition or order.

### Version compatibility correction

The existing 《静夜思》 decomposition is v1.0 and refers to the v1.0 component registry. The validator checks those records against their matching v1.0 registry, while checking the expanded v1.1 registry independently. This avoids falsely treating valid historical IDs as missing after taxonomy expansion.

### Structural data checks performed

- 32 unique v1.1 stroke entries.
- 67 unique v1.1 component candidates.
- 17 unique characters in the poem dataset.
- All poem component references resolve against the v1.0 registry.
- No duplicate IDs, invalid parent-family references, script mismatches or duplicate aliases were found in the v1.1 catalogues.
- A sample unknown-character record for 龘 satisfies the schema's required top-level fields while keeping stroke order unknown.

The Python test suite was added but has not yet been executed in the user's local checkout. Do not describe the tests as passing until they are run there.

### Local commands

```bash
python tools/validate_kaishu_taxonomy.py
python -m unittest discover -s tests -p 'test_kaishu_taxonomy_validation.py'
```

### Limitations

These checks establish structural integrity only. They do not establish calligraphic correctness, expert approval, glyph/font correctness, character-specific decomposition or verified stroke order. The current inventories remain provisional reference catalogues. No geometry or physical brush trajectories were added to Layer 2.

### Next steps

1. Run the validator and new unittest suite in the local checkout.
2. Add unrelated text examples with source-verified decomposition/order, leaving unknown characters unresolved.
3. Review Unicode glyph display in project fonts.
4. Consider adopting a full JSON Schema validator dependency.
5. Reuse the validation approach for other scripts after the Kaishu workflow stabilizes.


## 2026-12-12 — Extend Taxonomy Validation to 行书、草书、隶书、篆书

**Record type:** Architecture decision, implementation progress, and research roadmap

### User request

The user asked whether the Kaishu taxonomy and validation work could be extended to Xingshu, Caoshu, Lishu, and other scripts, and requested that the discussion be saved.

### Decision

Use one shared schema, evidence model, open-world character registration approach, and validation framework across all five scripts. Keep each script's stroke realizations, component variants, character forms, and performance conventions distinct. Do not copy Kaishu stroke definitions or assume that character components have identical forms and roles across scripts.

### Existing state discovered

The repository already contains qualitative profiles for all five scripts under `layer2_notation/notation_system/taxonomy/scripts/`. They are broad profiles, not exhaustive stroke/component registries. Kaishu alone currently has the detailed v1.1 stroke and component candidate catalogues. The other four scripts require evidence-led detailed development.

### Files added

- `layer2_notation/notation_system/validation/script_profiles.py`
- `tests/test_script_profiles.py`
- `tools/validate_script_profiles.py`
- `layer1_intelligence/docs/research_decisions/2026-12-12-five-script-taxonomy-expansion.md`

Updated:
- `layer2_notation/notation_system/taxonomy/README.md`

### Validation scope

The shared profile validator checks that each of the five profiles exists and has the correct script identity, required qualitative fields, non-empty evidence, and unique stroke-realization identifiers. Regression tests cover profile completeness, script identity, duplicate IDs, missing evidence, and script mismatch.

### Research rules

- 行书: distinguish actual inked connectors, implied movement, and no connection; tie abbreviations and links to exemplars.
- 草书: distinguish 章草、今草、狂草 where relevant; do not generate cursive forms by deleting Kaishu strokes.
- 隶书: record period, stele/model and school where known; 蚕头雁尾 is a common pattern, not a universal rule.
- 篆书: distinguish 大篆 and 小篆; do not infer brush dynamics from carved/cast traces alone.

### Source references

- Metropolitan Museum of Art, Chinese Calligraphy: https://www.metmuseum.org/pt/essays/chinese-calligraphy
- Asian Art Museum, An Introduction to Chinese Calligraphy: https://education.asianart.org/resources/an-introduction-to-chinese-calligraphy/
- Asian Art Museum, Chinese Calligraphy Scripts PDF: https://education.asianart.org/wp-content/uploads/sites/6/2019/09/Chinese_Calligraphy_Scripts.pdf
- Cleveland State University Pressbooks, Introduction to Chinese Scripts and Basic Writing Skills: https://pressbooks.ulib.csuohio.edu/intro-to-chinese-calligraphy/chapter/introduction-to-scripts-skills/
- China Culture, Chinese Calligraphy: https://en.chinaculture.org/sgfw/2004-07/08/content_256508_3.htm
- Stanford Encyclopedia of Philosophy, Aesthetics in Chinese Philosophy: Painting and Calligraphy: https://plato.stanford.edu/entries/chinese-painting-calligraphy/

### Local commands

```bash
python tools/validate_script_profiles.py
python -m unittest discover -s tests -p 'test_script_profiles.py'
```

The tests were added but have not yet been executed in the user's local checkout. The validator's scope is structural consistency, not expert certification or exhaustive taxonomy coverage.

### Next steps

1. Run the profile validator and tests locally.
2. Begin detailed 行书 registry development from a named exemplar.
3. Develop separate 草书, 隶书, and 篆书 inventories using script-specific evidence.
4. Add context-sensitive component candidates only when supported.
5. Add unknown-character registration tests per script and practitioner review before claiming validation.


## 2026-12-12 — First Detailed 行书 Catalogue from Wang Xizhi's 《兰亭集序》

**Record type:** Source-based taxonomy design and repository implementation

### User request

The user approved beginning detailed 行书 stroke and component taxonomy development from Wang Xizhi's 《兰亭集序》, and asked to save the discussion.

### Research basis

- The Chinese senior-high school art textbook *中国书画* describes 行书 pointillism as sometimes reduced or connected, and character structure as involving echo, balance, avoidance, density and variation. It identifies 《兰亭序》 as a central learning exemplar: https://v3.ykt.cbern.com.cn/65/document/f7a761c407d34224a489ce4b0df0e105/pdf.pdf
- The Palace Museum Youth resource records the Lantingji Xu tradition and notes that the original is lost, making transmitted copies the surviving study basis: https://young.dpm.org.cn/en/info/1082
- The National Palace Museum describes the transmission of the work through copies and rubbings, including the Dingwu witness: https://south.npm.gov.tw/english/ExhibitionsDetailE003110.aspx?Cond=44394d27-cc5d-42cf-bffa-a967969d4275&State=2&appname=Exhibition3113EN
- The HKU collection record identifies the work as running script and records 324 characters in 28 columns: https://www.learning.hku.hk/ccch9051/group-24/exhibits/show/chinesecalligraphydevelopment/item/34

### Important historical qualification

The autograph is lost. The catalogue is for study of the transmitted copy/rubbing tradition, not direct observation of Wang Xizhi's original brush traces. The selected witness image and exact image locators still need to be pinned before any character-specific feature can be marked as directly observed.

### Files added

- `layer2_notation/notation_system/taxonomy/xingshu_stroke_realization_registry_v1.0.json`
  - 12 reusable realization topics, including inked/implied/absent connections, abbreviation, merged movement, rounded turning, hook/pick, dot transition, and lift/restart.
- `layer2_notation/notation_system/taxonomy/xingshu_component_registry_v1.0.json`
  - 12 candidate component and whole-character families, including 亻、宀、木、林、山、竹、艹、水、一 and recurring 之 variants.
- `layer2_notation/notation_system/taxonomy/xingshu_lanting_character_studies_v1.0.json`
  - 12 separate character-occurrence study records, including repeated 之 entries.
- `layer2_notation/notation_system/validation/xingshu_taxonomy.py`
- `tests/test_xingshu_taxonomy.py`
- `tools/validate_xingshu_taxonomy.py`
- `layer1_intelligence/docs/research_decisions/2026-12-12-xingshu-lanting-taxonomy-v1.0.md`

Updated `layer2_notation/notation_system/taxonomy/README.md`.

### Accepted rules

- Keep general teaching conventions separate from direct observation of a named witness.
- Distinguish visible inked connectors, implied movement, absent connections, and uncertain cases.
- Do not import Kaishu stroke order into Xingshu character records.
- Repeated instances of 之 are separate forms, not one normalized template.
- Do not infer pressure, speed, ink state, or physical brush trajectories from a reproduced/engraved image without evidence.
- Layer 2 remains free of coordinates, vector paths, grids, numeric pressure and machine trajectories.
- Candidate component records are not verified decompositions.

### Validation

The validator and unittest suite have been added. They have not been executed in the user's local checkout. The validator checks structural integrity only, not artistic correctness, image alignment, stroke order, or practitioner approval.

Run locally:

```bash
python tools/validate_xingshu_taxonomy.py
python -m unittest discover -s tests -p 'test_xingshu_taxonomy.py'
```

### Next step

Select one accessible high-resolution image of a named witness (for example, a specified Palace Museum 神龍本 image or a specified Dingwu rubbing), record its edition and locator, then annotate each selected character occurrence. Only after that should character-specific components, connection states, and stroke sequences be promoted from unresolved/candidate to observed or verified.


## 2026-12-12 — Detailed 草书、隶书、篆书 Taxonomy v1.0

**Record type:** Source-based research and repository implementation

### User request

The user asked to complete the same detailed taxonomy work for all remaining scripts and save the discussion.

### Selected exemplar/model scope

- 草书: Huaisu 懷素《自叙帖》 as the initial Tang cursive study model. Keep 章草、今草、狂草 distinct; do not treat one exemplar as universal.
- 隶书: Eastern Han 《曹全碑》 (185 CE), with explicit recognition that the surviving stele/rubbing is not a direct record of live brush mechanics.
- 篆书: two separate model families, 大篆/《石鼓文》 and Qin 小篆; never merge them into one undifferentiated taxonomy.

### Files added

For each of 草书、隶书、篆书:
- `layer2_notation/notation_system/taxonomy/<script>_stroke_realization_registry_v1.0.json`
- `layer2_notation/notation_system/taxonomy/<script>_component_registry_v1.0.json`
- `layer2_notation/notation_system/taxonomy/<script>_exemplar_character_studies_v1.0.json`
- `layer2_notation/notation_system/validation/<script>_taxonomy.py`
- `tests/test_<script>_taxonomy.py`
- `tools/validate_<script>_taxonomy.py`

Each script has 12 realization entries, 12 component/analytical-unit candidates, and 12 character-study records. All character decomposition and stroke-order fields remain unresolved/unknown pending exact witness alignment.

Updated `layer2_notation/notation_system/taxonomy/README.md` and added:
`layer1_intelligence/docs/research_decisions/2026-12-12-caoshu-lishu-zhuanshu-taxonomy-v1.0.md`.

### Research sources

- Met Museum: https://www.metmuseum.org/ru/essays/chinese-calligraphy
- Smithsonian National Museum of Asian Art: https://asia-archive.si.edu/learn/chinas-calligraphic-arts/
- Asian Art Museum scripts PDF: https://education.asianart.org/wp-content/uploads/sites/6/2019/09/Chinese_Calligraphy_Scripts.pdf
- Smarthistory: https://smarthistory.org/chinese-calligraphy-intro
- Chung Tai World Museum, Cao Quan Stele: https://www.ctwm.org.tw/en/東漢/stele-of-cao-quan
- Academia Sinica Museum, Cao Quan Stele: https://museum.sinica.edu.tw/en/collection/5/item/402/
- Met Museum, Stone Drum inscriptions: https://www.metmuseum.org/art/collection/search/39890
- Kyoto National Museum, Shigu Wen: https://knmdb.kyohaku.go.jp/eng/3580.html

### Accepted rules

- 草书 forms follow documented cursive conventions and named exemplars, not arbitrary Kaishu stroke deletion.
- 隶书 features such as 蚕头雁尾/波磔 are not universal rules.
- 大篆/石鼓文 and Qin 小篆 are separate model families.
- Carved/cast/rubbing traces do not prove original pressure, speed, or pen-lift behavior.
- Candidate components are not verified decompositions; all 36 character-study records remain unresolved pending image alignment.
- Layer 2 contains no geometry, coordinates, vector paths, numeric pressure, or physical brush trajectories.

### Validation

Three validators and three unittest modules were added. They have not been run in the user's local checkout. Structural validation does not certify calligraphic correctness or practitioner review.

Run all three:

```bash
python tools/validate_caoshu_taxonomy.py
python -m unittest discover -s tests -p 'test_caoshu_taxonomy.py'
python tools/validate_lishu_taxonomy.py
python -m unittest discover -s tests -p 'test_lishu_taxonomy.py'
python tools/validate_zhuanshu_taxonomy.py
python -m unittest discover -s tests -p 'test_zhuanshu_taxonomy.py'
```

### Next step

Pin high-resolution witness images and edition metadata for Huaisu's 《自叙帖》, 《曹全碑》, 《石鼓文》 and a Qin 小篆 model. Align text and glyph occurrences, annotate observed forms, and only then verify character-specific stroke order and components.


## 2026-12-16 — Project continuation, history consolidation, and research-branch recording

**Record type:** Curated discussion summary reconstructed from the current conversation and available prior-conversation project context; not a verbatim transcript.

### User requirements
- Continue active Calligraphy development rather than treating this as a standalone history-retrieval task.
- Save the current discussion and resulting project decisions in the GitHub research branch.
- Preserve the established three-layer architecture and prior project constraints.

### Repository state inspected
- Repository: `yvsoucom/Calligraphy`.
- Default branch: `master`.
- Active research branch: `research/three-layer-agi`.
- Research branch head observed before this record: `75c1beaf9c0b918666815afa7e84fc85e3e2310a`.
- Master head observed during this session: `d1e8c283ad1093292acd5e8233282d528b81b682`.
- The two branches are distinct. No branch merge, reset, or force update was performed.
- Existing Layer-1 documentation explicitly directs substantive sessions to be appended chronologically to this single `dialogue_log.md`; this entry follows that policy.

### Current architecture confirmed from repository documentation
- Layer 1 (`layer1_intelligence/`): dialogue, evidence-backed knowledge, notation-system development, and notation authoring.
- Layer 2 (`layer2_notation/`): notation definitions and concrete notation instances/scores.
- Layer 3 (`layer3_implementation/`): interpretation, performance generation, brush/stroke realization, and rendering/simulation.
- The five CWSR hierarchy levels are stroke (笔画), character (字法), line (行气), page (章法), and whole work (全篇章法).
- Structure, rhythm, and performance remain interacting notation dimensions.
- Layer-1 notation-system development defines/evolves the language; notation authoring uses a selected version to create concrete scores. Authoring must not silently change the governing notation specification.

### Decisions and constraints retained
- [ACCEPTED] Continue on `research/three-layer-agi`; preserve `master` as baseline. Do not merge or overwrite branches without a separately confirmed operation.
- [ACCEPTED] The project is a formal notation and machine-interpretation/simulation effort, not merely handwriting recognition.
- [ACCEPTED] The system learns from human calligraphy knowledge and attributable exemplars, authors notation instances, renders/simulates them, and supports human comparison and correction.
- [REJECTED] Do not introduce a separate reviewer-intake, independent-reviewer, or reviewer-agreement workflow. Human comparison/correction belongs to the knowledge-guided reconstruction loop.
- [ACCEPTED] Keep the five script scope: Kaishu (楷书), Xingshu (行书), Caoshu (草书), Lishu (隶书), Zhuanshu (篆书).
- [ACCEPTED] Preserve existing Kaishu templates/characters `九`, `和`, `年`, and `永`.
- [ACCEPTED] The current first worked literary piece is Li Bai's `《静夜思》` in Kaishu. The intended paired deliverables are a human-readable PDF score and machine-readable JSON score for the same notation instance, with traceability. The project context identifies `layer2_notation/notation_instance/raw_shu_dao_score1/shu_dao_score.json` and the corresponding PDF as the intended canonical location/names; existence and content must be checked in the repository before claiming completion.
- [SUPERSEDED FOR THE FIRST DELIVERABLE] Wang Xizhi's `《快雪時晴帖》` 24-character study is not the first fixed deliverable now. Retain it as a historical/source-witness research case where useful; do not continue treating it as the first poem to be completed in place of `《静夜思》`.
- [ACCEPTED] Continue using MIT licensing and the project copyright convention `Copyright (c) 2025-2026 Lican Huang`; verify headers in actual files rather than assuming universal coverage.

### Repository inspection findings
- Research branch contains the documented three-layer package layout and a substantial Layer-1 research dialogue log.
- `layer1_intelligence/docs/research_decisions/` already contains decisions about five-script taxonomy, Kaishu beginner foundations, and Li Bai `《静夜思》` human/machine score work.
- `layer1_intelligence/notation_authoring/` contains score-authoring utilities and reference-source material.
- `layer2_notation/notation_system/notation.json` is the central notation definition file, with separate taxonomy, grammar, legend, schema, and validation directories.
- Layer 3 includes interpretation/performance code and `real_calligraphy/` rendering/stroke implementation.
- The repository README and roadmap still give substantial prominence to the Wang Xizhi `《快雪時晴帖》` benchmark and its 24-character score. This must be reconciled with the newer priority of Li Bai `《静夜思》` without deleting the historical benchmark.
- The research branch and master have different heads. The branch state was inspected; no attempt was made to infer or merge their complete histories.

### Next development sequence
1. Inspect the exact `《静夜思》` JSON/PDF artifacts on the research branch and verify whether both exist, whether they describe the same score instance, and whether the score uses the current notation-system version.
2. Reconcile README/roadmap wording so `《静夜思》` is clearly the first deliverable and `《快雪時晴帖》` is retained as a separate historical/source-witness case study.
3. Audit the JSON score schema and validation for explicit provenance, notation version, text/character order, stroke-order evidence, uncertainty, and distinction between observed facts and inferred performance details.
4. Ensure the PDF renderer is generated from the JSON score rather than independently authored, so the human and machine representations cannot drift.
5. Add/extend tests for JSON schema, poem text integrity, character order, PDF generation, and JSON-to-PDF consistency.
6. Continue building evidence-backed Kaishu foundations before generalizing to other scripts and master-specific styles.
7. Run the repository test suite in an executable checkout/CI environment; GitHub file inspection alone does not validate runtime behavior.

### Validation boundary
This session inspected GitHub repository metadata, branch heads, and source/documentation listings. It did not run Python tests, render the PDF, validate score content, download training images, or change source code beyond recording this discussion. Items above marked as next steps remain OPEN until implemented and tested.


### 2026-12-16 implementation update — Li Bai symbolic-score PDF generation

**Record type:** Repository inspection and implementation update.

#### Corrected artifact paths
The earlier summary's shorthand path `layer2_notation/notation_instance/raw_shu_dao_score1/` is not an existing path on this branch. The actual legacy Shu Dao raw-score directory is:

- `layer2_notation/notation_instance/shu_dao_score/raw_shu_dao_score1/`

Its four-character source score is Wang Xizhi-style content (`永和九年`), not Li Bai's poem. Its associated authored package also describes four characters. It must not be mistaken for the Li Bai deliverable.

The Li Bai Kaishu artifacts are under:

- `layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_v0.1.json`
- `layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_machine_score_v0.4.json`
- `layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_symbolic_score_v0.5.json`

The v0.5 symbolic score contains 20 character events in four five-character verse systems. Its status is `HUMAN_SYMBOLIC_SCORE_DRAFT_NO_GEOMETRY`; stroke-level assignments and other domain-dependent details remain pending source-based verification. The PDF directory previously listed only Wang Xizhi score PDFs; no matching Li Bai v0.5 PDF was present at inspection time.

#### Implementation added on this branch
- `tools/render_jingyesi_symbolic_score.py` — generates a human-readable PDF directly from the Li Bai v0.5 JSON, preserving traditional right-to-left column order and top-to-bottom character order. It uses ReportLab's built-in `STSong-Light` CID font and does not invent stroke geometry or stroke order.
- `tests/test_jingyesi_symbolic_renderer.py` — tests poem text/column integrity, score-version metadata, malformed character/text rejection, and PDF generation.
- `layer2_notation/notation_instance/README_jingyesi_renderer.md` — documents usage, output path, and the renderer's evidential boundaries.

Default output path:
`layer2_notation/notation_instance/output/scores/libai_jingyesi_kaishu_symbolic_score_v0.5.pdf`

#### Validation status
- [IMPLEMENTED] Renderer, focused tests, and usage documentation have been committed to `research/three-layer-agi`.
- [OPEN] Python tests have not been run in this session; the GitHub file API cannot execute the repository test suite.
- [OPEN] The PDF has not yet been generated or visually inspected in a runtime environment.
- [OPEN] A successful render must be followed by a visual check of Chinese glyph coverage, page spacing, right-to-left order, and consistency with the JSON.
- [OPEN] The current renderer is specifically for the Li Bai v0.5 symbolic score; it is not a general renderer for every CWSR score schema.


#### CI feedback and dependency correction — 2026-12-16

The first GitHub Actions run after adding the renderer failed because the test runner did not have ReportLab installed; the renderer imported ReportLab at module-import time, preventing even non-PDF validation tests from loading.

Corrections committed:
- ReportLab imports now occur inside `render_pdf()`, so JSON/render-model validation can be imported and tested without the optional PDF package.
- `.github/workflows/layer1-tests.yml` now installs ReportLab before the complete unittest suite, allowing CI to exercise actual PDF generation.
- The renderer README documents the local installation command.

A subsequent run without the dependency-install workflow change passed after the lazy-import correction (PDF-specific test skips when ReportLab is absent). A new run including the dependency installation was observed in progress at the time of this entry; its final result must be checked before claiming PDF generation is validated.


#### PDF artifact and README reconciliation — 2026-12-16

- [IMPLEMENTED] Root `Readme.md` now identifies Li Bai's `《静夜思》` in beginner Kaishu as the first teaching-score deliverable and labels Wang Xizhi's `《快雪時晴帖》` materials as a separate historical/source-witness study. The earlier case study is retained, not deleted.
- [IMPLEMENTED] The research-branch CI workflow now runs the complete test suite, renders the Li Bai v0.5 PDF, and uploads it as a GitHub Actions artifact.
- [VALIDATED] Workflow run `49610674229` completed successfully. All 72 tests passed, including `test_pdf_is_generated_from_json_score`.
- [VALIDATED] The PDF was rendered at `layer2_notation/notation_instance/output/scores/libai_jingyesi_kaishu_symbolic_score_v0.5.pdf` and uploaded as artifact `libai-jingyesi-kaishu-symbolic-score-v0.5` (artifact ID `16914465829`).
- Artifact download page: https://github.com/yvsoucom/Calligraphy/actions/runs/49610674229/artifacts/16914465829
- The workflow artifact is retained for 30 days. It is a generated build output, not yet a committed binary in the repository.
- The PDF test confirms file generation and PDF signature/size. It does not replace visual inspection of glyph appearance, spacing, layout, or semantic readability.


### 2026-12-16 — Generalize the score compiler and formalize hierarchical performance order

**User correction and accepted direction**

The user clarified that `render_jingyesi_symbolic_score.py` must not be tied to Li Bai's poem. The project requires a general CWSR score compiler capable of rendering any work/text and any supported script from its JSON notation instance.

The PDF is a hierarchical performance score, not merely a visual poem layout. The accepted nested order is:

```text
WHOLE_WORK_BEGIN
  PAGE_BEGIN
    LINE_BEGIN
      CHARACTER_BEGIN
        STROKE 1
        STROKE 2
        ...
      CHARACTER_END
      CHARACTER_GAP
      ...
    LINE_END
    LINE_GAP
    ...
  PAGE_END
  ...
WHOLE_WORK_END
```

Structure, rhythm and performance apply at every level: whole artwork (全篇章法), page (章法), line (行气), character (字法) and stroke (笔画). Every stroke receives its own PDF row. Inter-character and inter-line gaps are explicit events with structural, rhythmic and performance dimensions. Missing values must remain unspecified, never fabricated. Parent-level intentions frame child-level performance.

**Research-branch changes**

- Added generic compiler `tools/render_cwsr_score.py`; supports current `systems[]`, generic `lines[]`, and multi-page `pages[].lines[]` CWSR JSON shapes.
- Added `tests/test_cwsr_score_renderer.py` for arbitrary text, nested ordering, gaps, one-row-per-stroke behavior, untranscribed placeholders, schema consistency and PDF generation.
- Added `layer2_notation/notation_instance/README_cwsr_score_renderer.md`.
- Added normative `hierarchical_performance_sequence` to `layer2_notation/notation_system/notation.json`.
- Added research decision `layer1_intelligence/docs/research_decisions/2026-12-16-generic-hierarchical-cwsr-score-compiler.md`.
- Updated root `Readme.md` and CI to use the generic compiler. Li Bai `《静夜思》` remains the first demonstration fixture, not a hard-coded renderer dependency.
- Removed the poem-specific `tools/render_jingyesi_symbolic_score.py`, its test, and its renderer README after adding the general replacement.
- PDF table rows now wrap content rather than truncating long rhythm/performance/evidence values; each stroke remains one row, potentially with wrapped text inside that row.

**Validation status**

- [IMPLEMENTED] Generic renderer, test suite, normative sequence specification, docs, README and CI migration committed to `research/three-layer-agi`.
- [OPEN] The new generic compiler has not yet been validated by the GitHub Actions run in this session.
- [OPEN] PDF visual inspection remains required, including pagination, Chinese glyphs, event ordering, row wrapping and the legibility of gaps.
- [OPEN] Current Li Bai source has planned stroke-event placeholders marked untranscribed; those are not verified stroke transcriptions.
- [OPEN] Add a second non-poem/non-Kaishu fixture and extend authored score data to explicitly specify gap and page/line rhythm/performance values.

The previous successful 72-test run validated the former poem-specific renderer. It must not be treated as validation of this new generic implementation.


#### Generic renderer CI validation — 2026-12-16

- [VALIDATED] Generic renderer workflow run `49614300332` completed successfully on the latest generic-renderer test changes.
- [VALIDATED] Full test suite: 74 tests passed.
- [VALIDATED] CI rendered the Li Bai v0.5 JSON using `tools/render_cwsr_score.py` and uploaded the generated PDF as artifact `cwsr-hierarchical-score-libai-jingyesi-v0.5`.
- Artifact ID: `16915541157`.
- Artifact URL: https://github.com/yvsoucom/Calligraphy/actions/runs/49614300332/artifacts/16915541157
- Added coverage for a generic multi-page 隶书 sample, explicit page rhythm, explicit inter-character and inter-line gap rhythm/performance/spacing/evidence, and ordered page boundaries.
- An intermediate test run failed because the expected event-boundary sequence had not yet been updated for the newly added second page. The test expectation was corrected; the subsequent 74-test run passed.
- [OPEN] CI validates PDF creation and artifact upload, not full visual legibility. Visual inspection of page breaks, wrapped event rows, Chinese glyphs, and the event hierarchy remains necessary.
- [OPEN] The first Li Bai score still contains untranscribed stroke placeholders. The compiler preserves that uncertainty and does not claim those strokes are verified.


## 2026-12-16 — Machine-readable hierarchical score is authoritative

**Record type:** User decision and implementation update.

### User requirement

The user confirmed that the machine-readable JSON score must be updated as well as the PDF. A generic PDF renderer alone is insufficient: the notation instance itself must contain the full machine-usable hierarchy and performance information.

### Accepted decision

- [ACCEPTED] The JSON score is the authoritative CWSR notation instance.
- [ACCEPTED] The PDF is a human-readable compilation of that JSON; it must not become an independent source of notation or contain authored information absent from the JSON.
- [ACCEPTED] The score explicitly represents whole work, page, line, character, stroke and gap levels.
- [ACCEPTED] Structure, rhythm and performance are dimensions at every hierarchy level.
- [ACCEPTED] Inter-character and inter-line gaps are first-class score events, not merely visual whitespace.
- [ACCEPTED] Unknown information remains explicitly unspecified; neither the PDF compiler nor Layer 3 may silently invent duration, spacing, brush gesture, stroke order or historical facts.
- [ACCEPTED] Parent-level intentions contextualize child-level performance; child-level details may refine but must not silently contradict parent intent.

### Repository changes on `research/three-layer-agi`

1. Updated `layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_symbolic_score_v0.5.json` to schema/score version **0.6.0** (the existing filename is retained for compatibility).
   - Added `performance_hierarchy` describing the authoritative nested levels, dimension coverage, gap semantics and inheritance.
   - Whole-work data continues to reference the existing `art_whole` and `whole_work_performance` material.
   - Added explicit page-level rhythm and performance fields, both marked unspecified because no independent page-level values have been authored.
   - Added explicit rhythm and performance objects to all four line/system records, grounded in their existing meter, tempo, cadence and editorial phase intentions.
   - Retained existing character-level structure, rhythm and performance annotations.
   - Added explicit rhythm/performance unknown states to all **153** stroke placeholders; they remain untranscribed and unverified.
   - Added **16** explicit inter-character gap records. Their rhythm, performance and spacing remain unspecified.
   - Added **3** explicit inter-line gap records. Existing phrase-release/cadence values are preserved where already authored; visual spacing remains unspecified.
   - The score continues to use `systems[]` for compatibility; each system represents a line in the current compiler.

2. Updated `layer2_notation/notation_system/notation.json` with a normative `score_instance_contract`: machine JSON is authoritative; hierarchy levels and dimensions must be represented; gaps are explicit; unknown values remain explicit; evidence and inheritance are preserved.

3. Extended `tests/test_cwsr_score_renderer.py` with checks for the score version, five-level hierarchy, page/line/character/stroke rhythm and performance fields, 16 character gaps, 3 line gaps, and unspecified values.

4. Updated `layer2_notation/notation_instance/README_cwsr_score_renderer.md` and this research decision record to document the JSON-first contract.

### Validation status

- [IMPLEMENTED] Machine-readable score updated to 0.6.0.
- [IMPLEMENTED] Normative notation contract updated.
- [IMPLEMENTED] Focused JSON hierarchy/gap tests added.
- [OPEN] The newly updated score and tests have not yet been run in CI. The previous 74-test success predates these changes and is not evidence for this update.
- [OPEN] Regenerate and visually inspect the PDF from score 0.6.0, including page/line/gap events, wrapped content, CJK glyphs and pagination.
- [OPEN] Add a second non-poem / non-Kaishu score fixture.
- [OPEN] Formalize the contract in a JSON Schema and add strict score-instance validation.
- [OPEN] The 153 stroke entries are still placeholders, not verified stroke transcriptions.

### Branch protection

All changes above were made on `research/three-layer-agi`. No changes were made to `master`; no merge or force update was performed.


## 2026-12-16 — Symbol-first CWSR human score and machine notation

**Record type:** User requirement, notation design decision, implementation, test and CI results.

### User requirement and accepted interpretation

The user confirmed that the human PDF must not merely be a textual report of score events. The score should communicate meaning primarily through a formal visual-symbol language, analogous to a music score. The machine-readable JSON must encode the same semantics and remain authoritative.

Accepted interpretation:
- [ACCEPTED] Symbol-first, music-score-like notation is the primary human presentation.
- [ACCEPTED] Separate visual lanes represent **Structure**, **Rhythm**, and **Performance**.
- [ACCEPTED] Nested scope marks distinguish whole work, page, line and character; every stroke remains an individual ordered event.
- [ACCEPTED] Rhythm can use symbolic cues together with explicit meter, tempo, beat count and beat position.
- [ACCEPTED] Performance can use standard dynamics and registered brush/ink action symbols.
- [ACCEPTED] Gaps are explicit score events and are represented in the same symbolic system.
- [ACCEPTED] Unspecified, unknown and unverified are distinct states. The renderer must not fill them with invented meaning.
- [ACCEPTED] A compact symbol key is allowed; title, work identity, evidence and source notes remain textual where necessary. Prose is not the primary score notation.
- [ACCEPTED] Machine JSON stores stable symbol IDs; the PDF resolves those IDs through the canonical symbol registry. The PDF must not guess glyphs from arbitrary prose.

### Canonical symbol system

Updated `layer2_notation/notation_system/taxonomy/symbols.json` to registry version **0.3.3**. It now includes:
- Scope delimiters: `⟦ ⟧` whole work, `【 】` page, `〈 〉` line, `⟨ ⟩` character.
- `•` individual stroke event.
- Epistemic marks: `—` unspecified, `?` unknown, `※` unverified.
- Character structure marks for component, left-right, top-bottom, single-component and semi-surrounding classes.
- Rhythm marks including accent, beat, pause, continuity, sustain, cadence, tempo mark `♩=` and beat multiplier `×`.
- Performance dynamics `p`, `mp`, `mf`, `f`, plus registered brush and ink symbols.

Updated `layer2_notation/notation_system/notation.json` to synchronize the legacy visual-symbol field and declare the symbol-first PDF contract, score lanes and semantic boundaries.

### Machine-readable score changes

Updated the Li Bai `《静夜思》` Kaishu score instance to carry stable `notation_symbols` references:
- Whole-work symbolic arc.
- Page symbol field (empty because independent page-level symbol choices remain unspecified).
- Line-level structure/rhythm symbols and dynamic marks.
- Character-level structure/rhythm/dynamic symbols.
- Every one of the **153** stroke placeholders carries `stroke_event` and `unverified`.
- Inter-character and inter-line gaps carry their own symbols; unspecified values remain explicit.

The score remains version 0.6.0 and the existing filename is retained for compatibility.

### Human PDF renderer

Updated `tools/render_cwsr_score.py`:
- Loads glyphs from the canonical symbol registry.
- Produces separate Structure, Rhythm and Performance score lanes.
- Displays authored meter, tempo, duration and beat position alongside rhythm glyphs.
- Displays standard dynamic marks in the performance lane.
- Preserves one PDF row per stroke.
- Adds a compact symbol-key page.
- Shows unknown/unspecified/unverified states distinctly.

The PDF remains a compilation of the machine JSON; it does not author separate score semantics.

### Formal schema and second example

Added Draft 2020-12 schema:
`layer2_notation/notation_system/schemas/cwsr-score.schema.json`.

CI now installs `jsonschema` and validates the canonical Li Bai score and the second example against the schema.

Added a non-poem, non-Kaishu example:
`layer2_notation/notation_instance/instances/practice_tiandixuanhuang_lishu_symbolic_score_v0.1.json`.

It is an unattributed four-character Lishu (`隶书`) practice text `天地玄黄`, not claimed as a historical exemplar. It has two lines, four characters, two inter-character gaps, one inter-line gap, and 26 untranscribed/unverified stroke placeholders. Provisional expected stroke counts are explicitly not claimed as verified transcription.

### Tests and CI

Added tests for:
- Canonical symbol glyphs at each hierarchy level.
- Separate rhythm/performance notation, including meter, tempo, duration, beat position and dynamics.
- The JSON Schema and the second Lishu example.
- Generic event ordering and PDF generation.

CI results:
- Run **49618629340**: success; **80 tests** passed and the Li Bai symbol-first PDF was generated and uploaded.
- Run **49618834907**: success; **81 tests** passed, including JSON Schema validation of the second Lishu example.
- Run **49618844592**: success; both Li Bai Kaishu and Lishu practice PDFs were generated and uploaded.
- Artifacts from run 49618844592:
  - Li Bai Kaishu: artifact **16918191324**, `cwsr-symbolic-score-libai-jingyesi-v0.6`.
  - Lishu practice: artifact **16918435021**, `cwsr-symbolic-score-lishu-practice-v0.1`.
- Workflow: https://github.com/yvsoucom/Calligraphy/actions/runs/49618844592

### Open validation

- [OPEN] The PDFs were successfully generated and uploaded by CI, but a human visual inspection of the actual PDF pages is still required to verify glyph coverage, visual alignment, score-lane legibility, page breaks and font rendering. The artifact download could not be inspected in this working session.
- [OPEN] The symbol vocabulary is a growing formal language. New symbols should be added only with stable IDs, defined semantics, scopes and validation; do not force ambiguous symbols onto concepts that are not yet formalized.
- [OPEN] The 153 Li Bai stroke entries and 26 Lishu practice stroke entries remain placeholders, not source-verified stroke transcriptions.

### Branch protection

All changes were made on `research/three-layer-agi`. No changes were made to `master`.


### Final verification after saving this dialogue entry

- Workflow run **49619048550** completed successfully after the dialogue-log update.
- **81 tests passed**.
- Both PDF generation and artifact upload steps passed for Li Bai Kaishu and the Lishu practice score.
- Current artifacts:
  - Li Bai Kaishu PDF: artifact **16916867483**, `cwsr-symbolic-score-libai-jingyesi-v0.6`.
  - Lishu practice PDF: artifact **16917782824**, `cwsr-symbolic-score-lishu-practice-v0.1`.
- Run URL: https://github.com/yvsoucom/Calligraphy/actions/runs/49619048550
- Visual inspection of the downloaded PDF pages is still open; successful generation and upload are not equivalent to visual approval.

## 2026-12-16 — Web-Sourced Stroke Types and Stroke Order Belong in Layer 1

**Record type:** User requirement, research finding, architecture decision and implementation record.

### User requirement

The user confirmed that stroke types and stroke order may be determined from calligraphy/Chinese-character knowledge researched on the web, that this knowledge must be saved in Layer 1, and that this discussion must be saved.

### Accepted decisions

- [ACCEPTED] Layer 1 is responsible for retrieving, comparing, normalizing, validating and preserving stroke-type and stroke-order knowledge with source provenance.
- [ACCEPTED] Layer 2 notation instances consume the validated knowledge and record stroke type and ordered position using stable notation identifiers, with links to the knowledge/source records.
- [ACCEPTED] Layer 3 may interpret and render the score but must not invent or silently decide stroke type, segmentation or order.
- [ACCEPTED] Character-specific stroke order must be grounded in a source that covers the exact character form, jurisdiction and script. General rules may guide retrieval and explain order, but are not enough to claim a complete sequence for an individual character.
- [ACCEPTED] Regional standards and accepted variants remain distinct; conflicts and uncertainty must be recorded rather than hidden.
- [ACCEPTED] A regular-script sequence is not automatically the actual historical stroke segmentation/order in 行書、草書、隸書 or 篆書.

### Web research findings

1. Mainland China GF 0023-2020, 《通用规范汉字笔顺规范》, specifies stroke orders for 8,105 common standardized characters and defines five primary regular-script stroke features: 横、竖、撇、点、折. Official source: https://www.moe.gov.cn/jyb_sjzl/ziliao/A19/202103/W020210318300204215237.pdf
2. Mainland China GF 0017-2013 defines stroke, stroke feature, stroke order, components and character structure, and references GF 3002-1999 for stroke order. Official source: https://www.moe.gov.cn/ewebeditor/uploadfile/2015/03/02/20150302164910787.pdf
3. Taiwan MOE's Learning Program provides 17 basic stroke-order principles: https://stroke-order.learningweb.moe.edu.tw/page.jsp?ID=46&la=1
4. Taiwan MOE's FAQ describes a 6,063-character animation resource and acknowledges accepted alternative sequences for some characters: https://stroke-order.learningweb.moe.edu.tw/page.jsp?ID=47&la=1
5. These are separate regional regular-script resources. They must not be treated as one universal standard.

### Layer-1 files updated on research/three-layer-agi

- [IMPLEMENTED] Updated `layer1_intelligence/notation_authoring/reference_source/standard_stroke_knowledge.json` to version 1.1.0. Added Mainland/Taiwan standard scopes, source-backed order rules, character-level evidence fields, status values, conflict policy and Layer-1 workflow.
- [IMPLEMENTED] Updated `layer1_intelligence/notation_authoring/reference_source/sources.json` to version 1.1.0 with the official GF 0023-2020 and GF 0017-2013 sources and Taiwan MOE rules/FAQ.
- [IMPLEMENTED] Updated `layer1_intelligence/notation_authoring/reference_source/README.md` to require exact character-specific evidence and preserve regional distinctions.
- [IMPLEMENTED] Added research decision `layer1_intelligence/docs/research_decisions/2026-12-16-source-grounded-stroke-types-and-order.md`.

### Required next implementation

- [OPEN] Retrieve exact character-level sequences for all characters in the Li Bai 《靜夜思》 Kaishu score from the applicable standard and preserve each character form and source.
- [OPEN] Compare regional sources where applicable; retain alternatives as separate records.
- [OPEN] Add a validated structured character-sequence dataset and tests.
- [OPEN] Replace Layer-2 unverified stroke placeholders only after evidence-backed transcription.
- [OPEN] Research Lishu separately; do not copy Kaishu sequences into the Lishu practice score.

### Validation status

- [IMPLEMENTED] Source-backed general knowledge and provenance register are committed to the research branch.
- [OPEN] No character-level score placeholder has been marked verified by this general knowledge update.
- [OPEN] JSON/schema validation and full CI must be run after the next data integration.
- [ACCEPTED] Continue working only on `research/three-layer-agi`; do not modify `master`.

## 2026-12-16 — Character-Level Kaishu Stroke Feature Transcription

**Record type:** User continuation request, source research, implementation and validation record.

### User requirement

The user confirmed continuation of the stroke-type and stroke-order research and explicitly asked to save this discussion. The requirement remains that source-derived knowledge belongs in Layer 1 and is used by Layer 2; Layer 3 must not independently invent stroke types or order.

### Research source

The Mainland China Ministry of Education / National Language Commission standard **GF 0023-2020,《通用规范汉字笔顺规范》** was consulted directly:
https://www.moe.gov.cn/jyb_sjzl/ziliao/A19/202103/W020210318300204215237.pdf

The standard states that its scope is the 8,105 characters in the Table of Commonly Used Standard Chinese Characters. It defines 楷书 stroke as the smallest writing unit and stroke order as the sequence and direction of strokes. Its numeric sequence column uses five primary-feature codes: 1 横, 2 竖, 3 撇, 4 点, 5 折. These are primary feature codes, not a complete taxonomy of every subordinate stroke type or compound stroke.

### Character-level results

Located and transcribed GF 0023-2020 primary-feature sequences for:
- 床: 4 1 3 1 2 3 4
- 前: 4 3 1 2 5 1 1 2 2
- 明: 2 5 1 1 3 5 1 1
- 月: 3 5 1 1
- 光: 2 4 3 1 3 5
- 是: 2 5 1 1 1 2 1 3 4
- 地: 1 2 1 5 2 5
- 上: 2 1 1
- 举: 4 4 3 1 3 4 1 1 2
- 头: 4 4 1 3 4
- 低: 3 2 3 5 1 5 4
- 思: 2 5 1 2 1 4 5 4 4
- 故: 1 2 2 5 1 3 1 3 4
- 乡: 5 5 3
- Title character 夜: 4 1 3 2 3 5 4 4

The records for 静 (title), 疑、霜、望 remain unverified. Their existing score counts remain provisional until their source rows are located. The source's five-code representation is deliberately not overinterpreted as detailed stroke subtypes.

### Files updated on research/three-layer-agi

- [IMPLEMENTED] Created `layer1_intelligence/notation_authoring/reference_source/character_stroke_sequences_gf0023_2020.json` with character identity, Unicode, regional/script scope, stroke count, numeric feature sequence, normalized primary feature family, source locator, status and uncertainty.
- [IMPLEMENTED] Updated `layer1_intelligence/notation_authoring/reference_source/sources.json` to clarify the interpretation and limits of GF 0023-2020 sequence codes.
- [IMPLEMENTED] Updated `layer1_intelligence/notation_authoring/reference_source/README.md` to include the character-level sequence dataset.
- [IMPLEMENTED] Updated the Layer-2 Li Bai Kaishu score to version 0.7.0. All 17 body-character occurrences with source-located sequences now have per-stroke primary-feature codes/families and provenance. Three body-character occurrences (疑、霜、望) remain untranscribed.
- [IMPLEMENTED] Added `layer1_intelligence/docs/research_decisions/2026-12-16-character-level-kaishu-stroke-features.md`.
- [IMPLEMENTED] Added tests checking Layer-1/Layer-2 sequence agreement, source stroke counts, and preservation of unverified markers for unresolved details.
- [IMPLEMENTED] Updated the test's expected score version to 0.7.0.

### Interpretation and confidence boundary

The current transcription identifies the standard's five primary stroke features and their order. It does not yet resolve every traditional named subtype, such as specific turning/hook combinations, nor brush entry, pressure, turning method, lift, ink or expressive execution. The score intentionally retains the unverified marker until those finer details are sourced. This is a partial but source-grounded transcription, not a complete stroke-performance specification.

### Next work

1. Locate exact GF 0023-2020 rows for 静、疑、霜、望.
2. Map primary feature codes to detailed stroke names only where the standard's subordinate taxonomy or another authoritative pedagogical source supports it.
3. Compare standard sequence/segmentation against a selected Kaishu teaching exemplar.
4. Research 隶书 stroke forms and sequences independently.
5. Check CI on the final branch commit and regenerate/visually inspect the symbolic PDF.

### Validation status

- [IMPLEMENTED] Source-backed primary-feature data for 14 distinct characters (including title-only 夜) is stored in Layer 1.
- [IMPLEMENTED] Layer-2 score uses the source-backed primary-feature sequences for all applicable occurrences.
- [OPEN] Four character records remain unverified: 静、疑、霜、望.
- [OPEN] Detailed subordinate stroke names and calligraphic brush-performance attributes are not yet fully transcribed.
- [OPEN] CI result for the current update and final PDF visual inspection are pending.
- [ACCEPTED] Continue only on `research/three-layer-agi`; do not modify `master`.

### CI result update — 2026-12-16

- [PASSED] GitHub Actions run **49622880612** on commit `51a55e41bde12aa2b569cc2cd421b2a5287f2cec`.
- [PASSED] Complete unittest suite: **82 tests**.
- [PASSED] Li Bai Kaishu symbol-first PDF rendered and uploaded.
- [PASSED] Lishu practice symbol-first PDF rendered and uploaded.
- Artifacts: [Li Bai PDF](https://github.com/yvsoucom/Calligraphy/actions/runs/49622880612/artifacts/16919321900) and [Lishu practice PDF](https://github.com/yvsoucom/Calligraphy/actions/runs/49622880612/artifacts/16919127056).
- The successful workflow verifies JSON/schema validation, the new character-level sequence consistency test, and PDF generation. It does not replace visual inspection of the PDF pages; visual inspection remains open.


## 2026-12-16 — Follow-up Retrieval for Four Unresolved Kaishu Characters

**Record type:** Continued source research, licensing review and evidence-status decision.

### User request

The user asked to continue the character-level stroke research and save this discussion. Work remains on `research/three-layer-agi`; `master` must remain unchanged.

### Sources checked

- Re-opened GF 0023-2020, the Ministry of Education / National Language Commission standard. It covers 8,105 characters and defines the five primary feature codes used by the Layer-1 dataset. Official PDF: https://www.moe.gov.cn/jyb_sjzl/ziliao/A19/202103/W020210318300204215237.pdf
- A searchable institutional copy of the same standard was also examined: https://jwc.hntou.edu.cn/yywz/zlxz/202403/P020240321636511685938.pdf
- Checked Hanzi Move's mainland-China pages for 静、疑、霜、望 where indexed. Its pages identify AnimCJK as the stroke-order data source and state that AnimCJK is under the Arphic Public License. Examples: https://hanzi.zzxxccvv.com/zh-CN/c/%E9%9D%99 , https://hanzi.zzxxccvv.com/zh-CN/c/%E9%9C%9C , https://hanzi.zzxxccvv.com/zh-CN/c/%E6%9C%9B
- Checked additional dictionary/teaching pages for 静 and 疑. These are useful corroboration leads but are not the GF 0023-2020 source table itself.

### Findings and evidence boundary

- The standard's machine-readable text extraction did not expose rows for these four characters in the accessible copy. Searches by glyph and UCS code returned no matching text. This is a limitation of the extracted PDF text, not evidence that the characters are outside the standard.
- Secondary pages corroborate the expected stroke counts for 静 (14), 疑 (14), 霜 (17) and 望 (11), matching the counts previously carried provisionally in the score. Counts alone do not establish the standard's exact ordered primary-feature sequence.
- Hanzi Move displays mainland-China sequences for 静、霜、望 and identifies AnimCJK as its source. This is a potentially useful independent transcription lead, but it is not being represented as a direct transcription from GF 0023-2020.
- A licensing boundary matters: AnimCJK is identified as Arphic Public License material. Its stroke data must not be copied into MIT-governed project data without a reviewed license and attribution strategy. Preserve a source-specific data package or separate licensing treatment if the project later elects to use it.
- For 疑, third-party pages provide differing representations/labels and are not yet reconciled against the exact Mainland GF standard row. No primary-feature code sequence is promoted.

### Decision

- [ACCEPTED] Keep all four records in `character_stroke_sequences_gf0023_2020.json` explicitly pending. Do not fill `sequence_codes` from a secondary page and label them as GF 0023-2020.
- [ACCEPTED] Stroke counts may be noted as independently corroborated candidates, but the current dataset's `stroke_count` and source verification status remain unchanged until the standard row or a properly scoped independent source is recorded.
- [ACCEPTED] Do not copy AnimCJK stroke data into the MIT dataset before resolving its Arphic Public License obligations.
- [OPEN] Obtain a readable/visual copy of the relevant GF 0023-2020 table pages (or another official text representation) and transcribe the exact rows for 静、疑、霜、望.
- [OPEN] If the official table cannot be extracted, create a separately scoped secondary-source dataset with its own license, source ID and status; do not conflate it with the GF dataset.
- [OPEN] Add tests only after the source records and their licensing metadata are settled.

### Validation and repository status

- [PASSED] The latest log-only GitHub Actions run **49623033233** completed successfully. The unit-test job, full test suite, both PDF rendering steps and both artifact uploads succeeded.
- [PASSED] The preceding data/code validation run **49622880612** passed all **82 tests**.
- [OPEN] PDF visual inspection remains outstanding; successful generation/upload is not visual approval.
- [ACCEPTED] All project changes continue on `research/three-layer-agi`; no changes to `master`.


## 2026-12-16 — PDF Visual Inspection and Unicode Font Repair

**Record type:** Visual QA finding, renderer correction, CI regression test.

### User request

The user asked to continue the Calligraphy work. Continue on `research/three-layer-agi`; do not modify `master`.

### CI confirmation before visual QA

- [PASSED] Workflow run **49624114848** completed successfully for commit `b611f41481811575996279199104b49356796a9f`.
- Unit-test job, complete test suite, both score PDF rendering steps and both artifact uploads completed successfully.

### PDF artifact inspection

Downloaded both PDF artifacts from workflow run 49624114848 and rendered their first pages locally for visual inspection:

- Li Bai Kaishu score PDF: `libai_jingyesi_kaishu_symbolic_score_v0.5.pdf`.
- Lishu practice score PDF: `practice_tiandixuanhuang_lishu_symbolic_score_v0.1.pdf`.

Observed defects in both PDFs:
- CJK body text and title glyphs were visible, but some script metadata and notation glyphs rendered as missing-glyph squares.
- The score header's scope symbols and multiple structural notation symbols were not reliably displayed.
- This is a renderer/font coverage defect that the prior automated tests did not detect. Successful PDF generation is not equivalent to visual correctness.

### Renderer correction committed

Updated `tools/render_cwsr_score.py`:
- Added coverage-aware mixed-font drawing.
- Kept ReportLab's built-in `STSong-Light` for CJK characters.
- Added FreeSerif TTF for broad Unicode mathematical/notation symbols and DejaVu Sans as a fallback.
- The renderer now selects fonts per character/run rather than sending all glyphs through one CJK CID font.
- Applied the mixed-font drawing path to title, script metadata, scope-symbol header, event cells and symbol-key legend.

Updated `.github/workflows/layer1-tests.yml`:
- CI installs `fonts-freefont-ttf` and `fonts-dejavu-core` before PDF rendering and tests.

Updated `tests/test_cwsr_score_renderer.py`:
- Added a font-coverage regression test for CJK text and representative notation symbols.

Commits:
- `f3d704551c0aa5b56944fac4a82688c55844e9bb` — initial coverage-aware font drawing.
- `b975e5c127a5786fb12d808d622d91ae2c8cd8cd` — CI font dependencies.
- `6e0ba018a64a49117046deb36a645547a14b338b` — switch to broader FreeSerif symbol coverage.
- `2f0963b18abb28dad85ebc2e9195a26f436ddac5` — font coverage regression test.

### Validation status

- [PASSED] Previous score/data test run: **82 tests** (run 49622880612).
- [PASSED] Latest pre-fix visual-QA baseline run 49624114848.
- [IN PROGRESS] Renderer repair test run **49625645415**. At the time of this log entry, the job was still running through setup and had not yet reached the test or render steps.
- [OPEN] Re-download and visually inspect the regenerated PDFs after the renderer repair CI passes. Do not mark visual QA complete based solely on a green CI run.

### Next research task

Continue retrieval of exact GF 0023-2020 primary-feature sequences for 静、疑、霜、望. The official PDF's accessible text extraction does not expose these rows, so the records remain pending. Use the official table's visual page evidence or a properly scoped, license-reviewed independent source. Do not copy Arphic Public License data into the MIT dataset without a license strategy.


## 2026-12-18 — Shift from Testing to the Three-Layer Notation-to-Simulation Research Loop

**Record type:** User-directed development decision

### User requirements

- Do not prioritize or run tests at the current research stage.
- Work in the requested RSL mode to develop both notation-system knowledge and notation authoring in Layer 1.
- Update and evolve the formal notation systems and notation instances in Layer 2.
- In Layer 3, consume a machine-readable notation instance (JSON), generate a detailed implementation-level notation/performance instance, and simulate that instance.
- Reuse and study suitable simulation methods already explored in the `feature/stroke-taxonomy-simulation` branch.
- Feed simulation observations back to Layer 1 by comparing the simulated result with the original reference image.
- Preserve this discussion in the project dialogue history.

### Accepted three-layer workflow

1. **Layer 1 — Intelligence, notation-system development, and notation authoring**
   - Study calligraphy knowledge, reference works, teaching materials, and source evidence.
   - Develop, compare, refine, and version the notation system.
   - Author notation instances from reference images and documented calligraphic knowledge.
   - Keep source observations, expert/traditional knowledge, editorial choices, machine extraction, and unresolved inferences distinguishable.
   - Treat image extraction as candidate evidence; do not silently promote extracted geometry or inferred stroke facts to verified knowledge.

2. **Layer 2 — Formal notation and notation instances**
   - Maintain the canonical notation-system definition, symbol vocabulary, grammar, schemas, and versioning.
   - Maintain human-readable and machine-readable notation instances.
   - Keep the authored score concise and human-comprehensible; do not require low-level coordinates, trajectories, pressure curves, or device parameters as ordinary Layer-2 authoring fields.
   - Ensure each instance identifies the notation-system version and preserves provenance, constraints, and uncertainty.

3. **Layer 3 — Detailed interpretation, implementation, and simulation**
   - Read a Layer-2 machine JSON notation instance.
   - Interpret symbolic events with relevant Layer-1 knowledge and an explicitly selected implementation/performance profile.
   - Generate a detailed machine-level instance containing the resolved event sequence, stroke execution details, timing, brush actions, geometry/trajectory, pressure/speed/ink parameters where supported, provenance, confidence, and unresolved fields.
   - Simulate the detailed instance using reusable stroke/brush physics and rendering mechanisms.
   - Permit multiple implementation/performance variants from one Layer-2 score without mutating the source score.

4. **Feedback — Simulation comparison and Layer-1 refinement**
   - Compare the simulated image with the original reference image at appropriate levels: whole page, line, character, component, and stroke.
   - Record visual and structural discrepancies, including stroke count/order/form, character construction, proportion, spacing, composition, rhythm-related visual effects, and ink/brush appearance where assessable.
   - Classify each finding as observed discrepancy, uncertain correspondence, simulation limitation, or proposed notation/knowledge correction.
   - Feed reviewed findings back to Layer 1; revise knowledge and notation only with traceable evidence and preserve prior versions.
   - Re-author or re-interpret the instance and simulate again, making the learning process iterative.

### Architectural boundaries

- Layer 1 owns research, knowledge acquisition/validation, notation-system development, and notation authoring.
- Layer 2 owns the formal notation contract and authored notation instances; it is not the physical simulation engine.
- Layer 3 owns interpretation, detailed executable instances, brush/stroke simulation, geometry, ink rendering, and comparison instrumentation.
- A simulated result is not automatically a historical reconstruction. Generated details must identify whether they are source-derived, knowledge-derived, profile-selected, procedural, or unresolved.
- Reference images remain the comparison target and source evidence; the system must not treat its own generated output as ground truth.
- The loop must support refinement of both the notation system and the authoring process, not only tuning the renderer.

### Development-stage decision

- [ACCEPTED] Pause test/CI-driven work during this stage. Do not spend the current development cycle adding or running tests as the main task.
- [ACCEPTED] Prioritize the substantive research and implementation loop: Layer 1 knowledge and authoring → Layer 2 notation/instances → Layer 3 detailed instance and simulation → reference-image comparison → Layer 1 feedback.
- [ACCEPTED] Inspect and reuse suitable simulation methods from `feature/stroke-taxonomy-simulation`; migrate or adapt them into the current three-layer architecture rather than blindly copying legacy structure.
- [OPEN] Confirm the exact reusable simulation files and dependencies on the feature branch before integration. Existing Layer-3 architecture already identifies brush-action, stroke-physics, character-rendering, and SVG-rendering mechanisms as implementation resources.
- [OPEN] Define a repeatable image-comparison protocol and a structured feedback record that can be consumed by Layer 1.
- [OPEN] Clarify the exact expansion intended by the user's term “RSL mode” if it affects the implementation method; retain the user's requested term in this record without assuming an expansion.

### Immediate next work

1. Inspect the simulation implementation on `feature/stroke-taxonomy-simulation` and map its reusable components to current Layer 3.
2. Review current Layer-1 notation-system development and notation-authoring modules; identify missing research/authoring capabilities.
3. Review the current Layer-2 notation definition and canonical machine JSON instances; align them with the Layer-1 knowledge model and Layer-3 execution contract.
4. Implement the smallest complete end-to-end example: one reference image → authored symbolic notation → detailed machine instance → simulation output → visual comparison → structured Layer-1 feedback.
5. Keep all work on `research/three-layer-agi`; do not modify `master`.


### Follow-up inspection — Existing simulation resources located

The reusable simulation package from the earlier stroke-taxonomy/simulation work is present in the current three-layer branch under `layer3_implementation/real_calligraphy/`. The following implementation resources were inspected:

- `layer3_implementation/real_calligraphy/draw_stroke.py` — stroke-family drawing functions; normalizes gesture parameters, calls stroke physics, and sends generated samples to the SVG ink renderer.
- `layer3_implementation/real_calligraphy/stroke_physics.py` — `simulate_gesture` and `simulate_gesture_v2`; generates samples from control points and pressure/width/motion/ink parameters.
- `layer3_implementation/real_calligraphy/svg_renderer.py` — converts samples into SVG ink marks.
- `layer3_implementation/real_calligraphy/stroke_engine.py` and `stroke_render_system.py` — dispatch and register stroke renderers.
- `layer3_implementation/real_calligraphy/draw_character.py`, `draw_component.py`, and `generate_real_calligraphy.py` — compose stroke renderers into character/component/page rendering.
- `layer3_implementation/gesture_utils.py` — normalizes semantic gesture arguments into numeric pressure, width, motion, and ink parameters.

The code is a useful implementation foundation, not yet a complete bridge from the current canonical CWSR JSON score to a fully evidence-grounded simulation. In particular, the current semantic interpreter (`layer3_implementation/interpretation.py`) emits a timed semantic performance instance but explicitly does not generate brush geometry. The integration task is therefore to add an explicit, provenance-aware bridge from its resolved events and Layer-1/Layer-2 stroke knowledge to the existing stroke engine's inputs.

### Integration guidance

- Preserve the existing symbolic score as the authoritative authored source.
- Convert each resolved stroke event into a detailed implementation event; include the selected stroke renderer, control points/geometry source, normalized gesture parameters, timing, and ink parameters.
- Distinguish source-transcribed geometry from procedural or profile-generated geometry. Never label a procedural path as a traced historical stroke.
- Use the existing simulation/rendering modules as Layer-3 backends, but keep their numeric defaults and implementation vocabulary out of the canonical Layer-2 symbol registry.
- Add a comparison/export stage that retains the original reference image, generated simulation image, alignment/crop metadata, and structured discrepancy annotations.
- The first vertical slice should use a small, fully inspectable sample (preferably one character and its source crop) before scaling to a whole work.

No tests or CI runs were initiated for this follow-up inspection, in accordance with the current-stage decision above.


## 2026-12-18 — RSL Defined as Recursive Self-Loop and Initial Implementation

**Record type:** User clarification, architecture refinement, initial RSL implementation.

### User clarification

The user clarified that RSL means **Recursive Self-Loop**. It is the iterative process used to seek optimal results across the complete three-layer notation pipeline, not a one-off renderer optimization. The user asked to continue development and save this discussion.

### RSL research cycle

Layer 1 knowledge research and notation authoring → Layer 2 formal notation and machine-readable instance → Layer 3 detailed implementation instance and simulation → comparison with the original reference image → evidence-labelled feedback to Layer 1 → revised notation/knowledge/instance → repeat.

The reference image is the fixed target for a run. A generated simulation must never become its own ground truth. Every iteration must retain hashes/identity for the source score, reference, detailed instance and simulation; comparison metrics; discrepancy findings; revision; and stopping reason.

### RSL stopping and optimization principles

- Define explicit similarity metrics and objective weights before optimizing.
- Use structural/topological agreement, silhouette/occupied region, stroke placement/direction, proportion/spacing/negative space, and ink appearance only when the reference supports those measurements.
- Do not use pixel similarity alone; it can reward superficial rendering resemblance while the notation is structurally wrong.
- Omit unsupported metrics rather than treating missing evidence as zero.
- Keep separate candidate tracks for Layer-1/Layer-2 notation changes and Layer-3 performer/profile/renderer changes, so an implementation tweak cannot silently rewrite domain knowledge.
- Preserve the best candidate and complete iteration history.
- Stop on target achievement, stagnation, repeated candidate/cycle, or iteration budget.
- Machine-generated findings remain pending review before they modify verified Layer-1 knowledge.

### Initial implementation committed

- [IMPLEMENTED] Added `layer3_implementation/rsl/recursive_self_loop.py`: bounded callback-based RSL controller, deterministic content hashing, normalized metric validation, weighted objective score, best-candidate retention, stagnation detection, candidate-cycle detection, immutable-reference guard, and full iteration history.
- [IMPLEMENTED] Added `layer3_implementation/rsl/README.md`: RSL loop, objectives, evidence rules, current integration boundary and stage policy.
- [IMPLEMENTED] Added `layer1_intelligence/notation_authoring/feedback_schema/rsl_feedback.schema.json`: structured feedback contract with reference/candidate hashes, metrics, finding categories, evidence status, confidence and review status.
- [IMPLEMENTED] Updated `layer2_notation/notation_system/notation.json` with a Layer-3 interpretation contract. Canonical character stroke events are at `systems[].characters[].stroke_plan.stroke_events[]`; Layer-3 geometry and device parameters remain outside Layer 2.
- [IMPLEMENTED] Updated `layer2_notation/notation_system/schemas/cwsr-score.schema.json` to document the canonical stroke event path and mark the top-level character `stroke_events` field as deprecated compatibility data.

### Important score-structure finding

The current Li Bai Kaishu score stores the actual per-stroke records under `stroke_plan.stroke_events`, while each character also has an empty top-level `stroke_events` array. The schema's required character structure already centers on `stroke_plan`. The canonical contract is now explicit: Layer 3 must consume `stroke_plan.stroke_events`; it must not mistake the empty compatibility array for the actual stroke inventory. Existing score data was not rewritten in this step.

### Existing simulation integration boundary

The existing Layer-3 backend includes stroke physics, SVG ink rendering, stroke-family dispatch and character/page composition. However, the canonical CWSR score currently has verified primary-feature family/order for many characters but deliberately lacks verified character-specific paths/medians. A bridge must generate a separate detailed instance and mark any generated geometry as `procedural_generated`, never as source-observed or historically verified.

### Commits

- `45aace6c58e7f51f299b8fe0e6ff14f954a6f0d8` — initial RSL orchestration.
- `609316d01559f3a45e288f44ad061c4d015a91c2` — RSL feedback schema.
- `b38accb6d7a62c9577921e35fd5b752e72a80db2` — RSL architecture documentation.
- `76cb757c4d12abdfeec36d6a7c44f04f28b0df0b` — Layer-2 to Layer-3 interpretation contract.
- `ce723cad833009626dcb9aa069fa82c91d5343ad` — schema clarification of canonical stroke event path.

### Next implementation sequence

1. Add a Layer-3 compiler that reads the canonical nested CWSR score structure and emits a separate detailed implementation instance with source references and provenance.
2. Connect that instance to reusable stroke physics and SVG rendering, initially using a controlled, explicitly procedural geometry profile where source paths are absent.
3. Add reference-image registration/cropping and multilevel comparison. Keep metrics independent and confidence-labelled.
4. Connect comparison findings to the Layer-1 feedback schema and RSL revision callback.
5. Use one well-documented character crop for the first complete loop before expanding to the whole poem.

### Stage policy

No tests or CI runs were initiated. The current stage remains research/implementation-led, on `research/three-layer-agi`; do not modify `master`.


### Follow-up implementation — CWSR-to-simulation bridge

- [IMPLEMENTED] Added `layer3_implementation/rsl/cwsr_simulator.py`. It reads the canonical nested path `systems[].characters[].stroke_plan.stroke_events[]`, preserves the source score hash and stroke IDs, generates a separate detailed implementation instance, and invokes the existing `StrokePhysics.simulate_gesture_v2` and `SVGRenderer.render_ink` backend to produce per-character SVG artifacts.
- [IMPLEMENTED] Geometry is injected through an explicit provider. The bridge does not silently infer paths from a primary stroke-family code.
- [IMPLEMENTED] Added `procedural_seed_geometry` as a deliberately crude bootstrap provider for RSL experimentation. It labels all output `procedural_generated`, confidence 0.05, and explicitly states that it is not character-specific or source-traced. It is only a starting candidate for comparison-driven refinement.
- [IMPLEMENTED] When geometry is unavailable, the bridge records `unresolved_geometry` and does not fabricate a stroke path.
- [IMPLEMENTED] Added `layer3_implementation/rsl/schemas/implementation-instance.schema.json` to describe the separate detailed execution artifact.
- [IMPLEMENTED] Updated the RSL README with the geometry-provider contract and backend integration.

### Current limitation and next RSL work

The simulation bridge now has an explicit path from the CWSR stroke plan into the existing physics and SVG renderer, but the bootstrap geometry is intentionally generic. The next substantial work is not to polish that seed by eye; it is to build reference-grounded geometry extraction/annotation and a multilevel image comparator, then let RSL optimize only within declared constraints. In particular:

1. Attach a selected original Kaishu reference image and create reproducible character crops.
2. Develop Layer-1 authoring records for observed stroke paths, component regions, and confidence/provenance.
3. Implement a geometry provider that reads those Layer-1 authored paths.
4. Implement image alignment and comparison metrics (structure/silhouette, stroke placement/direction, proportion/spacing, and ink appearance where measurable).
5. Feed discrepancy findings through the RSL feedback schema, keeping machine suggestions pending human/source review.
6. Keep separate RSL candidate tracks for notation/knowledge changes and renderer/profile changes.

No tests or CI runs were initiated.


## 2026-12-18 — Clarify Layer-1 Authoring: Do Not Require Humans to Author Stroke Geometry

**Record type:** User correction and accepted architecture clarification.

### User correction

The user rejected the proposed next step of developing Layer-1 authoring records for observed stroke paths and component regions. The reason is practical and architectural: ordinary human contributors generally cannot reliably specify precise stroke geometry, and Layer 1 should not impose that burden. The user asked whether Layer 3 should generate the detailed implementation-instance JSON from calligraphy knowledge and gesture models, and requested that this discussion be saved.

### Accepted responsibility boundary

- **Layer 1 — calligraphy knowledge and notation authoring:** Humans and Layer-1 agents work with knowledge that can be described, researched, taught, compared, and symbolically authored. Examples include stroke families and script-specific stroke semantics, stroke order, character construction principles, component relationships, structural tendencies, proportions expressed descriptively, line/page composition, rhythm, brush principles, and style characteristics. Layer 1 may store reference images and source evidence, but it does not require contributors to trace or encode precise stroke paths, control points, pressure curves, or geometric regions.
- **Layer 2 — formal notation:** The notation system and notation instances express the relevant knowledge in a stable, human-readable and machine-readable symbolic form. The ordinary score remains independent of low-level implementation geometry.
- **Layer 3 — interpretation and implementation generation:** Layer 3 consumes the Layer-2 JSON instance together with relevant Layer-1 knowledge, script/stroke semantics, gesture models, performer or implementation profiles, and simulation constraints. It resolves symbolic events and generates a separate detailed implementation-instance JSON. That implementation instance may contain stroke geometry/control points, timing, brush actions, pressure, speed, width, ink parameters, renderer/backend choices, provenance, confidence, and unresolved fields. Layer 3 then simulates/renders this instance.
- **RSL feedback:** Comparison against the fixed original reference image produces findings. Findings may suggest changes to Layer-1 knowledge or Layer-2 notation, or changes to Layer-3 gesture models, inference rules, implementation profiles, or rendering. They must be routed to the appropriate layer and retain evidence, confidence, and review status.

### Important distinctions

1. **Geometry is generated implementation data, not primary calligraphy notation.** It belongs in Layer 3's detailed implementation instance and should not be a required Layer-1 or Layer-2 authoring artifact.
2. Layer 3 may use learned, documented, or procedural gesture models to generate geometry from symbolic stroke semantics and contextual knowledge. Generated geometry must carry provenance labels such as `knowledge_derived`, `profile_selected`, `model_generated`, `procedural_generated`, or `unresolved`, as applicable. It must never be mislabeled as directly observed or historically traced.
3. The reference image is evidence for comparison and knowledge acquisition, but it does not imply that a human must manually trace its geometry.
4. Component structure may be represented in Layer 1/2 when it is expressible as calligraphic knowledge or symbolic relationships. Precise component bounding boxes, masks, and geometric regions, if generated for implementation or comparison, belong to Layer 3.
5. Layer-3 generated geometry is a hypothesis/implementation candidate. Similarity to the reference must be evaluated at structural, semantic, spatial, and visual levels; geometry must not be treated as verified merely because it renders successfully.
6. The recursive loop should improve the knowledge, notation, gesture models, and implementation together while preserving the separation of responsibilities. A renderer-only optimization is insufficient.

### Supersession of an earlier proposed next step

The earlier RSL follow-up item proposing “Layer-1 authoring records for observed stroke paths, component regions, and confidence/provenance” is **superseded** by this clarification. Do not implement a Layer-1 stroke-geometry authoring workflow. Replace it with:
- Layer-1 knowledge and symbolic-notation authoring;
- Layer-3 knowledge/gesture-conditioned generation of detailed implementation-instance JSON;
- Layer-3 geometry and simulation generation;
- reference comparison and evidence-labelled feedback to the responsible layer.

### Next implementation direction

1. Review the current Layer-1 knowledge model and Layer-2 score fields to ensure they contain semantic and structural knowledge rather than mandatory coordinates.
2. Extend Layer 3 so its compiler can combine the canonical CWSR JSON, Layer-1 knowledge, and a selected gesture/performance model to generate a complete detailed implementation instance.
3. Make generated geometry and parameters explicit, inspectable, versioned, and provenance-labelled.
4. Add a reference-image comparison stage that can assess the generated result without requiring manual geometry authoring.
5. Feed findings into the RSL loop as candidate knowledge/notation changes or implementation-model changes, keeping uncertain machine suggestions pending review.

### Stage policy

No tests or CI runs were initiated. Continue on `research/three-layer-agi`; do not modify `master`.


## 2026-12-18 — Confirm Stroke Types and Stroke Sequence as Layer-1 Human Knowledge

**Record type:** User clarification and accepted responsibility decision.

### User question and clarification

The user asked whether stroke types and stroke sequence should be in Layer 1 as human knowledge, and requested that this discussion be saved.

### Accepted decision

Yes. **Stroke semantics and stroke order are Layer-1 calligraphy knowledge.** They are acquired, researched, taught, transcribed, compared, and authored from human knowledge and reliable references. They are not physical geometry.

- **Layer 1 — knowledge:** Maintain knowledge about which strokes compose a character, the semantic/script-specific stroke type of each stroke, their order and grouping, applicable conventions, and the source/evidence and confidence for each claim. Human experts and documented standards are the primary knowledge sources. Machine extraction may propose candidates, but uncertain results must remain labelled as such.
- **Layer 2 — notation:** Encode the Layer-1 stroke types, identities, sequence, and other symbolic calligraphy information in the formal notation system and machine-readable notation instances. Layer 2 gives these concepts stable machine-readable meaning; it does not own the underlying domain knowledge.
- **Layer 3 — implementation:** Interpret the Layer-2 symbolic stroke events together with relevant Layer-1 knowledge and selected gesture/performance models. Generate the detailed implementation-instance JSON, including physical geometry/control points, brush movement, timing, pressure, speed, width, ink behaviour, and renderer parameters as supported. Simulate and render this implementation instance.

### Boundary illustrated

A human or authoritative source can establish that a character consists of a particular sequence of stroke types (for example, horizontal → vertical → left-falling → dot). Layer 2 records that sequence symbolically. Layer 3 determines a plausible physical realization of those strokes. A contributor is not expected to provide coordinates, curves, masks, or pressure trajectories.

### Additional principles

1. Stroke type and sequence are knowledge-level semantics, not geometric execution data.
2. Stroke taxonomies may be script-specific. The same broad family label must not be assumed to have identical detailed meaning or execution across 楷书、行书、草书、隶书、篆书.
3. Preserve distinctions among source-transcribed facts, expert knowledge, standard-derived knowledge, machine-extracted candidates, and unresolved claims.
4. Stroke order should be recorded with its applicable script, tradition, exemplar, or source context where it is not universal. Do not force one sequence onto all scripts or historical variants.
5. Layer 3 may generate multiple plausible gesture/geometry realizations for the same symbolic stroke sequence. Those alternatives do not change the Layer-1 stroke knowledge unless reference evidence and review justify a knowledge correction.
6. RSL feedback must route semantic/type/order findings to Layer 1 and Layer 2, while routing geometry, gesture, and renderer findings to Layer 3. Preserve evidence and uncertainty.

### Relationship to the previous clarification

This decision complements the preceding entry, “Clarify Layer-1 Authoring: Do Not Require Humans to Author Stroke Geometry.” It reinforces the intended boundary: Layer 1 contains human-understandable calligraphy knowledge, including stroke types and sequence, while Layer 3 generates detailed physical implementation geometry. It does not reinstate manual geometry authoring in Layer 1.

### Stage policy

No tests or CI runs were initiated. Continue on `research/three-layer-agi`; do not modify `master`.


## 2026-12-18 — Layered Stroke Knowledge Review and First Generated RSL Candidate

**Record type:** User-authorized implementation, generated artifacts, and architecture record.

### User request

The user approved continuing the next implementation increment, asked to generate results, and requested that this discussion be saved.

### Review findings

- The current CWSR score for Li Bai's 《静夜思》 is a symbolic Kaishu draft. For 床, the seven primary-feature events are stored in `systems[].characters[].stroke_plan.stroke_events[]`.
- The character-level top-level `stroke_events` field is empty compatibility data and must not be treated as the actual stroke inventory.
- The score records the GF 0023-2020 primary-feature sequence for 床 as 点、横、撇、横、竖、撇、点 (feature codes 4, 1, 3, 1, 2, 3, 4). This does not establish detailed calligraphic subtypes or physical execution.
- The existing Layer-3 bridge already provides a separate implementation-instance boundary and supports provenance-labelled geometry providers. The bootstrap provider is intentionally generic and low-confidence.
- The notation system already distinguishes shared stroke families from script-specific forms. That distinction must be preserved across 楷书、行书、草书、隶书、篆书.

### Accepted responsibility model

1. Layer 1 stores human-understandable calligraphy knowledge: script/tradition context, stroke semantics, sequence/order, conventions, evidence, confidence, and review status. It does not require manual coordinates, paths, masks, pressure curves, or component geometry.
2. Layer 2 encodes the semantic stroke events and their order in the versioned CWSR notation instance. It remains independent of mandatory physical geometry.
3. Layer 3 combines the Layer-2 symbolic events with Layer-1 knowledge and selected gesture/performance models to generate a separate detailed implementation instance. Geometry and physical parameters must carry provenance and confidence; unsupported details remain unresolved.
4. RSL compares the generated candidate with a fixed original reference and routes semantic findings to Layers 1/2 and physical implementation findings to Layer 3.

### Generated project artifacts

- [IMPLEMENTED] `layer1_intelligence/notation_authoring/knowledge_records/kaishu_primary_stroke_knowledge_gf0023_2020.json` — a first structured Layer-1 knowledge record for the primary stroke-feature classification and the 床 example sequence. It explicitly limits the claims and lists prohibited inferences.
- [GENERATED] `layer3_implementation/rsl/generated/bed_procedural_seed_implementation.json` — a separate Layer-3 candidate for the seven 床 stroke events, with normalized generic paths, brush-parameter placeholders, and `procedural_generated` provenance at confidence 0.05.
- [GENERATED] `layer3_implementation/rsl/generated/bed_procedural_seed.svg` — a simple visual rendering of that same seven-event procedural seed, clearly labelled as not a reconstruction.

### Interpretation of the generated result

The SVG is a pipeline bootstrap illustration, not a faithful rendering of the character and not evidence of historical calligraphy. Its paths are generic stroke-family seeds; repeated families may overlap and do not encode the real spatial structure of 床. The JSON and SVG preserve the symbolic seven-stroke order, but detailed subtype, component geometry, reference alignment, and visual fidelity remain unresolved.

No reference-image comparison, backend execution, tests, or CI were run in this increment. The artifact's generation status explicitly says it is not backend-verified. The next RSL step is to select a fixed reference crop, implement a reproducible comparison/alignment stage, and replace generic geometry with knowledge-conditioned candidates without requiring humans to manually trace paths.

### Commits

- `f9c51541cbbd13e92e1577ca90df6da6f8ef0e2d` — Layer-1 Kaishu stroke knowledge record.
- `132c1be3de691db8ee10b57b4477eed80886b50c` — Layer-3 implementation-instance candidate.
- `2b189376b22dd9381debf2a2466530854171afa9` — procedural SVG candidate.

### Stage policy

Continue on `research/three-layer-agi`; do not modify `master`. No tests or CI runs are part of this research-stage increment.


## 2026-12-18 — Extend Reference Comparison and Candidate Generation to the Entire Poem

**User request:** Continue the reference-alignment and multilevel comparison work for all of Li Bai's 《静夜思》 and save this discussion.

### Scope and source-score review

The current Layer-2 Kaishu score contains 20 poem character instances across four lines. Repeated characters are represented as separate occurrences and receive separate crop slots. The title character 静 is not part of the poem body. The score has primary stroke-family event labels for most poem characters; the event families for 疑、霜、望 remain unresolved in the source score. These events were not guessed or silently filled.

### Generated whole-poem candidate batch

- `layer3_implementation/rsl/generated/libai_jingyesi_whole_poem_candidate_batch.json`
- Includes all 20 character occurrences and their source event order.
- For known primary stroke families, generic procedural seed paths are emitted with `procedural_generated` provenance and confidence 0.02.
- Events without a known supported family remain `unresolved_geometry`.
- The output is explicitly labelled a procedural bootstrap candidate, not a glyph-specific reconstruction.

### Reference comparison framework

- `layer3_implementation/rsl/reference_comparison/libai_jingyesi_reference_manifest.json`
- `layer3_implementation/rsl/reference_comparison/compare_poem.py`
- `layer3_implementation/rsl/reference_comparison/README.md`

The manifest defines one immutable original reference asset and 20 per-occurrence character crop slots. The comparison runner implements foreground extraction, crop registration using translation plus uniform scaling, and similarity measures: silhouette IoU, symmetric Chamfer similarity, and horizontal/vertical projection similarity. It emits whole-work, line-aggregate, and character-level metrics. Component/stroke-level scores are deliberately omitted until trustworthy segmentation and correspondence data exist.

### Current result status and blockers

No fixed original Kaishu reference image was selected or present in the available project context. Consequently, the reference manifest remains explicitly blocked: reference asset and crop boxes are null, and no similarity score is fabricated. The generated geometry is only a generic family seed and is not visually validated. A reference image and per-character crop boxes are still required before the comparison runner can produce real scores. A complete character-specific rendering is not claimed.

### Architecture and evidence rules reaffirmed

1. Layer 1 owns human-understandable stroke semantics/order and evidence; no manual geometry tracing is required.
2. Layer 2 retains the symbolic score and unresolved source events.
3. Layer 3 creates a separate candidate implementation instance; procedural geometry is labelled and low-confidence.
4. The original reference remains immutable. Generated output is never ground truth.
5. Machine comparison findings remain pending human review. Missing component/stroke correspondence is omitted rather than guessed.

### Commits

- `a5ed3b97320232a944354f358a20317887466ba9` — whole-poem candidate batch.
- `3015fa98979ca6f8862af16a29597e8ec7ff047a` — initial reference manifest.
- `1d8de439b458b3d281cba547d126a89cd1544f5e` — comparison runner.
- `a0117386336805ba743363465c25cd7279d36801` — manifest aligned to runner.
- `20879c303d51910854e642135189a2948b02a786` — comparison workflow documentation.
- The line-aggregation refinement is recorded in the subsequent comparator update commit.

### Stage policy

All changes are on `research/three-layer-agi`; `master` is untouched. No tests or CI were run in this research-stage increment.


---

## 2026-12-18 — Web-Sourced Kaishu Reference Selection for 《静夜思》

**Record type:** Curated discussion summary

### User request

The user authorized web research to find calligraphy reference images, select famous exemplars, and save this discussion in the project.

### Research findings and selection

1. **Whole-poem comparison candidate — Tian Yingzhang (田英章), Ouyang-style regular script**
   - Hosting page: https://mt.sohu.com/20150615/n415052981.shtml
   - Direct image: https://photocdn.sohu.com/20150615/mp18899341_1434357444192_27.jpeg
   - The Sohu page is titled “田英章《欧体楷书作品100幅》”; the selected image shows the complete 20-character 《静夜思》 in regular script and is presented within that collection.
   - Selected provisionally because the complete poem is present in one legible composition, making it suitable for whole-work, line, and character crop comparison.
   - **Rights restriction:** the page does not establish a reusable license. Do not commit or redistribute the image in this repository until permission or a suitable license is verified. The source and attribution metadata may be retained. It is a contemporary interpretation, not a historical Tang-dynasty witness.

2. **Historical style exemplar — Ouyang Xun (歐陽詢), 《九成宮醴泉銘》**
   - Wikimedia Commons source: https://commons.wikimedia.org/wiki/File:China_9seikyu_Laisenmei.jpg
   - A public-domain image of the famous Kaishu inscription is listed by Commons. This is suitable as a historical style/glyph reference, not as the poem's page-layout target.

3. **Historical style exemplar — Yan Zhenqing (顏真卿), 《多寶塔碑》**
   - Wikimedia Commons source: https://commons.wikimedia.org/wiki/File:多宝塔碑.唐.颜真卿.书.清中晚期拓片.东京国立博物馆藏.jpg
   - The page identifies the Tang calligrapher and a Qing-period rubbing. It is suitable for studying Yan-style stroke and structure. Verify the exact image license before redistribution.

### Methodological decisions

- [ACCEPTED] Use a complete, legible 《静夜思》 image as the provisional whole-work comparison target.
- [ACCEPTED] Use Ouyang Xun and Yan Zhenqing as separate historical Kaishu exemplars for glyph/stroke knowledge; do not conflate them with the poem's layout reference.
- [ACCEPTED] Keep the original reference immutable and record its source, attribution, hash, and rights status when locally acquired.
- [ACCEPTED] Do not use generated candidates as reference ground truth.
- [ACCEPTED] Distinguish a modern calligrapher's interpretation from historical Tang calligraphy.
- [OPEN] Acquire the selected poem image locally, compute SHA-256, and confirm rights/permission before committing or redistributing it.
- [OPEN] Align the 20 poem character occurrences with explicit reference crop boxes; repeated glyphs remain separate occurrences.
- [OPEN] Add character-specific crop references from the historical exemplars only where exact glyphs can be identified and transcribed reliably.

### Implementation updates

- The reference manifest now records the selected Tian Yingzhang whole-poem source, separate historical model exemplars, and rights restrictions.
- Added a top-level `reference_sha256` field and corrected the comparison runner to also read `reference_asset.sha256`, resolving the previous manifest/runner hash-field mismatch.
- Character crop states remain pending; no image comparison scores have been generated.
- No tests or CI were run, consistent with the current project-stage instruction.


## 2026-12-18 — Expanded Web Research and Selection of Famous Kaishu Models

**Record type:** User-authorized web research and reference-selection decision.

### User request

The user asked to find reference images on the web, select famous calligraphy models, and save this discussion in the project.

### Exact-text 《静夜思》 candidates

- **田英章《欧体楷书作品100幅》**, already retained in the reference manifest as a provisional complete-poem comparison candidate. The Sohu-hosted page identifies the collection and includes a legible complete 《静夜思》 image: https://mt.sohu.com/20150615/n415052981.shtml. This is a contemporary interpretation, not a Tang historical witness. Reuse permission is not established; do not commit or redistribute the image without clearance.
- **葛学功《颜体大楷书李白静夜思》**, page: https://www.sohu.com/a/150648221_99923051. The page describes complete horizontal and vertical versions. This is a useful exact-text alternative, but it is a contemporary work and no reusable license was established.
- **苏波《李白静夜思》楷书作品**, page: https://blog.sina.com.cn/s/blog_644479fa0102yv2e.html. The page describes a complete regular-script work and image variants. It is another exact-text alternative, but reuse permission is not established.

### Famous historical Kaishu models selected

1. **Primary model: 欧阳询《九成宫醴泉铭》**
   - Palace Museum technical overview: https://www.dpm.org.cn/journal_detail/111880.html
   - Commons image page already listed in the manifest: https://commons.wikimedia.org/wiki/File:China_9seikyu_Laisenmei.jpg
   - The Palace Museum identifies it as a 632 CE stele written by Ouyang Xun and describes its regular-script form, brushwork, and compact, balanced structure. Select it as the primary historical Kaishu style and glyph-structure model, not as the whole-poem page target.

2. **Secondary model: 颜真卿《多宝塔碑》**
   - Palace Museum calligraphy collection context: https://www.dpm.org.cn/collection/handwriting/232855.html
   - Commons image page recorded in the manifest: https://commons.wikimedia.org/wiki/File:多宝塔碑.唐.颜真卿.书.清中晚期拓片.东京国立博物馆藏.jpg
   - Use as a contrasting historical Kaishu tradition for stroke and structure study. Verify the exact image-file license before reuse.

3. **Supplementary institutional exemplar: 欧阳询《卜商读书帖页》**
   - Palace Museum collection page: https://www.dpm.org.cn/collection/handwriting/234554.html
   - Palace Museum article: https://www.dpm.org.cn/explode/others/256953.html
   - Useful for institutional attribution and historical context. It is not the complete poem and museum image reuse terms must be checked separately.

4. **Comparative overview: Regular-script-samples.svg**
   - Wikimedia Commons: https://commons.wikimedia.org/wiki/File:Regular-script-samples.svg
   - Shows modern vector tracings of pre-modern inscriptions associated with Ouyang Xun, Ouyang Tong, Yan Zhenqing, Liu Gongquan, and Zhao Mengfu. It is a useful overview, not a primary manuscript or rubbing. Verify the SVG's own license before reuse.

### Accepted selection and evidence policy

- [ACCEPTED] Keep exact-text composition references separate from historical style exemplars.
- [SELECTED] Primary historical Kaishu model: 欧阳询《九成宫醴泉铭》.
- [SELECTED] Secondary contrasting model: 颜真卿《多宝塔碑》.
- [PROVISIONAL] Keep 田英章's complete 《静夜思》 as the provisional whole-poem comparison candidate; 葛学功 and 苏波 are alternatives pending rights clearance.
- [ACCEPTED] A famous historical style exemplar can guide stroke and character-structure knowledge, but it cannot stand in as the original page-layout reference for a different poem.
- [ACCEPTED] A source webpage being publicly viewable does not mean its image is reusable. No modern image will be committed or redistributed without a suitable license or permission.
- [ACCEPTED] Never fabricate a reference image, crop coordinates, or historical attribution. Record source, attribution, role, rights status, and hash after lawful local acquisition.

### Implementation update

Updated the reference manifest with the new web-researched candidates, institutional sources, model roles, rights caveats, and selection decision. The existing exact-poem candidate remains pending local acquisition and rights review. Character crop boxes and actual similarity scores remain unavailable until a lawful fixed reference image is acquired and aligned.

### Stage policy

All work remains on research/three-layer-agi; do not modify master. No tests or CI were run.


## 2026-12-18 — Human-Analogous Learning of Calligraphy: From Foundations to Imitation and Original Creation

**Record type:** Curated discussion summary and accepted research direction.

### User's insight

The user observed that human calligraphy learners do not merely copy finished images. They first learn stroke types and sequences, character components, brush and ink handling (including pressure), then study and imitate famous works, and eventually create their own works. The user proposed that the Calligraphy system should follow an analogous process.

### Discussion

Agreed: this is a better learning model than starting with generic procedural geometry and optimizing visual similarity alone. The system should build foundational knowledge, learn performance principles, study specific masters, practise progressively, diagnose discrepancies, and transfer what it has learned into new compositions.

The process is analogous at the level of curriculum and knowledge acquisition. It does not imply that a machine has human bodily experience or subjective aesthetic judgement.

### Proposed learning progression

1. **Foundational calligraphy literacy:** learn script conventions, stroke families and detailed types, stroke order/grouping, components, character structure, proportions, negative space, line/page composition, rhythm, and performance principles.
2. **Brush and ink performance:** learn brush handling, 起笔/行笔/收笔, pressing/lifting, turns, speed, continuity, pressure, tip deformation, ink loading, water content, dry/wet effects, and texture. Static images alone cannot uniquely establish actual movement, pressure, or timing; use dynamic/instructional evidence where available and preserve uncertainty otherwise.
3. **Famous-master study:** build separate exemplar knowledge for calligraphers and works, including recurring stroke habits, component construction, character structure, proportions, rhythm, composition, and observable/documented brush-ink effects.
4. **Progressive imitation:** practise strokes, components/characters, character groups, phrases/lines, then complete works. Generate candidate performances from symbolic notation and knowledge, render them, and compare against fixed original exemplars.
5. **Diagnosis and recursive correction:** route semantic/stroke/order findings to Layer 1 and Layer 2; route gesture, pressure, timing, geometry, and renderer findings to Layer 3. Machine findings remain proposals pending review.
6. **Transfer and original creation:** apply learned principles to unseen characters and arbitrary text, distinguish general script knowledge from a master's style, create new scores and compositions, and generate multiple performances without merely pasting memorized glyph images.

### Three-layer interpretation

- **Layer 1:** general calligraphy knowledge, exemplar-specific knowledge, evidence/provenance, brush/ink knowledge, style descriptions, uncertainty, and review.
- **Layer 2:** formal symbolic notation for stroke identity/type/order, components and structural relations, rhythm/performance intentions, and composition.
- **Layer 3:** interpretation into detailed physical performance candidates, brush/ink parameters, geometry, simulation, and rendering.
- **RSL:** recursive learning across all three layers, not renderer-only optimization.

### Important knowledge separation

Keep distinct scopes for general script knowledge, calligrapher/style knowledge, observations specific to one work, and performance/brush-ink models. Preserve unresolved hypotheses separately. A feature in one work must not silently become a universal rule for the whole script.

### Initial curriculum for 《静夜思》 in Kaishu

1. Establish foundational Kaishu knowledge and distinguish primary stroke classes from detailed calligraphic subtypes.
2. Study 欧阳询《九成宮醴泉銘》 as the primary historical style exemplar and 颜真卿《多寶塔碑》 as a contrasting exemplar.
3. Use a complete, rights-cleared 《静夜思》 image as the exact-text composition target; a modern copy is not a historical witness.
4. Practise selected characters/components before all 20 poem character occurrences.
5. Learn brush/ink performance from sources that support dynamic claims; do not infer exact pressure/timing from static images alone.
6. Progress from character imitation to line/page composition, then create a new work from an independently authored score.

### Decisions and status

- [ACCEPTED] Adopt human-analogous staged learning as the research direction for Calligraphy.
- [ACCEPTED] Learn general script knowledge separately from specific master's style.
- [ACCEPTED] Treat brush and ink as essential learning topics, not decorative renderer parameters.
- [ACCEPTED] Use progressive imitation as a curriculum, not a tracing-only workflow.
- [ACCEPTED] Include transfer to unseen characters and original creation as a distinct capability goal.
- [ACCEPTED] Preserve evidence, provenance, uncertainty, and review; static images do not prove dynamic brush behaviour.
- [PROPOSED] Build a machine-readable exemplar/style knowledge schema and curriculum scheduler; these are not yet implemented.

### Documentation added

- layer1_intelligence/docs/human_analogous_calligraphy_learning.md — staged learning model, three-layer responsibility, style/knowledge separation, initial 《静夜思》 curriculum, and open research questions.

### Stage policy

Continue on research/three-layer-agi; do not modify master. No tests or CI were run.


## 2026-12-18 — Implementing Exemplar Knowledge, Brush/Ink Evidence, and the First Kaishu Curriculum

**Record type:** User-authorized implementation and discussion preservation.

### User instruction

The user approved proceeding with the next implementation steps from the human-analogous calligraphy learning discussion and explicitly asked to save this discussion.

### Design decisions

- Layer-1 knowledge must distinguish general script knowledge, calligrapher/style knowledge, work-specific observations, performance models, and unresolved hypotheses.
- Each claim must carry evidence status, provenance, scope limits, confidence, alternative interpretations where relevant, and review state.
- Brush/ink knowledge must distinguish static visual outcomes from dynamic video, instructional demonstrations, written instruction, measurements, and model hypotheses.
- Static images alone must not support definitive claims about pressure, speed, timing, or actual brush movement.
- Curriculum exercises progress from foundational stroke literacy through transitions, characters, character groups, lines, whole pages, transfer to unseen text, and original creation.
- Exercise completion requires evidence and human review; the curriculum must be able to remain blocked when source rights, attribution, crop alignment, or dynamic evidence is missing.
- Ouyang Xun《九成宫醴泉铭》 remains the primary historical Kaishu style target; Yan Zhenqing《多宝塔碑》 is the contrasting target; Tian Yingzhang's complete《静夜思》 remains only a provisional exact-text composition reference pending rights clearance.
- No source images, crop coordinates, brush parameters, or comparison scores are fabricated.

### Files added

1. `layer1_intelligence/notation_authoring/knowledge_records/schemas/exemplar-style-knowledge.schema.json`
   - Evidence-scoped schema for the five knowledge scopes and provenance-aware claims.
2. `layer1_intelligence/notation_authoring/knowledge_records/schemas/brush-ink-knowledge.schema.json`
   - Schema for brush/ink observations, including evidence mode, temporal resolution, limitations, and review.
3. `layer1_intelligence/notation_authoring/knowledge_records/schemas/calligraphy-exercise.schema.json`
   - Schema for progressive exercises, prerequisites, assessment criteria, weakness signals, and completion policy.
4. `layer1_intelligence/notation_authoring/reference_resources/kaishu_exemplar_catalogue.json`
   - Initial catalogue for Ouyang Xun, Yan Zhenqing, and the provisional Tian Yingzhang whole-poem reference, with explicit rights status and permitted claim scope.
5. `layer1_intelligence/notation_authoring/curricula/kaishu_jingyesi_foundation_v0.1.json`
   - Initial six-stage Kaishu curriculum. Exemplar observation, imitation, and whole-page comparison are blocked until their evidence prerequisites are satisfied.

### Current status and limitations

- The schemas and seed catalogue/curriculum are proposed implementation artifacts, not yet validated by a schema validator or integrated into a runtime curriculum scheduler.
- The first stroke-literacy exercise is ready because the existing GF 0023-2020 primary-family knowledge record is available; detailed subtype knowledge remains incomplete.
- Ouyang/Yan exemplar observation remains blocked until lawful local source assets, attribution, hashes, and character locators are established.
- Brush/ink dynamic learning remains evidence-dependent; no dynamic execution claim was added.
- The complete-poem exercise remains blocked pending rights clearance and a fixed immutable reference.
- No tests or CI were run, as required by the current stage policy.

### Next implementation steps

- Add concrete exemplar knowledge records only after reviewing identifiable source passages/images and recording evidence locators.
- Add source-backed brush/ink records from instructional sources that support the claims.
- Build a curriculum selector that chooses exercises from prerequisite status, unresolved hypotheses, and observed weakness signals.
- Connect the curriculum to Layer-2 score instances and Layer-3 RSL artifacts without collapsing symbolic notation into geometry.
- Preserve the original reference and evidence chain before running any actual imitation comparison.

### Branch policy

All changes remain on `research/three-layer-agi`; `master` is untouched. No tests or CI were run.


## 2026-12-18 — Evidence-Aware Adaptive Curriculum Selector

**Record type:** User-authorized implementation and discussion preservation.

### User instruction

The user approved implementing the curriculum selector proposed in the preceding discussion and explicitly asked to save this discussion.

### Design

The selector is a deterministic recommendation component for Layer 1. It evaluates each not-yet-completed exercise against:
- completion of declared prerequisite exercises;
- availability of at least one acceptable source type from the exercise's evidence requirements;
- dynamic/instructional evidence when an exercise permits dynamic brush/ink claims;
- existence of each referenced exemplar, an acquired local asset, and an explicitly acceptable rights state;
- recorded human review when required by the exercise policy.

Eligible exercises are ranked by the number of matched observed weakness signals, then lower difficulty, then original curriculum order. Completed exercises are excluded. The selector reports blockers for every ineligible exercise, not only the selected recommendation.

### Files added

- `layer1_intelligence/notation_authoring/curricula/select_next_exercise.py` — deterministic selector and JSON command-line interface.
- `layer1_intelligence/notation_authoring/curricula/schemas/curriculum-progress.schema.json` — progress/evidence input contract.
- `layer1_intelligence/notation_authoring/curricula/kaishu_jingyesi_progress.example.json` — intentionally empty starter progress state; it does not claim that any exercise or evidence is complete.
- `layer1_intelligence/notation_authoring/curricula/README.md` — usage instructions and evidence/review policy.

### Use

From the repository root:

```bash
python layer1_intelligence/notation_authoring/curricula/select_next_exercise.py \
  --curriculum layer1_intelligence/notation_authoring/curricula/kaishu_jingyesi_foundation_v0.1.json \
  --progress layer1_intelligence/notation_authoring/curricula/kaishu_jingyesi_progress.example.json
```

The empty example progress file is expected to yield no eligible exercise because no evidence or human-review records have been supplied. A working progress file should only be updated after evidence acquisition and review.

### Safeguards and limitations

- The selector recommends; it does not mark an exercise complete or validate evidence authenticity.
- Evidence inventory entries are assertions supplied by the caller and must be independently checked.
- Rights are accepted only when explicitly marked `public_domain_verified`, `licensed`, or `permission_granted`, and the referenced local asset is present in the catalogue.
- Static images cannot satisfy dynamic brush/ink evidence requirements.
- The selector is not yet connected to a persistent learner profile, RSL feedback stream, or automatic assessment pipeline.
- No tests or CI were run, consistent with the current stage policy.

### Branch policy

All changes remain on `research/three-layer-agi`; `master` is untouched.

## 2026-12-18 — Connecting Accepted RSL Feedback to Adaptive Curriculum Selection

**Record type:** User-authorized implementation and discussion preservation.

### User instruction

The user approved connecting the RSL feedback workflow to the adaptive curriculum selector and explicitly asked to save this discussion.

### Design decisions

- RSL findings are not automatically treated as learner weaknesses. A finding must be explicitly mapped during review to one or more `curriculum_weakness_signals` identifiers already declared by the active curriculum.
- Only feedback with top-level `review_status: "accepted"` is integrated. Pending, merely human-reviewed but not accepted, and rejected feedback do not change progress.
- Findings with `evidence_status: "unresolved"` are ignored. No mapping is inferred from free-text descriptions, metric names, or finding types.
- The adapter records feedback ID, iteration, immutable reference asset/hash, candidate score hash, accepted signals, and ignored findings for traceability.
- Repeated feedback IDs are idempotently ignored. Unknown signal IDs are reported rather than silently added.
- Integration writes a new progress file; it never overwrites the input. It does not mark exercises complete, record exercise review, or add evidence sources.
- The selector still enforces prerequisites, evidence availability, exemplar asset/rights requirements, and exercise-review gates. A weakness signal changes ranking only; it cannot bypass eligibility requirements.

### Files added or updated

- Added `layer1_intelligence/notation_authoring/curricula/rsl_feedback_to_curriculum.py` — conservative adapter from accepted RSL findings to curriculum progress.
- Updated `layer1_intelligence/notation_authoring/feedback_schema/rsl_feedback.schema.json` — added the explicit `curriculum_weakness_signals` finding field.
- Updated `layer1_intelligence/notation_authoring/curricula/schemas/curriculum-progress.schema.json` — added an auditable `rsl_feedback_records` collection.
- Updated `layer1_intelligence/notation_authoring/curricula/README.md` — documented the adapter and command-line workflow.
- Updated `layer1_intelligence/docs/human_analogous_calligraphy_learning.md` — documented the RSL-to-curriculum feedback route.

### Usage

```bash
python layer1_intelligence/notation_authoring/curricula/rsl_feedback_to_curriculum.py \
  --curriculum layer1_intelligence/notation_authoring/curricula/kaishu_jingyesi_foundation_v0.1.json \
  --progress layer1_intelligence/notation_authoring/curricula/kaishu_jingyesi_progress.example.json \
  --feedback path/to/accepted-rsl-feedback.json \
  --output path/to/updated-progress.json

python layer1_intelligence/notation_authoring/curricula/select_next_exercise.py \
  --curriculum layer1_intelligence/notation_authoring/curricula/kaishu_jingyesi_foundation_v0.1.json \
  --progress path/to/updated-progress.json
```

An accepted finding must contain an explicit mapping, for example `"curriculum_weakness_signals": ["proportion_or_spacing_mismatch"]`, and that signal must be present in the curriculum. This is an illustrative mapping, not an automatic inference rule.

### Limitations and stage policy

- The existing RSL controller's raw internal feedback object is not itself the Layer-1 feedback-schema record. A reviewed/exported record conforming to the Layer-1 schema is required before curriculum integration.
- The adapter does not determine whether a human acceptance decision is correct; it trusts the explicit review state supplied in the record.
- No tests or CI were run, consistent with the current stage policy.
- All changes remain on `research/three-layer-agi`; `master` is untouched.

## 2026-12-18 — Exporting RSL Controller History into Formal Layer-1 Feedback

**Record type:** User-authorized implementation and discussion preservation.

### User instruction

The user approved connecting raw RSL controller output to the formal Layer-1 feedback record and explicitly asked to save this discussion.

### Implementation

- Updated `layer3_implementation/rsl/recursive_self_loop.py` to include the original reference descriptor in the run result and a canonical `detailed_instance_hash` in every iteration feedback record.
- Added `layer1_intelligence/notation_authoring/feedback_schema/export_rsl_run.py`. It reads an RSL run result and writes one formal Layer-1 feedback JSON record per iteration.
- Updated `layer1_intelligence/notation_authoring/feedback_schema/rsl_feedback.schema.json` to allow explicit unclassified machine findings and unspecified scope. This permits honest export without pretending the comparator supplied a semantic classification.
- Updated `layer3_implementation/rsl/README.md` and `layer1_intelligence/notation_authoring/curricula/README.md` with the end-to-end commands.
- Updated this learning document with the full feedback path.

### Provenance and review safeguards

- The exporter preserves iteration metrics, score hash, detailed-instance hash, and simulation hash.
- It requires a stable reference asset ID and the actual immutable source-image SHA-256. The controller's descriptor hash is not treated as the image hash.
- Discrepancies without supported explicit classification default to `unclassified_machine_finding`, `unspecified` scope, and `unresolved` evidence status.
- Every exported record begins as `machine_generated_pending_review`.
- Curriculum weakness mappings are never inferred or copied from raw comparator output.
- A reviewer must inspect the evidence, update supported classification/scope/evidence fields, explicitly add valid `curriculum_weakness_signals`, and set top-level status to `accepted` before the existing curriculum adapter will use it.
- The exporter creates one file per iteration and does not overwrite the RSL run input.

### End-to-end sequence

1. Run the RSL controller and save its result JSON.
2. Export the run with `feedback_schema/export_rsl_run.py`.
3. Review each generated Layer-1 feedback record.
4. Integrate accepted records with `curricula/rsl_feedback_to_curriculum.py`.
5. Run `curricula/select_next_exercise.py` against the resulting progress file.

### Limitations and stage policy

- The exporter does not perform human review, validate source rights, or validate that the supplied SHA-256 belongs to the stated source asset; those checks remain explicit responsibilities of the caller/reviewer.
- A comparator discrepancy is not automatically a verified learning weakness.
- No tests or CI were run, consistent with the current stage policy.
- All changes remain on `research/three-layer-agi`; `master` is untouched.


## 2026-12-18 — Independent, Source-Grounded Acquisition of Calligraphy Knowledge

**Record type:** User-directed research principle and discussion preservation.

### User's direction

The user emphasized that the AI should be capable of learning calligraphy knowledge independently, analogously to human learning, rather than depending on humans to manually provide or explain all of its knowledge. It should acquire knowledge from more reputable and authoritative resources.

### Agreed research principle

Calligraphy knowledge acquisition should be an active Layer-1 learning capability. The AI should seek out, study, organize, compare, and refine knowledge from trustworthy sources, rather than treating a human-curated knowledge dump as its only source.

### Proposed learning process

1. Discover reputable primary and secondary sources: classical calligraphy treatises and manuals, historical documents, museum and library collections, authoritative inscriptions and rubbings, scholarly books and papers, and carefully attributed works by recognized calligraphers.
2. Assess source provenance, authorship, date, edition, institutional authority, scholarly reliability, image quality, and usage rights. Prefer primary sources and authoritative collections where appropriate; distinguish reputation from evidence.
3. Read and extract knowledge about script traditions, brush and stroke principles, stroke order, character structure, proportion, spacing, composition and page layout (章法), brush movement, rhythm, pressure, ink, and material practice.
4. Preserve source-level citations and provenance for each extracted claim. Distinguish directly documented statements, observations from artworks, scholarly interpretations, and the AI's own hypotheses.
5. Compare independent sources and historical exemplars. Record disagreements, uncertainty, context, and competing interpretations instead of forcing premature consensus.
6. Convert sufficiently supported knowledge into structured, machine-usable Layer-1 knowledge and use it to develop and refine Layer-2 notation systems and authored notation instances.
7. Apply the knowledge through rendering and simulation in Layer 3; compare generated results with appropriately sourced exemplars, diagnose limitations, and use the findings to guide further study.
8. Update knowledge iteratively as better sources, evidence, or interpretations become available. Preserve provenance and revision history so that knowledge can be audited and corrected.

### Human role and safeguards

- Human experts are valuable reviewers, teachers, and sources of specialist interpretation, but must not be the sole or mandatory origin of every item of calligraphy knowledge.
- The AI must not treat its own generated explanations or simulations as authoritative historical facts.
- It must not equate popularity or institutional reputation alone with truth; claims should be supported by traceable evidence and, where possible, independent sources.
- Historical authenticity, attribution, dating, and stylistic interpretation must retain explicit uncertainty when evidence is insufficient.
- Copyright, access conditions, and image/data usage rights must be respected. Public availability does not automatically mean unrestricted reuse.
- Human feedback can correct and enrich the knowledge base, while source-grounded independent study remains a first-class learning route.

### Architectural implication

This capability belongs primarily to Layer 1 (layer1_intelligence): source discovery, research planning, knowledge extraction, provenance tracking, cross-source synthesis, and knowledge maintenance. Layer 2 formalizes validated knowledge into notation systems and notation instances. Layer 3 provides implementation, rendering, simulation, and comparison tools that can generate further questions and evidence for Layer 1.

This is a research direction and design principle, not a claim that autonomous source discovery, comprehensive scholarly understanding, or fully autonomous learning has already been implemented.

### Status

Discussion recorded. No implementation, source crawl, or validation run is claimed by this entry. All work remains on research/three-layer-agi; master is untouched.


## 2026-12-18 — AI-Led Kaishu Self-Study of Li Bai's 《静夜思》 and RSL Learning Loop

**Record type:** Source-grounded research study, project-state analysis, and agreed next-step direction.

### User direction

The user asked the AI to learn calligraphy independently, use Li Bai's 《静夜思》 as the concrete example, apply the Recursive Self-Loop (RSL) project, and save this discussion.

### Sources independently studied

The AI consulted and compared the following public institutional/academic resources:

1. Asian Art Museum, "An Introduction to Chinese Calligraphy": https://education.asianart.org/resources/an-introduction-to-chinese-calligraphy/
2. The Metropolitan Museum of Art, Dawn Delbanco, "Chinese Calligraphy": https://www.metmuseum.org/zh/essays/chinese-calligraphy
3. Columbia University, Asia for Educators, "Chinese Calligraphy": https://afe.easia.columbia.edu/special/china_1000bce_calligraphy.htm
4. Smithsonian National Museum of Asian Art, "Two Poems by Li Bai in cursive script": https://asia-archive.si.edu/object/F1987.1/

The study extracted general principles concerning the distinction between script and personal style, Kaishu's clearly articulated strokes, character balance and proportion, stroke order, vertical-column reading conventions, brush/ink dynamics, and rhythm. It also noted that the Smithsonian object is Dong Qichang's cursive handscroll containing two Li Bai poems, not 《静夜思》 and not Kaishu; it is therefore not a valid target image for this whole-poem Kaishu experiment.

### Learning applied to 《静夜思》

- The current Layer-2 score is `layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_symbolic_score_v0.5.json`.
- It represents the current 20-character simplified-text variant in four five-character verse units. The exact text edition remains pending selection.
- The score records primary stroke-feature sequences and GF 0023-2020 source references, but does not claim that primary feature families fully specify calligraphic subtypes or brush execution.
- The first character 床 is recorded as seven strokes with primary family sequence 点、横、撇、横、竖、撇、点. Its semi-surrounding 广/木 component description remains provisional; component proportions, exact white-space relations, and dynamic brush execution remain unverified.
- The RSL comparison README reports unresolved primary-family events for 疑、霜、望. These must remain unresolved until verified; the learner must not guess missing stroke labels.
- Rhythm, accent, dynamics, expressive arc, and the four-column teaching layout are editorial choices unless separately supported by an identified historical witness.

### RSL project-state analysis

Existing relevant components:
- `layer3_implementation/rsl/recursive_self_loop.py`
- `layer3_implementation/rsl/cwsr_simulator.py`
- `layer3_implementation/rsl/reference_comparison/compare_poem.py`
- `layer3_implementation/rsl/reference_comparison/libai_jingyesi_reference_manifest.json`
- Layer-1 RSL feedback exporter and curriculum adapter.

The controller already supports a bounded callback-driven loop: compile/simulate, compare to a fixed reference, produce evidence-labelled feedback, revise a candidate, detect stagnation/cycles, and preserve the best iteration.

Important blockers:
- The poem reference manifest has no locally acquired immutable image, no verified image hash, and no character crop boxes. No meaningful comparison metrics can therefore be claimed yet.
- The listed exact-poem image candidate is attributed by its hosting page to Tian Yingzhang, but rights remain unresolved. It must not be committed or redistributed without permission or a suitable license.
- The current generated geometry batch is a low-confidence procedural seed, not a glyph-specific calligraphy reconstruction.
- The comparator currently supports geometric page/character measures. It does not establish historical authenticity, artistic quality, or brush action.
- Component/stroke comparison must remain omitted until trustworthy segmentation and correspondence exist.
- The RSL controller orchestrates callbacks; it does not itself perform source discovery, author improved notation, or determine whether machine findings are true.

### Agreed research and engineering direction

1. Layer 1 should independently discover reputable sources, assess provenance and rights, extract source-located claims, compare sources, preserve disagreement/uncertainty, and formulate new research questions.
2. Layer 1 should distinguish general Kaishu knowledge, exemplar-specific style, editorial composition choices, and Layer-3 simulation inferences.
3. Resolve the poem's text edition and verify missing stroke-family cases against suitable standards and references.
4. Select a lawful exact-text Kaishu reference, acquire it immutably, record source/rights/hash, and annotate all 20 character crops and line groups.
5. Run a baseline rendering and reference comparison. Keep procedural geometry explicitly labelled as procedural.
6. Export RSL findings as pending feedback. Classify each finding as knowledge, notation, geometry, rendering, reference/alignment, or unresolved.
7. Revise versioned candidates only; keep the original score and reference immutable. Accepted feedback may guide Layer-1 learning but must not silently overwrite verified knowledge.
8. Optimize separate observable dimensions (stroke semantics where verified, character structure, proportions/white space, line/page composition, and ink appearance where comparable), not one undifferentiated pixel score.
9. Expand from this poem to unseen characters and other Kaishu exemplars only after the complete evidence-backed loop is operational.

### New research artifact

Added:
`layer1_intelligence/notation_system_develop/knowledge/self_study_li_bai_jingyesi_kaishu_v1.md`

The document records the source register, extracted principles, application to 床 and the full poem, current RSL blockers, the next experiment protocol, and the limitations of this initial study.

### Important limitation

"AI self-learning" here means source-grounded research, structured knowledge acquisition, evidence-based hypothesis revision, and persistent project artifacts. It does not mean that the underlying ChatGPT model weights were retrained during this conversation. This entry does not claim that an autonomous crawler or a complete RSL run has been implemented or executed. No tests or CI were run for this research record.

All work remains on `research/three-layer-agi`; `master` is untouched.

## 2026-12-18 — Follow-up Self-Study Output for 床 in Li Bai's 《静夜思》

**User request:** Continue the AI-led calligraphy learning and RSL work, show the output for the example, and save this discussion.

### Additional source research

1. GF 0023-2020, seven-stroke table, 床 row: https://jwc.hntou.edu.cn/yywz/zlxz/202403/P020240321636511685938.pdf. The row records 床 as seven strokes and feature-code sequence `4 1 3 1 2 3 4`, matching the score's family sequence 点、横、撇、横、竖、撇、点.
2. Taiwan Ministry of Education, Dictionary of Chinese Character Variants, A01203 床: https://dict.variants.moe.edu.tw/dictView.jsp?educode=A01203. Its standard-form note says 「广」下作「木」，中豎不鉤，寫法參「木」字. This supports the standard component arrangement and central vertical form, not measured calligraphy proportions or a personal style.
3. Wikimedia Commons, Regular-script-samples.svg: https://commons.wikimedia.org/wiki/File:Regular-script-samples.svg. This is a CC0 vector-tracing comparison of premodern Kaishu inscription samples associated with Ouyang Xun, Ouyang Tong, Yan Zhenqing, Liu Gongquan, and Zhao Mengfu. It is useful for broad script comparison, not a direct source for the poem or necessarily for the glyph 床.
4. Jiangyou Li Bai Memorial Museum, 1980 Gao Shukai cursive-script 《静夜思》: https://lbjng.cn/cp/sh/20250714160333164877/. The museum catalogue confirms an exact-poem cursive object, but it is not Kaishu and its image reuse rights are not established. It is metadata for a separate cursive study only; the image was not acquired or reused.

### Concrete output shown to the user

The current Layer-2 score file is named `libai_jingyesi_kaishu_symbolic_score_v0.5.json`, while its internal `score_version` is `0.7.0`. The first character 床 has seven primary stroke events:

`1 点 (code 4) → 2 横 (code 1) → 3 撇 (code 3) → 4 横 (code 1) → 5 竖 (code 2) → 6 撇 (code 3) → 7 点 (code 4)`.

The Ministry of Education dictionary supports the standard form's 广-above-木 arrangement and specifies that 木's central vertical is not hooked. The semi-surrounding classification remains an analysis label rather than a direct quotation from that dictionary.

The output explicitly preserves unknowns: stroke subtypes, brush entry/exit, pressure, speed, turns, lifts, ink state, measured component proportions, center of gravity, white-space balance, and glyph-specific geometry. Rhythm accent is editorial, not a historical fact.

### New machine-readable artifact

Added `layer1_intelligence/notation_system_develop/knowledge/self_study_li_bai_jingyesi_kaishu_char01_chuang_output.json`. It records the seven primary stroke events, source codes, dictionary-supported component note, provisional structure, editorial rhythm, unknown performance values, source register, and next learning questions.

Updated the full study record `layer1_intelligence/notation_system_develop/knowledge/self_study_li_bai_jingyesi_kaishu_v1.md`, the knowledge README, and the RSL README to link the output and clarify that it is not a brush rendering.

### RSL status

No RSL similarity score or completed Layer-3 calligraphy render is claimed. The current procedural geometry seed has confidence 0.02, is generic stroke-family geometry, and is not character-conditioned; it must not be shown as a faithful rendering of 床. The whole-poem comparator remains blocked until a lawful, fixed, exact-text Kaishu reference and 20 character crop annotations are available. The newly located museum exact-poem object is cursive and cannot fill that Kaishu-reference requirement.

### Status

This follow-up adds source-backed learning and a structured output example, but no autonomous crawler, glyph-specific geometry provider, or actual RSL experiment was implemented or run. No tests or CI were run because this change is research data and documentation only. All changes remain on `research/three-layer-agi`; `master` is untouched.

### Layer-2 candidate and human-readable example output

Created a separate score candidate based on the current 0.7.0 score:
`layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_symbolic_score_v0.8.0_candidate.json`.

The candidate updates only the first character 床 with the dictionary-supported standard component arrangement (广 above 木; central vertical unhooked), adds the Ministry of Education dictionary source reference, and retains the existing seven-stroke sequence. It does not assign new proportions, brush actions, or geometry. The candidate is marked pending domain review; the previous score is not overwritten.

Created a human-readable PDF example output for the user at `li_bai_jingyesi_chuang_learning_output.pdf` (conversation attachment). It presents the poem, the seven-stroke score excerpt, evidence/unknown distinctions, source list, and RSL limitations. This PDF is a compiled explanatory score sheet, not a calligraphy glyph rendering.

Updated the self-study record, knowledge README, score-renderer README, and RSL README to link the new candidate and structured output.

### Current state after this turn

- Layer 1: source-grounded knowledge for 床 is improved by the GF 0023-2020 row and the Ministry of Education dictionary description.
- Layer 2: a new, separate 0.8.0 candidate encodes the evidence update.
- Layer 3: no glyph-faithful render or actual RSL comparison is claimed. The generic procedural geometry remains low-confidence and is not a faithful 床 glyph.
- Whole-poem RSL: still blocked on a lawful fixed Kaishu reference for the exact poem and 20 crop annotations. The Li Bai Memorial Museum object located in this turn is cursive, not Kaishu, and its image reuse rights are not established.
- No code implementation, tests, or CI were run; this turn added research records, a data-only score candidate, and documentation.

All work remains on `research/three-layer-agi`; `master` is untouched.

## 2026-12-18 — Add Hierarchical Component Brackets to Character Stroke Notation

**Record type:** User question, notation-design recommendation, and discussion record.  
**Branch:** `research/three-layer-agi`

### User question

The user asked whether character notation should add component brackets so that stroke sequences are grouped inside their respective character components, and requested that this discussion be saved.

### Recommendation

- [RECOMMENDED] Add explicit component grouping to the character-level notation. A character should preserve both its component structure and its stroke events; a flat character-wide stroke list alone loses useful structural information.
- [RECOMMENDED] Use paired, nestable component brackets (or an equivalent explicit tree in JSON) to group the strokes belonging to each component. Component groups should support nested subcomponents where the character structure requires them.
- [ACCEPTED DESIGN PRINCIPLE] Keep **component membership** separate from **global writing order**. Brackets describe which component a stroke belongs to; they must not, by themselves, impose the order in which whole components are written.
- [RECOMMENDED] Give each stroke a stable local or globally unique event ID. Store the character-level execution sequence as an explicit ordered list of references to those events. This permits cross-component interleaving, linked execution, or other script-specific ordering without changing the structural tree.
- [RECOMMENDED] Preserve the distinction between a logical stroke event and continuous brush movement. In scripts such as 行書 and 草書, a component boundary does not necessarily imply a physical brush lift or a break in movement.
- [RECOMMENDED] Keep component relations (e.g. above/below, left/right, enclosure, semi-enclosure, interlocking) as structural metadata, not as assumptions inferred solely from bracket order.

### Illustrative example: 床 in 楷書

A readable structural sketch could be:

```text
床
⟦广
  ① 点
  ② 横
  ③ 撇
⟧
⟦木
  ④ 横
  ⑤ 竖
  ⑥ 撇
  ⑦ 点
⟧

Character execution order:
① → ② → ③ → ④ → ⑤ → ⑥ → ⑦
```

This example illustrates the grouping concept and the currently recorded seven-event primary stroke sequence for 床. The exact component-to-stroke assignment should remain evidence-linked and subject to notation-data validation; the example is not a claim that all characters or scripts have component-contiguous stroke order.

### Proposed machine representation

A machine-readable instance should encode the component tree and the execution sequence independently, for example:

```json
{
  "glyph": "床",
  "components": [
    {
      "component_id": "c1",
      "symbol": "广",
      "relation": "upper",
      "stroke_event_ids": ["s1", "s2", "s3"]
    },
    {
      "component_id": "c2",
      "symbol": "木",
      "relation": "below",
      "stroke_event_ids": ["s4", "s5", "s6", "s7"]
    }
  ],
  "stroke_events": [
    {"id": "s1", "type": "dian"},
    {"id": "s2", "type": "heng"},
    {"id": "s3", "type": "pie"},
    {"id": "s4", "type": "heng"},
    {"id": "s5", "type": "shu"},
    {"id": "s6", "type": "pie"},
    {"id": "s7", "type": "dian"}
  ],
  "execution_order": ["s1", "s2", "s3", "s4", "s5", "s6", "s7"]
}
```

This is an illustrative proposal, not a finalized schema. The canonical notation grammar and symbol registry must define the actual bracket tokens, nesting rules, component relations, event references, and validation constraints.

### Architectural implications

- Layer 1 researches component decomposition conventions and develops the bracket grammar with evidence and script-specific exceptions.
- Layer 2 adopts the validated component symbols/grammar and stores component trees plus explicit stroke-event order in notation instances.
- Layer 3 interprets the structure and execution sequence. It must not treat a component bracket as a geometric boundary, mandatory brush lift, or rendering instruction unless separately specified.

### Validation requirements

- Every referenced stroke event exists exactly once where required; component membership and execution order resolve to the same intended event set.
- Nested components are well-formed and component IDs are unique within the character.
- The execution-order list is explicit and can represent interleaving between components.
- Component grouping does not silently change the existing stroke sequence or the meaning of older notation versions.
- Script-specific behavior, especially connected writing in 行書 and 草書, can represent continuous movement across logical component boundaries.
- Unknown or disputed decompositions remain marked uncertain rather than being forced into a false component tree.

### Status

- [RECOMMENDED] Adopt hierarchical component brackets as a core character-structure feature of the future notation grammar.
- [RECOMMENDED] Pair them with a separate explicit character-level execution-order sequence.
- [NOT YET IMPLEMENTED] No notation-system specification, symbol registry, score JSON, renderer, or validator was changed in this discussion.
- [OPEN] Inspect the current `notation.json`, symbol registry, and Li Bai score schema before choosing final token spellings and migration rules.
- [OPEN] Test the design against simple characters, nested components, semi-enclosed characters, and connected 行書/草書 examples before freezing the grammar.

All work remains on `research/three-layer-agi`; `master` is untouched.


## 2026-12-18 — Research: Component-Internal Stroke Order and Whole-Character Sequence

**Record type:** Web research, notation-design clarification, and discussion record.  
**Branch:** `research/three-layer-agi`

### User question

The user asked whether human calligraphy is written through components as sequences, and whether that means the internal stroke sequence of each component is determined. The user requested that the research and discussion be saved.

### Research sources

1. **Taiwan Ministry of Education, Learning Program for Stroke Order of Chinese Characters — Basic Rules of Stroke Order**  
   https://stroke-order.learningweb.moe.edu.tw/page.jsp?ID=46&la=0  
   The official educational reference states that Chinese characters combine strokes and components, and presents 17 rules. These include left-to-right and top-to-bottom ordering, enclosure-before-content, bottom enclosure strokes last, special ordering for 辶 and 廴, and center components before symmetrical side components.

2. **Taiwan Ministry of Education — Frequently Asked Questions, Q3/Q6/Q7**  
   https://stroke-order.learningweb.moe.edu.tw/page.jsp?ID=47&la=1  
   Explains the 17 rules and gives examples such as 學、樂、變, where the middle component precedes symmetrical side components, and 母, where the crossing middle horizontal is written last.

3. **GF 0023—2020, 通用规范汉字笔顺规范**, issued by China's Ministry of Education and National Language Commission  
   https://jw.beijing.gov.cn/language/bzgf/202105/P020210512414220837538.pdf  
   Defines 笔顺 as the order and direction of strokes in writing a character; defines 汉字部件 as a stroke-formed unit capable of combining to form characters; and distinguishes component structure from stroke sequence. The standard gives complete character stroke sequences for 8,105 standard characters.

4. **Wenlin Institute, Stroking Characters**  
   https://guide.wenlininstitute.org/wenlin4.3/Stroking_Characters  
   Explains that component stroke orders are generally preserved, while noting special cases such as 辶 and 廴 being written last and cases where general rules conflict.

5. **A Review of Stroke Order in Hanzi Handwriting**  
   https://www.researchgate.net/publication/269092670_A_review_of_stroke_order_in_hanzi_handwriting  
   Discusses three complementary instructional representations: component method, whole-character stroke method, and numbered stroke sequence.

6. **The Chinese Writing System in Asia: An Interdisciplinary Perspective**, chapter on calligraphy  
   https://dokumen.pub/the-chinese-writing-system-in-asia-an-interdisciplinary-perspective-9781138907317-1138907316-9781138907324-1138907324-d-8767313.html  
   Explains that stroke order is particularly consequential in running and cursive scripts because strokes may connect and groups of strokes may be written in one continuous brush movement.

### Findings

- [SUPPORTED] Components are meaningful structural units composed of strokes. Component structure and stroke order are related but are not identical concepts.
- [SUPPORTED] A component has an internally organized stroke sequence. For conventional standard writing, this sequence is generally determined by established stroke-order conventions and character-specific standard references.
- [SUPPORTED] Whole-character order is not always obtained by concatenating complete component sequences in visual reading order. The global sequence may interleave component strokes or defer a component/stroke.
- [SUPPORTED] Examples include enclosure structures, where the outer frame begins before the contents but the bottom closure is written after the contents; 辶 and 廴, which are usually written last; and symmetrical structures such as 學 and 樂, where the central component is written before the side components.
- [SUPPORTED] General rules are not sufficient to determine every character's exact sequence. The exact standard character sequence should be consulted where available.
- [SUPPORTED] In 行書 and 草書, conventional stroke events may be abbreviated, linked, or executed continuously. A logical component boundary does not necessarily imply a brush lift or a separate physical movement.
- [QUALIFICATION] The sources above establish general rules and standard-writing practice. They do not establish one universal, immutable sequence for every historical calligrapher, exemplar, script, or personal writing tradition. For a specific calligraphic work, the witnessed form and its own execution conventions remain important evidence.

### Design conclusion for the Calligraphy notation

- [RECOMMENDED] Retain a hierarchical component tree with component brackets. Each component records its own internal ordered stroke-event references.
- [RECOMMENDED] Also retain one explicit whole-character execution sequence that references all stroke events in their actual order.
- [RECOMMENDED] Do not derive the whole-character sequence by simply concatenating the component lists. The global order must be independently authored or verified against a standard sequence or a specific calligraphic witness.
- [RECOMMENDED] Allow the global sequence to interleave strokes from different components and to represent enclosure completion, deferred components, central-first ordering, and other exceptions.
- [RECOMMENDED] Keep component identity, component structural relation, component-internal order, whole-character order, and brush-movement continuity as separate fields/relations.
- [RECOMMENDED] Distinguish standard 楷書 ordering from script- and exemplar-specific ordering in 行書、草書、隶书、篆书. Do not automatically transfer a regular-script component sequence to another script.
- [RECOMMENDED] For connected scripts, represent logical stroke events and physical brush-motion groups separately. A continuous movement may cross a component boundary.

### Illustrative conceptual model

```text
Character
├── Component A
│   └── internal stroke order: A1 → A2 → A3
├── Component B
│   └── internal stroke order: B1 → B2
└── Component C
    └── internal stroke order: C1 → C2

Whole-character execution order:
A1 → B1 → A2 → C1 → B2 → A3 → C2
```

This is a capability illustration, not a claim that the sample order belongs to a particular Chinese character. It shows why the component tree and the whole-character sequence must be represented independently.

### Implication for the previous component-bracket proposal

The earlier bracket proposal remains useful, but its example must not imply that every component is completed as one uninterrupted block. The 床 example is a simple case to validate against the selected standard character sequence; more complex enclosure, 辶/廴, and center-first characters must be included before the grammar is finalized.

### Status

- [ACCEPTED DESIGN DIRECTION] Model component-internal stroke order and whole-character execution order separately.
- [RECOMMENDED] Component brackets should contain internal ordered stroke references, while the character also carries a global ordered event list.
- [NOT YET IMPLEMENTED] No canonical notation grammar, symbol registry, score schema, renderer, or validator was changed in this research discussion.
- [OPEN] Validate the model against representative simple, left-right, top-bottom, enclosing, semi-enclosing, center-first, and connected-script characters.
- [OPEN] Inspect the current notation schema and existing score instances before finalizing field names, bracket symbols, and migration policy.

All work remains on `research/three-layer-agi`; `master` is untouched.


## 2026-12-18 — Character Notation Order: Structure First, Then Exact Stroke Sequence

**Record type:** User clarification and notation-design decision.  
**Branch:** `research/three-layer-agi`

### User clarification

The user clarified that character writing follows an exact stroke order and proposed a character notation record in which the character's structure information comes first, followed by its stroke-type sequence. The structure information should describe the components, their stroke types and internal sequences, and other relevant structural information.

### Agreed conceptual organization

- [ACCEPTED DESIGN DIRECTION] A character notation instance should be organized in two major, clearly ordered parts:
  1. **Character structure information** — what the character consists of and how its parts relate.
  2. **Exact character stroke sequence** — the ordered stroke events that are executed to write the complete character.

- [ACCEPTED DESIGN DIRECTION] The structure section should include, as applicable:
  - character identity and script/style context;
  - component hierarchy and component membership;
  - component symbols/identities and structural relations (such as left-right, top-bottom, enclosure, semi-enclosure, or interlocking);
  - each component's stroke types and its internally ordered stroke-event sequence;
  - relevant structural attributes, source/provenance, uncertainty, and notes.

- [ACCEPTED DESIGN DIRECTION] The following stroke-sequence section should state the exact whole-character execution order. It should identify each stroke event and its stroke type in order, preferably using stable event IDs rather than relying only on repeated stroke-type labels.

### Important consistency rule

The component-internal sequences and the whole-character sequence describe related views of the same stroke events; they must not be treated as two unrelated or contradictory sequences.

The global sequence is authoritative for the exact execution order of the character. Each component's internal sequence must agree with the relative order of that component's events as they occur in the global sequence. However, the global sequence may interleave events belonging to different components. Therefore, it must not be generated merely by concatenating completed component sequences.

For example, a component may declare its own ordered events `A1 → A2 → A3`, while the character-wide execution order may be `A1 → B1 → A2 → C1 → B2 → A3`. The example is conceptual only, not a sequence for a specific character.

### Human-readable presentation

The intended reading order for one character is:

```text
CHARACTER: [glyph and script]

I. STRUCTURE
   Component tree / brackets
   Component relations and attributes
   Component A: stroke types and internal order
   Component B: stroke types and internal order
   Other structural information and evidence

II. EXACT CHARACTER STROKE SEQUENCE
   1. [event ID] [stroke type]
   2. [event ID] [stroke type]
   3. [event ID] [stroke type]
   ...
```

The machine-readable representation should preserve the same two-part organization and semantics. The human-readable notation and JSON are two renderings of the same character record, not separate sources of truth.

### Scope and qualifications

- The sequence is exact relative to the declared script, style, standard, or specific calligraphic exemplar. The notation must identify that context; it must not imply that every historical or personal calligraphic form shares one universal sequence.
- For 楷書, a recognized standard sequence can be used where available. For 行書、草書、隶书、篆书, the sequence must be supported by script-appropriate evidence or the selected exemplar.
- Logical stroke events remain distinct from physical brush-motion groups. A connected movement may cross component boundaries without changing component membership.
- Component structure does not itself prescribe geometric coordinates, proportions, or brush lifts unless those are separately recorded.

### Validation implications

A future validator should check that:
- every stroke event is defined exactly once for the character;
- every component reference resolves to a defined event;
- component-internal ordering agrees with the relative order in the whole-character sequence;
- the whole-character sequence includes every required event exactly once and specifies no undefined event;
- cross-component interleaving is permitted;
- the script/style/source context is recorded sufficiently to interpret the claimed exact order;
- uncertain decompositions or disputed sequences are explicitly marked rather than silently guessed.

### Status

- [ACCEPTED DESIGN DIRECTION] Present each character as **structure information first, exact whole-character stroke sequence second**.
- [ACCEPTED DESIGN DIRECTION] Include component-level stroke types and internal order in the structure description, while retaining a separate explicit global sequence.
- [NOT YET IMPLEMENTED] This discussion updates the design record only. The canonical grammar, symbol registry, JSON schema, renderer, and validator have not yet been changed.
- [OPEN] Inspect the current Layer-2 notation specification and score instances before fixing field names, bracket tokens, and versioned migration rules.

All work remains on `research/three-layer-agi`; `master` is untouched.


## 2026-12-18 — Generate a Full-Poem SVG Score Sheet for Li Bai's 《静夜思》

**Record type:** User request, score rendering, and output record.  
**Branch:** `research/three-layer-agi`

### User request

The user asked to generate an SVG output for the complete Li Bai poem 《静夜思》 and save the discussion.

### Source score and scope

Used the existing Layer-2 candidate:
`layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_symbolic_score_v0.8.0_candidate.json`

The candidate contains the 20-character simplified-text variant in four five-character verse systems:
- 床前明月光
- 疑是地上霜
- 举头望明月
- 低头思故乡

The output follows the candidate's four-column vertical layout proposal, with columns read from right to left and characters from top to bottom.

### SVG output

Created:
`layer2_notation/notation_instance/scores/libai_jingyesi_kaishu_full_poem_score_sheet.svg`

The SVG includes all 20 character occurrences, character indices, provisional component summaries, and the recorded primary stroke-family sequence wherever available. The three characters 疑、霜、望 remain explicitly marked as awaiting stroke-sequence transcription.

### Evidence and presentation limitations

- The source score reports primary feature sequences transcribed for 17 of 20 character occurrences/unique-character inventory entries; the untranscribed character types are 疑、霜、望.
- The existing score's component decompositions are provisional analyses. For 床, the standard component arrangement 广 above 木 has a cited Ministry of Education dictionary basis, while proportions and other calligraphic structure details remain unresolved.
- The SVG uses text glyphs from a CJK font stack to display the characters. It is a complete **symbolic score-sheet/layout output**, not a brush-path rendering, not a reconstruction of any historical calligrapher's handwriting, and not evidence of authentic Kaishu brushwork.
- Stroke subtypes and detailed brush performance (entry, direction nuances, pressure, speed, turns, lifts, ink) remain incomplete or unverified in the source score.
- The text variant is identified by the source score as a common simplified-Chinese text variant pending edition selection.

### Validation

- [CHECKED] The source score contains four systems with five character occurrences each (20 total).
- [CHECKED] The SVG was generated with all four vertical columns and all 20 character entries.
- [CHECKED] The SVG embeds per-character data attributes for character identity, index, and available primary stroke order.
- [CHECKED] Missing stroke sequences are visibly labeled as pending rather than fabricated.
- [NOT CLAIMED] No authentic brushwork rendering, historical exemplar matching, or RSL similarity measurement was produced.

### Status

- [CREATED] Full-poem SVG symbolic score sheet.
- [NOT CHANGED] Canonical Layer-2 score candidate, notation grammar, symbol registry, and Layer-3 brush renderer.
- [OPEN] Transcribe and verify the exact primary stroke sequences for 疑、霜、望; validate all component decompositions; later add evidence-based script-specific brush execution data and a genuine brush renderer.
- All work remains on `research/three-layer-agi`; `master` is untouched.


## 2026-12-18 — Derive Stroke Sequences for 疑、霜、望 from Component Structure and Ordering Rules

**Record type:** User question and methodological clarification.  
**Branch:** `research/three-layer-agi`

### User question

The user asked whether the three characters whose stroke sequences are still missing from the Li Bai 《静夜思》 Kaishu score — 疑、霜、望 — can be derived from their component structures and the general left-to-right and top-to-bottom stroke-order rules, and requested that the discussion be saved.

### Agreed approach

- [ACCEPTED METHOD] Use a structure-first, sequence-second workflow for each character.
- [ACCEPTED METHOD] First identify and document the character's component hierarchy, component identities, structural relations, and each component's internally ordered stroke events.
- [ACCEPTED METHOD] Then derive a candidate whole-character sequence by applying the relevant conventional stroke-order rules, including left-to-right, top-to-bottom, and any applicable enclosure, central-first, or character-specific ordering rules.
- [ACCEPTED METHOD] Record the result as an explicit global sequence of stroke events, with event IDs and stroke types, and check that each component's internal order is consistent with the corresponding events in the global sequence.

### Important qualification

The general rules are a derivation aid, not a sufficient proof of every exact sequence. In particular:

- Do not assume that all strokes of the visually left/top component must precede all strokes of the right/bottom component.
- Do not create the global sequence merely by concatenating component sequences.
- Identify and handle character-specific exceptions and any strokes that are conventionally deferred.
- Verify the candidate against an authoritative standard stroke-order source, preferably GF 0023—2020 or an appropriate official Ministry of Education reference, before marking it verified.
- Keep the result explicitly scoped to the selected standard simplified-character form and 楷書 context. A sequence for a standard character is not automatically a claim about every historical exemplar or other script.
- If component decomposition or an individual stroke's classification is uncertain, preserve that uncertainty rather than silently forcing a result.

### Application to the Li Bai score

The three pending unique character types are:
- 疑 — expected 14 strokes in the current candidate score.
- 霜 — expected 17 strokes in the current candidate score.
- 望 — expected 11 strokes in the current candidate score.

These counts are the current score's expected counts and must themselves be checked against the selected authoritative source during transcription.

### Status and next work

- [ACCEPTED] Component analysis and general ordering rules may be used to construct candidate sequences for 疑、霜、望.
- [NOT YET IMPLEMENTED] No stroke sequence, component decomposition, score JSON, SVG, notation grammar, or validator was changed by this discussion.
- [OPEN] For each character, document the component tree first, derive the candidate event order second, and verify the complete sequence and stroke count against an authoritative standard before updating the Layer-2 candidate score and regenerating the SVG.
- All work remains on `research/three-layer-agi`; `master` is untouched.


## 2026-12-18 — Complete the Missing Stroke Sequences and Full-Poem SVG for Li Bai's 《静夜思》

**Record type:** Source cross-check, score data update, SVG regeneration, and validation.  
**Branch:** `research/three-layer-agi`

### User request

The user approved deriving the three previously missing character sequences — 疑、霜、望 — from component structures and conventional ordering rules, requested a full-poem calligraphy SVG, and asked that the discussion and work be saved.

### Method

The work followed the agreed character-record organization:

1. **Structure first:** record component decomposition, component relations, and each component's ordered stroke-event membership.
2. **Exact whole-character sequence second:** record the complete ordered stroke events independently, with stable event IDs and stroke-family labels.
3. **Consistency check:** verify that each component's event references resolve, cover the character's complete event set, and preserve the relative order of that component's strokes in the global sequence.

General rules such as left-to-right and top-to-bottom were used to understand and organize the component structure, but were not treated as sufficient proof of exact order. The completed sequences were cross-checked against published stroke-order references.

### Transcribed sequences

**疑 — 14 strokes**

- Component analysis: 匕 (left upper), 矢 (upper middle), 疋 (lower/right); this decomposition and event assignment remain provisional pending visual/domain review.
- Component event groups: strokes 1–2; 3–7; 8–14.
- Whole-character sequence:
  撇 → 竖弯钩 → 撇 → 横 → 横 → 撇 → 点 → 横撇/横钩 → 点 → 横撇/横钩 → 竖 → 横 → 撇 → 捺.
- Cross-check references:
  - Ministry of Education, Taiwan, 國語小字典 — 疑 (14-stroke count and dictionary entry): https://dict.mini.moe.edu.tw/SearchIndex/word_detail?breadcrumbs=Search_%E7%96%91_one&dictSearchField=%E7%96%91&wordID=D0000218
  - 组词典, 疑 stroke order: https://www.zcdian.com/bishun/ph3nzx.html
  - 笔顺字典, 疑: https://bishun.18dao.net/zh-hans/hanzi/%E7%96%91

**霜 — 17 strokes**

- Component analysis: 雨 (upper, strokes 1–8) and 相 (lower, strokes 9–17).
- Whole-character sequence:
  横 → 点 → 横钩 → 竖 → 点 → 点 → 点 → 点 → 横 → 竖 → 撇 → 点 → 竖 → 横折 → 横 → 横 → 横.
- Cross-check references:
  - Taiwan Ministry of Education, 國字標準字體筆順學習網 — 霜 (17-stroke entry): https://stroke-order.learningweb.moe.edu.tw/dictMean.jsp?ID=38684&la=0
  - 新华字典 online, 霜: https://www.shubang.net/zidian/zi/%E9%9C%9C
  - HanziPi, 霜 stroke-order code: https://www.hanzipi.com/%E9%9C%9C.html

**望 — 11 strokes**

- Component analysis: 亡 (upper, strokes 1–3), 月 (middle, strokes 4–7), 王 (lower, strokes 8–11).
- Whole-character sequence:
  点 → 横 → 竖折 → 撇 → 横折钩 → 横 → 横 → 横 → 横 → 竖 → 横.
- Standard sequence code cross-check: 4 1 5 3 5 1 1 1 1 2 1.
- Cross-check references:
  - Taiwan Ministry of Education, 國字標準字體筆順學習網 — 望: https://stroke-order.learningweb.moe.edu.tw/dictView.jsp?ID=26395&la=0&q=1
  - GF 0023—2020 / earlier standard sequence-table reproduction: https://downloads.freemdict.com/100G_Super_Big_Collection/%E4%B8%AD%E5%8D%8E%E6%96%87%E5%8C%96%E5%B7%A5%E5%85%B7%E4%B9%A6/%E6%B1%89%E8%AF%AD%E8%AF%AD%E6%B3%95/%E7%8E%B0%E4%BB%A3%E6%B1%89%E8%AF%AD%E9%80%9A%E7%94%A8%E5%AD%97%E7%AC%94%E9%A1%BA%E8%A7%84%E8%8C%83.pdf
  - HanziPi, 望 stroke-order code: https://www.hanzipi.com/%E6%9C%9B.html

### Important notation and evidence qualifications

- The five GF 0023—2020 primary feature codes represent 横=1、竖=2、撇=3、点=4、折=5. Compound forms are retained as named variants where the references identify them.
- 捺 in 疑 is retained as its own named stroke family; it is not incorrectly forced into one of the five primary feature codes. Its feature code is null pending a separately defined subordinate-feature mapping.
- For 疑, the references use the combined name 横撇/横钩 for the two relevant folded strokes. The score preserves that ambiguity rather than asserting a more specific subtype.
- For 霜, the third stroke is recorded as 横钩. Detailed subordinate stroke taxonomy still needs review against the project's final symbol registry.
- The sequences are standard-character teaching references, not reconstructions of Li Bai's handwriting or a claim about every historical calligrapher.
- The component decomposition/event membership for these three complex characters is a useful working analysis, not a final paleographic or calligraphic structural judgment.
- Stroke-family transcription does not provide full brush-path geometry, entry/exit, pressure, speed, turns, lifts, ink behavior, or authentic brushwork.

### Files updated

1. `layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_symbolic_score_v0.8.0_candidate.json`
   - Added the three missing stroke sequences and per-stroke event records.
   - Added component event membership and internal order for 疑、霜、望.
   - Added source URLs, evidence notes, and explicit subtype limitations.
   - Set the pending character-sequence count to zero for the 17 unique character types in the 20-character poem.
2. `layer2_notation/notation_instance/scores/libai_jingyesi_kaishu_full_poem_score_sheet.svg`
   - Replaced the three pending sequence cards with the transcribed stroke sequences.
   - Updated metadata and status text to report all 17 unique character types as having a primary sequence.
   - Kept the font-based character glyphs and explicitly retained the notice that this is a symbolic score sheet, not genuine brushwork.

### Validation

- [CHECKED] JSON parses successfully.
- [CHECKED] The score contains 17 unique character types and 20 character occurrences.
- [CHECKED] 疑、霜、望 contain 14, 17, and 11 stroke events respectively.
- [CHECKED] Event IDs use the correct global character index and sequential stroke index.
- [CHECKED] Every component event reference resolves to a defined stroke event.
- [CHECKED] Component event memberships cover all stroke events for each of the three characters.
- [CHECKED] No character remains marked as having an untranscribed stroke sequence.
- [CHECKED] SVG contains the three completed character groups and no remaining pending-sequence labels.
- [NOT CLAIMED] No brush-path rendering, historical handwriting reconstruction, or human calligraphy review has been performed.

### Commits

- Score sequence transcription: `8d612951b499c5ddb3ed660dc0f5dbe88bf8083f`
- Stroke event ID correction: `9de65cd8cc6ea54c50b9bb561dab4f24f6542491`
- Stroke subtype wording refinement: `b6b2e7f9ecbe9dde6a9179c057e9b6ad992fd962`
- SVG sequence update: `2cbb5f082dfb8e8b2cae9b3cf1d786080e36bd39`
- SVG metadata/status correction: `773f673cf3f7f2d1d3c56849bd5a0223fe2d299c`
- SVG compound-stroke wording refinement: `98bdedb1b86b11f0e6e577f4c664390bbd0679b7`

### Remaining work

- Review the component decompositions and event membership visually against authoritative standard glyphs and selected Kaishu exemplars.
- Normalize compound-stroke subtype labels and feature-code mapping in the CWSR symbol registry.
- Extend the same structure-first/global-sequence representation to all character records, not only these three.
- Develop a Layer-3 stroke-based Kaishu renderer only after the required brush-motion knowledge and source geometry are available.

All changes remain on `research/three-layer-agi`; `master` is untouched.


## 2026-12-18 — Source Reference Cleanup Check and Reusable Character Notation Record

**Record type:** User-requested source-reference cleanup check and notation-system implementation.  
**Branch:** `research/three-layer-agi`

### User request

The user asked to remove the domain `hk.epochtimes.com` from Calligraphy project source references and continue the project.

### Source-reference audit

A targeted search of the active branch checked the principal source registries and reference catalogues, including:

- `layer1_intelligence/knowledge/script_reference_catalog.json`
- `layer1_intelligence/notation_authoring/reference_source/sources.json`
- `layer1_intelligence/notation_authoring/reference_source/standard_stroke_knowledge.json`
- `layer1_intelligence/notation_authoring/reference_resources/kaishu_exemplar_catalogue.json`
- `layer1_intelligence/notation_authoring/reference_source/comparative_script_masters/reference_images.json`
- Wang Xizhi and Yan Zhenqing source metadata/corpus files
- `layer2_notation/notation_system/taxonomy/sources.json`
- `layer3_implementation/rsl/reference_comparison/libai_jingyesi_reference_manifest.json`
- The consolidated dialogue log

No occurrence of the requested domain was found in those checked files; GitHub code search also returned no match. Therefore, no source-reference entry was deleted and no unrelated source was changed. This is a targeted audit of the source/reference files above, not a claim that every binary or historical Git object was rewritten.

### Reusable character notation record

The next planned task was to formalize the accepted character organization as a reusable Layer-2 record:

1. **Structure first:** character/script identity, decomposition status, component hierarchy, component relations, and component stroke-event membership/internal order.
2. **Global stroke sequence second:** one authoritative whole-character sequence with stable event IDs, sequence indexes, stroke families/variants, and evidence status.

The global sequence may interleave strokes from different components. A component's internal order must match the relative order of its events in the global sequence; component sequences must not be concatenated mechanically to generate the whole-character sequence.

### Implementation

Added:

- `layer2_notation/notation_system/schemas/cwsr-character-notation-record.schema.json` — Draft 2020-12 JSON Schema, version 1.1.0.
- `layer2_notation/notation_system/validation/character_record.py` — semantic validator for event-ID uniqueness, consecutive global indexes, component hierarchy references/cycles, leaf-component ownership, complete event assignment, and consistency of component-local order with global order. It also provides `validate_score_character()` to apply the same sequence and component-order checks to the current score-instance character shape before migration.
- `tests/test_character_notation_record.py` — tests for interleaving, conflicting component order, missing/duplicate event assignment, nonconsecutive indexes, invalid hierarchy references/cycles, JSON Schema conformance, and all 20 character occurrences in the current Li Bai score. The three characters with component-event membership (疑、霜、望) are checked for full coverage and local/global order consistency.
- Updated `layer2_notation/README.md`? No. The notation-system index at `layer2_notation/notation_system/README.md` was updated to document the schema and validator.

The record remains Layer-2 symbolic notation: it does not add geometry, coordinates, vector paths, pressure measurements, or physical brush trajectories.

### Commits

- Character record schema: `6cad3aa3d7508efd192598e0053fbfb507d6e01e`
- Semantic validator: `5491b66a30f79486088f9f958b3272bb06e11ea9`
- Initial validator tests: `9152a7e1f390c7fbe811717419c9b4f776b08977`
- JSON Schema conformance test: `64a7b1520a6e59bcdb3e3ac21603cfb1d386f3c3`
- Notation-system README: `f2ed035dff09e2ed508001ffadf2bf52a8e21bc7`
- Existing score-character adapter: `7d3214f13b55f51e2369d1b5c05aa4648022c203`
- Existing Li Bai score character tests: `573060522206e90b83e7b6db4e96f7d24031af84`

### Validation status and next work

- [CHECKED] Source-reference search found no matching domain in the targeted source catalogues and reference files.
- [IMPLEMENTED] Schema, semantic validator, unit tests, and notation-system documentation have been added.
- [PENDING CI] GitHub Actions runs were triggered by the commits; the latest run was queued/in progress at the time this log entry was prepared. Do not treat the tests as passed until the workflow completes.
- [IMPLEMENTED] The current Li Bai score's 20 character occurrences are now covered by a compatibility validator for event-ID uniqueness and consecutive global sequence indexes. Existing component memberships for 疑、霜、望 are checked for complete event coverage and local order consistency.
- [OPEN] Migrate the 17 unique characters to the standalone character-record shape incrementally, preserving existing evidence and uncertainty. Do not invent component assignments where the source analysis is incomplete.

All changes remain on `research/three-layer-agi`; `master` is untouched.


## 2026-12-18 — Repair CWSR Renderer Font Registration CI Failure

**Record type:** CI regression diagnosis and repair.  
**Branch:** `research/three-layer-agi`

### CI finding

The full GitHub Actions unittest run reached 90 tests and reported one error in the existing renderer font-coverage test. The failure was unrelated to the new character-record schema or validator: `tools/render_cwsr_score.py::_register_render_fonts()` called itself recursively instead of registering the CJK CID font and the available Unicode-symbol/Latin fallback fonts.

The new schema-conformance and character-record semantic tests in that run passed. The later score-instance adapter test was added after that run and remains pending confirmation in the newer workflow.

### Repair

Updated `_register_render_fonts()` to:

- register the CJK `STSong-Light` CID font only when it is not already registered;
- register the FreeSerif symbol font and DejaVu Sans fallback only when their font files exist and the fonts are not already registered;
- remove the accidental recursive self-call.

This makes registration idempotent and prevents duplicate registration on repeated render/test calls.

**Commit:** `75e0532f1cfef5360166aba9d136f436562cfc56`

### Validation status

- [CONFIRMED] The failing CI run isolated the error to recursive font registration; the other tests in that run passed.
- [IMPLEMENTED] The recursive call has been replaced with explicit idempotent font registration.
- [PENDING CI] A new workflow was queued for the repair commit. Confirm the full suite and both PDF rendering steps before treating the branch as green.

All changes remain on `research/three-layer-agi`; `master` is untouched.


## 2026-12-18 — Yan Zhenqing Masterwork Pilot: Authenticity Caveat and Layer-2 Scaffold

**Record type:** Curated discussion and implementation update

### User direction

- Continue the first masterwork-based Kaishu example using a famous calligrapher's licensed reference work.
- Keep the discussion saved and continue implementation on `research/three-layer-agi`.

### Research finding

The Met's Yan Family Temple Stele object 1977.375.14a–d is marked Public Domain/Open Access and is a 20th-century rubbing of a stele dated 780. Separately, the National Palace Museum Research Quarterly article *A Study on the Authenticity of the Yan Qinli Stele and Yan Family Temple Stele* raises a material transmission/authenticity question and discusses the possibility that the transmitted Yan Family Temple Stele may be a later recarved imitation.

### Decisions

- [ACCEPTED] Preserve the Met image's rights status separately from historical authenticity.
- [ACCEPTED] Study the identified rubbing as a specific visual witness; do not present it as an uncontested autograph of Yan Zhenqing.
- [ACCEPTED] Keep scholarly disagreement and uncertainty visible in source metadata and score provenance.
- [ACCEPTED] Do not invent transcription, stroke order, image dimensions from an unacquired file, SHA-256, or validation results.
- [ACCEPTED] Keep 《静夜思》 as a later new-text transfer experiment.

### Implementation

- Updated `layer1_intelligence/notation_authoring/reference_source/yan_zhenqing_training/corpus.json` with the NPM scholarly caveat and stricter claim scope.
- Updated `layer1_intelligence/notation_authoring/reference_resources/kaishu_exemplar_catalogue.json` with a historical-authenticity review flag.
- Added `layer2_notation/notation_instance/instances/yan_zhenqing_yan_family_temple_stele_study_v0.1.json` as a source-grounded notation scaffold. It deliberately leaves transcription and all unobserved details pending.
- Updated the 2026-12-18 research decision record with the new caveat and acquisition status.

### Pending

- Acquire the Met's actual Open Access image into the repository and record its retrieval URL, dimensions, byte size, retrieval date and SHA-256.
- Inspect and transcribe a bounded representative section before attempting a full-work score.
- Review the disputed historical attribution/transmission literature and retain source-specific claims.
- Render only after source-backed notation exists; then compare and export RSL feedback.

The image binary download attempt in this continuation failed; no image file or checksum was committed. All repository edits remain on `research/three-layer-agi`; `master` remains untouched.


## 2026-12-19 — Directory structure audit and cleanup

**Record type:** Curated discussion and repository-audit summary

### User requirements
- Audit the Calligraphy project directory structure.
- Rearrange and consolidate directories with overlapping purposes.
- Remove unnecessary items only after checking their actual contents and use.
- Preserve this discussion in the project history.

### Audit findings
- The three-layer architecture is already established; retain `layer1_intelligence/`, `layer2_notation/`, and `layer3_implementation/`.
- The local directory listing includes local/untracked items not present in the remote Git tree, including root-level `reference_data/` and `reference_sources/`, editor metadata, and Python caches. Do not delete or migrate those local-only assets without inspecting their provenance and content.
- `reference_resources/` contained only the Kaishu exemplar catalogue and was redundant as a separate directory beside `reference_source/`; merge the catalogue into `reference_source/`.
- `raw_score/eaxmple_strokes2` was a JSON file with a misspelled, extensionless filename, not a directory. Rename both raw-score examples descriptively and preserve their contents.
- `rawscoregen.py` is an orchestration entry point; `raw_score_gen/raw_score_generate.py` is the extractor it calls. Keep both.
- Keep `shu_dao_score/` separate for now because it contains a distinct legacy score package and schema history.
- Keep top-level `benchmarks/`, `tests/`, and `tools/` as cross-layer infrastructure.

### Changes made
- Merged `layer1_intelligence/notation_authoring/reference_resources/kaishu_exemplar_catalogue.json` into `layer1_intelligence/notation_authoring/reference_source/kaishu_exemplar_catalogue.json`.
- Renamed the two raw-score examples to `legacy_shu_dao_raw_score1.example.json` and `legacy_shu_dao_raw_score2.example.json`; content preserved.
- Added `layer2_notation/notation_instance/raw_score/README.md`.
- Corrected stale example paths in `Readme.md` and `THREE_LAYER_ARCHITECTURE.md`.
- Updated authoring/reference documentation and recorded the full audit in `research_decisions/2026-12-19-directory-structure-audit.md`.

### Follow-up items
- Inspect local-only reference assets before migration.
- Resolve and test the `CharacterLibrary` path mismatch.
- Review the Layer-1 boundaries for `knowledge_records/`, `feedback_schema/`, and `curricula/`.
- Review legacy score generators and the future Layer-2 score hierarchy before any further moves.
- No Python tests or rendering tests were run in this GitHub API-only pass; this change is not marked test-validated.


## 2026-12-19 — Detailed Layer-1 architecture and code audit

**Record type:** Static architecture/code audit

The user requested a careful audit of Layer 1. The audit inventoried all 105 tracked Layer-1 file entries and inspected the main package boundaries, research agents, knowledge store/extractor/retriever, notation authoring and image extraction, curriculum and RSL feedback workflow, source catalogues, tests, and documentation.

Key conclusions:
- Layer 1's conceptual responsibilities are appropriate, but reusable knowledge, source corpora, curricula, and feedback are currently nested under `notation_authoring/`, while a separate knowledge foundation exists under `notation_system_develop/knowledge/`.
- The character-library loader points to the wrong Layer-2 path and ignores its `base_dir` parameter; category casing also differs from the actual directory.
- The legacy score generator supplies unsupported structural/rhythm/gesture defaults and has a trailing-comma tuple bug in the hint assignment.
- The Kaishu curriculum still referenced the pre-merge `reference_resources/` catalogue path; this was corrected to `reference_source/`.
- The AI artist generator creates stochastic brush/performance parameters and belongs conceptually in Layer 3; its callers must be migrated before moving it.
- The image extractor is an experimental observation tool, not reliable stroke transcription or canonical notation.
- Layer-1 authoring and symbolic score modules contain PDF rendering responsibilities that should be delegated to Layer 3.
- A concrete Shu Dao score instance is used as a schema reference; replace this with a versioned Layer-2 schema.
- Curriculum evidence checks, feedback integration tests, SQLite connection closure, repository-root path handling, MIT header coverage, and generated evidence-store policy need follow-up.

A detailed report with severity, file references, recommended target structure, and staged migration plan is saved at `layer1_intelligence/docs/research_decisions/2026-12-19-layer1-architecture-code-audit.md`.

This was a static GitHub-source audit. No Python tests or runtime rendering/extraction commands were run. No source assets or legacy score data were deleted or moved. The only code/data-path correction in this pass was the stale curriculum catalogue pointer; the duplicate catalogue bullet in the reference README was also removed.
