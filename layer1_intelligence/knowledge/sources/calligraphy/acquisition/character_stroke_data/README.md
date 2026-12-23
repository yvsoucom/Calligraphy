Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Character-Level Standard Stroke Data

This directory contains per-character standard stroke geometry/order and later semantic classification for the 24 main-text character occurrences in 快雪時晴帖.

## Source dataset

Use the upstream [Make Me a Hanzi](https://github.com/skishore/makemeahanzi) project:
- `graphics.txt`: stroke outline paths and median paths in source writing order; Arphic Public License.
- `dictionary.txt`: character decomposition and component mappings; LGPL-3.0-or-later with applicable Unihan notices.

The two files have distinct licensing. Preserve their notices and do not assume one license covers both.

## Extract

Download the upstream files from the source repository, then run from the project root:

```bash
python -m layer1_intelligence.notation_authoring.reference_source.character_stroke_data.extract_make_me_a_hanzi \
  --graphics /path/to/graphics.txt \
  --dictionary /path/to/dictionary.txt
```

The output is `kuai_xue_shi_qing_standard.json`.

## Interpretation limits

- The graphics array order is the dataset's standard/font-derived order, not Wang Xizhi's historical order in this manuscript.
- The graphics file provides geometry and median paths, not reliable semantic names for each stroke. Semantic labels such as 橫、豎、撇、捺 require a separate geometry/component classification and review.
- The dictionary decomposition is a structural aid, not a substitute for a specialist character-form analysis.
- Exact traditional forms are queried; missing rare characters are reported rather than replaced by simplified forms or guessed.
- The 24 occurrences include repeated characters. The manifest preserves occurrence indices; extracted reference data is keyed by unique character.
