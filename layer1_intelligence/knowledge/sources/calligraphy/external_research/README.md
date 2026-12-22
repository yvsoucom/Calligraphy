<!-- Copyright (c) 2025-2026 Lican Huang. Licensed under the MIT License. -->

# External Research Evidence

This directory stores compact, provenance-rich research records collected when local Layer-1 knowledge is insufficient.

## Record rules

- Record the exact source title, publisher/creator, URL, access date and locator.
- Separate source metadata from claims derived from the source.
- Each claim identifies its CWSR domain and applicable hierarchy scope.
- `review_status=reviewed` means the source page was inspected and the claim was scoped; it does not imply independent corroboration.
- Use `verification_status` to distinguish single-source support from corroborated claims.
- Use `coverage_level=framework_only` for broad principles. These provide context but must not close a specific analysis gap.
- Use `coverage_level=task_evidence` only for evidence applicable to the exact task and list target node IDs in `applies_to` where necessary.
- Record limitations, including when a source is pedagogical rather than historical.
- Do not infer undocumented brush pressure, angle, speed, timing, trajectory or gestures from static images.
- Do not copy long source passages or download images without checking the exact asset's reuse terms.

The Layer-1 coverage loader reads reviewed claim records from JSON files beneath the knowledge root. Framework-only records remain contextual and do not count as task-completing evidence.
