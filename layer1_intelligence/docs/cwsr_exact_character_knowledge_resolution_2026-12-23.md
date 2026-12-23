Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# CWSR v1.2.1 Exact-Character Knowledge Resolution and Agent Fallback

**Date:** 2026-12-23  
**Repository:** `yvsoucom/Calligraphy`  
**Branch:** `research/three-layer-agi`  
**Status:** Implementation committed; GitHub Actions verified successfully.

## 1. Architecture decision

The general CWSR composer is schema-driven and input-driven. It must not contain Li Bai-specific scenario builders, character IDs, poem assumptions, or example-specific knowledge logic. Li Bai request files may remain isolated regression fixtures.

The authoring hierarchy is:

`Whole artwork → Page → Line → Character → optional Stroke`

The composer analyzes every actual node in that hierarchy. At each scope, the analysis plan considers WORK, RHYTHM and PERFORMANCE. The canonical output remains a CWSR v1.2.1 score; research/coverage state remains in the analysis sidecar.

## 2. Local-first exact-glyph retrieval

For every character occurrence, the resolver searches structured Layer-1 JSON records by an exact `glyph`, `character`, or `字` field. It does not treat a substring match in prose as a character record. Records must match the requested script profile; a Kaishu record must not be reused as evidence for Xingshu, Caoshu, Lishu or Zhuanshu.

The resolver checks:
- exact glyph and script identity;
- stroke count against sequence-code and primary-feature array lengths;
- numeric feature-code consistency with the transcribed feature sequence;
- Chinese feature labels against the feature identifiers;
- presence of source ID and precise source locator;
- corresponding CWSR WORK stroke-family concepts and their stroke scope;
- script-specific stroke and component registry integrity.

A taxonomy concept marked `PROPOSED` is reported as proposed. It is not emitted as an approved exact stroke type. A general stroke family is not silently substituted for a detailed script-specific stroke subtype.

## 3. Concrete example: 明

The current Layer-1 corpus contains an exact record for 明 (`U+660E`) in:

`layer1_intelligence/knowledge/sources/calligraphy/foundations/character_stroke_sequences_gf0023_2020.json`

The record states:
- Script: Kaishu.
- Jurisdiction/form: Mainland China, GF 0023-2020 standardized simplified form.
- Stroke count: 8.
- Primary-feature sequence: 竖、折、横、横、撇、折、横、横.
- Source locator: GF 0023-2020, 8画表, 明条目.
- Sequence status: `primary_feature_transcribed`.
- Full subordinate stroke subtype status: `pending_subtype_mapping`.

The composer may therefore create a **partial** eight-event stroke plan. Each event stores only the sourced primary feature, source locator, character form, jurisdiction and confidence. It does not set `stroke_type_concept_id` to a guessed detailed subtype. The score records source provenance and the SHA-256 of the local transcription record.

The Kaishu component registry is a reusable candidate-component catalogue, not a character-specific decomposition for 明. No decomposition is invented from the presence of possible components in that catalogue. The unresolved component structure remains a knowledge gap.

## 4. Implemented Layer-1 agent fallback

When exact character knowledge is absent or partial, the composer can invoke the existing Layer-1 `NotationSystemAgent` from `layer1_intelligence/notation_system_develop/notation_system_agent.py`. It uses the existing research workflow, source adapters, evidence store and claim-review queue. The compatibility module `layer1_intelligence/agents/gen_score_agent.py` is not the research agent and is not used for this purpose.

The agent receives a targeted research instruction containing the affected glyphs, script profile and unresolved gaps. It may use the local reference catalogue and, when configured, Brave web search. The CLI automatically invokes the agent for unresolved character gaps; `--no-agent-research` disables this behavior. Web search is enabled by `--web-search` or an existing `BRAVE_SEARCH_API_KEY` environment variable.

Agent retrieval and synthesis are not automatic acceptance:
- retrieved sources and extracted claims remain review-required;
- a missing reasoning backend yields `NEEDS_REVIEW`, not invented conclusions;
- no agent output is automatically merged into the score or promoted to verified corpus knowledge;
- unresolved, conflicting or unavailable evidence remains explicitly unresolved.

The lower-level discovery bridge continues to handle other scope/domain gaps. Character-level WORK requests handled by the character research agent are excluded from the duplicate lower-level search batch.

## 5. Score and analysis-plan behavior

The resolver runs before the hierarchical planner so that evidence-backed partial stroke plans are represented in the analysis hierarchy. The planner then creates tasks for the character and each sourced stroke event. Character tasks receive concise knowledge status, source references and remaining gaps.

The composer validates the resulting score against the CWSR v1.2.1 JSON Schema and semantic validator. It does not claim that the complete hierarchical analysis is finished merely because a score and task plan exist.

## 6. Tests added

`tests/test_character_knowledge_resolver.py` covers:
- exact retrieval of 明 and the eight primary-feature sequence;
- partial rather than complete stroke-plan status;
- no fabricated detailed stroke types;
- CWSR WORK taxonomy and Kaishu registry checks;
- no reuse of Kaishu evidence for Xingshu;
- unknown glyphs remaining unresolved;
- invocation of the existing Layer-1 research-agent contract for unresolved gaps;
- no agent invocation when no character gaps remain.

GitHub Actions run [51177558113](https://github.com/yvsoucom/Calligraphy/actions/runs/51177558113) completed successfully on commit `46fdc681612335171fa8c3fa7d4db7f4db4769da`: 189 tests passed, 2 skipped. The workflow also completed CWSR v1.2.1 schema/semantic conformance, the three scenario generation steps, PDF compilation, migration-candidate validation and the complete unittest suite.

## 7. Remaining boundaries

- The GF 0023-2020 primary-feature sequence is not a complete calligraphic stroke-subtype transcription.
- The reusable Kaishu component registry does not prove a particular character's decomposition.
- Other scripts require script-specific evidence; Kaishu sequence data is not generalized across scripts.
- The default research agent can retrieve and record evidence, but without a configured reasoning/review backend it does not produce accepted claims.
- External findings require provenance, rights assessment and claim-level review before promotion.
- The current plain-text composer still derives one page from line breaks; explicit pagination remains a separate authoring input requirement.

Keep `master` untouched.
