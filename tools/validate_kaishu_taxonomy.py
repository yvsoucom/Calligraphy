# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Run structural validation for the Kaishu Layer 2 taxonomies."""
from layer2_notation.notation_system.validation.kaishu_taxonomy import validate_all
import json
import sys

report = validate_all()
print(json.dumps(report, ensure_ascii=False, indent=2))
sys.exit(0 if report["ok"] else 1)
