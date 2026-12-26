"""End-to-end tests for provenance-aware CRS calligraphy simulation."""
import json
import tempfile
import unittest
from pathlib import Path

from layer3_implementation.crs.realization import simulate_crs_instance


class CRSCalligraphySimulationTests(unittest.TestCase):
    def test_libai_fixture_renders_only_source_linked_geometry(self):
        root = Path(__file__).resolve().parents[1]
        fixture_path = (
            root / "layer3_implementation/crs/fixtures/"
            "libai_jingyesi_kaishu_v1.2.1.crs.json"
        )
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
        original = json.dumps(fixture, ensure_ascii=False, sort_keys=True)

        with tempfile.TemporaryDirectory() as directory:
            report = simulate_crs_instance(fixture, directory, render_png=False)
            svg_path = Path(directory) / "libai_jingyesi_crs_simulation.svg"
            report_path = Path(directory) / "libai_jingyesi_crs_simulation.report.json"
            self.assertTrue(svg_path.is_file())
            self.assertTrue(report_path.is_file())
            svg = svg_path.read_text(encoding="utf-8")
            saved_report = json.loads(report_path.read_text(encoding="utf-8"))

        self.assertEqual(report, saved_report)
        self.assertEqual(json.dumps(fixture, ensure_ascii=False, sort_keys=True), original)
        self.assertEqual(report["status"], "partial")
        self.assertEqual(report["summary"]["character_count"], 20)
        self.assertEqual(report["summary"]["characters_with_source_geometry"], 3)
        self.assertEqual(report["summary"]["strokes_in_crs"], 153)
        self.assertEqual(report["summary"]["simulated_strokes"], 42)
        self.assertEqual(report["summary"]["unresolved_strokes"], 111)
        self.assertEqual(len(report["unresolved_characters"]), 17)
        self.assertIn('data-geometry-provenance="knowledge_derived"', svg)
        self.assertIn('data-placeholder="not-simulated"', svg)
        self.assertIn("partial simulation", svg.lower())

    def test_rejects_non_crs_input(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises((ValueError, TypeError)):
                simulate_crs_instance({"systems": []}, directory, render_png=False)


if __name__ == "__main__":
    unittest.main()
