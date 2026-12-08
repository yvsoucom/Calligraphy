# CWSR semantic, expert-knowledge-driven notation

Copyright (c) 2026 Lican Huang  
SPDX-License-Identifier: MIT

## Primary design decision

**Trajectory coordinates are not required author input.** CWSR's primary authoring representation is semantic: the writer specifies the character, script, stroke identities, brushwork intentions, stroke relationships, and structural/compositional knowledge.

The author does not need to supply a grid, triangulation, measured points, or a trajectory for every stroke. The execution backend is responsible for any geometric realization it can infer from the semantic notation, script conventions, and a selected historical/exemplar model.

This is an important separation:

- **Knowledge and notation:** what the stroke is, how it should be written, and how it relates to the character.
- **Execution planning:** expert-informed brush-action guidance derived from the knowledge catalog.
- **Geometric realization:** an implementation responsibility of a future rendering backend, not a requirement imposed on the author.
- **Validation:** compare the result with identified exemplars and expert assessment; do not label a heuristic result as authentic by default.

## Semantic API

The new package `real_calligraphy.semantic` exposes:

- `make_semantic_document(...)`: create a semantic character record without coordinates.
- `validate_semantic_document(document)`: validate semantic content and reject accidental geometry fields.
- `compile_execution_plan(document)`: combine the semantic record with the expert-knowledge catalog and produce an ordered brush-action plan.

Example:

```python
from real_calligraphy.semantic import (
    make_semantic_document,
    compile_execution_plan,
)

document = make_semantic_document(
    character="十",
    style="kaishu",
    tradition="唐楷",
    strokes=[
        {
            "stroke_type": "横",
            "role": "主笔",
            "brushwork": {
                "entry": "藏锋",
                "travel": "中锋行笔",
                "exit": "回锋",
            },
        },
        {
            "stroke_type": "竖",
            "role": "supporting",
            "brushwork": {
                "travel": "中锋行笔",
                "exit": "提笔出锋",
            },
        },
    ],
    structure={
        "relationship": "横竖相交",
        "balance": "稳定而有变化",
    },
)

plan = compile_execution_plan(document)
```

No trajectory, point list, grid cell, or triangulated mesh appears in this author-facing notation.

## What is and is not implemented

Implemented now:

1. Geometry-independent semantic character and stroke records.
2. Validation of five script identifiers and semantic stroke records.
3. Explicit stroke roles, brushwork intentions, connection semantics, structure, and composition fields.
4. Compilation into ordered, source-linked expert-guidance operations.
5. Tests proving that semantic records work without coordinates and reject embedded trajectory data.

**Not yet implemented:** a complete backend that can infer historically accurate geometry and render an arbitrary character from semantic notation alone. The current compiler returns an execution plan, not a finished image. A renderer still needs a character-structure model, stroke placement inference, and style/exemplar-specific realization rules. This limitation is explicit rather than hidden behind invented coordinates.

## Optional low-level geometry

The existing renderer's trajectory input remains available as an advanced backend interface for imported exemplars, manually authored motion capture, or debugging. It is not part of the primary semantic notation and is not required for normal knowledge authoring. The legacy 1–9 coordinate format remains for backward compatibility.

## Knowledge sources and evidence status

The evidence-aware catalog in `real_calligraphy/knowledge/catalog.py` records source titles, publishers, URLs, supported topics, and evidence types. It includes museum and university educational references, including:

1. Smithsonian National Museum of Asian Art, [China's Calligraphic Arts](https://asia-archive.si.edu/learn/chinas-calligraphic-arts/).
2. The Metropolitan Museum of Art, [Chinese Calligraphy](https://www.metmuseum.org/ja/essays/chinese-calligraphy).
3. Asian Art Museum Education, [An Introduction to Chinese Calligraphy: Scripts](https://education.asianart.org/wp-content/uploads/sites/6/2019/09/Chinese_Calligraphy_Scripts.pdf).
4. Peking University Library, [中国书法——从笔法到创作](https://www.lib.pku.edu.cn/2xxzzfw/26xwgg/261xwlb/04cd93dbe62b4897a3366a90fa68d88a.htm).
5. Guangdong Polytechnic Normal University, teaching material on 提按、中侧、藏露.
6. Shanghai University of Traditional Chinese Medicine, [中国汉字的书写艺术](https://hl.shutcm.edu.cn/2023/0325/c7613a165511/page.htm).
7. Tsinghua University Press, [楷书基本笔画教学材料](https://www.tup.tsinghua.edu.cn/upload/books/yz/096910-01.pdf).

These sources provide documented principles and terminology. They do not certify generated CWSR output as expert-authentic. A source-backed general principle, a computational interpretation, and an experimentally generated hypothesis must remain distinguishable.

## Five script families

CWSR treats 篆书、隶书、楷书、行书、草书 as distinct script families, with historical subtraditions where documented. A script family must not be confused with an individual calligrapher's personal style. The selected tradition or exemplar should constrain the realization.

## Next engineering stage

1. Add semantic character-component relationships and stroke-order conventions.
2. Build an automatic character-structure planner that infers relative placement from semantic relationships, without asking users for grid coordinates.
3. Build script- and exemplar-specific stroke realization rules.
4. Connect the execution plan to a renderer that internally generates geometry.
5. Validate with identified historical exemplars and qualified calligraphy reviewers.

## Tests

Run:

```bash
python -m unittest discover -s tests -p "test_semantic_notation.py" -v
python -m unittest discover -s tests -p "test_calligraphy_knowledge.py" -v
python -m unittest discover -s tests -p "test_stroke_taxonomy_simulation.py" -v
python -m unittest discover -s tests -v
```

These tests validate data structures and execution planning. They do not establish calligraphic authenticity or physical brush accuracy.


## Famous-work reference studies and independent brush-action engine

The branch now includes `real_calligraphy/knowledge/reference_works.py`, a preliminary reference-work catalog spanning all five scripts. Entries record attribution, period, documentary status, study targets, source institution, and cautions about copies, rubbings, anonymous inscriptions, and disputed attributions. It is a research index, not a claim that all reference images have been acquired or rights-cleared.

Initial references include Wang Xizhi's *Orchid Pavilion Preface* (studied through identified copies/rubbings because the original is lost), Gui Changshi's 1629 cursive interpretation in the Asian Art Museum collection, Yan Zhenqing's *Duobao Pagoda Stele*, the anonymous Han *Cao Quan Stele*, and the Qin small-seal tradition. The exact image edition for the stele and seal-script studies must be selected and recorded before quantitative scoring.

A new package, `real_calligraphy/execution/`, implements an independent semantic brush-action planner. It is not a wrapper around `cwsr_simulator.py`. It compiles semantic strokes into phases (凌空取势、起笔、行笔、转折、收笔、离纸), preserving explicitly supplied brushwork intent and applying script-family execution priorities. It requires no author-supplied coordinates and deliberately does not claim to render pixels yet.

Run its tests:

```bash
python -m unittest discover -s tests -p "test_reference_works_and_brush_engine.py" -v
```

### Evaluation discipline

The first evaluation pass should be a structured visual review against the same character or comparable character forms in a named reference edition. Review stroke identity, entry/travel/turn/exit, brush-tip and pressure intent, character balance, script-specific connections, rhythm/spacing, and historical consistency. Record each observation as (a) visible in the reference, (b) expert interpretation, or (c) implementation hypothesis. Do not compute a numeric accuracy score until reference images, character alignment, and a repeatable rubric are established. An AI self-review is useful for finding obvious mismatches, but is not a substitute for a qualified calligrapher's assessment.

The independent semantic engine currently produces brush-action plans, not final rendered characters. A separate semantic-to-structure and structure-to-rendering backend remains the next major implementation stage.


## Qualitative brush-dynamics simulation

The independent execution layer now includes `simulate_brush_dynamics`. It converts semantic stroke records and the documented script knowledge catalog into an ordered event sequence: preparation, entry, travel, optional turning, exit, and release. Each event records contact state, qualitative pressure intent, tip-control intent, direction class, connection semantics, and a relative action-clock interval.

The simulation is intentionally not a coordinate renderer. Authors do not provide grids, points, triangulations, or trajectories; no such geometry is fabricated by this module. Relative action weights are deterministic engineering units for sequencing only. They are not measured brush speeds or historical constants. The output is marked as qualitative and requires review against named exemplars.

The five script profiles are deliberately differentiated but conservative:
- **Kaishu:** measured tempo and distinct articulation.
- **Lishu:** measured tempo with model-dependent horizontal modulation; no automatic wave-tail is imposed on every horizontal.
- **Zhuanshu:** deliberate, continuous line control.
- **Xingshu:** flowing tempo with explicit disconnected, implied, or visible connection semantics.
- **Caoshu:** gesture-driven tempo, while abbreviation and continuity remain subject to the selected cursive convention.

Run the focused tests with:

```bash
python -m unittest discover -s tests -p "test_brush_dynamics.py" -v
```

This is an executable qualitative brush-action simulation, not yet a validated visual reconstruction of any historical calligrapher. Image rendering and exemplar-based image comparison remain separate stages.


## Character-level semantic analysis (first reviewed record: 龍)

The new `real_calligraphy.character` package exposes `analyze_character(character, style, tradition=None)`. It retrieves a sourced character record, builds the semantic stroke sequence, and produces a semantic notation document ready for the brush-dynamics engine. The author supplies only the character and script selection; the character's stroke sequence is retrieved from the knowledge record. No coordinates, grid, triangulation, or trajectory are requested.

The first record is traditional `龍` (U+9F8D), with 16 strokes. Its stroke sequence is based on the Taiwan Ministry of Education standard stroke-order learning reference. The component description is deliberately cautious: available references differ in how they describe the character's internal composition, so the record does not force a simplistic left-right decomposition. The record is explicitly marked as requiring expert review of the component model.

Example:

```python
from real_calligraphy.character import analyze_character
from real_calligraphy.execution import simulate_brush_dynamics

analysis = analyze_character("龍", "kaishu", tradition="唐楷")
simulation = simulate_brush_dynamics(analysis["semantic_document"])
print(analysis["stroke_count"], len(simulation["strokes"]))
```

Run:

```bash
python -m unittest discover -s tests -p "test_character_analysis.py" -v
```

This stage performs character lookup, stroke-order retrieval, semantic decomposition, and brush-action simulation. It does **not** yet produce a calligraphic image. Visual reconstruction must not be claimed until an internal geometry inference/rendering backend exists and its output has been compared with an identified exemplar. The National Palace Museum's digitized *Song Rubbing of the Duobao Pagoda Stele* record is a candidate reference source; its page identifies CC BY 4.0 image downloads. The exact character crop and image edition must still be selected and recorded before benchmarking.


Continuous integration installs the existing image-test dependency `Pillow` before running the complete unit-test suite. This is required by the repository's reference-image ingestion tests.


### Verified first Kaishu reference source

The reference registry now includes the National Palace Museum's *Song Rubbing of the Duobao Pagoda Stele* (P1947 / 故帖000019). The museum identifies Yan Zhenqing as the calligrapher, identifies the work as regular script, and documents a CC0 1-megapixel download and a CC BY 4.0 6-megapixel download option. The annotation record preserves the source and rights information but remains pending because the exact folio and 龍 glyph crop have not yet been identified and ingested. A rubbing is evidence of a transmitted inscription, not the original brush-written surface.

The 龍 stroke-count and standard-order record now points to the Taiwan Ministry of Education's specific 龍 stroke-order page (ID 40845), with a secondary sequence cross-check. This is a standard-script dictionary baseline; it must not be imposed unchanged on cursive or other historical realizations.

The first `龍` character record is currently enabled for **Kaishu only**. Requests for Xingshu, Caoshu, Lishu, or Zhuanshu are rejected until a separate script-specific stroke sequence and exemplar record have been reviewed. The 16-stroke standard-script sequence is not silently reused for scripts that transform or merge strokes.


### First visual source inspection

A Palace Museum exhibition-review plate reproduces a Northern Song rubbing of Yan Zhenqing's *Duobao Pagoda Stele*. The lower-right panel on printed page 117 contains the inscription phrase `有娠是生龍象之徵`, so the target glyph `龍` is locatable in a named, documented regular-script exemplar. The page also identifies the plate as a Northern Song rubbing in the Palace Museum collection. The plate's reuse rights are not established; it is recorded for visual scholarly inspection only and is not copied into the repository. The separate National Palace Museum P1947 record provides a rights-documented image source for subsequent authorized image ingestion.

The published plate describes the visual reference, but this is not yet a stroke-level expert annotation or a quantitative validation. The next renderer stage must use a rights-cleared crop and distinguish visible ink shape from the hidden brush trajectory.


### Rights-aware IIIF retrieval for the first Kaishu exemplar

The repository now includes `agents.fetch_iiif_album`, a small standard-library downloader for the National Palace Museum's P1947 *Song Rubbing of the Duobao Pagoda Stele*. It reads the museum's IIIF manifest, extracts canvas image services from Presentation API v2 or v3 structures, downloads selected pages through the IIIF Image API, and writes both the original manifest and a `provenance.json` record. It does not crop the character, generate geometry, or infer a brush trajectory.

The museum's catalogue page documents two image tiers: a 1-megapixel CC0 option and a 6-megapixel CC BY 4.0 option. The downloader records the CC BY attribution and requested service URLs; before redistributing a downloaded image or derived crop, verify the actual delivered dimensions/tier and retain the applicable attribution. The recommended attribution is:

> Song Rubbing of the Duobao Pagoda Stele, National Palace Museum, Taipei, CC BY 4.0 @ www.npm.gov.tw

Run from the repository root:

```bash
python -m agents.fetch_iiif_album --output-dir reference_sources/npm_p1947 --size full
```

To retrieve selected album pages only:

```bash
python -m agents.fetch_iiif_album --pages 2 --output-dir reference_sources/npm_p1947 --size full
```

The default manifest is the museum's P1947 IIIF endpoint. The downloader supports IIIF Presentation API v2 and v3 canvas structures and uses HTTPS for image-service requests. It saves `iiif_manifest.json`, page JPEGs, and `provenance.json` under the selected output directory.

The museum's published transcription contains the phrase `有娠是生龍象之徵`, which supplies a textual anchor for locating the target glyph among the album leaves. The album comprises 25 image pages. Visual inspection of the Wikimedia-hosted page-2 preview confirms that the inscription panel on album page 2 contains this phrase and the target glyph 龍. The full-resolution IIIF page still needs to be downloaded before creating a glyph crop.

This retrieval stage is not visual validation. After retrieval, page identification should combine the inscription's text sequence with visual inspection. Glyph isolation may use computer vision to propose a candidate region, but the final crop must be confirmed by a human reviewer. The annotation must distinguish (1) visible ink contour, (2) inferred stroke correspondence, and (3) hypothetical hidden brush motion. A rubbing records transferred ink traces and cannot directly reveal the original brush's full 3D movement or pressure history.

Run the focused manifest parser tests:

```bash
python -m unittest discover -s tests -p "test_iiif_album_downloader.py" -v
```


#### Page identification result

The target character has now been located on **album page 2**. The page preview shows the inscription phrase `有娠是生龍象之徵` in the left-hand panel; the glyph 龍 appears in the expected textual sequence. The page preview is a location aid, not the image asset used for rendering. The repository annotation records page 2, the transcription anchor, and the preview source. The full-resolution page image and a confirmed glyph crop remain pending.


## Initial five-script 龍 SVG reference set

The repository now includes `reference_data/龍/commons_svg_references.json`, an explicit source registry for five Commons vector glyphs:

| Script | File | Reference tradition |
|---|---|---|
| 楷書 | `龍-kai-Kaicheng.svg` | Kaicheng Stone Classics regular script |
| 行書 | `龍-xingshu.svg` | Semi-cursive Xingshu |
| 草書 | `龍-caoshu.svg` | Cursive Caoshu |
| 隸書 | `龍-clerical-han.svg` | Han clerical script; Commons metadata names 肥致碑 as exemplar |
| 隸書（alternate） | `龍 張遷碑.svg` | Zhang Qian Stele comparison glyph |
| 篆書 | `龍-seal.svg` | Shuowen seal script |

The Commons file pages identify these vector representations as public domain or CC0. For Lishu, the primary Han-clerical vector is sourced to 肥致碑 in its Commons metadata; the Zhang Qian Stele tracing is retained as an alternate comparison. The registry preserves the exact file-page URLs, download URLs, script traditions, and caveats. These are digital vector tracings, not original inscription images. The Caoshu SVG has a small nominal 64 × 64 canvas and must be inspected before fine contour analysis.

Fetch the five files from Wikimedia Commons:

```bash
python -m agents.fetch_commons_svg_references
```

Optional network controls:

```bash
python -m agents.fetch_commons_svg_references --timeout 45 --retries 3
```

The downloader validates the SVG XML and writes `provenance.json` containing the source metadata, file size, SHA-256 checksum, viewBox, dimensions, and path-element count. It does not infer stroke order or brush trajectories.

**Interpretation boundary:** these SVGs are initial vectorized shape references. Their paths describe visible digital contours, not historical writing trajectories, stroke order, pressure, speed, or brush-tip orientation. Use them for silhouette, proportion, contour, and cross-script comparison. Historical exemplars and expert review remain necessary before making claims about authentic calligraphic execution. Keep the SVG-derived shape analysis separate from inferred brush-action hypotheses.


### SVG contour inspection utility

The initial SVG references are now paired with `real_calligraphy.references.inspect_svg_bytes` and `inspect_svg_file`. These functions validate the XML root and report dimensions, viewBox, element counts, path count, path command histograms, fills, strokes, and transforms. They explicitly mark brush trajectory, stroke order, and pressure as **not inferred**.

The downloader validates each response before saving it, restricts downloads to HTTPS Wikimedia Commons URLs, writes files atomically, and records inspection metadata and SHA-256 checksums in its provenance file.

Run the focused tests:

```bash
python -m unittest discover -s tests -p "test_svg_inspector.py" -v
```

Run the complete test suite:

```bash
python -m unittest discover -s tests -v
```

This stage establishes a reproducible vector-reference inventory and conservative contour metadata. It is not yet a five-style brush reconstruction engine. The next stage is image/contour comparison against source exemplars, followed by script-specific semantic stroke models whose brush actions remain separately evidenced.


### Automatic glyph geometry analysis

After the SVG downloader has retrieved the reference files, the geometric inventory can be generated without manually inspecting each SVG:

```bash
python -m agents.analyze_calligraphy_references
```

The command scans every `.svg` file in `reference_sources/commons_long_svg/`, joins each file to `reference_data/龍/commons_svg_references.json` by exact filename, and writes `artifacts/龍_reference_analysis.json`. It samples line, quadratic Bézier, cubic Bézier, and elliptical-arc path segments; records per-path bounds and sampled contour length; records SHA-256 checksums and source metadata; and reports unapplied transforms and non-path graphic elements rather than silently treating them as analysed geometry. Smooth cubic and quadratic commands use their respective SVG control-point reflection rules. The JSON also contains aspect-preserving normalized contour samples, glyph-level shape descriptors, and pairwise symmetric Chamfer distances between sampled outlines. These are approximate vector-outline similarity measures, not pixel-overlap scores or evidence of brush motion.  The same command also writes `artifacts/龍_exemplar_profiles.json`. Each profile combines observed per-path shape features and spatial relations with the selected script family's documented historical cautions, brushwork emphasis, connection policy, and source references. The profile labels SVG path units as unassigned visual units: they are not assumed to be brush strokes, and no stroke order or centerline is generated. Both JSON reports are uploaded together as the `calligraphy-reference-analysis` artifact.

This is an automatic **vector-geometry analysis stage**, not yet a validated image renderer. Transforms are reported but not applied, and non-path graphics such as polygons, rectangles, circles, and referenced elements are inventoried but not geometrically sampled. The analyzer does not treat path order as stroke order, nor does it claim that contour boundaries reveal pressure or brush motion. Each path also receives a coarse shape descriptor (bounds, elongation, normalized center, and approximate sampled signed area), and path pairs receive a non-grid spatial-relation record based on bounding-box overlap and separation. These records describe the SVG's vector decomposition only: a path may contain several subpaths, and a path is not assumed to represent one brush stroke or one semantic component. The signed-area estimate is approximate, especially for open or compound paths. The next reconstruction stage must use the geometric observations as visual targets while keeping expert-informed brush-action hypotheses separate.

Initial CI inventory of the six committed SVGs (glyph bounding-box width divided by height):

| Script/reference | Aspect ratio | Sampled contour points |
|---|---:|---:|
| Kaishu — Kaicheng | 1.102638 | 5,144 |
| Xingshu | 1.047068 | 10,150 |
| Caoshu | 0.923575 | 2,978 |
| Lishu — Feizhi Stele attribution | 1.190482 | 2,144 |
| Lishu — Zhang Qian Stele alternate | 1.396878 | 1,830 |
| Zhuanshu — Shuowen seal form | 0.618128 | 2,262 |

These measurements are derived from the committed vector contours, not from a reconstruction of brush movement. In particular, the two clerical-script exemplars differ substantially in overall proportion; the implementation therefore retains them as separate reference traditions rather than averaging them into one generic Lishu template. The sampled-point count measures vector-path complexity at the selected sampling resolution; it is not a stroke count.

Focused tests:

```bash
python -m unittest discover -s tests -p "test_glyph_geometry.py" -v
```
