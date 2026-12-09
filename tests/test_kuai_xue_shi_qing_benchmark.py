# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.

import unittest

from domains.calligraphy.benchmarks.kuai_xue_shi_qing import (
    SUPPORTED_SCRIPTS,
    BenchmarkError,
    build_five_script_scores,
    load_benchmark,
    validate_benchmark,
)


class KuaiXueShiQingBenchmarkTests(unittest.TestCase):
    def test_benchmark_has_five_scripts_and_one_page(self):
        benchmark = load_benchmark()
        self.assertEqual(set(benchmark["scripts"]), set(SUPPORTED_SCRIPTS))
        self.assertEqual(benchmark["benchmark_scope"]["page_count"], 1)

    def test_source_text_and_inscription_are_separate(self):
        benchmark = load_benchmark()
        source = benchmark["source_text"]
        self.assertEqual(source["main_text_character_count_excluding_punctuation"], 24)
        self.assertEqual(source["separate_inscription"], "山陰張侯")
        self.assertTrue(source["excluded_from_main_letter_text"])

    def test_generated_scores_preserve_same_text(self):
        benchmark = load_benchmark()
        scores = build_five_script_scores(benchmark)
        self.assertEqual(set(scores), set(SUPPORTED_SCRIPTS))
        for script, score in scores.items():
            self.assertEqual(score["script"], script)
            self.assertEqual(score["hierarchy_level"], "page")
            self.assertEqual(score["content"]["main_text"], benchmark["source_text"]["main_text"])
            self.assertEqual(score["content"]["separate_inscription"], "山陰張侯")
            self.assertTrue(score["constraints"]["preserve_main_text_exactly"])

    def test_invalid_character_count_is_rejected(self):
        benchmark = load_benchmark()
        benchmark["source_text"]["main_text_character_count_excluding_punctuation"] = 28
        with self.assertRaises(BenchmarkError):
            validate_benchmark(benchmark)


if __name__ == "__main__":
    unittest.main()
