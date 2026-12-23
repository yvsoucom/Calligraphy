# Archived `score_symbolic` compatibility package

This package preserves the former `notation_system_develop/score_symbolic/` import wrappers for historical reference.

The wrappers contain no notation research, symbol taxonomy, score-authoring engine, or renderer implementation. The actual historical PDF renderer is maintained under `layer1_intelligence/notation_authoring/rendering/pdf/legacy_symbolic/`, because its responsibility is presentation of legacy notation documents.

The old `notation_system_develop.score_symbolic` import path is retired. The root `cwsr.py` pipeline imports the renderer from its current Layer-1 notation-authoring location. New CWSR v1.2.1 score documents must use `general_cwsr_composer.py` and the current CWSR PDF renderer, not this archive.

Retain this package only as migration history. Do not add new features here.
