# CWSR Taxonomy and Symbols

This directory contains the controlled classification vocabulary and semantic symbol registry for the Calligraphy Writing Score Representation (CWSR).

## Files

- `taxonomy.json` — scripts, five composition levels, three dimensions, stroke-family index, character/line/page/whole-work categories, rhythm and performance vocabularies, and evidence policy.
- `symbols.json` — stable symbol IDs, display glyphs, meanings, scopes, and compact score syntax.

## Core model

CWSR classifies calligraphy at five levels:

1. Stroke — 笔画
2. Character — 字法
3. Line — 行气
4. Page — 章法
5. Whole work — 全篇章法

Structure (结构), rhythm (节奏), and performance (表现) apply at every level. The five script identifiers are kaishu (楷书), xingshu (行书), caoshu (草书), lishu (隶书), and zhuanshu (篆书).

## Taxonomy policy

The nine shared stroke families are cross-script indexes only. They do not assert identical forms or brush execution across scripts. Script-specific variants remain open until supported by sources or expert review. Descriptive character and composition categories are an organizing vocabulary, not a claim that every historical work follows a fixed formula.

## Symbol policy

Machine data should use stable symbol IDs; visual score sheets render the associated glyphs. Symbols express semantic intentions rather than calibrated physical values. Grouping and line-boundary marks are editorial score notation and must not be mistaken for source manuscript layout unless verified.

## Status and versioning

Both registries are provisional version 0.1.0 and correspond to CWSR notation version 0.2.0. They are working definitions, not formally registered releases. Changes should be versioned and existing notation instances must retain the version they were authored against.
