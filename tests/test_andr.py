import json
import tempfile
import unittest
from pathlib import Path
from notation.core.schema import normalize_style, make_document, validate_document
from agents.andr import ANDRAgent

class CWSRAndrTests(unittest.TestCase):
    def test_style_aliases(self):
        self.assertEqual(normalize_style("楷书"), "kaishu")
        self.assertEqual(normalize_style("Running Script"), "xingshu")
        self.assertEqual(normalize_style("草书"), "caoshu")
        self.assertEqual(normalize_style("隶书"), "lishu")
        self.assertEqual(normalize_style("篆书"), "zhuanshu")

    def test_schema(self):
        doc = make_document("kaishu", "永", {"strokes": []})
        self.assertEqual(validate_document(doc), [])

    def test_five_style_proposals(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            report = ANDRAgent(root).build_proposals(tmp)
            self.assertEqual(len(report["proposals"]), 5)
            for style in ("kaishu", "xingshu", "caoshu", "lishu", "zhuanshu"):
                data = json.loads((Path(tmp) / f"{style}.proposal.json").read_text(encoding="utf-8"))
                self.assertEqual(data["validation"]["status"], "not_validated")
                self.assertEqual(data["style"], style)

if __name__ == "__main__":
    unittest.main()
