# Legacy symbolic score PDF renderer

This package contains the historical symbol-drawing and PDF-rendering implementation previously located under `notation_system_develop/score_symbolic/`.

It belongs under `notation_authoring/rendering/pdf/` because it produces a human-readable representation of a legacy score. It does not define the canonical CWSR v1.2.1 notation grammar and does not generate physical brushwork.

The root `cwsr.py` legacy pipeline uses this renderer. The former `notation_system_develop/score_symbolic/` compatibility wrappers have been moved to `notation_system_develop/legacy/score_symbolic/`; the old import path is retired. New score sheets should use the current CWSR PDF renderer unless reproducing a legacy Shu Dao artifact.

The historical symbols and rendering behavior are retained without reinterpretation; unsupported brush-performance values remain legacy illustrative annotations, not source-verified facts.
