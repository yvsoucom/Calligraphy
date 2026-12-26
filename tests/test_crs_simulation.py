"""Hierarchical CRS simulator regression and dispatch tests."""
import copy,json,tempfile,unittest
from pathlib import Path
from layer3_implementation.crs.realization import simulate_crs_instance,load_crs_instance
from layer3_implementation.crs.realization.strokes import KAISHU_TYPE_IDS,STROKE_HANDLERS,resolve_stroke_handler
class CRSCalligraphySimulationTests(unittest.TestCase):
 def setUp(self):
  root=Path(__file__).resolve().parents[1]; self.path=root/"layer3_implementation/crs/fixtures/libai_jingyesi_kaishu_v1.2.1.crs.json"; self.crs=json.loads(self.path.read_text(encoding="utf-8"))
 def test_li_bai_coverage_and_input_immutability(self):
  original=copy.deepcopy(self.crs)
  with tempfile.TemporaryDirectory() as d:
   report=simulate_crs_instance(self.crs,d,render_png_output=False); svg=(Path(d)/"libai_jingyesi_crs_simulation.svg").read_text(); saved=json.loads((Path(d)/"libai_jingyesi_crs_simulation.report.json").read_text())
  self.assertEqual(report,saved); self.assertEqual(self.crs,original); self.assertEqual(report["status"],"partial")
  self.assertEqual(report["summary"],{"character_count":20,"characters_with_source_geometry":3,"strokes_in_crs":153,"simulated_strokes":42,"unresolved_strokes":111})
  self.assertEqual(len(report["unresolved_characters"]),17); self.assertIn('data-geometry-provenance="knowledge_derived"',svg); self.assertIn('data-placeholder="not-simulated"',svg); self.assertIn("partial simulation",svg.lower())
 def test_json_path_is_supported(self):
  with tempfile.TemporaryDirectory() as d: self.assertEqual(simulate_crs_instance(self.path,d,render_png_output=False)["summary"]["simulated_strokes"],42)
 def test_all_32_kaishu_types_have_explicit_handlers(self):
  self.assertEqual(len(KAISHU_TYPE_IDS),32)
  for concept in KAISHU_TYPE_IDS: self.assertTrue(callable(resolve_stroke_handler(concept)),concept)
  self.assertIsNone(resolve_stroke_handler("cwsr.work.stroke.type.kaishu.unknown"))
  self.assertGreaterEqual(len(STROKE_HANDLERS),32)
 def test_rejects_non_crs_input(self):
  with tempfile.TemporaryDirectory() as d:
   with self.assertRaises((ValueError,TypeError)): simulate_crs_instance({"systems":[]},d,render_png_output=False)
  with self.assertRaises(ValueError): load_crs_instance(42)
if __name__=="__main__": unittest.main()
