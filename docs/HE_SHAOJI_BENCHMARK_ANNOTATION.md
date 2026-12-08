# He Shaoji Kong Zhou Stele benchmark: first annotation

## Source and evidence

- Work: *Excerpt from the Kong Zhou Stele in clerical script*
- Artist: He Shaoji (1799–1873)
- Date: ca. 1860–61
- Institution/accession: Smithsonian National Museum of Asian Art, Freer Gallery of Art Collection, F1982.7
- Official record: https://asia.si.edu/explore-art-culture/collections/search/edanmdm:fsg_F1982.7/

The Smithsonian states that He Shaoji copied a passage from the back of the Kong
Zhou Stele, which records the names and birthplaces of Kong Zhou's followers.
Its curatorial description identifies a tightly held perpendicular brush and
suspended arm, compact/squat characters, elongated diagonals, emphatic
horizontals, occasional heavy accents, and randomly spaced wet-ink blobs that
evoke chipped and weathered stone. These are source-backed observations, not
measurements of force, speed, or brush trajectory.

## Image inspection and region selection

The user supplied `FS-8068_20.webp` (733 × 2048 pixels). Its SHA-256 is
`97ba8f78cfb8204e12af93a325498f12a4e157b73daaaf56fdb1c18fe88f6a92`.

The JSON annotation file selects eight coarse regions from the rightmost
column, top to bottom. A National Palace Museum transcription of the reverse
side of the original Kong Zhou Stele begins
"□（門）生鉅鹿癭陶□□（張雲）字子平", which provisionally matches the first
eight visible glyphs in this He Shaoji copy: 門、生、鉅、鹿、癭、陶、張、雲.
This is a separate rubbing of the original stele, not the same physical He
Shaoji scroll; the correspondence is recorded as provisional and must be
checked glyph-by-glyph by an expert. See
https://digitalarchive.npm.gov.tw/Collection/Detail/34658?dep=P .

Bounding boxes are navigation aids, not tight ink segmentation. The measured
dark-pixel fraction in these coarse boxes is only an image statistic; it is
not physical ink density or pressure.

The image and derived crops are not included in Git because the Smithsonian
record states "Usage Conditions Apply" and warns of restrictions on media reuse.
The repository stores source metadata and annotation coordinates only. Check
the Smithsonian Terms of Use and obtain any required permission before
redistribution or publication of image crops.

## First experimental renderer profile

The profile ID is `he_shaoji_kong_zhou`. It is applied only to `lishu`
documents and is kept separate from the generic five-script profile.

Initial visual hypotheses include:
- slightly heavier overall line weight;
- modest additional emphasis for horizontal semantic stroke types;
- conservative width treatment for diagonal types;
- a small rightward compositional shear;
- darker ink wash and the existing curvature-triggered local pooling.

The parameter values and bounded tuning ranges are in
`reference_data/master_calligraphers/he_shaoji_kong_zhou_render_profile.json`.
They are starting controls, not calibrated physical properties. The renderer
does not yet reproduce the museum-described randomly spaced wet-ink marks as a
validated physical ink model.

Example API (requires a semantic document whose script is `lishu`):

```python
from real_calligraphy.execution.renderer import render_brush_svg

result = render_brush_svg(
    lishu_semantic_document,
    seed=42,
    master_profile_id="he_shaoji_kong_zhou",
)
with open("he_shaoji_candidate.svg", "w", encoding="utf-8") as stream:
    stream.write(result["svg"])
```

The profile cannot be applied to a Kaishu or other-script document; the renderer
rejects a script mismatch. Reference image geometry is never passed to the
generator.

## What is not yet ready for automatic optimization

A valid image-based optimizer needs all of the following:
1. expert-checked transcription of at least one selected glyph;
2. exact, tight crop bounds for that glyph;
3. a reviewed semantic Lishu stroke sequence and component structure for the
   same character;
4. a documented alignment/normalization procedure;
5. legibility and topology constraints in addition to image similarity.

The present eight boxes are deliberately coarse, and the glyph identities have
not yet been verified. The current character knowledge library also does not
provide a source-backed He Shaoji Lishu semantic document for these glyphs.
Consequently, it would be scientifically invalid to claim that an automatic
search has found an optimal He Shaoji rendering. The current milestone is
source annotation plus a testable initial style profile. Once the glyph
transcription and semantic notation are reviewed, a bounded, seeded parameter
search can compare generated outputs against the corresponding crops, with
human/expert review deciding acceptance.

## Evidence boundaries

Observed: visible shape, relative proportions, stroke widths, dark-pixel
coverage, edge irregularity, and ink marks in the supplied image.

Museum-documented: brush held tightly and perpendicular; arm suspended;
curatorial description of compact forms, elongated diagonals, emphatic
horizontals, heavy accents, and wet-ink blobs.

Not recoverable from this static image alone: exact stroke order, centerline,
pressure trace, speed, brush-tip angle, bristle state, moisture, or paper
absorption.
