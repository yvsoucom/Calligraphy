Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Layer-1 Agent Compatibility

The historical `gen_score_agent.py` implementation has moved to
`layer3_implementation/real_calligraphy/legacy_ai_artist.py` because it fills
brush-performance and realization parameters rather than researching or
authoring notation systems.

This package retains `gen_score_agent.py` as a compatibility re-export for
older callers. New code should import the Layer-3 implementation directly.

The legacy generator uses heuristic defaults and random variation. Its output
must not be treated as source-observed, historically verified, or canonical
CWSR data.
