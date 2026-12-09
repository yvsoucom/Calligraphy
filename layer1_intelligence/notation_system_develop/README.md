# Notation System Development

This package is responsible for researching, designing, comparing, validating, and evolving notation systems.

## Responsibilities

- Gather notation requirements and representative use cases.
- Compare alternative notation concepts and design choices.
- Define and revise notation vocabularies, symbols, grammar, semantics, constraints, and validation criteria.
- Maintain design rationale, alternatives, evidence, and version history.
- Produce reviewed notation-system specifications for use by notation authoring and downstream layers.

## Boundary

This package develops the notation language itself. It does not own the concrete calligraphy scores authored with that language. A proposed change becomes authoritative only through an explicit specification/version update; authoring feedback must not silently alter the active specification.

## Planned interfaces

Detailed data models, agents, workflows, and tests remain to be designed. This directory establishes the package boundary only.
