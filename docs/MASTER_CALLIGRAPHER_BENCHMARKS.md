# Master-calligrapher benchmark and iterative simulation plan

## Objective

Move from generic procedural brush rendering to evidence-backed, named-work
simulation. The first objective is not to claim exact historical reconstruction.
It is to produce a legible character whose structure and visible brushwork are
measurably closer to a documented exemplar and whose remaining uncertainty is
explicit.

## First benchmark set

The initial reference set deliberately uses collection records with identifiable
artists, works, dates, and curatorial descriptions:

| Script | Calligrapher / work | Initial benchmark purpose |
|---|---|---|
| 楷书 | 颜真卿《多宝塔碑》 | articulated structure, starts, endings, turns and hooks |
| 行书 | 王羲之《兰亭序》, using a named later copy/rubbing | stroke connection, rhythm, spacing and flow |
| 草书 | 孙过庭《书谱》 | joining, compression, rhythm and line-weight variation |
| 隶书 | 何绍基《临张迁碑》 | centered brushwork, dark ink, controlled tremor, personal reinterpretation |
| 篆书 | 邓石如篆书作品 | continuity, line consistency, transitions and proportion |

The exact catalogue records and caveats are in
`reference_data/master_calligraphers/benchmark_registry.json`.

### Important source distinctions

- The Smithsonian's Yan Zhenqing Duobao Pagoda item is a twentieth-century
  rubbing of an inscription dated 752, not a live brush recording.
- The original Wang Xizhi Orchid Pavilion manuscript is lost. A Tang copy,
  later copy, or rubbing must be identified by its actual edition and lineage.
- Sun Guoting's *Shupu* is a surviving manuscript held by the National Palace
  Museum; its image documents the finished writing, not measured brush force.
- He Shaoji's Zhang Qian Stele copy is explicitly described by the National
  Palace Museum as his own reinterpretation, not a faithful reproduction.
- Deng Shiru's Smithsonian record identifies a late-eighteenth-century seal
  script work.

These distinctions are part of the benchmark metadata, not optional footnotes.

## Data acquisition and annotation

For each benchmark work:

1. Resolve the institution's high-resolution image or IIIF manifest.
2. Record the object/accession identifier, image dimensions, edition/copy
   lineage, source URL, retrieval date, rights statement, and checksum.
3. Select a small set of characters that are actually visible in that work.
   Do not assume that a requested character appears in a scroll.
4. Obtain character crops from the source image while preserving the original
   uncropped source and crop coordinates for audit.
5. Annotate visible structure: component proportions, occupied area, balance,
   stroke spacing, and neighboring-stroke relations.
6. Annotate visible stroke appearance conservatively: width profile, edge
   character, ink density, taper, corner shape, and connection/disconnection.
7. Keep inferred action labels (提按、顿挫、转锋、折锋、藏锋、露锋) in a
   separate expert-interpretation layer with confidence and rationale.

A static image cannot by itself establish historical pressure, speed, brush
angle, moisture, or the exact sequence of hand actions. Store those as
hypotheses, not observations.

## Simulation architecture

Separate the system into four cooperating but non-confused layers:

1. **Reference evidence:** image, metadata, rights, crops, observed contours,
   and measurable visual descriptors. This layer never supplies traced paths
   to the generator.
2. **Master-style knowledge profile:** documented and expert-reviewed
   structural and brushwork tendencies for a particular artist/work/tradition.
   Every parameter has a source, confidence, and scope.
3. **Knowledge-driven generator:** semantic character structure, stroke
   identities, relational topology, and brush-action events generate new paths.
   Master profiles condition the rules and qualitative parameter ranges.
4. **Independent evaluator:** aligns output and reference crops for comparison,
   reports structural/visual metrics, and presents side-by-side images for
   human review. It does not silently modify the generator.

The generator must continue to work from traditional calligraphy knowledge,
semantic notation, and explicit master-style profiles—not copied reference
geometry.

## Evaluation protocol

Evaluate each candidate on the same character, script, canvas, and fixed seed.
Keep the baseline output unchanged. Report:

- structure: component size ratios, center of mass, margins, occupied area,
  balance, and inter-component spacing;
- stroke appearance: width-profile shape, taper, corner/turn appearance,
  connectivity, ink density distribution, and edge texture;
- style identity: whether a reviewer can distinguish the target master from
  other master profiles;
- legibility: whether the character remains recognizable;
- evidence quality: which features are observed, documented, inferred, or
  unknown.

Image metrics are diagnostic only. They cannot decide whether brushwork is
artistically faithful. Use blinded side-by-side expert review where possible.

## Automatic iteration

Run a controlled search over bounded profile parameters, not unconstrained
random visual noise:

- change one parameter family at a time (structure, pressure envelope, turn
  behavior, ink, or texture);
- preserve random seeds and record every candidate configuration;
- reject candidates that damage semantic topology or character legibility;
- rank candidates by a weighted diagnostic score plus human/expert review;
- test the best candidate on at least one additional character before accepting
  it as a master profile update.

Never optimize against one glyph alone and then call the result a general
calligrapher model.

## First implementation milestone

Start with He Shaoji's *Excerpt from the Kong Zhou Stele in clerical script*
(Smithsonian accession F1982.7, ca. 1860–61). The Smithsonian explicitly
catalogues it as clerical script and describes the compact, squat character
structure, elongated diagonal strokes, emphatic horizontals, heavy accents,
wet-ink blobs, and the rightward slant characteristic of He Shaoji's personal
clerical style. The museum also documents his perpendicular brush hold and
suspended arm. These are valuable curatorial observations, but the static
image does not provide measured stroke trajectories or pressure curves.

The user supplied the Smithsonian image `FS-8068_20.webp` in the conversation;
its inspected dimensions are 733 × 2048 pixels. The image is not yet committed
to this repository. The Smithsonian record states **Usage Conditions Apply**
and warns of restrictions on reuse, so do not redistribute the image in the
repository until the applicable terms and permissions have been checked. The
source image may be used for local research analysis subject to those terms.

The National Palace Museum's *Copy of the Zhang Qian Stele* remains a separate
supplementary He Shaoji reference with its own CC BY 4.0 attribution terms. It
must not be conflated with the Smithsonian object. After the He Shaoji visual
benchmark, validate the pipeline on Yan Zhenqing's Kaishu, followed by the
other three scripts. Select only characters actually visible in each acquired
source.

## Current status

The five source records have been identified. The Smithsonian He Shaoji image
has been supplied by the user and inspected locally, but is not committed to
the repository; image reuse rights, character selection, and expert annotations
remain pending. The other benchmarks still require image acquisition and
rights verification. The current renderer is a baseline, not yet a
master-specific simulator.

## Implemented first-source acquisition utility

The He Shaoji catalogue's IIIF manifest endpoint has now been resolved from the
National Palace Museum's own **Copy IIIF** link:

`https://digitalarchive.npm.gov.tw/Integrate/GetJson?cid=17545&dept=P`

The catalogue identifies the work as *Copying the Zhang Qian Stele*, by He
Shaoji, in clerical script. It describes centered-brush execution, dark ink,
trembling strokes, and explicitly says this is He Shaoji's own interpretation,
not a faithful copy of the Han stele. The page offers a 1-megapixel CC0 image
and a 6-megapixel CC BY 4.0 image; the required attribution for the latter is
recorded in the acquisition manifest.

Use the new downloader:

```bash
python -m agents.fetch_master_calligrapher_reference --pages 1
```

It resolves IIIF Presentation API v2/v3 canvas image services, requests the
maximum image size over HTTPS, uses bounded timeouts/retries and an image-size
limit, prints progress, and writes:
- the original IIIF manifest JSON;
- the downloaded page image(s), with SHA-256 checksums;
- `provenance.json`, including catalogue identity, rights, attribution,
  retrieval URLs, and research limitations.

For a slow or unreliable connection, use `--timeout 20 --retries 2`, or
select one canvas with `--pages 1`. The script does not bypass the catalogue's
download CAPTCHA; it uses the public IIIF manifest and image service. It also
does not claim that a maximum-size IIIF response is necessarily the catalogue's
6-megapixel derivative: verify actual dimensions and the applicable tier
before redistributing the downloaded image.

The acquisition utility is implemented and unit-tested. The source image itself
has not yet been confirmed downloaded in this repository. Do not proceed to
glyph crops or image-based evaluation until the manifest and image response
have been inspected and their dimensions and page count verified.


## He Shaoji benchmark: first annotation and renderer integration

The user-supplied Smithsonian image has now been inspected. See
`docs/HE_SHAOJI_BENCHMARK_ANNOTATION.md` for source evidence, coarse region
boxes, image measurements, rights handling, and limitations.

Added:
- `reference_data/master_calligraphers/he_shaoji_kong_zhou_image_annotations.json`
- `reference_data/master_calligraphers/he_shaoji_kong_zhou_render_profile.json`
- `real_calligraphy/execution/master_profiles.py`

The renderer accepts
`render_brush_svg(document, master_profile_id="he_shaoji_kong_zhou")` for
semantic documents whose script is `lishu`. It applies bounded qualitative
visual controls for line weight, horizontal emphasis, diagonal width, rightward
slant, ink wash, and turn response. A wrong-script profile is rejected. No
reference image contour or crop coordinate is used to construct generated paths.

This is a first experimental profile, not yet an optimized style model. The
eight right-column image regions have coarse bounds and intentionally unset
transcriptions. Until a glyph is transcribed, tightly cropped, and paired with
reviewed Lishu semantic notation for the same character, automated image
optimization would compare unlike forms and would not be valid. Candidate
search and parameter acceptance therefore remain pending those prerequisites.


## First He Shaoji character model: 門

The first character-level Lishu model is now documented in
`docs/HE_SHAOJI_MEN_LISHU_MODEL.md`. It uses the Ministry of Education's
canonical eight-stroke writing convention and general traditional Lishu
brushwork knowledge, while explicitly avoiding claims that this is He
Shaoji's recovered historical stroke sequence.

The semantic analyzer supports `analyze_character("門", "lishu")`; the
relational compiler provides a `double_door_enclosure` grammar; and the
renderer accepts the He Shaoji profile. CI is configured to generate a seeded
SVG preview. The local bounded evaluator
`agents/optimize_master_profile.py` ranks candidates against the separately
supplied image crop. It is a visual proxy, not an automatic historical or
expert-quality acceptance mechanism.
