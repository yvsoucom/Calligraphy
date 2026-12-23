# Layer-2 instance-level human review notes

**Date:** 2026-12-23  
**Project:** Calligraphy  
**Branch:** research/three-layer-agi  
**Record type:** Architecture decision and next-step refinement

## User clarification

The proposed next improvement was described as displaying retrieved source text alongside each unresolved character in a human review interface. The user clarified that **there should be no separate interface**. Human review and correction should be represented directly in the Layer-2 notation-instance score, using notes attached to unresolved items.

## Decision

1. Do not build a dedicated human review interface or a separate UI workflow for this task.
2. Keep each unresolved character, or more precisely each unresolved character-level claim/feature, represented in the generated Layer-2 CWSR score instance.
3. Attach structured review notes/evidence to the relevant unresolved item so that a human inspecting the score can understand what was retrieved, why it matters, and what remains undecided.
4. Preserve a concise, relevant retrieved source-text excerpt alongside its provenance. Do not rely on a search snippet as evidence and do not copy an entire source when a focused excerpt and locator are sufficient.
5. Record, as supported by the active schema:
   - target glyph and script/form/scope;
   - unresolved claim or feature (e.g. decomposition, primary stroke sequence, subtype, component-internal order, or performance);
   - retrieved evidence excerpt;
   - source title and exact URL;
   - exact page/section/row/paragraph locator where available;
   - retrieval date and retrieval/provider information where available;
   - evidence origin and status, distinguishing Layer-1 reviewed knowledge, externally retrieved but unreviewed material, reviewed provisional evidence, and rule-derived candidates;
   - applicability limitations, uncertainty, and conflicts;
   - human correction or review outcome, reviewer identity/role where supplied, and review timestamp.
6. A human correction should update or annotate the score instance transparently; it must not erase the original retrieved evidence or its provenance.
7. Do not silently promote external evidence or a score-instance correction into trusted Layer-1 knowledge. Promotion requires source/applicability validation and explicit acceptance. Preserve the evidence and audit trail when promoting.
8. The general composer remains input- and glyph-independent. This is a general score-instance capability, not a Li Bai-specific feature.

## Schema and implementation constraints

- The active notation schema is CWSR v1.2.1. Inspect its actual structures before implementation.
- Reuse schema-supported note, description, rationale, evidence, provenance, and review fields where they accurately represent the information.
- Do not invent unsupported JSON properties or overload an unrelated field in a misleading way.
- If CWSR v1.2.1 cannot represent the required note/evidence/review information, propose a deliberate, versioned schema extension and update validators/tests together. Do not emit invalid v1.2.1 instances.
- Keep the note attached to the smallest relevant unresolved scope (feature/claim where possible; character scope when the whole character remains unresolved), while retaining the enclosing whole-artwork → page → line → character hierarchy.
- A score can be structurally valid while still containing unresolved, review-required content. Schema validity must not be mistaken for evidence acceptance or a complete stroke plan.

## Conceptual record (illustrative only; not a claim about current schema fields)

The conceptual record contains a target glyph and script, the unresolved claim, a short exact evidence excerpt, source title and URL, source locator, retrieval date, evidence origin, review status, limitations, and a pending human-review outcome. These are conceptual data requirements, not approved CWSR property names. Do not copy invented property names into a v1.2.1 score.

## Next implementation sequence

1. Inspect CWSR v1.2.1 and the current composer/evidence structures to identify the canonical location for instance-level notes.
2. Trace the current NotationSystemAgent/research-agent output and determine where retrieved readable text, source metadata, and unresolved claims are currently retained or lost.
3. Add a schema-compliant instance-level note/evidence record for each unresolved character claim or feature, preserving exact source excerpts and locators.
4. Ensure provider failures, unreadable sources, and absent evidence remain explicit; do not fabricate excerpts or locators.
5. Add tests for multiple unresolved characters, multiple claims for one character, source excerpt/provenance preservation, conflicting sources, unreviewed evidence remaining unresolved, human correction auditability, and no automatic Layer-1 promotion.
6. Validate generated instances against CWSR v1.2.1 and its semantic validators. If the schema needs extension, version it explicitly before emitting new fields.
7. Keep the score itself as the human-readable review artifact; no UI implementation is part of this task.

## Status boundary

This document records the architecture decision and implementation plan. It does not claim that the score schema or composer has already been changed, that retrieved source text is currently preserved end-to-end, or that tests/CI pass. master remains untouched.
