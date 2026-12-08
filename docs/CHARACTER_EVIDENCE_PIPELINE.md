# Scalable character evidence pipeline

## Design

Character processing is character-independent at the engine level. The character
record is data; the semantic notation and brush simulation engines are shared.
Each request names one Unicode code point and one of the five supported scripts:
`kaishu`, `xingshu`, `caoshu`, `lishu`, or `zhuanshu`.

The resolver uses a strict evidence order:

1. **Documented character knowledge.** An exact character/script record with a
   reviewed stroke sequence is compiled into semantic notation and is eligible
   for brush-action simulation.
2. **Reference-figure fallback.** If no documented sequence exists, a matching
   analysed exemplar profile may be returned as visual evidence. This profile
   does not become a stroke sequence: SVG path order is not stroke order, and a
   filled contour is not automatically one brush stroke.
3. **Insufficient evidence.** If neither source is available, the resolver
   reports what is missing. It does not fabricate a sequence.

The repository's current built-in character record is traditional `龍` in
Kaishu. Other characters and script-specific forms must be added as sourced,
reviewed data; the architecture does not pretend that all records already
exist.

## API

```python
from real_calligraphy.character import (
    analyze_character_evidence,
    analyze_character_batch,
)
from real_calligraphy.execution import simulate_brush_dynamics

result = analyze_character_evidence("龍", "kaishu", tradition="唐楷")
if result["simulation_ready"]:
    simulation = simulate_brush_dynamics(result["analysis"]["semantic_document"])

batch = analyze_character_batch(["龍", "永"])
```

To supply additional reviewed character knowledge, pass records using this
shape:

```python
records = {
    "永": {
        "unicode": "U+6C38",
        "styles": {
            "lishu": {
                "stroke_count": 5,
                "stroke_sequence": [
                    ("点", "top", "point"),
                    ("横", "upper", "horizontal"),
                    ("竖", "middle", "vertical"),
                    ("撇", "left", "left_fall"),
                    ("捺", "lower", "right_fall"),
                ],
                "sources": [{"title": "Source title", "url": "https://..."}],
                "evidence_status": "reviewed_documented_sequence",
            }
        },
    }
}
```

The example above illustrates the data contract only; it is not a claimed
historical sequence for a particular Lishu tradition. Production records must
cite actual authoritative sources and identify the script tradition.

For the visual fallback, pass the `profiles` array returned by
`build_exemplar_profiles` as `exemplar_profiles`. A profile is selected by
both character and script. The resolver deliberately returns
`simulation_ready=False` until semantic stroke segmentation and order have
been independently reviewed.


## Web-knowledge adapter

`analyze_character_evidence` accepts an optional `knowledge_provider(character, style)`
callback. It is invoked after the built-in reviewed registry and before figure
fallback. A provider must return a record containing a non-empty
`stroke_sequence` and source metadata in `sources`; unsourced output is not
accepted as documented knowledge. This is an adapter contract, not a bundled
search-engine client: connect it to an approved search/catalog service and
preserve the source page, edition, tradition, and retrieval metadata in each
record. A web search result alone is not proof that a sequence is authoritative;
the extracted sequence still requires source checking and review.

## Scaling strategy

- Store character/script/tradition records as data, not per-character code.
- Reuse the same stroke taxonomy, semantic notation, brush dynamics, and future
  renderer for every character.
- Support batches over arbitrary character lists and script selections.
- Keep source URL, evidence status, tradition, and review state with each record.
- Add character records incrementally from authoritative references; use
  analysed figures only to fill documented gaps, not to invent historical facts.
- Keep unsupported or variant glyphs unresolved until their evidence is adequate.

The API accepts one Unicode code point per character. Grapheme sequences,
ideographic variation sequences, and multi-code-point compatibility forms
require explicit normalization/segmentation policy before being treated as a
single character record.


## First large-scale source: CNS11643

The repository now includes an importer for the Taiwan government's CNS11643
Full Character Library. The official dataset describes a properties archive
containing per-character stroke-order data and a separate mapping archive
mapping CNS codes to Unicode. The importer reads:

- `Properties.zip` → `CNS_strokes_sequence.txt`
- `MapingTables.zip` → the `CNS2UNICODE_Unicode*` tables

Official source: https://data.gov.tw/dataset/5961
Official properties archive: https://data.cns11643.gov.tw/opendata/Properties.zip
Official mapping archive: https://data.cns11643.gov.tw/opendata/MapingTables.zip

The sequence field uses only five broad codes: 1=横, 2=竖, 3=撇,
4=点, 5=折. It is therefore a useful large-scale standard-script sequence
baseline, not a complete compound-stroke taxonomy, brush-motion model, or
database for all five historical scripts. The importer records this as
`stroke_type_resolution="coarse_five_class"`. It never claims to recover
brush trajectories.

If multiple CNS codes map to the same Unicode character with conflicting
stroke sequences, the character is retained with all sequence variants and
marked ambiguous. The provider will not silently choose one. The importer
also does not reinterpret this Taiwan standard-script sequence as Xingshu,
Caoshu, Lishu, or Zhuanshu order.

### Import and use

```bash
python -m agents.import_cns11643_stroke_data \
  --properties-zip /path/to/Properties.zip \
  --mapping-zip /path/to/MapingTables.zip \
  --output artifacts/cns11643_character_knowledge.json
```

```python
from real_calligraphy.character import (
    load_cns11643_dataset,
    make_cns11643_knowledge_provider,
    analyze_character_evidence,
)

dataset = load_cns11643_dataset("artifacts/cns11643_character_knowledge.json")
provider = make_cns11643_knowledge_provider(dataset)
result = analyze_character_evidence("永", "kaishu", knowledge_provider=provider)
```

GitHub Actions downloads the two official archives, builds the Unicode-indexed
knowledge artifact, and uploads it with the test and reference-analysis
artifacts. The generated data file is an artifact rather than a manually
maintained source file, so it can be refreshed from the upstream dataset.


## Second source tier: official MOE ordered stroke geometry

For characters covered by the Taiwan Ministry of Education's 2025 stroke-order
learning site, the system can retrieve the character page
`dictView.jsp?ID=<decimal Unicode code point>`. The page embeds XML containing
an ordered `Stroke` sequence. Each stroke contains an `Outline` (MoveTo,
LineTo, QuadTo, CubicTo commands) and a `Track` (ordered points, optionally
with size values). The MOE site documents the stroke-order animation and
provides downloadable stroke-order layouts for its supported character set.

The parser in `real_calligraphy.character.moe_stroke` preserves the ordered
outlines and track points. It does **not** automatically label every stroke
with a detailed compound stroke type, and it does not interpret animation
track size as historically measured brush pressure. This geometry is an
authoritative standard-script teaching reference, not a historical rubbing or
a measured Yan Zhenqing / Wang Xizhi brush trajectory.

Use the command:

```bash
python -m agents.fetch_moe_character_strokes 永 龍 --output-dir artifacts/moe_stroke_geometry
```

Or use the API:

```python
from real_calligraphy.character import (
    fetch_moe_character_strokes,
    make_moe_geometry_provider,
    analyze_character_evidence,
)

geometry = fetch_moe_character_strokes("永")
result = analyze_character_evidence(
    "永", "kaishu",
    geometry_provider=make_moe_geometry_provider(),
)
```


### Geometry-to-stroke hypotheses

The new `classify_moe_stroke_geometry` function derives track features (path
length, chord length, straightness, direction, bounding dimensions, and turning
angles) from the official MOE track points. It proposes basic labels such as
横、竖、撇、捺、点、折、提 only when the measured geometry supports them.
Uncertain tracks remain unclassified.

These labels are explicitly `provisional_geometry_hypothesis`, carry a
confidence value and a reason, and keep the source geometry unchanged. They
must not be described as expert-validated or treated as historical truth. The
classifier is a visual-analysis fallback to be compared against script-specific
expert knowledge; it does not replace the documented sequence source.

The resolver's evidence order is now: (1) reviewed character/script sequence
knowledge, including source-backed web/catalog providers; (2) official
character-specific ordered stroke geometry; (3) analysed exemplar figures;
(4) explicit insufficient evidence. MOE geometry is returned as
`official_geometry_reference` and is not falsely marked as simulation-ready
until semantic stroke-type mapping is completed.

The MOE site currently describes a 6,063-character standard-script corpus.
That is a useful broad baseline, but it does not imply five-style coverage.

## Validation boundary

A successful semantic resolution means a documented sequence is available; it
does not by itself prove brush-action or image-rendering authenticity. Figure
fallback means visual evidence is available; it does not mean stroke order is
known. Quantitative visual validation must compare against an identified,
rights-cleared reference edition and a documented evaluation rubric.
