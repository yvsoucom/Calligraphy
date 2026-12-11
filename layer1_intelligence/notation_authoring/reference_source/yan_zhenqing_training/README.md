# Yan Zhenqing Regular-Script Learning Corpus

Copyright (c) 2025-2026 Lican Huang  
Licensed under the MIT License. See the project-root LICENSE.

## Purpose

This is the first master-specific corpus curation stage. The goal is to learn from multiple works attributed to 顏真卿 (Yan Zhenqing), then write arbitrary unseen text in a learned Yan-style regular script. It is not a fixed-text conversion benchmark and does not claim exact reproduction of Yan's hand.

## Files

- `corpus.json` — source-work records, provenance, rights, confidence, caveats and corpus roles.
- `download_corpus.py` — downloads only records explicitly marked `download_allowed: true`; computes SHA-256 and writes a local `download_report.json`.
- `images/` — created locally by the downloader. Source images are not committed by this metadata-only change.

## Initial source candidates

1. **多寶塔碑** — Smithsonian Freer Gallery object F1976.26. The page dates the inscription to 752, identifies Yan Zhenqing, describes the item as a 20th-century rubbing, and states CC0 1.0 for the image. This is a core starter image candidate.
2. **顏家廟碑** — The Met object 1977.375.14a–d. The Met marks its image Public Domain / Open Access. This is a second core starter image candidate, but it is a later rubbing, not the original stele.
3. **大字麻姑仙壇記（何紹基舊藏本）** — CUHK Art Museum object 1994.0061, catalogued as a Song rubbing of Yan's 771 inscription. It is a high-priority research candidate, but no open image reuse license is confirmed; metadata only until permission is established.
4. **顏勤禮碑** — Smithsonian object F1980.31.1a–d. The museum attributes it to Yan and dates the inscription 779, but its media carries usage conditions. A National Palace Museum research article discusses authenticity and transmission debates. It is explicitly excluded from gold-standard training pending review.

## Download

From the repository root:

```bash
python layer1_intelligence/notation_authoring/reference_source/yan_zhenqing_training/download_corpus.py
```

The script retrieves only the two records marked `download_allowed: true`. It saves unchanged source files under `images/<work_id>/`, computes SHA-256 and records source URL, byte count and file path in `download_report.json`. If a source cannot be retrieved, it reports failure rather than substituting another image.

## Training discipline

- Do not treat a rubbing as an autograph manuscript or the original stele.
- Preserve each witness as its own source record; do not merge different recuts or editions as if identical.
- Do not infer actual historical brush pressure, speed, angle, pen lifts or trajectories from static image pixels.
- Do not label character/stroke segmentation as ground truth until reviewed.
- Split datasets by complete work/source witness to prevent train/test leakage.
- A two-image starter corpus is not enough to train or validate a generative model. It establishes the acquisition and provenance workflow only.

## Sources

- Smithsonian, The Duobao Pagoda Stele: https://asia-archive.si.edu/object/F1976.26/
- The Met, Yan Family Temple Stele: https://www.metmuseum.org/art/collection/search/64029?showOnly=openAccess
- CUHK Art Museum, 大字麻姑仙壇記: https://www.artmuseum.cuhk.edu.hk/zh/collections/results/detail/8454
- Smithsonian, Yan Qinli Stele: https://asia.si.edu/explore-art-culture/collections/search/edanmdm%3Afsg_F1980.31.1a-d/
- National Palace Museum research, authenticity/transmission of Yan Qinli and Yan Family Temple steles: https://www.npm.gov.tw/NewChineseArtDownload.ashx?bid=4016
- Tokyo National Museum, Yan Zhenqing and the Calligraphy of the Tang Dynasty: https://www.tnm.jp/modules/r_free_page/index.php?id=1767&lang=en
