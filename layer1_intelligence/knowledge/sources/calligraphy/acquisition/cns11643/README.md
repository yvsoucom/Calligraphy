Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# CNS11643 stroke-order reference data

This directory contains a source snapshot and a focused extraction for the 24-character main text of Wang Xizhi's 快雪時晴帖.

## Files

- `kuai_xue_shi_qing_stroke_reference.json`: extracted 20 unique traditional characters, all 24 text occurrences, CNS code, Unicode, stroke count, numeric sequence, and five broad stroke labels.
- `source_snapshot/CNS_strokes_sequence.txt`: upstream CNS11643 sequence table.
- `source_snapshot/CNS_stroke.txt`: upstream CNS11643 stroke-count table.
- `source_snapshot/CNS2UNICODE_Unicode_BMP.txt`: CNS-to-Unicode BMP mapping needed to resolve the target characters.

## Stroke code mapping

The official CNS11643 attribute-data description defines the sequence digits as:

- 1 = 橫
- 2 = 豎
- 3 = 撇
- 4 = 點
- 5 = 折

These are five broad categories. The data does not distinguish all compound stroke forms (for example, 橫折鉤) and does not include stroke geometry or actual brush-motion trajectories.

## Provenance and license

The dataset is published by Taiwan's Ministry of Digital Affairs through the CNS11643 Full Character Library and Taiwan Government Open Data Portal:

- https://data.gov.tw/dataset/5961
- https://www.cns11643.gov.tw/
- Attribute format description: https://www.cns11643.gov.tw/pageView.jsp?ID=59&la=1

The official dataset is available under the Taiwan Open Government Data License, Version 1.0 (the official portal also describes a separate OFL-1.1 option for font files). This directory contains attribute data, not font software. Preserve source attribution when redistributing or using the data.

For this initial repository snapshot, the source text files were retrieved from the public mirror https://github.com/yintzuyuan/CNS11643-OpenData at commit `27a0ea7451215a4b4e5bad0fa1640977630e4b00`. The mirror identifies the Taiwan government open-data portal as its source. The official dataset page remains the authoritative provenance and license reference.

## Interpretation cautions

- These sequences are CNS11643 conventional character stroke-order references. They are not transcription of Wang Xizhi's brush-event sequence.
- Do not treat these five labels as a complete calligraphic stroke taxonomy.
- Keep this data separate from the witness-specific 行書 analysis, connected strokes, visual segmentation, rhythm, pressure, speed, and ink behavior.
- A character's sequence is keyed by its character/CNS code. Repeated occurrences in the帖 are preserved in the `occurrences` array.

## Validation status

- [IMPLEMENTED] Downloaded the relevant source tables into this repository snapshot.
- [IMPLEMENTED] Resolved all 20 unique characters in the 24-character main text.
- [IMPLEMENTED] Cross-checked each extracted sequence length against the CNS stroke-count table.
- [OPEN] Independent expert review of the conventional stroke classifications.
- [OPEN] Compare the standard sequence against the uploaded manuscript image when available; do not infer historical brush order from this dataset.
