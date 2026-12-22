# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Run structural validation for the provisional Xingshu catalogues."""
from layer2_notation.notation_system.validation.xingshu_taxonomy import validate
import json
report = validate()
print(json.dumps(report, ensure_ascii=False, indent=2))
raise SystemExit(0 if report["ok"] else 1)
