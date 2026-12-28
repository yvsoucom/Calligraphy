Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Legacy notation-authoring utilities

These modules and example-specific artifacts are retained for historical reproducibility and inspection. They are not active authoring interfaces or authoritative calligraphy references. The active score contract is CWSR v1.2.1.

Use `layer1_intelligence.notation_authoring.general_cwsr_composer` for new CWSR v1.2.1 work.

## Archived modules

- `cwsr_instance_authoring.py` — CWSR v1.0.0 migration-candidate validator/builder; its schema is archived.
- `score_authoring.py` — Wang Xizhi 快雪時晴帖 authoring against the legacy Shu Dao JSON structure.
- `score_symbol.py` — pre-v1.2 symbolic score compiler dependent on the retired standalone `symbols.json` registry.
- `rawscoregen.py` and `raw_score_gen/` — preliminary image-extraction/orchestration workflow. Its output is an unreviewed extraction candidate, not validated notation.
- `score_json/` — legacy Shu Dao JSON score generator and character-template loader. It is retained for historical reproduction, not new CWSR authoring.
- `examples/requests/` — superseded Li Bai 《静夜思》 JSON/text request variants, including the former JSON CLI request. They are retained as historical request examples and are not active inputs. The sole active request for the current regeneration workflow is `../requests/libai_jingyesi_kaishu.txt`.

The archive preserves source behavior except for the archived `rawscoregen.py` import path and repository-root path constants in moved scripts, which were adjusted for the additional `legacy/` directory level. Historical commands and output formats are not active interfaces.

## Compatibility paths

- `notation_authoring/score_json/` remains as compatibility re-exports; the implementation now lives in `legacy/score_json/`.
- `layer1_intelligence/agents/gen_score_agent.py` remains as a compatibility re-export; the implementation now lives in Layer 3 because it generates realization parameters.
- No active `libai_jingyesi_v1_2_1_scenarios.py` fixture generator is present on this branch. Older Li Bai scenario requests and test artifacts are archived under `examples/requests/`, `legacy/tests/`, and Layer-2 legacy instance directories. New generation uses only the approved plain-text request and the general composer.
- The v1.2.0 composer and its tests remain active.

Do not restore archived modules as competing production authoring paths. Any future migration or deletion requires a separate consumer and artifact audit.
