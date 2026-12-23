# Legacy CWSR PDF renderers

This package contains schema-specific renderers retained only for historical score reproduction and regression.

- `cwsr_score_renderer_v1.py` renders forward-only CWSR v1.0.0 instances. It validates through the archived Layer-1 v1.0.0 authoring validator and uses the manifest-loaded domain taxonomies. It is not used for new authoring.

The public `cwsr_score_renderer.py` dispatcher retains schema-version routing for compatibility, but imports this renderer from the explicit `legacy` package. The canonical CWSR v1.2.1 compiler remains `../cwsr_score_renderer_v1_2_1.py`.

Pre-v1.0.0 score rendering is still embedded in the dispatcher because it shares normalization and symbol-registry helpers with that compatibility path. It has not yet been split into a separate module; do not treat the dispatcher fallback as a current notation contract.
