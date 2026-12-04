# CWSR — Calligraphy Writing Score Representation

**A Computational Notation Framework for Representing, Analyzing, and Reconstructing Calligraphic Writing Processes**

Copyright © 2026 Lican Huang  
License: MIT

## Overview

Calligraphy Writing Score Representation (CWSR) is a structured computational framework for representing East Asian calligraphy as an ordered writing process rather than merely a static visual artifact.

Traditional digital representations of calligraphy primarily preserve the final appearance of written characters. CWSR aims to represent the underlying writing process, including individual brush strokes, their execution order, spatial relationships, trajectories, and performance characteristics.

By encoding calligraphy as structured and interpretable notation, CWSR provides a foundation for computational analysis, visualization, reconstruction, and AI-assisted generation.

## Research Motivation

Calligraphy combines visual structure, motor execution, spatial organization, and temporal dynamics.

A digital image can preserve the final appearance of a character, but it does not necessarily describe how that character was written.

CWSR addresses this limitation by introducing a structured representation of the writing process.

The framework is designed to connect:

- Calligraphic knowledge
- Stroke-level structure and execution
- Spatial composition
- Temporal and rhythmic characteristics
- Computational interpretation
- AI-based analysis and generation

## Core Representation

CWSR organizes calligraphic information at multiple levels:

1. **Stroke level:** Individual brush strokes and their attributes.
2. **Character level:** Stroke ordering, geometric relationships, and character structure.
3. **Composition level:** Spatial organization, balance, and layout.
4. **Performance level:** Writing trajectories, pressure, pacing, and dynamic execution.

Depending on the implementation, a CWSR representation can encode:

- Stroke type
- Execution sequence
- Spatial coordinates
- Brush trajectory
- Brush pressure
- Movement and pacing
- Character composition
- Relationships between strokes

## Research Objectives

The project explores how structured notation can support:

- Computational representation of calligraphic writing
- Analysis of stroke structures and writing processes
- Visualization and reconstruction
- AI-assisted calligraphy generation
- Translation between visual, structural, and executable representations
- Future integration with robotic writing systems

## Relationship to the Universal Notation Hypothesis

CWSR is also a practical example of a broader research direction: representing domain knowledge through structured notation that can be interpreted and processed by computational systems.

The same underlying calligraphic knowledge may be represented in different forms for different purposes:

- Visual representations for appearance and recognition
- CWSR for structured writing processes
- Teaching representations for human learning
- Robotic control representations for physical execution

These representations can preserve different aspects of the same domain knowledge.

CWSR provides a concrete research example for investigating how structured notation can connect human knowledge, computational models, and physical realization.

## Publication

Lican Huang.

*Shu Dao: A Calligraphy Score Framework Linking Calligraphy, Music, and Performance.*

arXiv:2606.00001, 2026.

https://arxiv.org/abs/2606.00001

## Repository Contents

This repository contains the CWSR research implementation, supporting source code, examples, and related documentation.

The precise organization and capabilities of each module are described in their respective directories.

## Installation

Installation requirements and instructions depend on the implementation and dependencies included in this repository.

Please consult the project configuration files and individual module documentation.

## Usage

See the examples and documentation included in this repository for instructions on creating, interpreting, and processing CWSR representations.

## License

This project is licensed under the MIT License.

See the [LICENSE](LICENSE) file for the complete license terms.

## Author

**Lican Huang**

Research interests include artificial intelligence, computational knowledge representation, notation systems, and cross-domain knowledge reconstruction.

For academic reference, please cite the publication listed above.

## Experimental multi-style CWSR and ANDR extension

This version adds an experimental five-style registry and an ANDR
(Autonomous Notation Discovery and Reconstruction) proposal workflow.

Supported style identifiers:

- `kaishu` / 楷书 — existing project source style
- `xingshu` / 行书
- `caoshu` / 草书
- `lishu` / 隶书
- `zhuanshu` / 篆书

The original Kaishu character library remains the only supplied character
library. The four additional styles are represented initially by research
profiles and character-level conversion tasks. These are not claimed to be
historically validated character templates.

### Generate bootstrap proposals (no LLM required)

From the repository root:

```bash
python -m agents.expand_styles
```

The command creates `andr_output/` with one style proposal per script and
character-level tasks based on the actual source Kaishu templates.

### Enable an LLM

The LLM adapter uses an OpenAI-compatible Chat Completions endpoint:

```bash
export CWSR_LLM_BASE_URL="https://api.openai.com/v1"
export CWSR_LLM_MODEL="your-model-name"
export CWSR_LLM_API_KEY="your-api-key"
python -m agents.expand_styles --llm
```

Do not commit API keys. The LLM output is treated as a proposal and must be
checked against authoritative references, real examples, and independent
rendering or expert evaluation before it is accepted as a target-style
character template.

### Tests

```bash
python -m unittest discover -s tests -v
```

### Schema and evidence policy

CWSR schema version `2.0` preserves the four existing representational
dimensions: stroke, character, composition, and performance. Style-specific
extensions are additive. Every generated proposal records its provenance
and starts with validation status `not_validated`.


### Cross-style stroke inventory (experimental)

CWSR 0.2 adds a shared stroke-identity inventory with style-dependent realization
dimensions for all five script families. It currently catalogs basic strokes
and compound/variant strokes, and records whether a corresponding renderer
method exists in the current implementation.

The inventory deliberately separates:
- **Stroke identity:** the semantic name/family of a stroke.
- **Style realization:** how that stroke is shaped, connected, turned, entered,
  and finished in a particular script.
- **Geometry:** coordinates, control points, segments, and spatial relations.
- **Execution:** brush direction, pressure, speed, lift events, and ink behavior.
- **Evidence:** references, examples, confidence, and validation status.

The inventory is an extensible research taxonomy, not a claim that the five
scripts share one closed or historically universal list. Style-specific
dimensions are hypotheses for systematic investigation. No missing geometry
or historical forms are fabricated.

Inspect the inventory:

```bash
python -m agents.expand_styles --list-strokes
```

Generate style proposals with the inventory included in each proposal:

```bash
python -m agents.expand_styles
```

Configure an OpenAI-compatible endpoint from the command line or environment:

```bash
export CWSR_LLM_API_KEY="..."
export CWSR_LLM_MODEL="..."
python -m agents.expand_styles --llm --base-url "https://api.openai.com/v1" --model "..."
```

The adapter is endpoint-compatible; provider-specific model names and endpoint
requirements must be checked with the provider. API keys should be supplied
through environment variables and never committed to the repository.


## Automatic character notation generation and image rendering

CWSR 0.2 adds an experimental character-generation pipeline. It creates a
machine-readable CWSR notation document first, then renders SVG and (when
CairoSVG is installed) PNG images from that notation.

### Generate the bundled test character

```bash
python -m agents.generate_character 永 --styles all
```

The output is written to `generated/永/` and includes, for each style:

- `永_<style>.cwsr.json` — generated CWSR notation
- `永_<style>.svg` — vector image rendered from that notation
- `永_<style>.png` — raster preview, if CairoSVG is installed
- `manifest.json` — files, stroke counts, and generation provenance

The repository includes `character_lib/kaishu/永.candidate.json` as an
experimental bootstrap geometry seed. The original `永.json` source template
is preserved. The candidate seed is not independently validated.

### Generate a character not present in the local library

Configure the existing OpenAI-compatible LLM adapter:

```bash
export CWSR_LLM_BASE_URL="https://api.openai.com/v1"
export CWSR_LLM_MODEL="your-model-name"
export CWSR_LLM_API_KEY="your-api-key"

python -m agents.generate_character 龘 --styles all --llm
```

The LLM is asked to produce a complete ordered stroke list and 1..9 grid
geometry. CWSR validates the JSON structure and coordinate bounds, then renders
images from the returned notation. This validation does not prove that stroke
order, character form, or calligraphic style is historically correct.

### Important limits of the no-LLM preview

When a character already has a Kaishu source template and `--llm` is omitted,
CWSR can reuse its stroke topology for the five output previews. For Xingshu,
Caoshu, Lishu, and Zhuanshu, this first version applies style-conditioned
rendering presets but does not reconstruct authentic historical style-specific
stroke forms. The notation provenance records this limitation and every output
remains `not_validated`.

For a character with no local template, `--llm` or a reviewed source template is
required. The initial command handles one Chinese character per run.

### Generated test example

See `examples/generated/永/` for the notation documents and rendered images
created by this pipeline.

## CWSR 0.4-alpha: style-specific stroke simulation

The character-generation renderer now uses `real_calligraphy/cwsr_simulator.py`.
It simulates a variable-width brush footprint from the CWSR stroke trajectories,
with separate experimental profiles for Kaishu, Xingshu, Caoshu, Lishu, and Zhuanshu.

The generator no longer silently reuses Kaishu topology for another script. If a
requested script has no character template, provide a style-specific reviewed
notation or use `--llm` to create an unvalidated candidate:

```bash
python -m agents.generate_character 永 --styles kaishu
python -m agents.generate_character 永 --styles all --llm
python -m unittest discover -s tests -v
```

See [docs/STROKE_SIMULATION_REWRITE.md](docs/STROKE_SIMULATION_REWRITE.md) for
the simulation model, style assumptions, limitations, and reference-data needs.

## Web-reference learning experiment: 龍 (0.4.2-alpha)

The `reference_data/龍/sources.json` registry records web-discovered examples for all five
scripts. The Cidianwang and SFTJ catalogues identify specific calligraphers and source works
for 楷书、行书、草书、隶书 and 篆书. Catalogue pages are discovery indexes; their images are
not assumed to be reusable. Check rights for each selected image before copying or redistributing.

A five-script comparison chart by Syaoran is available from Wikimedia Commons under CC BY-SA
3.0 (the file page also offers GFDL). It is a comparative glyph chart, not authenticated dynamic
brush data. Fetch it with attribution metadata:

```bash
python -m agents.fetch_cc_reference_chart
```

For a rights-reviewed image saved locally, add it to the relevant style reference set:

```bash
python -m agents.ingest_reference_image 龍 kaishu ./long-kaishu.png \
  --source-url "SOURCE_IMAGE_OR_PAGE_URL" --artist "ARTIST" \
  --work "WORK" --rights "LICENSE_OR_PERMISSION_STATUS"
```

Preprocess the image:

```bash
python -m agents.analyze_reference_image ./long-kaishu.png \
  --output-dir reference_analysis/龍/kaishu
```

The image analyzer creates a binary mask and connected-region report. It does not equate
connected components with strokes and does not claim to recover stroke order, brush trajectory,
pressure, speed or brush angle from a static image. Those require expert/source annotation or
dynamic writing data. See `reference_learning/README.md` and `reference_data/龍/sources.json`.
