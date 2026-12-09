# Layer 1 Dialogue Records

This directory stores the human–AI dialogue evidence used by Layer 1 (Intelligence and Knowledge).

## Files

- `dialogue_log.jsonl`: append-only conversation-turn records. Each non-empty line is one valid JSON object.
- `dialogue_schema.json`: JSON Schema for validating each record.

## Recording rules

1. Preserve the user's message and the assistant's response as separate records, in their original order.
2. Use the same `exchange_id` for the user/assistant pair.
3. Record the timestamp, speaker, content, project context, and provenance.
4. Do not silently rewrite historical records. Corrections should be added as new records with an explicit correction or supersession relationship.
5. Keep source references and attachments as references/URLs or repository paths; do not pretend that an inaccessible attachment has been archived.
6. Do not store passwords, access tokens, private keys, or other secrets. Sensitive personal information should be omitted or redacted.
7. Treat dialogue as evidence, not automatically as verified knowledge. Knowledge extracted from it must retain provenance and a validation status.

## Append a future exchange

Append one JSON object per line to `dialogue_log.jsonl`. Add the user's message first and the assistant's response second. Validate each object against `dialogue_schema.json`.

This repository file does **not** automatically capture future ChatGPT conversations. Automatic capture requires a future application/agent integration that explicitly writes each turn to this log. Until then, records must be exported or appended deliberately.

## Provenance values

Use clear provenance labels such as `human`, `assistant`, `published_source`, `ai_inference`, `ai_generated`, and `human_corrected`. A dialogue record's provenance identifies who said it; it does not establish factual correctness.

## Privacy and publication

This is a research record. Before publishing the repository or sharing logs, review them for personal data, confidential material, and content that the participants did not intend to make public.
