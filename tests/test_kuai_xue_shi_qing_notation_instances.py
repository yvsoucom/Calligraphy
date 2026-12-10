# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTANCE_DIR = ROOT / "layer2_notation/notation_instance/instances"
SCRIPTS = ("kaishu", "xingshu", "caoshu", "lishu", "zhuanshu")


class KuaiXueShiQingNotationInstanceTests(unittest.TestCase):
    def load_json(self, name):
        with (INSTANCE_DIR / name).open(encoding="utf-8") as handle:
            return json.load(handle)

    def test_master_instance_has_fixed_text_and_separate_inscription(self):
        master = self.load_json("kuai_xue_shi_qing_master.json")
        source = master["source_text"]
        self.assertEqual(len(source["characters_in_order"]), 24)
        self.assertEqual("".join(source["characters_in_order"]), "羲之頓首快雪時晴佳想安善未果為結力不次王羲之頓首")
        self.assertEqual(source["separate_inscription"]["text"], "山陰張侯")
        self.assertEqual(master["source_layout"]["page_count"], 1)

    def test_five_script_instances_share_the_master_text(self):
        master = self.load_json("kuai_xue_shi_qing_master.json")
        expected = master["source_text"]["characters_in_order"]
        for script in SCRIPTS:
            with self.subTest(script=script):
                instance = self.load_json(f"kuai_xue_shi_qing_{script}.json")
                self.assertEqual(instance["script"], script)
                self.assertEqual(instance["master_instance_id"], master["instance_id"])
                self.assertEqual(instance["content"]["characters_in_order"], expected)
                self.assertEqual(instance["content"]["separate_inscription"], master["source_text"]["separate_inscription"])
                self.assertEqual(instance["page_count"], 1)
                self.assertFalse(instance["constraints"]["do_not_claim_historical_reconstruction"] is False)

    def test_unverified_historical_layout_is_not_claimed(self):
        master = self.load_json("kuai_xue_shi_qing_master.json")
        self.assertEqual(master["source_layout"]["original_line_count"], 4)
        self.assertEqual(master["source_layout"]["original_lineation_status"], "four_line_count_confirmed; per_character_line_breaks_not_transcribed")
        self.assertIn("Do not treat editorial phrase groups as historical lines", master["source_layout"]["rule"])


if __name__ == "__main__":
    unittest.main()
