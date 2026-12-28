Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Python brush simulation and rendering package research for Layer 3

**Research date:** 2026-12-24  
**Repository:** `yvsoucom/Calligraphy`  
**Branch:** `research/three-layer-agi`  
**Purpose:** Select candidate Python technologies for Layer-3 brush/calligraphy realization and SVG/raster export.  
**Status:** Research recommendation only. No dependency has been installed or adopted by this decision.

## 1. Executive recommendation

There is no single Python package found in this review that should be treated as a complete, production-ready Chinese brush-calligraphy simulator with realistic brush mechanics, ink/paper interaction, and all desired output formats.

Use a **modular backend stack**, not one monolithic package:

1. **Simulation kernel candidate: Taichi.** Use it as the leading technology to prototype custom numerical brush/ink/paper simulation kernels if profiling shows that NumPy/Python is insufficient. Taichi is a Python-embedded parallel computing framework designed for high-performance numerical computation and physical simulation. It is a framework for building our model, not a ready-made Chinese calligraphy engine.
2. **Reference implementation to evaluate: Open-Watercolor-Sim.** Inspect its Taichi-based fluid/pigment approach for reusable ideas or algorithms. It models watercolor effects, not Chinese ink-brush calligraphy. Treat it as an experimental reference and verify implementation details, maturity and dependency compatibility before considering reuse.
3. **Vector output: retain direct SVG generation initially.** The current repository already uses Python's `xml.etree.ElementTree` to build SVG. Continue emitting SVG from a renderer-neutral geometry/ink representation. Do not select `svgwrite` as a new core dependency: its own project page marks it inactive/unmaintained.
4. **Raster output: Skia (`skia-python`) is the leading renderer candidate.** It offers CPU raster and GPU drawing paths and image encoding including PNG/JPEG. It also has an experimental SVG backend, so do not make its SVG backend the only canonical vector writer.
5. **Conversion/fallback: CairoSVG.** Keep it as a useful SVG-to-PNG/PDF conversion option, not as a brush simulator. Its documented converter supports SVG, PNG, PDF and PostScript.
6. **Image utilities: Pillow.** Use for ordinary raster manipulation and JPEG/PNG encoding where Skia is not needed or is not the chosen raster renderer.

This stack lets the CES implementation profile select a simulator and renderer independently. A second implementation may consume the same CES and produce a different valid realization.

## 2. Candidate assessment

### 2.1 Taichi — recommended simulation technology to prototype

Taichi is an imperative, parallel programming language embedded in Python. Its stated use cases include numerical computation and physical simulation; its JIT kernels target CPU and supported GPU backends. The Taichi project describes integration with Python, NumPy and PyTorch, and lists macOS among supported operating systems.

**Strengths for this project**
- Can accelerate custom particle, grid, field and fluid-like simulation kernels.
- Suitable for experimenting with bristle particles, contact, pigment/water transport, diffusion and paper interaction.
- Separates simulation mathematics from SVG/JPEG rendering.
- Offers a route to performance without embedding all numerical loops in ordinary Python.

**Limitations**
- It does not provide a ready-made Chinese brush model, stroke grammar, calligraphic semantics or historically validated parameter sets.
- A Taichi backend still requires our own brush/contact/ink/paper models and validation.
- GPU backend and performance must be tested on the actual development and CI platforms; do not assume every backend behaves identically.

**Recommendation:** prototype only after defining the CES-to-simulator interface and a small physical-model benchmark. Keep a CPU/reference implementation for deterministic comparison.

### 2.2 Open-Watercolor-Sim — useful research reference, not a drop-in calligraphy engine

PyPI lists Open-Watercolor-Sim 0.1.1, released 2026-02-03, as an Apache-2.0 GPU-accelerated watercolor simulation framework built on Taichi. Its description documents adjustable brush radius, pressure/pigment load and water release, plus diffusion, evaporation, edge darkening and granulation. The project describes CUDA, Metal and Vulkan backends and an extensible research-toolbox intent.

**Why inspect it**
- It provides a concrete Python/Taichi example of a brush interacting with a fluid/pigment field.
- Some ink transport, diffusion and deposition ideas may be adaptable.
- Its Apache-2.0 license is permissive, subject to normal attribution and license review.

**Why not adopt it wholesale**
- Watercolor pigment/water behavior is not equivalent to Chinese ink, brush bristles, dry-brush effects, pressure/tilt/contact, brush deformation, or absorbent Xuan paper.
- Its current PyPI release is 0.1.1 and the project lists one maintainer; this is a reason to treat it as an experimental dependency, not proof of poor quality.
- The project description and package metadata should be checked directly for Python-version/dependency compatibility before any integration.

**Recommendation:** inspect source and architecture; extract ideas only after identifying which equations/data structures are applicable. Do not represent watercolor behavior as validated Chinese calligraphy physics.

### 2.3 Skia Python bindings — recommended raster renderer candidate

`skia-python` provides Python bindings to Google's Skia graphics library. Its documentation describes raster, GPU, PDF, picture and experimental SVG canvas backends. The bindings support macOS arm64 as well as other common platforms, and Skia image APIs support encoding such as PNG and JPEG.

**Strengths**
- High-quality antialiased raster drawing.
- Good candidate for compositing many brush/ink layers.
- PNG and JPEG output from the same raster pipeline.
- Python wheels are documented for macOS arm64.

**Limitations**
- It is a rendering engine, not a physical brush simulator.
- The SVG backend is documented as experimental; preserve an independent canonical SVG writer.
- Verify version and rendering consistency on macOS and CI.

**Recommendation:** benchmark Skia for PNG/JPEG output and compare with CairoSVG for SVG rasterization. Do not make rendering-library primitives the CES schema itself.

### 2.4 CairoSVG — useful SVG conversion tool

CairoSVG is a Python library and command-line converter for SVG 1.1. Its documentation lists SVG, PNG, PDF and PostScript conversion, and describes support for common SVG paths, shapes, styles and transformations.

**Strengths**
- Straightforward conversion of generated SVG into PNG/PDF.
- Useful for preview generation and regression snapshots.
- Existing SVG remains the interchange representation.

**Limitations**
- It consumes SVG; it does not model brush bristles, pressure dynamics or ink diffusion.
- It is a converter, not a high-fidelity brush renderer.
- Installation can require Cairo and related system libraries depending on platform.

**Recommendation:** retain as a fallback/conversion backend and compare its raster output against Skia.

### 2.5 Pillow — raster utilities, not simulation

Pillow reads/writes common raster formats, including JPEG and PNG. It is useful for final image conversion, color-mode normalization, metadata, resizing and image comparisons. It does not provide physical brush simulation or SVG authoring.

**Recommendation:** keep Pillow available as a utility dependency; do not put simulation behavior into it.

### 2.6 Schift Calligraphy — trajectory-generation research, with scope and license caveats

Schift Calligraphy is a model/repository for Korean and Japanese pen writing. It generates a sequence of pen movements and pressure values rather than drawing pixels directly; the trajectories can be rendered as ink or exported as SVG. Its model card documents CUDA, Apple Silicon MPS and CPU execution.

**Potential value**
- A useful reference for separating trajectory generation from rendering.
- Demonstrates a model that predicts pen-up/down and pressure over time.
- Could inform future learned trajectory adapters.

**Important limitations**
- It is scoped to Japanese and Korean text and a pen-oriented trajectory model, not validated Chinese brush calligraphy.
- The model is licensed CC BY-NC-SA 4.0, described as non-commercial, with share-alike requirements. It is not suitable for unreviewed incorporation into a permissively licensed commercial-compatible codebase.
- A short line is reported as taking about 10 seconds on an M-series Mac; benchmark before assuming interactive performance.

**Recommendation:** use as a research reference only unless license and domain suitability are separately resolved.

### 2.7 sho.js — strong brush-engine design reference, but not Python

The `enpts/sho` project describes a browser-based JavaScript brush calligraphy engine. Its stroke input includes points with position, pressure, brush angle, speed and pause. It simulates individual bristles, ink depletion, dry-brush streaks, pooling and bleeding. The repository is MIT-licensed.

**Recommendation:** study its data model and deterministic brush behavior as a design reference. It is not a Python package and would require a JavaScript runtime/bridge or a clean-room Python implementation. Do not confuse it with an installable Python simulator.

### 2.8 svgwrite — do not choose as a new dependency

`svgwrite` is a Python SVG authoring library, but its own PyPI and GitHub pages say the package is inactive/unmaintained; its GitHub repository was archived in 2024. The repository already writes SVG using the standard-library ElementTree API.

**Recommendation:** continue direct SVG generation with ElementTree or evaluate a currently maintained alternative only if the renderer abstraction needs it. A wrapper is not necessary for our present SVG requirements.

## 3. Findings from the current Calligraphy implementation

The repository already has an initial custom pipeline:

- `real_calligraphy/stroke_physics.py` interpolates input points and derives samples from pressure, width, wetness/ink, motion and gesture parameters.
- `real_calligraphy/draw_stroke.py` contains stroke-family-specific geometry and invokes the physics sampler.
- `real_calligraphy/svg_renderer.py` emits SVG circles at sampled points, with width/opacity derived from parameters.
- `real_calligraphy/generate_real_calligraphy.py` and RSL simulation code connect input data to generated output.

This is a useful prototype, but the current `StrokePhysics` is primarily deterministic parametric interpolation and heuristic ink decay/pooling. It does not yet constitute a calibrated physical bristle, fluid, ink absorption or paper-fiber simulation. The current SVG renderer's circle stamping is also a simple approximation of the brush footprint. We should preserve this as a baseline backend and compare future models against it rather than silently replacing it.

A further separation is needed between:
- semantic gesture interpretation and source-event traceability;
- time-indexed brush/tool state and trajectory;
- brush-footprint/ink deposition simulation;
- vector/raster rendering and export.

## 4. Proposed Layer-3 pipeline

Keep the CES architecture implementation-neutral and let a selected implementation profile declare its simulator and renderer:

```text
CWSR v1.2.1 score (immutable)
        |
        v
CES compiler / interpretation adapter
        |
        v
CES realization graph
  - source score event references
  - trajectory and timing
  - brush/tool state
  - material/paper model parameters
  - provenance and unresolved fields
        |
        v
Simulator backend (pluggable)
  - current deterministic parametric backend
  - future Taichi brush/ink backend
  - other conforming backends
        |
        v
Renderer-neutral realization representation
        |
        +--> SVG writer (canonical vector output)
        |
        +--> Skia raster renderer --> PNG / JPEG
        |
        +--> CairoSVG converter --> PNG / PDF preview
        |
        +--> Pillow post-processing / format conversion
```

Do not store only the final pixels. Preserve the CES execution records and renderer-neutral geometry/material representation so the output can be reproduced, inspected, compared, and rendered by another backend.

## 5. Suggested package roles

| Role | Candidate | Status |
|---|---|---|
| Numerical simulation framework | Taichi | Prototype candidate |
| Initial/reference brush model | Existing `StrokePhysics` | Preserve as baseline; label heuristic |
| Fluid/pigment research reference | Open-Watercolor-Sim | Inspect and benchmark; not drop-in |
| Vector document writer | Python ElementTree (existing) | Keep initially |
| Raster renderer | `skia-python` | Benchmark candidate |
| SVG conversion | CairoSVG | Useful converter/fallback |
| Raster processing/encoding | Pillow | Utility |
| Learned pen trajectories | Schift Calligraphy | Research only; license/domain restrictions |
| Bristle behavior reference | `sho.js` | Design reference, not Python |
| New SVG wrapper | `svgwrite` | Avoid as inactive |

## 6. Evaluation plan before adding dependencies

Create a small, repeatable benchmark with the same fixed CES realization input:

1. A straight stroke with controlled pressure ramp.
2. A turn and hook with speed/pressure change.
3. A dry-brush stroke with visible bristle separation.
4. A wet stroke with pooling and edge spread.
5. A multi-stroke character with overlap and compositing.

For each candidate, record:
- visual fidelity against an explicitly labelled reference;
- deterministic repeatability and seed behavior;
- CPU and GPU runtime, peak memory and output dimensions;
- macOS arm64 and CI/Linux compatibility;
- SVG/PNG/JPEG output correctness and alpha handling;
- provenance from CES fields to each generated result;
- dependency/license and maintenance status.

The benchmark must not claim physical accuracy merely because an effect looks plausible. Separate visual plausibility, deterministic behavior, and measured physical validity. Where ground-truth measurements are unavailable, label results as heuristic or visually evaluated.

## 7. Final recommendation

For the first implementation stage, **do not install or adopt a large simulation framework immediately**. First define the renderer-neutral CES realization data and establish the current simulator as a baseline. Then benchmark a small Taichi prototype against it. In parallel, test Skia for PNG/JPEG rendering while retaining ElementTree SVG output and CairoSVG as a conversion fallback.

The likely long-term combination is:

- **Taichi** for custom high-performance brush/ink simulation where needed;
- **Skia** for high-quality raster output;
- **ElementTree-generated SVG** for editable, inspectable vector output;
- **Pillow** for raster utilities;
- **CairoSVG** as an SVG conversion fallback.

This is a modular recommendation, not a declaration that any one package already solves Chinese calligraphy simulation.

## 8. Web sources

- Taichi project: https://github.com/taichi-dev/taichi
- Taichi website: https://www.taichi-lang.org/
- Open-Watercolor-Sim PyPI: https://pypi.org/project/open-watercolor-sim/
- Skia Python bindings: https://github.com/skia-python/skia-python
- Skia canvas documentation: https://github.com/skia-python/skia-python/blob/main/docs/tutorial/canvas.rst
- CairoSVG documentation: https://cairosvg.org/documentation/
- Pillow image format documentation: https://pillow.readthedocs.io/en/stable/handbook/image-file-formats.html
- Schift Calligraphy model card and license: https://huggingface.co/schift-io/schift-calligraphy
- sho.js brush engine: https://github.com/enpts/sho
- svgwrite maintenance status: https://github.com/mozman/svgwrite

