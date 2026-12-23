Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Layer 1 Dialogue Recorder

A persistent Layer 1 component implemented with Python's standard library and SQLite.

## Design

- SQLite is the local source of truth for dialogue and extracted knowledge.
- JSONL is the portable import/export and archival format.
- Each exchange stores the human message and assistant response separately, linked by an exchange ID. Both records are committed atomically.
- Knowledge items retain provenance, source dialogue record IDs/references, optional confidence, privacy, and validation status.
- AI-inferred/generated knowledge is unverified by default. Verification is an explicit reviewer action.
- JSONL imports are idempotent by record ID.

## Import the initial conversation snapshot

From the repository root:

```bash
python -m layer1_intelligence.dialogue.cli import-jsonl layer1_intelligence/dialogue/dialogue_log.jsonl
```

Default database: `data/layer1_intelligence/knowledge.sqlite3`. It is ignored by Git so private local dialogue is not accidentally committed. Global option `--db PATH` goes before the subcommand.

## Record an exchange

```bash
python -m layer1_intelligence.dialogue.cli record \
  --human "Your instruction" \
  --assistant "The assistant response" \
  --topic notation --topic calligraphy
```

Records are internal by default. Mark content public only after reviewing it.

## Search dialogue

```bash
python -m layer1_intelligence.dialogue.cli search-dialogue "notation"
```

## Add and search knowledge

```bash
python -m layer1_intelligence.dialogue.cli add-knowledge \
  --title "Notation/implementation separation" \
  --content "A notation definition is independent of any one interpreter." \
  --category principle --provenance ai_inference \
  --source-record-id RECORD_ID

python -m layer1_intelligence.dialogue.cli search-knowledge "notation"
python -m layer1_intelligence.dialogue.cli search-knowledge "notation" --verified-only
```

Only mark knowledge verified after explicit review or validation. The Python API also provides `update_knowledge_validation(knowledge_id, status)`.

## JSONL export/import

```bash
python -m layer1_intelligence.dialogue.cli export-jsonl data/layer1_intelligence/dialogue-export.jsonl
python -m layer1_intelligence.dialogue.cli import-jsonl data/layer1_intelligence/dialogue-export.jsonl
```

Use `--public-only` on export to exclude internal and redacted records.

## Tests

```bash
python -m unittest discover -s tests -p "test_layer1_dialogue_store.py" -v
```

## Automatic capture limitation

This repository code cannot access ChatGPT's private conversation stream and does not automatically capture chats from this website. It provides a recorder API and CLI. The future Layer 1 application/agent must call `DialogueStore.record_exchange()` for each permitted interaction, or conversations must be explicitly exported/imported. No background capture is claimed.

## Privacy

Do not record passwords, API keys, access tokens, private keys, or other secrets. Review/redact sensitive personal or confidential material before export or publication. SQLite is plaintext unless the host filesystem provides encryption; this implementation does not encrypt the database. Keep original dialogue separate from extracted knowledge.

## Knowledge extraction and evidence-based retrieval

The deterministic baseline extractor proposes candidate statements from recorded
dialogue. It preserves source record IDs and marks every extracted item as
`ai_inference` with `unreviewed` validation status. It is a conservative
heuristic, not an LLM and not a substitute for expert review.

Preview candidates without saving:

```bash
python -m layer1_intelligence.dialogue.cli extract-knowledge --query "notation"
```

Persist candidates explicitly:

```bash
python -m layer1_intelligence.dialogue.cli extract-knowledge --query "notation" --persist
```

Retrieve prior evidence:

```bash
python -m layer1_intelligence.dialogue.cli reason --query "notation interpreter"
python -m layer1_intelligence.dialogue.cli reason --query "notation interpreter" --verified-only
```

The retriever ranks stored knowledge and dialogue by transparent lexical
overlap. Its output includes source record IDs and validation status. It
returns evidence rather than presenting an unsupported generated conclusion.
`--verified-only` restricts the knowledge store to verified items; original
dialogue may still appear unless retrieval is configured through the Python API
with `include_dialogue=False`.

New tests:

```bash
python -m unittest discover -s tests -p "test_layer1_knowledge_agents.py" -v
```
