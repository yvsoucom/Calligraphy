import json, tempfile, unittest
from pathlib import Path
from agents.prepare_reference_character import prepare, STYLES

class ReferenceCharacterTests(unittest.TestCase):
    def test_prepare_five_style_reference_bundle_for_long(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"龍"
            report=prepare("龍",out)
            self.assertEqual(report["standard_dictionary_stroke_count"],16)
            self.assertEqual([x["style"] for x in report["styles"]],list(STYLES))
            for style in STYLES:
                task=json.loads((out/style/f"龍_{style}.task.json").read_text(encoding="utf-8"))
                ann=json.loads((out/style/f"龍_{style}.annotation.json").read_text(encoding="utf-8"))
                self.assertEqual(task["status"],"awaiting_reference_image_and_annotation")
                self.assertEqual(ann["validation"]["status"],"pending_human_annotation")
                self.assertEqual(ann["style"],style)
    def test_rejects_multiple_characters(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError): prepare("龍鳳",Path(tmp))

if __name__=="__main__": unittest.main()
