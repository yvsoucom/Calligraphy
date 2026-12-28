> **Terminology update (2026-12-25):** This record was originally written using CES (Calligraphy Execution Score). The approved current name is **CRS — Calligraphy Realization Specification**. References below describe the same Layer-3 contract under its new name. CRS is performer-neutral: a realization agent may be human, robotic, computational, or hybrid. CWSR v1.2.1 is unchanged.

# CWSR-to-CRS-to-realization workflow pipeline

**Date:** 2026-12-24  
**Repository:** `yvsoucom/Calligraphy`  
**Development branch:** `research/three-layer-agi`  
**Status:** Workflow architecture decision; end-to-end implementation not yet completed

## User's proposed pipeline

The user asked whether the workflow should be:

1. Start with a Layer-2 CWSR score-instance file.
2. Use the CRS schema to generate a CRS score-instance file.
3. Have the CRS interpreter interpret that CRS instance.
4. Call a simulator package function to draw/render images.
5. Save this discussion.

**Decision: yes. This is the intended high-level workflow**, with an important distinction: a JSON Schema validates and constrains a CRS instance; it does not itself transform CWSR into CRS. A CWSR-to-CRS compiler/adapter performs that transformation and emits the CRS instance.

## Canonical pipeline

```text
Layer-2 CWSR score instance (JSON)
        |
        v
CWSR v1.2.1 schema + semantic validation
        |
        v
CWSR-to-CRS compiler / adapter
        |  - read WORK / RHYTHM / PERFORMANCE
        |  - preserve hierarchy and source events
        |  - attach exact source score identity/version/hash
        |  - resolve realization requirements using declared profiles/rules
        |  - preserve provenance, uncertainty and alternatives
        v
CRS score instance (JSON)
        |
        v
CRS Core + calligraphy execution-profile validation
        |
        v
CRS interpreter / realization planner
        |  - interpret CRS actions and dependencies
        |  - prepare semantic performance plan
        |  - derive execution phases and trajectories as needed
        |  - select performer/material/backend configuration
        v
Simulator package interface
        |
        +----> heuristic baseline backend
        +----> future alternative backend(s), e.g. Taichi
        |
        v
Renderer-neutral realization
        |
        +----> SVG renderer
        +----> raster renderer (PNG/JPEG)
        +----> other output adapters
        |
        v
Image files + execution/provenance report
```

## Responsibilities of each stage

### 1. Input: CWSR score instance

The input is an existing Layer-2 score instance conforming to CWSR v1.2.1. It remains the authoritative source for the notated work and its WORK, RHYTHM and PERFORMANCE semantics.

### 2. CWSR validation

Validate the input against the CWSR v1.2.1 JSON Schema and applicable semantic/domain validators before compilation. Invalid input should fail with actionable diagnostics rather than be silently repaired.

### 3. CWSR-to-CRS compiler / adapter

This is the transformation stage. It reads the source score and creates a distinct CRS score instance. It must:
- pin the exact source score ID/version, CWSR schema version, canonical content hash and immutable source locator/snapshot;
- preserve source element/event IDs and hierarchy;
- map source semantics to CRS realization records;
- add implementation-required execution detail only with explicit origin/provenance;
- identify the selected CRS Core and calligraphy-profile versions;
- record unsupported, unresolved or ambiguous source requirements rather than silently dropping them;
- preserve candidate alternatives when there is no justified unique interpretation.

The compiler may use generic rules and a declared performer/execution profile, but it must not pretend that inferred or configured details were explicitly present in the source score.

### 4. CRS score instance

The CRS output is a separate JSON artifact. It conforms to CRS Core plus the applicable calligraphy execution profile. It is an realization-oriented plan, not a rendered image and not a replacement for the CWSR source score.

### 5. CRS validation

Validate the generated CRS instance against its composed schemas and semantic rules. Check source-score linkage, event traceability, profile compatibility, required realization fields, provenance, and capability/unsupported-feature declarations.

### 6. CRS interpreter / realization planner

The interpreter or planner consumes the validated CRS instance and prepares a realization request for the selected human, robotic, computational, or hybrid agent. Where trajectory or other low-level details are derived during realization, those derivations must remain traceable and auditable.

The interpreter is distinct from the schema validator and from the simulator. It should not be coupled to one specific rendering engine.

### 7. Simulator package interface

The interpreter calls a stable realization interface, passing a typed/validated execution request and selected backend configuration. A human performer, robot, computer engine, or hybrid team may realize the CRS. A simulator is one optional backend and may model brush, ink, paper, performer, and motion behavior before a renderer produces digital media. Initially, the current deterministic heuristic simulator can be wrapped as the baseline backend; alternative backends can be added later without changing CWSR.

### 8. Renderers and image outputs

Separate renderers consume the renderer-neutral realization:
- SVG output for vector inspection and structured paths;
- raster output such as PNG/JPEG;
- optional conversion/export adapters.

The renderer should not define the CRS semantics or become the simulator's data model. Store output artifact metadata and links to the CRS execution/run that produced each image.

## Important separation of responsibilities

- **CRS schema:** defines and validates the structure of the execution-score instance.
- **CWSR-to-CRS compiler:** transforms the source score into a CRS instance.
- **CRS interpreter:** interprets CRS and prepares executable simulator requests.
- **Simulator:** computes brush/ink/paper realization.
- **Renderer:** converts realization into image artifacts.

These should be independently testable components with explicit interfaces.

## Persistence and reproducibility

Keep the original CWSR score immutable. Save the generated CRS instance as a separate artifact. Each execution run should record:
- source CWSR score identity/version/hash;
- CRS instance identity/version/hash;
- CRS Core and profile schema versions;
- compiler/interpreter version;
- simulator backend name/version and configuration;
- performer, brush, ink and paper profile identities;
- renderer name/version and output settings;
- warnings, unresolved features and provenance;
- output artifact paths, formats and hashes.

This allows the same source score to be compiled into different CRS profiles or executed by different simulator backends, while preserving a reproducible chain from notation to image.

## Recommended implementation order

1. Finalize CRS Core and the calligraphy execution-profile schemas.
2. Define a minimal CRS instance contract and validate it with hand-authored fixtures.
3. Implement the CWSR v1.2.1 reader/validator and CWSR-to-CRS compiler.
4. Add compiler tests for source linkage, event preservation, provenance and unresolved/unsupported cases.
5. Implement CRS validation and the interpreter/execution-planner contract.
6. Define the simulator protocol and wrap the existing heuristic backend.
7. Define renderer-neutral realization and connect the existing SVG renderer through an adapter.
8. Add raster output adapters after the data contract is stable.
9. Run end-to-end tests from a fixed CWSR input to CRS JSON, simulation result and SVG/PNG/JPEG artifacts; verify determinism and artifact provenance.

## Scope and status

This is the agreed high-level workflow. It clarifies that CRS schema validation and CWSR-to-CRS generation are separate stages. It does not claim that the compiler, CRS instance, interpreter, simulator protocol or end-to-end image generation has already been implemented. CWSR v1.2.1 remains unchanged. Development stays on `research/three-layer-agi`; no change to `master` is authorized by this record.


## Realization-agent neutrality

CRS does not require a computer simulator. A realization agent may be a human calligrapher, a robot, a computer-based engine, or a hybrid arrangement. Software interpreters and planners may translate CRS into instructions, allocate tasks, simulate candidate outcomes, or coordinate agents, but these are Layer-3 support mechanisms rather than the definition of realization itself. A physical performance, a robot-produced artifact, and a computer-rendered image are different possible results of the same general realization contract.
