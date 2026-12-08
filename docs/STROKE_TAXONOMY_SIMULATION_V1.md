# CWSR knowledge-driven calligraphy foundation

Copyright (c) 2026 Lican Huang  
SPDX-License-Identifier: MIT

## Design decision

CWSR now treats documented calligraphy knowledge as the primary design input. Existing code and numerical rendering profiles are implementation artifacts, not authorities on authentic brushwork.

The knowledge model does **not** require a fixed character grid, triangulation, manually measured coordinates, or a large hand-measured trajectory dataset. The renderer now accepts direct `trajectory` points in normalized 0..1 coordinates (or explicit canvas coordinates), independently of the legacy 1..9 row/column format. Geometry may be supplied by an exemplar or generated later by an agent, but it is optional and must not be confused with the calligraphic knowledge itself.

## New knowledge package

- `real_calligraphy/knowledge/catalog.py` contains an evidence-aware knowledge catalog.
- `real_calligraphy/knowledge/__init__.py` exposes its public API.
- `get_script_knowledge(style)` returns qualitative knowledge for 篆书、隶书、楷书、行书、草书.
- `get_brushwork_knowledge()` returns shared brush-action vocabulary, including 起笔、行笔、转折、收笔, 中锋、侧锋、藏锋、露锋、提按, 方折 and 圆转.
- `build_execution_guidance(style, stroke_type, tradition)` turns the documented knowledge into qualitative execution cues without inventing geometry, and can select a named historical subtradition such as 唐楷 or 章草.
- `get_stroke_variants(stroke_type)` returns source-linked teaching variants such as 左点、右点、垂露竖、悬针竖 and 波磔横.
- `list_knowledge_sources()` provides source titles, publishers, URLs, and the topics each source supports.

## Evidence and attribution

The catalog uses museum and university educational material, including:

1. Smithsonian National Museum of Asian Art, [China's Calligraphic Arts](https://asia-archive.si.edu/learn/chinas-calligraphic-arts/).
2. The Metropolitan Museum of Art, [Chinese Calligraphy](https://www.metmuseum.org/ja/essays/chinese-calligraphy).
3. Asian Art Museum Education, [Five Basic Scripts](https://education.asianart.org/wp-content/uploads/sites/6/2019/09/Chinese_Calligraphy_Scripts.pdf).
4. Peking University Library, [中国书法——从笔法到创作](https://www.lib.pku.edu.cn/2xxzzfw/26xwgg/261xwlb/04cd93dbe62b4897a3366a90fa68d88a.htm), a university-hosted lecture by calligraphy scholar Zhu Tianshu.
5. Guangdong Polytechnic Normal University, university teaching material on 提按、中侧、藏露.
6. Shanghai University of Traditional Chinese Medicine, [中国汉字的书写艺术](https://hl.shutcm.edu.cn/2023/0325/c7613a165511/page.htm).
7. Tsinghua University Press, [楷书基本笔画教学材料](https://www.tup.tsinghua.edu.cn/upload/books/yz/096910-01.pdf).

These sources support general principles and terminology. They do not certify that CWSR's generated output is expert-authentic, nor do they define one universal technique for every historical period or calligrapher.

## Five script families

The five target families are treated as distinct traditions, not five parameter settings of one renderer:

- **篆书:** controlled continuity, balanced forms, and model-dependent rounded turns. Historical seal-script forms are diverse; small seal is not the whole category.
- **隶书:** characteristic horizontal emphasis and selected wave-like or flared endings, without adding a flourish to every horizontal.
- **楷书:** clearly articulated strokes and deliberate entry, travel, turns, and exits, with living variation rather than rigid polygons.
- **行书:** continuity and selective connections while retaining substantial legibility. Connections must be explicitly represented.
- **草书:** conventional abbreviation, transformation, and expressive continuity. Randomly joining strokes is not cursive script.

A script family must also be distinguished from an individual calligrapher's personal style. The catalog records historically meaningful subtraditions where supported—for example, 大篆/小篆, 汉简/汉碑隶书, 晋楷/魏碑/唐楷, 王羲之系行书, and 章草/今草/狂草. A later stage should identify the historical model or exemplar family being approximated.

## How execution should use the knowledge

The stroke vocabulary also includes source-linked teaching variants such as 左点、右点、垂露竖、悬针竖 and 波磔横. These are descriptive knowledge entries, not fixed geometric templates.

The shared brush vocabulary is decomposed conceptually into approach, entry, travel, turn, exit, and lift. This is not a claim that every stroke contains six visible pauses. Each script engine selects relevant actions according to its own conventions and the selected exemplar.

The current numerical profiles in `simulation/engine.py` and `cwsr_simulator.py` remain provisional rendering heuristics. They are **not measured expert constants** and should not override qualitative guidance. The new `build_execution_guidance` API exposes the knowledge-based layer to simulation clients.

## Validation status

Knowledge entries distinguish documented general knowledge from exemplar-specific validation. A generated realization remains unvalidated until compared with an identified reference and reviewed. The next development stage should add:

1. model-specific stroke variants and transformation rules;
2. notation records for brush actions, stroke relationships, character structure, and composition;
3. a renderer adapter that consumes these records;
4. side-by-side exemplar review and expert feedback.

Quantitative measurements can be added when useful, but are not prerequisites for representing or executing the knowledge.

## Tests

Run:

    python -m unittest discover -s tests -p "test_calligraphy_knowledge.py" -v
    python -m unittest discover -s tests -p "test_trajectory_rendering.py" -v
    python -m unittest discover -s tests -v

The tests check source traceability, five-script knowledge coverage, qualitative execution guidance, and separation between documented principles and unvalidated generated output. They do not establish historical authenticity or physical accuracy.
