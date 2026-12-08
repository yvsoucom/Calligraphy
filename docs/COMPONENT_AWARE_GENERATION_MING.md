# Component-aware semantic generation: 明

## Purpose

明 is the first controlled component-aware generation case. Its standard
modern structure is left-to-right: 日 followed by 月. The Taiwan Ministry of
Education stroke-order resource identifies the standard character entry and
eight-stroke sequence; its revised dictionary records 日 as the radical,
four residual strokes, and eight strokes in total. A Cambridge reference
grammar explicitly describes 明 as 日 on the left and 月 on the right.

## Semantic record

The reviewed Kaishu record contains eight ordered strokes, grouped into four
strokes for 日 and four for 月. Each stroke carries a component identifier
and a topological role (boundary, turn, hook, or interior horizontal).
These annotations express structural function. They are not points,
coordinates, contours, or copied paths.

The record distinguishes source-backed facts from provisional interpretation:
the standard stroke sequence, total count, and left-right component relation
are source-backed; the fine-grained role labels are project annotations and
still require calligraphy-expert review.

## Layout and rendering

The relational layout compiler first uses component order to establish the
broad left/right regions. Within each component it interprets topological
role categories to generate provisional relative placement parameters.
The renderer then creates new brush gestures from semantic stroke types and
the selected script's qualitative brush profile.

No MOE track, SVG reference, raster glyph, or exemplar contour is used to
place generated strokes. Such references remain independent evaluation
material. The generated SVG is still an exploratory brush-mark study, not
a validated reconstruction of a calligrapher's handwritten 明.

## Scope

This is a Kaishu proof of concept for reusable component relationships.
It does not establish equivalent sequences for Xingshu, Caoshu, Lishu, or
Zhuanshu. Those styles remain blocked until script-specific evidence and
reviewed semantic annotations are supplied.
