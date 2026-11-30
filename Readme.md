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
