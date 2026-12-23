Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# 《静夜思》 Human–Machine Performance Score v0.3

**Date:** 2026-12-12  
**Branch:** research/three-layer-agi  
**Status:** Structured teaching draft; not yet stroke-executable

## Objective

Create one score that is easy for a human calligrapher to read and straightforward for software to parse. It describes the whole writing performance from the first character to the final brush lift, in the spirit of a musical score. The same semantic content is represented in a human PDF and a machine JSON file.

## Score organization

The poem is represented by four ordered systems, one per poetic line. Each system is one six-quarter-beat measure in a proposed 6/4 meter:

| Position | Notation | Duration | Meaning |
|---|---|---:|---|
| Characters 1–4 | Quarter-note character events | 1 beat each | Regular progression |
| Character 5 | Dotted-quarter character event | 1.5 beats | Phrase-ending extension |
| Phrase release | Eighth rest | 0.5 beat | Brush release, breath and transition |

Each line totals six quarter-note beats. The four lines form one continuous 24-beat score. The final rest represents a silent release after the last completed character; it is not another written glyph.

Per-line tempo, dynamic intention, accent cues and mood are included. These are adjustable editorial teaching choices, not claims about Li Bai's writing or a historical calligrapher's actual speed, pressure or gesture.

## Character structure is first-class data

Every character record reserves fields for component decomposition and structural type; component proportions and outer contour; center of gravity, baseline and main axis; internal spacing, stroke density and white-space balance; confidence and evidence references.

Structural type is not guessed from the glyph. Exact proportions and center of gravity remain pending until supported by a reviewed reference or explicitly labeled analysis.

## Stroke and performance data

Each character has a stroke-plan slot for verified stroke count, order and individual stroke events. Each event will eventually carry geometry and performance parameters such as brush entry, movement, pressure, angle, speed, lift/turn and ink state. Those fields remain unknown or untranscribed until established.

## Two reading directions

- The score timeline is read horizontally from left to right, system 1 through system 4, to make time and rhythm easy to understand.
- The proposed calligraphy page remains four vertical columns, read right-to-left and top-to-bottom. The timeline is a performance view, not a change to traditional page-reading order.

## Current status

- 20 characters; four systems; 24 quarter-note beats total.
- Every system's character durations and phrase rest sum to six beats.
- PDF and JSON share the same line order, per-character sequence, timing and editorial performance arc.
- Machine execution is explicitly disabled. A preview renderer may display sequence and timing, but may not claim to simulate verified brush writing.

## Evidence and next step

A static glyph or manuscript image does not by itself establish historical pressure, speed, brush angle, pen-lift timing or actual trajectory. Keep standard teaching knowledge, source observation, editorial choice, simulation inference and unknown information separate.

Next: analyze each of the 20 characters from reliable stroke-order and calligraphy references; review component structure and proportions; then author stroke-level events and map them to Layer 3 geometry and brush-state controls.

## Files

- Machine JSON: layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_machine_score_v0.3.json
- Human PDF: downloadable conversation artifact libai_jingyesi_kaishu_human_score_v0.3.pdf (not committed as a repository binary).
