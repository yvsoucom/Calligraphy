# Relational character-structure decision engine

`real_calligraphy.character.compile_character_structure(document)` compiles
source-backed semantic component relationships and the five-script knowledge
catalog into qualitative composition decisions.

It handles broad relations such as left-right, top-bottom, enclosing,
single-block, and multi-component structures. It does not assign numeric
positions or generate a geometric template. For each relation it returns
structural priorities such as preserving breathing space, coordinating
component weight, maintaining enclosure coherence, or balancing a principal
stroke with supporting strokes.

Script-specific priorities differ for 楷書、行書、草書、隸書、篆書.
They are derived from the repository's cited general calligraphy knowledge,
not from measurements of an individual master. The output also carries
unresolved requirements: for example, a complex single-block character may
need further internal structural analysis before a layout can be considered
complete.

## Example

```python
from real_calligraphy.character import compile_character_structure
from real_calligraphy.semantic import make_semantic_document

document = make_semantic_document(
    "明", "kaishu", [{"stroke_type": "横", "role": "principal"}],
    structure={
        "structure_type": "left_right",
        "components": ["日", "月"],
    },
)
plan = compile_character_structure(document)
```

## Evidence boundary

This engine consumes semantic relationship labels and traditional script
knowledge only. It never reads reference SVGs or raster contours, and it
does not generate coordinates, grids, triangulations, or trajectories.
Missing relationships are reported as unresolved rather than guessed.
Reference geometry remains available to a separate evaluator.
