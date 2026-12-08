import unittest

from real_calligraphy.stroke_types import (
    STYLES, get_stroke, normalize_stroke_type, style_realization_template,
    validate_stroke_record,
)
from real_calligraphy.simulation import (
    STYLE_EXECUTION_PROFILES, simulate_stroke, progressive_frames,
)

class StrokeTaxonomyTests(unittest.TestCase):
    def test_aliases_resolve_to_stable_ids(self):
        self.assertEqual(normalize_stroke_type("横"), "heng")
        self.assertEqual(normalize_stroke_type("horizontal"), "heng")
        self.assertEqual(normalize_stroke_type("竖钩"), "shu_gou")

    def test_unknown_stroke_is_not_silently_accepted(self):
        with self.assertRaises(KeyError):
            get_stroke("invented_stroke")

    def test_style_realizations_are_explicitly_unvalidated(self):
        for style in STYLES:
            item = style_realization_template(style, "heng")
            self.assertEqual(item["validation_status"], "requires_exemplar_specific_review")
            self.assertEqual(item["geometry_policy"], "optional_reference_derived_no_grid_required")
            self.assertTrue(item["background_knowledge_refs"])
            self.assertTrue(item["dimensions_to_annotate"])

    def test_geometry_validation(self):
        self.assertEqual(validate_stroke_record({"type": "heng", "start": [1, 1], "end": [2, 2]}, require_geometry=True), [])
        self.assertTrue(validate_stroke_record({"type": "unknown"}))

class StrokeSimulationTests(unittest.TestCase):
    def test_all_styles_produce_distinct_execution_profiles(self):
        self.assertEqual(set(STYLE_EXECUTION_PROFILES), set(STYLES))
        signatures = {tuple(v["pressure"]) + (v["speed"], v["taper"], v["nib_ratio"]) for v in STYLE_EXECUTION_PROFILES.values()}
        self.assertEqual(len(signatures), 5)

    def test_samples_are_time_ordered_and_have_variable_width(self):
        samples = simulate_stroke([(0, 0), (40, 2), (80, 0)], "kaishu", sample_count=32)
        self.assertEqual(len(samples), 32)
        self.assertEqual(samples[0]["t"], 0.0)
        self.assertEqual(samples[-1]["t"], 1.0)
        self.assertTrue(all(b["time"] >= a["time"] for a, b in zip(samples, samples[1:])))
        self.assertGreater(max(s["width"] for s in samples), min(s["width"] for s in samples))
        self.assertTrue(all(s["footprint_major"] > 0 and s["footprint_minor"] > 0 for s in samples))

    def test_progressive_frames_are_cumulative(self):
        samples = simulate_stroke([(0, 0), (50, 0)], "kaishu", sample_count=20)
        frames = progressive_frames(samples, frame_count=5)
        self.assertEqual(len(frames), 5)
        self.assertTrue(all(len(a) <= len(b) for a, b in zip(frames, frames[1:])))
        self.assertEqual(frames[-1], samples)

    def test_invalid_inputs_fail_clearly(self):
        with self.assertRaises(ValueError):
            simulate_stroke([(1, 1)], "kaishu")
        with self.assertRaises(KeyError):
            simulate_stroke([(0, 0), (1, 1)], "unknown")

if __name__ == "__main__":
    unittest.main()
