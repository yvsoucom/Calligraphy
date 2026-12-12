# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Run 篆书 taxonomy structural validation."""
import json
from layer2_notation.notation_system.validation.zhuanshu_taxonomy import validate
result=validate(); print(json.dumps(result,ensure_ascii=False,indent=2)); raise SystemExit(0 if result["ok"] else 1)
