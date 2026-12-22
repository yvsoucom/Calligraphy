# Layer 1 Documentation

This directory stores the research dialogue history used by the Calligraphy Layer-1 agents.

## Files

- `dialogue_log.md` — one chronological, consolidated record of substantive human–AI research discussions. Append dated sections here instead of creating a new file for every conversation.
- `layer1_layer2_outdated_file_audit_2026-12-23.md` — recursive Layer 1/Layer 2 file inventory, active/legacy/compatibility classification, documentation corrections, and safe cleanup plan.
- Structured knowledge extracted from dialogue belongs in `layer1_intelligence/knowledge/`, not in this historical log.
- Executable dialogue persistence and CLI code belongs in `layer1_intelligence/dialogue/`.

## How Layer 1 should use the dialogue log

Treat the log as a source of research context and design history, not as an unquestioned knowledge base.

1. Read relevant dated sections when continuing a topic.
2. Extract reusable concepts, requirements, evidence, constraints, decisions, and unresolved questions.
3. Preserve the distinction between what the user requested, what the assistant proposed, what was agreed, and what has actually been implemented.
4. Never turn a proposal or an inference into an established fact without validation.
5. When information conflicts, retain the history and mark the newer decision or correction; do not silently erase the earlier record.
6. Link extracted knowledge to its evidence and related source files where possible.

## Status vocabulary

| Status | Meaning |
|---|---|
| `ACCEPTED` | Explicitly agreed project direction or requirement |
| `PROVISIONAL` | Proposal or interpretation not yet validated |
| `REJECTED` | Discarded or superseded approach; retain only as history |
| `OPEN` | Unresolved question requiring research or a decision |
| `IMPLEMENTED` | Reflected in repository source or data files; implementation still may require tests |
| `VALIDATED` | Supported by identified evidence or successful tests; state what was validated |

Do not use `IMPLEMENTED` as a synonym for `VALIDATED`.

## Dialogue recording policy

- Keep one consolidated `dialogue_log.md`; add a new dated section for each substantive research session.
- Prefer concise, structured summaries over raw chat dumps. Preserve exact wording only when it matters to a requirement, notation, quotation, or decision.
- Include the topic, user requirements, discussion/proposals, decisions and their status, changes made, related paths, evidence/provenance, and open questions.
- Record corrections and rejected approaches when they explain why the project changed.
- Do not record greetings, repetitive acknowledgements, or unrelated personal information.
- A record reconstructed from available conversation context must be labelled as a summary, not a verbatim transcript.
- ChatGPT cannot append to GitHub automatically in the background. A discussion is saved when the user asks for it or authorizes a repository update in the active session.

## Suggested entry template

```markdown
## YYYY-MM-DD — Topic

**Record type:** Curated discussion summary (or verbatim transcript)

### User requirements
...

### Discussion and proposals
...

### Decisions
- [ACCEPTED] ...
- [PROVISIONAL] ...

### Implementation and repository changes
- `path/to/file` — ...

### Evidence and provenance
...

### Open questions
...
```


## Notation-system development and notation authoring

These are separate Layer-1 responsibilities:

- `notation_system_develop/` researches, designs, compares, validates, and versions notation systems. It changes the definition of the notation language only through an explicit, reviewed specification revision.
- `notation_authoring/` creates and edits concrete scores and notation instances using an identified notation-system version. Each authored artifact should retain its system/version reference and provenance.

The first module develops the language; the second uses the language. Feedback from authoring can propose a system improvement, but must not silently rewrite the governing specification.
