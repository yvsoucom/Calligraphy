import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from real_calligraphy.character.cns11643 import (
    import_cns11643_archives,
    make_cns11643_knowledge_provider,
)
from real_calligraphy.character import analyze_character_evidence


class CNS11643ImportTests(unittest.TestCase):
    def _archives(self, root: Path):
        properties = root / "properties.zip"
        mappings = root / "mappings.zip"
        with zipfile.ZipFile(properties, "w") as archive:
            archive.writestr(
                "Properties/CNS_strokes_sequence.txt",
                "1-4421\t1\n1-4422\t23\n1-4423\t45\n",
            )
        with zipfile.ZipFile(mappings, "w") as archive:
            archive.writestr(
                "MapingTables/Unicode/CNS2UNICODE_Unicode BMP.txt",
                "1-4421\t4E00\n1-4422\t4E01\n1-4423\t4E01\n",
            )
        return properties, mappings

    def test_imports_and_maps_cns_codes_to_unicode(self):
        with tempfile.TemporaryDirectory() as directory:
            properties, mappings = self._archives(Path(directory))
            dataset = import_cns11643_archives(properties, mappings)
        self.assertEqual(dataset["statistics"]["characters_with_sequence_data"], 2)
        self.assertEqual(dataset["statistics"]["unambiguous_characters"], 1)
        self.assertEqual(dataset["records"]["一"]["stroke_sequence"][0]["stroke_type"], "横")
        self.assertTrue(dataset["records"]["丁"]["sequence_ambiguity"])
        self.assertEqual(dataset["records"]["丁"]["stroke_type_resolution"], "coarse_five_class")

    def test_provider_only_returns_unambiguous_kaishu_record(self):
        with tempfile.TemporaryDirectory() as directory:
            properties, mappings = self._archives(Path(directory))
            dataset = import_cns11643_archives(properties, mappings)
        provider = make_cns11643_knowledge_provider(dataset)
        self.assertIsNotNone(provider("一", "kaishu"))
        self.assertIsNone(provider("丁", "kaishu"))
        self.assertIsNone(provider("一", "xingshu"))

    def test_provider_integrates_with_evidence_first_pipeline(self):
        with tempfile.TemporaryDirectory() as directory:
            properties, mappings = self._archives(Path(directory))
            dataset = import_cns11643_archives(properties, mappings)
        result = analyze_character_evidence(
            "一", "kaishu",
            knowledge_provider=make_cns11643_knowledge_provider(dataset),
        )
        self.assertEqual(result["resolution"], "web_knowledge_provider")
        self.assertTrue(result["simulation_ready"])
        self.assertEqual(result["analysis"]["stroke_type_resolution"], "coarse_five_class")

    def test_missing_or_malformed_archive_member_fails_explicitly(self):
        with tempfile.TemporaryDirectory() as directory:
            properties = Path(directory) / "properties.zip"
            mappings = Path(directory) / "mappings.zip"
            with zipfile.ZipFile(properties, "w") as archive:
                archive.writestr("CNS_stroke.txt", "1-4421\t1\n")
            with zipfile.ZipFile(mappings, "w") as archive:
                archive.writestr("CNS2UNICODE_Unicode BMP.txt", "1-4421\t4E00\n")
            with self.assertRaisesRegex(ValueError, "CNS_strokes_sequence"):
                import_cns11643_archives(properties, mappings)


if __name__ == "__main__":
    unittest.main()
