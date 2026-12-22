# Legacy notation-authoring utilities

These modules are retained for historical reproducibility and inspection. They are not the active CWSR v1.2.0 authoring pipeline.

Use `layer1_intelligence.notation_authoring.general_cwsr_composer` for new CWSR v1.2.0 work.

## Archived modules

- `cwsr_instance_authoring.py` — CWSR v1.0.0 migration-candidate validator/builder; its schema is archived.
- `score_authoring.py` — Wang Xizhi 快雪時晴帖 authoring against the legacy Shu Dao JSON structure.
- `score_symbol.py` — pre-v1.2 symbolic score compiler dependent on the retired standalone `symbols.json` registry.
- `rawscoregen.py` and `raw_score_gen/` — preliminary image-extraction/orchestration workflow. Its output is an unreviewed extraction candidate, not validated notation.

The archive preserves source behavior except for the archived `rawscoregen.py` import path and repository-root path constants in moved scripts, which were adjusted for the additional `legacy/` directory level. Historical commands and output formats are not active interfaces.

## Deliberately retained outside this archive

- `notation_authoring/score_json/` remains in its current location because the existing `cwsr.py` entry point imports it.
- `layer1_intelligence/agents/gen_score_agent.py` remains in place because `cwsr.py` imports it.
- `libai_jingyesi_v12_scenarios.py` remains an active regression-fixture generator and delegates shared composition to the general composer.
- The v1.2.0 composer and its tests remain active.

Do not restore archived modules as competing production authoring paths. Any future migration or deletion requires a separate consumer and artifact audit.
