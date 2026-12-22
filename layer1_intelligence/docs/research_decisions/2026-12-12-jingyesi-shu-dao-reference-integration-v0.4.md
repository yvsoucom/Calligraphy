# 《静夜思》 Full-Work Score v0.4 — Shu Dao Reference Integration

**Date:** 2026-12-12  
**Branch:** `research/three-layer-agi`  
**Status:** Full-work structural draft; stroke geometry and stroke-type transcription pending

## User request

Use the project's Shu Dao score machine JSON and PDF as references, and expand Li Bai's 《静夜思》 example across the complete range from stroke types to the whole artwork. Keep the human score understandable and the machine representation explicit.

## Reference files located

The user supplied a slightly shortened path. The actual repository location is:

- `layer2_notation/notation_instance/shu_dao_score/raw_shu_dao_score1/shu_dao_score.json`
- `layer2_notation/notation_instance/shu_dao_score/raw_shu_dao_score1/shu_dao_score.pdf`

The JSON uses four top-level areas: beginning/description, paragraph, Art/Whole, and line-by-line sequence. Its character records demonstrate structure, component composition, hints, stroke lists, stroke types, stroke rhythm, stroke art, artist action and start/end coordinates. The PDF is the companion human visual reference.

Also reviewed:
- `layer2_notation/notation_instance/shu_dao_score/authored_shu_dao_score1/shu_dao_score_authored.json`, which emphasizes source snapshots, provenance, explicit review states and non-fabrication of unknowns.
- Existing Kaishu character records for 永、和、九、年.

## Design decision

Use the Shu Dao score's expressive breadth as a reference, but do not copy its Wang Xizhi-specific annotations into Li Bai's poem. The Li Bai example is a beginner Kaishu teaching score, not a Wang Xizhi imitation score.

The v0.4 machine score includes:
1. Beginning/metadata and poem text.
2. Global stroke-family taxonomy and stroke-event schema.
3. Character structure for every occurrence (20 occurrences, 17 unique characters), with component/topology proposals and fields for proportion, center of gravity, spacing, density and white space.
4. Stroke-event slots for each character, with provisional standard-form stroke-count expectations and explicit untranscribed type/order/geometry fields.
5. Character composition and brush-action semantic fields.
6. Four line systems with continuous music-like rhythm.
7. Page layout (vertical writing, right-to-left columns).
8. Art/Whole materials, paper, brush, ink, inkstone, breath/body coordination, gesture, ink state, whole-work artistic arc and final release.

## Evidence and licensing

The project's raw Shu Dao JSON is treated as an unreviewed reference, not as proof that every stroke annotation is correct. Character stroke geometry must come from an identifiable source with its license recorded. Make Me a Hanzi provides stroke paths and medians for thousands of characters; its graphics are derived from Arphic fonts and carry the Arphic Public License. Do not copy those graphics into this MIT-licensed repository without preserving the applicable license and notices. The source dataset's coordinate convention must be normalized carefully.

A static reference does not prove historical pressure, speed, brush angle or motion. Distinguish source observation, standard teaching knowledge, editorial performance choices, simulation inference and unknowns.

## Current validation

- 20 poem character occurrences, 17 unique characters, four line systems.
- Every occurrence has structure fields and stroke-event slots.
- Whole-art materials, page, continuous rhythm and performance fields are present.
- Stroke types, order and vector geometry are not yet verified; machine execution remains disabled.

## Next step

Acquire and license-check the stroke path dataset for all 17 unique characters; map each stroke to the CWSR stroke-family taxonomy; visually inspect stroke order and component structure; then update the human PDF and Layer 3 renderer from the same JSON source.
