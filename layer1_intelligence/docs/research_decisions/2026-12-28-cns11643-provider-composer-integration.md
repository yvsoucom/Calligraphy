# CNS11643 provider and recursive composer integration

Copyright (c) 2025-2026 Lican Huang  
SPDX-License-Identifier: MIT

## Decision implemented

CNS11643 is now the composer's primary external standard-glyph IDS source for character occurrences. The provider supplements, rather than overwrites, explicitly authored trees and the more specific reviewed local exact-scope corpus. Its output is a candidate until reviewed against the actual calligraphy exemplar and script form.

## Implementation

- Added `layer1_intelligence/notation_authoring/cns11643_provider.py`.
- Added `CNS11643Provider`, which looks up a character by its exact Unicode scalar, validates the Unicode code point reported by the detail page, extracts CNS code and IDS expression, records the official detail URL, retrieval timestamp and SHA-256 of the returned HTML, and caches records as JSON.
- The cache is stored outside the repository by default at `~/.cache/calligraphy/cns11643/records.json`. Offline cache lookup is the default. Use the composer's `--cns11643-online` option to enable bounded live requests. This avoids hidden network dependence in reproducible runs.
- The online adapter uses the official CNS11643 Unicode query page (`search.jsp?ID=12`) and follows a `wordView.jsp` result. It rejects a result unless the detail page reports the exact requested Unicode scalar.
- The IDS parser supports the 14 IDC operators documented by CNS11643. It preserves operator and operand order, and maps available positional roles for left/right, top/bottom, ternary layouts, enclosure and overlay. Expressions using the CNS modifiers `↔` or `〾`, malformed expressions, non-ideographic operands and unsupported tokens are not normalized by guesswork.
- Recursive child lookup uses exact Unicode characters, cache deduplication, cycle/depth/record-count guards, and explicit unresolved leaves. The source's original IDS string is retained in `source_records`, separately from the expanded tree.
- The score tree is marked `candidate`, not `verified_exact_glyph`, because CNS11643's standard glyph does not by itself prove the exact Kaishu/Xingshu/Caoshu/Lishu/Zhuanshu exemplar. Its source profile and notes make that boundary explicit.
- Existing explicit trees and reviewed exact-scope local trees take precedence. CNS candidates fill only occurrences without an existing tree.
- The schema now retains raw CNS records on the component tree. No metric geometry, stroke ownership, stroke order, or component stroke partition is inferred.

## Tests

Added `tests/test_cns11643_provider.py` with deterministic mocked HTTP pages and records. It covers nested binary/ternary IDS parsing, modifier rejection, exact-Unicode validation, cache persistence, recursive expansion, unresolved leaves, nested positional roles, and preservation of pre-existing score trees.

Run:

```bash
python -m unittest tests.test_cns11643_provider
python -m unittest discover -s tests
```

The online request path is tested with injected fixtures. Live CNS11643 retrieval was not exercised in this environment because outbound DNS resolution is unavailable; the live adapter therefore remains not live-network-verified. GitHub Actions run 52162722413 passed the CWSR v1.2.1 schema/semantic conformance stage and the complete repository unittest suite: https://github.com/yvsoucom/Calligraphy/actions/runs/52162722413. Offline cache and parser behavior are covered by deterministic tests.

## Boundaries

- No authoritative Li Bai v1.2.1 score or generated candidate changed.
- No Layer 3 files changed.
- No reviewed component-stroke membership, global-to-local stroke partition, or geometry was added.
- CRS acceptance gates remain unchanged and fail-closed.
- No fonts or TTF files were downloaded.
- No source data is silently promoted to verified calligraphy evidence.

## Official CNS11643 references

- Unicode query: https://www.cns11643.gov.tw/search.jsp?ID=12&SN=&lang=tw
- IDS query and its 14 IDC / minimum-division rules: https://www.cns11643.gov.tw/searchI.jsp?la=1
- Component decomposition principles: https://www.cns11643.gov.tw/pageView.jsp?ID=104&SN=&lang=tw
- CNS11643 introduction and character repertoire: https://www.cns11643.gov.tw/pageView.jsp?ID=2&la=1
