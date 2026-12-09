# He Shaoji benchmark character: 門 (Lishu)

## Evidence and scope

The first visible glyph in the rightmost column of the supplied Smithsonian
image is provisionally identified as 門. The inscription context is
`門生`; the National Palace Museum's transcription of the reverse-side
inscription on the Kong Zhou Stele begins with `□（門）生鉅鹿癭陶...`.
This confirms the textual reading, not He Shaoji's individual stroke order.

Sources:
- Smithsonian object F1982.7:
  https://asia.si.edu/explore-art-culture/collections/search/edanmdm:fsg_F1982.7/
- National Palace Museum transcription of the reverse-side rubbing:
  https://digitalarchive.npm.gov.tw/Collection/Detail/34658?dep=P
- Ministry of Education Dictionary of Chinese Character Variants, 門:
  https://dict.variants.moe.edu.tw/dictView.jsp?educode=A04370
- National digital textbook, basic clerical-script stroke forms:
  https://r3-ndr.ykt.cbern.com.cn/edu_product/esp/assets_document/a4a312f4-1689-4e56-ab95-660905db81ec.pkg/pdf.pdf

The Ministry of Education entry records 門 as eight strokes, describes the
semantic origin as two 戶 (door leaves), gives the left-half-before-right-half
writing convention, and notes the final horizontal-fold-hook. This is a
canonical character-writing convention, not evidence of He Shaoji's precise
historical movement sequence.

The textbook describes general Lishu brush conventions: reverse-tip entry,
center-brush travel, flat and wave horizontals, verticals, folds and turns.
The model uses these as traditional Lishu execution knowledge. The assignment
of one primary wave horizontal to the lower bar of the left leaf is a
provisional compositional hypothesis, not a source-transcribed fact.

## Semantic model

The built-in analyzer now supports:

```python
from real_calligraphy.character.analyzer import analyze_character

analysis = analyze_character("門", "lishu")
document = analysis["semantic_document"]
```

The eight semantic operations are:
1. left leaf outer vertical;
2. left leaf upper fold;
3. left leaf upper interior horizontal;
4. left leaf lower primary wave horizontal;
5. right leaf interior vertical;
6. right leaf upper horizontal;
7. right leaf interior horizontal;
8. right leaf outer horizontal-fold-hook boundary.

Stroke roles and semantic labels express the paired-door structural grammar.
They do not encode pixel coordinates, reference contours, or measured
centerlines. The stroke order is the Ministry of Education canonical order
convention, adapted as a starting Lishu semantic sequence; it is not claimed
to be historically verified for this particular He Shaoji writing.

## Procedural topology

The relational layout compiler recognizes `double_door_enclosure`. It
generates fresh normalized paths from the paired-door relation and semantic
stroke roles. The renderer applies the `he_shaoji_kong_zhou` profile only to
Lishu documents. This produces a controlled exploratory candidate, not an
expert-validated facsimile.

Example:

```python
from real_calligraphy.generation import generate_character

result = generate_character(
    "門", "lishu",
    tradition="Han clerical-script convention",
    seed=42,
    render=True,
    master_profile_id="he_shaoji_kong_zhou",
)
svg = result["visual_rendering"]["svg"]
```

CI writes:
- `artifacts/previews/he_shaoji_men_lishu_seed42.svg`
- `artifacts/previews/he_shaoji_men_lishu_seed42.json`

## Evaluation and automatic iteration

Do not optimize against the coarse annotation box currently in the image
annotation file. It includes surrounding paper and is not a tight glyph crop.
Before a valid visual optimizer is enabled:
1. expert-check the 門 transcription and exact ink-only crop;
2. annotate visible glyph silhouette/structure independently of generation;
3. review the eight-stroke semantic sequence and the Lishu-specific role map;
4. compare candidates using scale/translation-normalized silhouette and
   negative-space measures, plus stroke-topology and legibility constraints;
5. use seeded bounded parameter search and preserve every candidate's
   parameter set and score;
6. accept changes only after human review across more than one character.

A static scan cannot supply measured pressure, speed, brush angle, or ink
moisture. Image similarity is a visual objective, not historical motion
recovery. No image-derived coordinates or contours may be fed back into
generation paths.


## Bounded visual tuning prototype

A local tuning harness is available at `agents/optimize_master_profile.py`.
It requires Pillow and CairoSVG; install CairoSVG if it is not already present:

```bash
python -m pip install CairoSVG
python agents/optimize_master_profile.py \
  --reference-image /path/to/FS-8068_20.webp \
  --trials 48 \
  --seed 42
```

The harness reads the tight evaluation crop from the annotation JSON, renders
seeded candidates from semantic notation, rasterizes each SVG, and ranks them
using a simple weighted proxy: silhouette IoU, row/column ink projection
similarity, and aspect-ratio similarity. Parameter values are constrained to
the declared bounds in `master_profiles.py`. It saves candidate SVGs and
`optimization_results.json` locally. The source image is not copied into the
repository.

This is a **ranking prototype**, not an automatic acceptance system. It does
not measure stroke-order correctness, historical pressure, brush speed, or
expert calligraphic quality. The generated topology is still a provisional
semantic model; the highest-scoring candidate must be reviewed for legibility,
structure, and style identity, and then checked on additional characters.
