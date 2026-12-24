# CWSR-to-CES-to-simulation workflow pipeline

**Date:** 2026-12-24  
**Repository:** `yvsoucom/Calligraphy`  
**Development branch:** `research/three-layer-agi`  
**Status:** Workflow architecture decision; end-to-end implementation not yet completed

## User's proposed pipeline

The user asked whether the workflow should be:

1. Start with a Layer-2 CWSR score-instance file.
2. Use the CES schema to generate a CES score-instance file.
3. Have the CES interpreter interpret that CES instance.
4. Call a simulator package function to draw/render images.
5. Save this discussion.

**Decision: yes. This is the intended high-level workflow**, with an important distinction: a JSON Schema validates and constrains a CES instance; it does not itself transform CWSR into CES. A CWSR-to-CES compiler/adapter performs that transformation and emits the CES instance.

## Canonical pipeline

```text
Layer-2 CWSR score instance (JSON)
        |
        v
CWSR v1.2.1 schema + semantic validation
        |
        v
CWSR-to-CES compiler / adapter
        |  - read WORK / RHYTHM / PERFORMANCE
        |  - preserve hierarchy and source events
        |  - attach exact source score identity/version/hash
        |  - resolve execution requirements using declared profiles/rules
        |  - preserve provenance, uncertainty and alternatives
        v
CES score instance (JSON)
        |
        v
CES Core + calligraphy execution-profile validation
        |
        v
CES interpreter / execution planner
        |  - interpret CES actions and dependencies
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

### 3. CWSR-to-CES compiler / adapter

This is the transformation stage. It reads the source score and creates a distinct CES score instance. It must:
- pin the exact source score ID/version, CWSR schema version, canonical content hash and immutable source locator/snapshot;
- preserve source element/event IDs and hierarchy;
- map source semantics to CES execution records;
- add implementation-required execution detail only with explicit origin/provenance;
- identify the selected CES Core and calligraphy-profile versions;
- record unsupported, unresolved or ambiguous source requirements rather than silently dropping them;
- preserve candidate alternatives when there is no justified unique interpretation.

The compiler may use generic rules and a declared performer/execution profile, but it must not pretend that inferred or configured details were explicitly present in the source score.

### 4. CES score instance

The CES output is a separate JSON artifact. It conforms to CES Core plus the applicable calligraphy execution profile. It is an execution-oriented plan, not a rendered image and not a replacement for the CWSR source score.

### 5. CES validation

Validate the generated CES instance against its composed schemas and semantic rules. Check source-score linkage, event traceability, profile compatibility, required execution fields, provenance, and capability/unsupported-feature declarations.

### 6. CES interpreter / execution planner

The interpreter consumes the validated CES instance. It interprets execution records, resolves their dependencies and prepares the simulator request. Where trajectory or other low-level details are derived at execution time, those derivations must remain traceable and auditable.

The interpreter is distinct from the schema validator and from the simulator. It should not be coupled to one specific rendering engine.

### 7. Simulator package interface

The interpreter calls a stable simulator interface, passing a typed/validated execution request and selected backend configuration. The simulator models the chosen brush, ink, paper, performer and execution behavior and returns a renderer-neutral realization. Initially, the current deterministic heuristic simulator can be wrapped as the baseline backend; alternative backends can be added later without changing CWSR.

### 8. Renderers and image outputs

Separate renderers consume the renderer-neutral realization:
- SVG output for vector inspection and structured paths;
- raster output such as PNG/JPEG;
- optional conversion/export adapters.

The renderer should not define the CES semantics or become the simulator's data model. Store output artifact metadata and links to the CES execution/run that produced each image.

## Important separation of responsibilities

- **CES schema:** defines and validates the structure of the execution-score instance.
- **CWSR-to-CES compiler:** transforms the source score into a CES instance.
- **CES interpreter:** interprets CES and prepares executable simulator requests.
- **Simulator:** computes brush/ink/paper realization.
- **Renderer:** converts realization into image artifacts.

These should be independently testable components with explicit interfaces.

## Persistence and reproducibility

Keep the original CWSR score immutable. Save the generated CES instance as a separate artifact. Each execution run should record:
- source CWSR score identity/version/hash;
- CES instance identity/version/hash;
- CES Core and profile schema versions;
- compiler/interpreter version;
- simulator backend name/version and configuration;
- performer, brush, ink and paper profile identities;
- renderer name/version and output settings;
- warnings, unresolved features and provenance;
- output artifact paths, formats and hashes.

This allows the same source score to be compiled into different CES profiles or executed by different simulator backends, while preserving a reproducible chain from notation to image.

## Recommended implementation order

1. Finalize CES Core and the calligraphy execution-profile schemas.
2. Define a minimal CES instance contract and validate it with hand-authored fixtures.
3. Implement the CWSR v1.2.1 reader/validator and CWSR-to-CES compiler.
4. Add compiler tests for source linkage, event preservation, provenance and unresolved/unsupported cases.
5. Implement CES validation and the interpreter/execution-planner contract.
6. Define the simulator protocol and wrap the existing heuristic backend.
7. Define renderer-neutral realization and connect the existing SVG renderer through an adapter.
8. Add raster output adapters after the data contract is stable.
9. Run end-to-end tests from a fixed CWSR input to CES JSON, simulation result and SVG/PNG/JPEG artifacts; verify determinism and artifact provenance.

## Scope and status

This is the agreed high-level workflow. It clarifies that CES schema validation and CWSR-to-CES generation are separate stages. It does not claim that the compiler, CES instance, interpreter, simulator protocol or end-to-end image generation has already been implemented. CWSR v1.2.1 remains unchanged. Development stays on `research/three-layer-agi`; no change to `master` is authorized by this record.
