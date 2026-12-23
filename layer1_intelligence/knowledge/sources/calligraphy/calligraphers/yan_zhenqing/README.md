Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Yan Zhenqing Regular-Script Learning Corpus

## Purpose

This is the first master-specific corpus curation stage. The goal is to learn from multiple works attributed to 顏真卿 (Yan Zhenqing), then write arbitrary unseen text in a learned Yan-style regular script. It is not a fixed-text conversion benchmark and does not claim exact reproduction of Yan's hand.

## Organization

- `corpus.json` — multi-work source manifest, provenance, rights, confidence, caveats and corpus roles.
- `works/<work_id>/work.json` — work- and witness-specific metadata.
- `works/<work_id>/images/` — immutable original source assets, one directory per work/witness.
- `download_corpus.py` — downloads only records explicitly marked `download_allowed: true`; refuses to overwrite existing originals and writes SHA-256/retrieval data to `download_report.json`.
- `download_report.json` — historical retrieval report; original retrieval dates and hashes are retained.

## Existing acquired assets

- **顏家廟碑** — The Met object 1977.375.14a–d, a 20th-century rubbing. The Open Access image is present under `works/yan_family_temple_stele_met/images/`; the report records SHA-256 `cddd29cfe88163bb2c4e57b95632cf8d013c5b687418f08fdb891248063941fd`. The work's historical transmission/authenticity remains subject to scholarly discussion.
- **多寶塔碑** — Smithsonian Freer object F1976.26, a 20th-century rubbing. A previously acquired image is retained under `works/duobao_pagoda_stele/images/`, but the media rights record is conflicting. It is not cleared for redistribution or training until the individual media rights are resolved.

## Metadata-only candidates

- **大字麻姑仙壇記（何紹基舊藏本）** — CUHK Art Museum object 1994.0061; metadata only until image reuse rights are confirmed.
- **顏勤禮碑** — Smithsonian object F1980.31.1a–d; media usage conditions and scholarly authenticity/transmission discussion remain unresolved. It is excluded from gold-standard training pending review.

## Download

From the repository root:

```bash
python layer1_intelligence/knowledge/sources/calligraphy/calligraphers/yan_zhenqing/download_corpus.py
```

The script stores files under `works/<work_id>/images/`. It only downloads records marked `download_allowed: true`, refuses to overwrite existing originals, computes SHA-256 and records source URL, byte count and file path. Rights-pending assets remain skipped.

## Training discipline

- Do not treat a rubbing as an autograph manuscript or the original stele.
- Preserve each witness as its own source record; do not merge different recuts or editions as if identical.
- Do not infer actual historical brush pressure, speed, angle, pen lifts or trajectories from static image pixels.
- Do not label character/stroke segmentation as ground truth until reviewed.
- Split datasets by complete work/source witness to prevent train/test leakage.
- The current assets establish acquisition/provenance handling only; they are not a sufficient expert-reviewed training dataset.

## Sources

- Smithsonian, The Duobao Pagoda Stele: https://asia-archive.si.edu/object/F1976.26/
- The Met, Yan Family Temple Stele: https://www.metmuseum.org/art/collection/search/64029?showOnly=openAccess
- CUHK Art Museum, 大字麻姑仙壇記: https://www.artmuseum.cuhk.edu.hk/zh/collections/results/detail/8454
- Smithsonian, Yan Qinli Stele: https://asia.si.edu/explore-art-culture/collections/search/edanmdm%3Afsg_F1980.31.1a-d/
- National Palace Museum research, authenticity/transmission of Yan Qinli and Yan Family Temple steles: https://www.npm.gov.tw/NewChineseArtDownload.ashx?bid=4016
- Tokyo National Museum, Yan Zhenqing and the Calligraphy of the Tang Dynasty: https://www.tnm.jp/modules/r_free_page/index.php?id=1767&lang=en
