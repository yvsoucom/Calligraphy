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

    def test_default_a4_layout_and_li_bai_coverage(self):
        from layer3_implementation.crs.realization.layout import calculate_layout
        context = RunContext.build(self.crs)
        work = realize_work(self.crs["realization_hierarchy"], context)
        self.assertAlmostEqual(work["output_page"]["width_px"], 210 / 25.4 * 96, places=4)
        self.assertAlmostEqual(work["output_page"]["height_px"], 297 / 25.4 * 96, places=4)
        self.assertEqual(len(work["layout_frames"][0]["lines"]), 4)
        first = work["pages"][0]["lines"][0]["characters"][0]["layout_frame"]
        self.assertEqual(first["origin"], "layer3_derived")
        self.assertGreater(first["size_px"], 0)
        self.assertEqual(sum(len(c["strokes"]) for p in work["pages"] for l in p["lines"] for c in l["characters"]), 153)

    def test_landscape_custom_and_square_output_profiles(self):
        from layer3_implementation.crs.realization.layout import calculate_layout
        for config, expected in [
            ({"format": "A4", "orientation": "landscape"}, (1122.5197, 793.7008)),
            ({"format": "custom", "width": 100, "height": 200, "units": "mm"}, (1133.8583, 755.9055)),
            ({"format": "square", "side": 200, "units": "mm"}, (755.9055, 755.9055)),
        ]:
            work = realize_work(self.crs["realization_hierarchy"], RunContext.build(self.crs), output_page=config)
            self.assertAlmostEqual(work["output_page"]["width_px"], expected[0], places=3)
            self.assertAlmostEqual(work["output_page"]["height_px"], expected[1], places=3)

    def test_horizontal_and_reverse_writing_directions(self):
        config = {"format": "custom", "width": 300, "height": 200, "units": "mm",
                  "orientation": "landscape"}
        work = realize_work(self.crs["realization_hierarchy"], RunContext.build(self.crs),
                            output_page=config)
        work["context"]["layout"] = {"writing_mode": "horizontal",
            "line_order": "bottom-to-top", "character_direction": "right-to-left"}
        from layer3_implementation.crs.realization.layout import calculate_layout
        # Recalculate on a small renderer-neutral hierarchy copy to exercise the alternate axes.
        import copy
        tree = copy.deepcopy(work)
        tree.pop("output_page", None)
        tree.pop("layout_frames", None)
        tree.pop("layout_warnings", None)
        tree = calculate_layout(tree, config)
        self.assertEqual(tree["pages"][0]["layout_frame"]["writing_mode"], "horizontal")
        self.assertGreater(tree["pages"][0]["lines"][0]["layout_frame"]["center"][1],
                           tree["pages"][0]["lines"][1]["layout_frame"]["center"][1])

    def test_advisory_grid_does_not_change_source_geometry(self):
        import copy
        from layer3_implementation.crs.realization.layout import calculate_layout
        before = copy.deepcopy(self.crs)
        tree = realize_work(self.crs["realization_hierarchy"], RunContext.build(self.crs))
        tree["pages"][0]["lines"][0]["characters"][0]["context"]["layout"] = {
            "guide_grid": {"type": "jiugongge", "visible": True}}
        tree = calculate_layout(tree)
        frame = tree["pages"][0]["lines"][0]["characters"][0]["layout_frame"]
        self.assertEqual(frame["guide_grid"]["divisions"], 3)
        self.assertTrue(frame["guide_grid"]["advisory"])
        self.assertEqual(self.crs, before)

    def test_affine_transform_order_and_validation(self):
        from layer3_implementation.crs.realization.geometry import apply_affine, compose_affine
        points = [(1.0, 2.0)]
        translated = (1, 0, 0, 1, 10, 20)
        scaled = (2, 0, 0, 2, 0, 0)
        self.assertEqual(apply_affine(points, compose_affine(translated, scaled)), [(12.0, 24.0)])
        with self.assertRaises(ValueError):
            apply_affine(points, (1, 2, 3))

    def test_output_page_rejects_invalid_margins_and_dimensions(self):
        from layer3_implementation.crs.realization.layout import calculate_layout
        with self.assertRaises(ValueError):
            calculate_layout({"context": {"layout": {"margins": {"left": 0.6, "right": 0.6}}},
                             "pages": [{"context": {}, "lines": []}]},
                             {"format": "custom", "width": 10, "height": 10, "units": "mm"})
        with self.assertRaises(ValueError):
            calculate_layout({"context": {}, "pages": []},
                             {"format": "custom", "width": 0, "height": 10, "units": "mm"})

if __name__ == "__main__": unittest.main()

 def test_default_a4_layout_and_li_bai_coverage(self):
  context=RunContext.build(self.crs)
  work=realize_work(self.crs["realization_hierarchy"],context)
  self.assertAlmostEqual(work["output_page"]["width_px"],210/25.4*96,places=4)
  self.assertAlmostEqual(work["output_page"]["height_px"],297/25.4*96,places=4)
  self.assertEqual(len(work["layout_frames"][0]["lines"]),4)
  first=work["pages"][0]["lines"][0]["characters"][0]["layout_frame"]
  self.assertEqual(first["origin"],"layer3_derived")
  self.assertGreater(first["size_px"],0)
  self.assertEqual(sum(len(c["strokes"]) for p in work["pages"] for l in p["lines"] for c in l["characters"]),153)
 def test_landscape_custom_and_square_output_profiles(self):
  for config,expected in [
   ({"format":"A4","orientation":"landscape"},(1122.5197,793.7008)),
   ({"format":"custom","width":100,"height":200,"units":"mm"},(377.9528,755.9055)),
   ({"format":"square","side":200,"units":"mm"},(755.9055,755.9055))]:
   work=realize_work(self.crs["realization_hierarchy"],RunContext.build(self.crs),output_page=config)
   self.assertAlmostEqual(work["output_page"]["width_px"],expected[0],places=3)
   self.assertAlmostEqual(work["output_page"]["height_px"],expected[1],places=3)
 def test_horizontal_and_reverse_writing_directions(self):
  import copy
  from layer3_implementation.crs.realization.layout import calculate_layout
  config={"format":"custom","width":300,"height":200,"units":"mm","orientation":"landscape"}
  tree=realize_work(self.crs["realization_hierarchy"],RunContext.build(self.crs),output_page=config)
  tree["context"]["layout"]={"writing_mode":"horizontal","line_order":"bottom-to-top","character_direction":"right-to-left"}
  tree=calculate_layout(tree,config)
  self.assertEqual(tree["pages"][0]["layout_frame"]["writing_mode"],"horizontal")
  self.assertGreater(tree["pages"][0]["lines"][0]["layout_frame"]["center"][1],
                     tree["pages"][0]["lines"][1]["layout_frame"]["center"][1])
 def test_advisory_grid_does_not_change_source_geometry(self):
  import copy
  from layer3_implementation.crs.realization.layout import calculate_layout
  before=copy.deepcopy(self.crs)
  tree=realize_work(self.crs["realization_hierarchy"],RunContext.build(self.crs))
  tree["pages"][0]["lines"][0]["characters"][0]["context"]["layout"]={"guide_grid":{"type":"jiugongge","visible":True}}
  tree=calculate_layout(tree)
  frame=tree["pages"][0]["lines"][0]["characters"][0]["layout_frame"]
  self.assertEqual(frame["guide_grid"]["divisions"],3)
  self.assertTrue(frame["guide_grid"]["advisory"])
  self.assertEqual(self.crs,before)
 def test_affine_transform_order_and_validation(self):
  from layer3_implementation.crs.realization.geometry import apply_affine,compose_affine
  points=[(1.0,2.0)]
  translated=(1,0,0,1,10,20); scaled=(2,0,0,2,0,0)
  self.assertEqual(apply_affine(points,compose_affine(translated,scaled)),[(12.0,24.0)])
  with self.assertRaises(ValueError): apply_affine(points,(1,2,3))
 def test_output_page_rejects_invalid_margins_and_dimensions(self):
  from layer3_implementation.crs.realization.layout import calculate_layout
  with self.assertRaises(ValueError):
   calculate_layout({"context":{"layout":{"margins":{"left":0.6,"right":0.6}}},"pages":[{"context":{},"lines":[]}]},
                    {"format":"custom","width":10,"height":10,"units":"mm"})
  with self.assertRaises(ValueError):
   calculate_layout({"context":{},"pages":[]},{"format":"custom","width":0,"height":10,"units":"mm"})

if __name__=="__main__": unittest.main()
