# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Run structural validation for all five CWSR script profiles."""
from layer2_notation.notation_system.validation.script_profiles import validate_all_profiles
import json
import sys

report = validate_all_profiles()
print(json.dumps(report, ensure_ascii=False, indent=2))
sys.exit(0 if report["ok"] else 1)
