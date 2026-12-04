import json
import tempfile
import unittest
from pathlib import Path
from PIL import Image, ImageDraw
from agents.ingest_reference_image import ingest
from agents.analyze_reference_image import analyze

class ReferenceIngestionTests(unittest.TestCase):
    def test_ingest_records_provenance_and_rights(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); source=root/'sample.png'
            Image.new('RGB',(32,32),'white').save(source)
            result=ingest('龍','kaishu',source,'https://example.org/sample.png','Artist','Work','permission pending',root/'refs')
            meta=json.loads(result.with_suffix('.png.metadata.json').read_text(encoding='utf-8'))
            self.assertTrue(result.exists())
            self.assertEqual(meta['rights_status'],'permission pending')
            self.assertEqual(meta['stroke_annotation_status'],'pending_human_review')

    def test_analysis_creates_mask_and_does_not_call_components_strokes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); source=root/'sample.png'
            im=Image.new('RGB',(40,40),'white'); d=ImageDraw.Draw(im)
            d.line((5,5,30,30),fill='black',width=4)
            im.save(source)
            report=analyze(source,root/'out',190)
            self.assertTrue(Path(report['normalized_mask']).exists())
            self.assertIn('Connected components are not equivalent to calligraphic strokes.',report['limitations'])
            self.assertEqual(report['status'],'image_preprocessed_stroke_annotation_pending')

if __name__=='__main__': unittest.main()
