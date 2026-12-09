# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.

"""Build five script-specific Layer-2 page scores from a fixed benchmark text."""

from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path

BENCHMARK_PATH = Path(__file__).parent / "kuai_xue_shi_qing.json"
SUPPORTED_SCRIPTS = ("kaishu", "xingshu", "caoshu", "lishu", "zhuanshu")


class BenchmarkError(ValueError):
    """Raised when the benchmark definition is incomplete or inconsistent."""


def load_benchmark(path: str | Path = BENCHMARK_PATH) -> dict:
    with Path(path).open(encoding="utf-8") as handle:
        benchmark = json.load(handle)
    validate_benchmark(benchmark)
    return benchmark


def validate_benchmark(benchmark: dict) -> None:
    if not isinstance(benchmark, dict):
        raise BenchmarkError("benchmark must be an object")
    text = benchmark.get("source_text", {})
    main_text = text.get("main_text")
    if not isinstance(main_text, str) or not main_text:
        raise BenchmarkError("source_text.main_text is required")
    actual_count = sum(not char.isspace() and char not in "，。；：、！？,.!?;:" for char in main_text)
    expected_count = text.get("main_text_character_count_excluding_punctuation")
    if actual_count != expected_count:
        raise BenchmarkError(
            f"main text character count mismatch: expected {expected_count}, got {actual_count}"
        )
    inscription = text.get("separate_inscription")
    if not isinstance(inscription, str) or not inscription:
        raise BenchmarkError("separate_inscription must be provided separately")
    scripts = benchmark.get("scripts", {})
    if set(scripts) != set(SUPPORTED_SCRIPTS):
        raise BenchmarkError("benchmark must define exactly the five supported scripts")
    if benchmark.get("benchmark_scope", {}).get("page_count") != 1:
        raise BenchmarkError("this benchmark must remain a one-page work")


def build_five_script_scores(benchmark: dict | None = None) -> dict[str, dict]:
    """Return five Layer-2 page-score drafts with identical text and distinct scripts.

    These are score drafts, not validated calligraphic realizations. Script-specific
    stroke knowledge and page layouts must be supplied and reviewed separately.
    """
    benchmark = deepcopy(benchmark) if benchmark is not None else load_benchmark()
    validate_benchmark(benchmark)
    source = benchmark["source_text"]
    template = benchmark["score_template"]
    results = {}
    for script in SUPPORTED_SCRIPTS:
        spec = benchmark["scripts"][script]
        results[script] = {
            "score_id": f"{benchmark['benchmark_id']}-{script}",
            "notation_version": template["notation_version"],
            "script": script,
            "hierarchy_level": "page",
            "content": {
                "title": benchmark["title_zh"],
                "main_text": source["main_text"],
                "separate_inscription": source["separate_inscription"],
                "page_count": 1,
                "original_line_count": source["original_line_count"],
                "original_lineation_status": source["original_lineation_status"],
                "script_design_brief": spec["design_brief"],
                "script_knowledge_status": spec["knowledge_status"]
            },
            "constraints": deepcopy(template["constraints"]),
            "events": deepcopy(template["events"]),
            "source": {
                "benchmark_id": benchmark["benchmark_id"],
                "collection_record": benchmark["source"]["collection_record"],
                "attribution_status": benchmark["attribution"]["attribution_status"],
                "interpretation_status": "new_script_interpretation_not_historical_reproduction"
            },
            "validation_status": "draft_not_yet_script_validated"
        }
    return results
