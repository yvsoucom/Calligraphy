"""Hierarchical CRS simulator regression and dispatch tests."""
import copy,json,tempfile,unittest
from types import SimpleNamespace
from pathlib import Path
from layer3_implementation.crs.realization import simulate_crs_instance,load_crs_instance
from layer3_implementation.crs.realization.strokes import KAISHU_TYPE_IDS,STROKE_HANDLERS,resolve_stroke_handler
from layer3_implementation.crs.realization.context import RunContext
from layer3_implementation.crs.realization.work import realize_work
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
 def test_work_rhythm_performance_context_is_inherited_to_strokes(self):
  context=RunContext.build(self.crs)
  work=realize_work(self.crs["realization_hierarchy"],context)
  stroke=work["pages"][0]["lines"][0]["characters"][0]["strokes"][0]
  scope=stroke["context"]
  self.assertEqual(scope["work"]["title"],"静夜思")
  self.assertIn("rhythm",scope); self.assertIn("performance",scope)
  self.assertIn("work",scope["source_context_by_level"])
  self.assertIn("page",scope["source_context_by_level"])
  self.assertIn("line",scope["source_context_by_level"])
  self.assertIn("character",scope["source_context_by_level"])
  self.assertIn("stroke",scope["source_context_by_level"])
 def test_each_kaishu_handler_is_independently_callable(self):
  context=SimpleNamespace(cell_size=160.0,source_canvas_size=1024.0)
  for concept in KAISHU_TYPE_IDS:
   handler=resolve_stroke_handler(concept)
   points,metadata=handler({"source_context":{}},context)
   self.assertIsNone(points,concept); self.assertIn("source_refs",metadata,concept)
 def test_rejects_non_crs_input(self):
  with tempfile.TemporaryDirectory() as d:
   with self.assertRaises((ValueError,TypeError)): simulate_crs_instance({"systems":[]},d,render_png_output=False)
  with self.assertRaises(ValueError): load_crs_instance(42)
if __name__=="__main__": unittest.main()
