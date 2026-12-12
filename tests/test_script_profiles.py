# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Regression tests for the five script-specific qualitative profiles."""
import copy
import unittest

from layer2_notation.notation_system.validation.script_profiles import (
    EXPECTED_SCRIPTS,
    load_profile,
    validate_all_profiles,
    validate_profile,
)


class ScriptProfileTests(unittest.TestCase):
    def test_all_five_script_profiles_are_present_and_structurally_valid(self):
        report = validate_all_profiles()
        self.assertTrue(report["ok"], report["errors"])
        self.assertEqual(set(report["scripts"]), set(EXPECTED_SCRIPTS))
        self.assertTrue(all(count > 0 for count in report["profile_entry_counts"].values()))

    def test_each_profile_keeps_its_script_identity(self):
        for script_id, name_zh in EXPECTED_SCRIPTS.items():
            profile = load_profile(script_id)
            self.assertEqual(profile["script_id"], script_id)
            self.assertEqual(profile["name_zh"], name_zh)

    def test_duplicate_realization_ids_are_rejected(self):
        profile = copy.deepcopy(load_profile("xingshu"))
        profile["stroke_realization"].append(copy.deepcopy(profile["stroke_realization"][0]))
        errors = validate_profile(profile, "xingshu")
        self.assertTrue(any("duplicate realization id" in error for error in errors))

    def test_profile_mismatch_is_rejected(self):
        profile = copy.deepcopy(load_profile("caoshu"))
        profile["script_id"] = "xingshu"
        errors = validate_profile(profile, "caoshu")
        self.assertTrue(any("script_id mismatch" in error for error in errors))

    def test_missing_evidence_is_rejected(self):
        profile = copy.deepcopy(load_profile("lishu"))
        profile["evidence"] = []
        errors = validate_profile(profile, "lishu")
        self.assertTrue(any("evidence" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
