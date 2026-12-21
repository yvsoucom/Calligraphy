## 2026-12-19 — Registering 田英章 as a Contemporary Calligraphy Reference

**Record type:** Curated discussion summary; source conversation link supplied by the user.

### User clarification
- The artist intended by the name “Ying Zhang” is **田英章 (Tian Yingzhang)**.
- The user wants the linked Calligraphy-project conversation treated as a source reference for the intended calligraphy example/model.

### Source conversation
- User-provided conversation URL: https://chatgpt.com/g/g-p-6b204afb4790819180fcb068e88912f6-calligraphy/c/6b25c694-2618-83ec-830f-674b014852ec
- Conversation ID: `6b25c694-2618-83ec-830f-674b014852ec`
- Retrieval status: the URL and identity clarification are recorded, but the full transcript has not been retrieved or independently inspected. Do not describe it as a verified transcript or infer an exact work title from the URL.

### Verified identity and scope
- 田英章 (1950–2024) was a contemporary Chinese calligrapher, particularly associated with 欧楷, a modern regular-script practice rooted in 歐陽詢's tradition.
- Publisher catalogue records identify him as author of modern regular-script and running-script instructional materials.
- He is a **contemporary pedagogical/style reference**, not a historical master and not a representative of all 楷書.
- The exact work/image intended by the linked conversation remains to be identified.

### Decisions
- [ACCEPTED] Register 田英章 as a contemporary calligrapher in the Layer-1 source catalogue.
- [ACCEPTED] Keep the 田英章 modern-reference track distinct from the 顏真卿 historical-master pilot.
- [ACCEPTED] Do not add an image or work record until its exact identity, edition, source and rights are established.
- [ACCEPTED] Distinguish 毛筆 and 硬筆 materials; do not mix their execution evidence.
- [ACCEPTED] A publicly viewable copybook or conversation link does not establish permission to redistribute images or use them for training.

### Supporting public references
- Shanghai Jiao Tong University Press, 当代书坛名家钢笔书法教程（第一辑）: https://www.jiaodapress.com.cn/Data/BookContent/12495
- Shanghai Jiao Tong University Press, 田英章硬笔书法入门教程（楷书笔画偏旁）: https://www.jiaodapress.com.cn/Data/BookContent/12111
- The Paper, 2024-09-29 report on his death: https://www.thepaper.cn/newsDetail_forward_28895607

### Open work
- Retrieve and inspect the linked conversation transcript.
- Identify the exact 田英章 work/copybook/image referenced there.
- Confirm whether the intended medium is 毛筆楷書 or 硬筆楷書.
- Verify edition-level and image-level rights before acquisition or use.

## 2026-12-21 — Li Bai 《静夜思》 Human and Machine Scores v0.8.0

**Record type:** User-requested score generation and project decision record  
**Branch:** `research/three-layer-agi`

### User request
Use Li Bai's moonlight poem 《静夜思》 as the example, generate both human-readable and machine-readable scores, and save this discussion.

### Canonical work and score
- Work: 李白《静夜思》 — 床前明月光，疑是地上霜。举头望明月，低头思故乡。
- Script: 楷书 (Kaishu), beginner teaching track.
- Canonical Layer-2 machine score: `layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_machine_score_v0.8.0.json`.
- Human-readable PDF output: `libai_jingyesi_kaishu_human_score_v0.8.0.pdf`, generated from the canonical JSON by the generic Layer-1 CWSR compiler.
- The PDF is configured as a GitHub Actions artifact named `libai-jingyesi-human-score-v0.8.0`.

### Accepted architecture
- The machine-readable JSON is authoritative.
- The human PDF is compiled from that same JSON; do not author a separate, divergent human score.
- The score preserves the hierarchy whole-work → page → line → character → stroke and the three dimensions structure, rhythm and performance.
- Layer 2 expresses traditional calligraphy knowledge qualitatively. Geometry, grids, coordinates, vector paths and measured physical forces remain outside this score and belong to Layer 3 implementations.
- The four poem lines remain four score systems. The human score uses symbolic Structure, Rhythm and Performance lanes, plus the symbol-key page.
- The current 6/4 beat model and tempo/dynamic cues are explicitly editorial teaching choices, not claims about Li Bai's historical writing performance.

### Evidence and limitations
- v0.8.0 promotes the source-grounded candidate containing primary stroke-sequence data for the 17 unique character types in the poem.
- Character component topology for many glyphs remains provisional. The component trees for 疑、霜、望 still require visual/domain review.
- Compound-stroke subtype mapping, per-stroke brush entry/exit, 提按, brush angle, speed, ink state and trajectory are not fully verified.
- Any null, unknown, unverified or pending field must remain explicit; the score must not invent missing brush behavior.
- This is a symbolic teaching/performance score, not yet a machine-executable brush trajectory or a reproduction of Li Bai's original calligraphy.

### Implementation
- Added the canonical machine-score JSON at the path above, based on the existing v0.8.0 source-grounded candidate.
- Updated `.github/workflows/layer1-tests.yml` to compile the PDF with `tools/render_cwsr_score.py` and upload it as a workflow artifact.
- CI is expected to run on this branch push. The PDF artifact is available only after the workflow completes successfully; generation and visual review must not be claimed before that result is confirmed.
- Existing candidate fixture is retained as provenance/history.
- `master` remains untouched.

### Next validation
- Confirm the branch workflow succeeds, including PDF compilation and the full unittest suite.
- Inspect the generated PDF for CJK/symbol glyph coverage, page breaks, stroke-row readability and all 20 character occurrences.
- Obtain qualified Kaishu review of stroke sequences, component structures and brush-performance annotations before promoting this score beyond draft status.

## 2026-12-21 — Store Li Bai Human PDF Beside Canonical Machine Score

**Record type:** User-requested repository layout decision and implementation
**Branch:** research/three-layer-agi

### User request and decision
- User asked where the generated PDF is and whether it should be stored in the same directory as its machine-readable JSON.
- [ACCEPTED] Keep the human-readable PDF beside its authoritative machine-readable JSON so the two representations of the same notation instance are discoverable together.

### Canonical paired files
- Machine score: layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_machine_score_v0.8.0.json
- Human score: layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_human_score_v0.8.0.pdf
- The PDF remains a generated view compiled from the JSON; it is not independently authored and must be regenerated whenever the JSON score changes.

### CI implementation
- Update the branch workflow to render the PDF directly into the canonical instance directory, upload that same file as a workflow artifact, and commit the generated PDF on push events so it is present in the Git repository alongside the JSON.
- Use the repository's GitHub Actions token with contents write permission; the generated-file commit uses a skip-CI marker to avoid a recursive workflow run.
- Pull-request runs may generate and upload the PDF but do not push commits.
- Preserve master as untouched baseline.

### Validation
- Confirm the PDF is committed at the canonical path and inspect the next workflow run, including the full test suite.

## 2026-12-21 — Consolidate Layer 2 Shu Dao Score Directory

**Record type:** User-requested repository cleanup  
**Branch:** research/three-layer-agi

### Decision and implementation
- User confirmed that the Layer 2 Shu Dao score area should retain only one top-level score directory, named `shu_dao_score1`, and remove the other sibling subdirectories.
- Renamed the former `raw_shu_dao_score1` directory to `shu_dao_score1` by preserving its Git tree and contents.
- Removed the sibling directories `authored_shu_dao_score1`, `legacy_authored_scores`, and `legacy_raw_score_examples`.
- Retained the existing raw score JSON/PDF/SVG files and the nested AI score records/renders under the single canonical directory.
- The cleanup applies only to `research/three-layer-agi`; `master` remains untouched.

### Canonical location
`layer2_notation/notation_instance/shu_dao_score/shu_dao_score1/`

### Validation
- Inspected the committed recursive Git tree after the change.
- Confirmed that `shu_dao_score1` is now the only top-level subdirectory under `shu_dao_score`.
