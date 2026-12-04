import unittest
from real_calligraphy.cwsr_simulator import STYLE_PROFILES, simulate_stroke, render_document

class SimulatorTests(unittest.TestCase):
    def test_all_five_styles_have_distinct_physics_profiles(self):
        self.assertEqual(len(STYLE_PROFILES), 5)
        signatures = {(v['width'], v['pressure'], v['taper'], v['curvature'], v['nib_angle'])
                      for v in STYLE_PROFILES.values()}
        self.assertEqual(len(signatures), 5)

    def test_simulation_returns_variable_width_trajectory(self):
        stroke = {'type':'heng', 'start':[4,2], 'end':[4,8]}
        for style in STYLE_PROFILES:
            samples = simulate_stroke(stroke, style, 512)
            self.assertGreater(len(samples), 10)
            self.assertTrue(all(s['width'] > 0 and 0 <= s['t'] <= 1 for s in samples))
            self.assertGreater(max(s['width'] for s in samples), min(s['width'] for s in samples))

    def test_rendering_is_not_centerline_stroke_only(self):
        doc = {'style':'zhuanshu','character':'一','payload':{'strokes':[{'type':'heng','start':[4,2],'end':[4,8]}]}}
        svg = render_document(doc, size=256)
        paths = [e for e in list(svg.iter()) if e.tag.endswith('path')]
        self.assertEqual(len(paths), 1)
        self.assertIn(' Z', paths[0].attrib['d'])

if __name__ == '__main__':
    unittest.main()
