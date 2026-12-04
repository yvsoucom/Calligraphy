# CWSR web-reference learning: 龍 (U+9F8D)

This experiment now has web-discovered references for all five scripts. The sources are
recorded in `reference_data/龍/sources.json`; they are separated into (a) comparison charts
with explicit licenses and (b) catalogue pages that identify specific examples and artists.

## Web sources found

The Cidianwang catalogue page identifies actual examples of 龍 in each script:

| Script | Example artists / works listed by the catalogue | Discovery page |
|---|---|---|
| 楷书 | 赵孟頫《真草千字文》; 潘伯鹰《临大字阴符经》; 颜真卿《麻姑仙坛记》 | https://www.cidianwang.com/shufa/long7945_ks1.htm |
| 行书 | 董其昌《临米芾方圆庵记》; 黄庭坚《松风阁诗》; 米芾 | https://www.cidianwang.com/shufa/long7945_xs1.htm |
| 草书 | 怀素《小草千字文》; 康里巎巎《谪龙说卷》; 智永《真草千字文》 | https://www.cidianwang.com/shufa/long7945_cs.htm |
| 隶书 | 萧娴《临石门颂》; 刘炳森《千字文》; 何绍基《临汉碑》 | https://www.cidianwang.com/shufa/long7945.htm |
| 篆书 | 赵之谦《铙歌册》; 邓石如《弟子职》; 吴大澂《李公庙碑》; 李阳冰 | https://www.cidianwang.com/shufa/long7945_zs.htm |

A second discovery catalogue, https://www.sftj.com/9F8D/, also organizes 龍 examples under
楷书、行书、草书、隶书、篆书 and provides named calligraphers/inscriptions.

### Reusable comparison chart

Wikimedia Commons provides a five-script/historical-form comparison image:

- Image: https://upload.wikimedia.org/wikipedia/commons/b/b8/Chinese_character_%E9%BE%8D_-_Dragon-Syaoran.png
- File page: https://commons.wikimedia.org/wiki/File:Chinese_character_%E9%BE%8D_-_Dragon-Syaoran.png
- Author: Syaoran
- License: CC BY-SA 3.0 (the file page also offers GFDL)
- License: https://creativecommons.org/licenses/by-sa/3.0/

This is a comparison chart, not a set of five authenticated brush-performance recordings. Some
panels are designed typefaces. It is useful for script-form comparison, but should not be treated
as ground truth for brush pressure, stroke order, speed or trajectory.

## Download and ingest

Download the openly licensed comparison chart with attribution metadata:

```bash
python -m agents.fetch_cc_reference_chart
```

For individual examples from the catalogue pages, first check the image's reuse terms. The
catalogue pages' image rights were not established during this research, so do not redistribute
their images unless permission or a suitable license is confirmed. If you have a rights-cleared
image saved locally, ingest it with explicit provenance:

```bash
python -m agents.ingest_reference_image 龍 kaishu ./龍_楷書.png \
  --source-url "SOURCE_IMAGE_OR_PAGE_URL" \
  --artist "ARTIST" --work "WORK" --rights "CC BY-SA 4.0"
```

Preprocess an ingested or locally saved image:

```bash
python -m agents.analyze_reference_image ./龍_楷書.png \
  --output-dir reference_analysis/龍/kaishu
```

The preprocessing script produces a normalized binary mask, foreground bounds and connected
image regions. Connected regions are **not** assumed to equal strokes: touching strokes can merge.
The tool does not claim to recover original stroke order, brush centerlines, pressure, speed or
brush angle from a final raster image. Those require source stroke-order evidence, expert
annotation, or dynamic writing data.

## Learning and validation protocol

1. Select one or more exemplars for each script; preserve the source and rights metadata.
2. Crop and normalize the character region; retain the untouched original.
3. Annotate stroke order only when supported by the source or expert review.
4. Trace centerline samples and mark pressure/speed/brush-angle only when measured or explicitly
   identified as estimates.
5. Build separate style-specific CWSR notations; do not force cursive or seal forms into the
   standard 16-stroke Kaishu decomposition.
6. Render from the notation and compare with the reference; hold out a second exemplar for
   validation.

The standard dictionary form of 龍 is listed as 16 strokes. Historical, cursive and individual
calligraphic realizations may merge, omit or transform strokes. Therefore, 16 is a baseline for
the standard form, not a fixed count for every script exemplar.
