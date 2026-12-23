Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# CWSR Three-Domain Taxonomy and Symbol Baseline Audit

**Audit date:** 2026-12-22  
**Branch:** `research/three-layer-agi`  
**Status:** Repository baseline audit; semantic decisions and implementation pending  
**Scope:** WORK, RHYTHM and PERFORMANCE taxonomy/symbol systems

## 1. Audit conclusion

The repository already contains substantial material relevant to all three domains, but it does **not yet contain three complete, independently governed canonical taxonomies and symbol registries**.

The current design is a single CWSR taxonomy with three dimensions—structure, rhythm and performance—applied across five composition levels. The current 59-entry symbol registry mixes concepts from those dimensions, uses unqualified legacy IDs and descriptive/mixed categories, and does not enforce a canonical domain owner. Separate performance ontology and event-vocabulary documents are useful drafts, not a finalized symbol registry. The taxonomy also contains descriptive work/rhythm/performance vocabularies and per-script catalogues, but several are explicitly provisional or incomplete.

Therefore, the correct next step is to derive three domain-owned inventories from the existing evidence and source occurrences, preserve the established cross-domain relationships, and then implement them through a controlled migration. Do not replace the current registry with three guessed lists.

## 2. Files and exact baseline versions

| Source | Current state | Audit finding |
|---|---|---|
| `taxonomy/symbols.json` | Registry `0.4.0`; 59 entries | One mixed registry; 59 unique current IDs; IDs are short/unqualified. |
| `taxonomy/taxonomy.json` | Taxonomy `0.3.0`; provisional | One CWSR taxonomy, five scripts, five composition levels and three dimensions. |
| `taxonomy/README.md` | Documentation still reports registry `0.2.0` | Documentation/version metadata is stale relative to the actual `symbols.json` file. |
| `notation.json` | CWSR notation `0.2.0`; symbol-registry pointer reports `0.2.0` | Metadata must be reconciled; do not rewrite score pins by assumption. |
| `ontology/CWSR_SYMBOL_SEMANTIC_CLASSIFICATION_REVIEW.md` | Row-by-row review of 59 symbols | Existing detailed first-pass semantic review; six ambiguities and 12 move-out candidates remain review gates. |
| `ontology/CWSR_SYMBOL_ID_DOMAIN_INVENTORY.md` | Initial ownership inventory | Establishes proposed `cwsr.work.*`, `cwsr.rhythm.*`, `cwsr.performance.*` namespaces; ownership assignments are provisional. |
| `ontology/CWSR_PERFORMANCE_ONTOLOGY.md` | `0.1.0-draft` | Broad whole-session/event ontology; not a finalized symbol taxonomy. |
| `ontology/CWSR_PERFORMANCE_EVENT_VOCABULARY.md` | `0.1.0-draft` | Provisional event families and IDs; not integrated into the canonical registry. |
| `ontology/CWSR_THREE_SCENARIO_VALIDATION.md` | Desk-validation report | Validates the three-domain relationship conceptually; not proof of complete vocabularies. |
| `ontology/CWSR_SCHEMA_DESIGN_REVIEW.md` | Scenario schema design/review | Its document-local event/entity ID policy concerns score instances, not reusable canonical symbol IDs. Keep these identity layers separate. |

## 3. Existing WORK-related material

The current taxonomy already describes work/compositional concepts across the five levels:

- **Stroke:** stroke family, script-specific form, entry/path/turning/ending/connection.
- **Character:** component topology, order, proportion, axis, opening/closure, white space, density, balance and interlocking.
- **Line:** character order, line axis, spacing, scale/orientation variation, linkage, continuity, contrast, clustering and visual pulse.
- **Page:** column order/shape, margins, density map, blank-space network, visual center, page balance, inscription/signature/seal placement and visual route.
- **Whole work:** format, textual architecture, section sequence, inscription relationships, optional opening/development/climax/resolution and overall coherence.

The character taxonomy lists eight structural relations and eight structural features. The line taxonomy lists 14 relations and seven structural features. The page taxonomy lists 12 relations and eight structural features. The whole-work taxonomy lists five structural features. These are descriptive vocabularies, not yet a closed and fully symbolized WORK-domain inventory.

## 4. Existing RHYTHM-related material

The taxonomy describes rhythm at all five levels. Current vocabulary includes duration, pace, acceleration/deceleration, pause, continuity, grouping, accent, density, momentum, cadence, suspension and release.

The taxonomy's rhythm section contains:
- 14 temporal-event concepts;
- a five-step pace scale;
- five composition-level entries;
- eight rhythm dimensions.

The 59-entry symbol registry currently includes rhythm-oriented tokens such as `beat`, `short_pause`, `long_pause`, `accelerate`, `decelerate`, `cadence`, `suspension`, `tempo_mark` and `beat_count`, plus mixed-owner candidates such as `accent`, `sustain` and `release`.

Important semantic safeguards already identified:
- A compositional rest, prescribed interval, performer-intended pause, observed pause and generated timing interval are not interchangeable.
- Logical sequence order is not elapsed time.
- Music BPM may be an optional synchronization convention, not the universal CWSR time unit.
- Rhythm may be absent, sparse or detailed; no meter or musical beat is mandatory.

These concepts need a formal RHYTHM taxonomy, typed temporal values/relations and a canonical symbol inventory.

## 5. Existing PERFORMANCE-related material

The taxonomy describes performance at all five composition levels. Its performance section contains:
- 11 action-phase concepts;
- a five-step dynamic scale;
- four ink-state concepts;
- six expression concepts;
- six performance dimensions.

The separate performance ontology covers sessions, phases, events, performers/agents, actions, objects/materials/tools, spaces, expression, relations, observations and Layer-3 realizations. The event-vocabulary draft proposes families for lifecycle, preparation, embodied movement, tool/material interaction, writing/brush execution, temporal transitions, expression, audience/presentation and contextual actions.

These are valuable foundations, but the event IDs remain draft proposals. The final system must distinguish reusable symbols from event types, event values, entity types, contextual metadata and occurrence IDs. Layer-2 intention/observation must remain separate from Layer-3 physical trajectory and geometry.

## 6. Current symbol-registry baseline

The current `symbols.json` contains 59 unique IDs. The IDs are not domain-prefixed, and its `category` field is not a reliable ownership field. It includes pure and mixed category labels (for example, `rhythm_expression`, `performance_structure`, `rhythm_performance`, `structure_performance`, `structure_rhythm`, `structure_expression`, and `character_structure`).

The existing row-by-row review records this corrected first-pass disposition:
- 18 WORK candidates;
- 10 RHYTHM candidates;
- 13 PERFORMANCE candidates;
- 12 proposed move-outs to structural/container, event-type or epistemic/verification representation;
- 6 concepts needing refinement or splitting.

These are review candidates, **not final assignments**. In particular, `continuity`, `sustain`, `transition`, `echo`, `variation` and `release` require semantic refinement. The 12 proposed move-outs must be checked against source occurrences before any migration. The prior review also identifies two Li Bai score references absent from the current registry (`sequence_cross_checked`, `stroke_subtype_pending`) and a score registry pin of `0.3.3` versus the audited registry file's `0.4.0`.

## 7. Related script catalogues are not the three domain registries

The taxonomy directory also contains script-specific stroke-realization, component and exemplar-character files for 楷书、行书、草书、隶书、篆书. These are important source material for WORK and PERFORMANCE semantics, but they are organized by calligraphy script, not by the three top-level notation domains.

The README explicitly says:
- Kaishu has more detailed v1.1 stroke/component candidate catalogues.
- Running script has a provisional Lanting Xu catalogue.
- Cursive, clerical and seal script have provisional v1.0 catalogues.
- Concrete variants and character studies require named-exemplar image annotation and evidence.
- Structural validation does not establish expert verification or exhaustive coverage.

Do not mistake the five calligraphy script catalogues for the WORK/RHYTHM/PERFORMANCE taxonomy set, and do not claim that script-specific inventories are exhaustive where their source files say they are provisional.

## 8. Identity and ownership rules to preserve

1. A reusable canonical symbol ID identifies a semantic definition, not a score occurrence.
2. Each retained symbol has exactly one owning domain and a globally unique canonical ID across the complete symbol registry.
3. Proposed namespaces are `cwsr.work.*`, `cwsr.rhythm.*` and `cwsr.performance.*`.
4. The `domain` owner is distinct from descriptive tags/categories and from cross-domain references.
5. Glyphs, display codes and renderer output are not canonical identity.
6. Score occurrence IDs remain document-local and entity-type-scoped under the applicable score schema; they are not required to share the symbol-ID namespace.
7. Structural delimiters, event types and epistemic/status values must not be forced into the three symbol registries merely because they currently have glyphs.
8. A shared definition is reusable across domains only if its semantics are identical; otherwise split the concepts and link them explicitly.
9. Preserve legacy IDs through explicit alias/disposition records. Never silently reinterpret unknown, missing or historically pinned data.

## 9. Version and documentation inconsistency

The actual symbol registry file says `0.4.0`, while the taxonomy README and `notation.json` symbol-registry pointer still say `0.2.0`. At least one score reviewed in the earlier audit declares `0.3.3`. These may represent historical pins or stale metadata; the source history and version snapshots must be inspected before any correction.

The separate scenario-schema review's `0.2.0-draft`/`0.3.0-draft` versions concern performance scenario document contracts. They must not be confused with the symbol registry's semantic version.

## 10. Next work plan

1. Complete the source-occurrence audit for all 59 legacy symbols, including score, renderer, schema, PDF and test consumers.
2. Finalize the six semantic refinements and the 12 move-out decisions against exact occurrences.
3. Audit the existing WORK, RHYTHM and PERFORMANCE vocabularies and their source evidence; identify missing concepts, duplicates, synonyms and over-broad categories.
4. Produce three domain-owned inventories plus a cross-domain relationship/shared-definition register. Each entry must include a proposed canonical ID, definition, semantic scope, value/parameter model, syntax/constraints, relations, rendering/display mapping, evidence/provenance, legacy aliases and validation requirements.
5. Reconcile registry-version metadata and resolve the two missing Li Bai references.
6. Review the complete inventories before implementing production registries, schemas, renderers, validators and migration tests together.

## 11. Changes and validation boundary

This document records the baseline audit only. It does not finalize any symbol ownership, claim exhaustive coverage, change registry versions or authorize production migration. No production registry, taxonomy JSON, schema, score, renderer, PDF or test was changed by this audit. No test pass is claimed. All work remains on `research/three-layer-agi`; `master` remains untouched.


## 12. First-pass consumer/occurrence audit

The branch tree was inspected recursively (291 paths; tree was not truncated). A focused consumer set was fetched, including the current Li Bai machine score, three performance scenario instances, legacy Shu Dao score JSONs, score grammar/schema, notation manifest, PDF/SVG renderers and CWSR tests.

### Confirmed machine-score references

The current Li Bai machine score contains exactly **580 values in `notation_symbols[]` across 20 distinct IDs**. The current registry contains 18 of those IDs; two referenced values are absent:
- `sequence_cross_checked`: 84 occurrences.
- `stroke_subtype_pending`: 84 occurrences.

This confirms that these are not merely stray strings: they occur as repeated score annotations. Their exact semantic role and migration target still require inspecting their containing records and neighboring fields. Preserve all 168 occurrences until a typed replacement or explicit canonical definition is approved.

The other 18 distinct score references currently found in the registry are:
`stroke_event`, `unverified`, `unspecified`, `components`, `accent`, `semi_surrounding`, `dynamic_mp`, `sustain`, `left_right`, `single_component`, `top_bottom`, `cadence`, `short_pause`, `visual_flow`, `continuity`, `dynamic_p`, `dynamic_mf`, and `section_boundary`.

### Consumer findings

- `notation.json` embeds a compatibility copy of the symbol list and points to the registry; its registry version is stale relative to the actual 0.4.0 file.
- `cwsr_score_renderer.py` directly handles a subset of current IDs and includes legacy token mappings such as `RHYTHM.ACCENT`, `RHYTHM.CONTINUE`, `RHYTHM.PAUSE`, `RHYTHM.SUSTAIN`, `COMPOSITION.FLOW` and `COMPOSITION.SECTION`. It currently resolves unqualified IDs; it has no canonical domain-owner check.
- `cwsr-score.schema.json` currently constrains symbol IDs to an unqualified identifier pattern, so dotted canonical IDs such as `cwsr.work.*` will require a coordinated schema change.
- The three performance scenario examples are governed by their own scenario schema and do not establish coverage of the canonical `notation_symbols[]` registry.
- The legacy Shu Dao score files use a different token/score convention. They must be inventoried and migrated through explicit adapters where necessary, not treated as if they already use the canonical symbol-ID field.
- The SVG symbol renderer and test fixtures also need separate review; a simple substring match is not sufficient to establish semantic symbol use.

### Audit method and limits

The 580-occurrence count was obtained by traversing the Li Bai JSON and counting exact string values only in arrays named `notation_symbols`. Other consumer-file scans were used to identify candidate literal references, not to assert structured semantic use. The 59-symbol row-by-row review remains the authoritative first-pass semantic classification; the consumer scan supplements it with source locations and migration impact.

No production files were changed during this consumer audit.

 
## 12. Decision update — concept-owned optional symbols and no compatibility layer

The earlier target proposal for parallel symbol registries and a compatibility period is superseded by the approved project decision recorded in Section 12 of `CWSR_LAYER2_THREE_DOMAIN_TAXONOMY_AND_SYMBOL_ARCHITECTURE.md`:

- Each taxonomy concept owns its semantic definition and an optional embedded `symbol` object.
- There is no separate canonical symbol registry.
- Legacy IDs are replaced directly; no aliases, runtime resolver or backward-compatible score reader is retained.
- A temporary non-runtime mapping worksheet records the migration and is deleted after successful verification.

The consumer audit is `CWSR_LEGACY_ID_AND_CONSUMER_MIGRATION_AUDIT.md`. The worksheet is `../migration/legacy_id_mapping_v0.1.json`. Production files and score IDs remain unchanged pending the coordinated migration.
