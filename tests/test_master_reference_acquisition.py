import unittest

from agents.fetch_master_calligrapher_reference import (
    extract_image_services,
    image_url_for_service,
)


class TestMasterReferenceAcquisition(unittest.TestCase):
    def test_extracts_presentation_v2_image_service(self):
        manifest = {
            "sequences": [{
                "canvases": [{
                    "images": [{
                        "resource": {
                            "@id": "https://images.example.org/iiif/abc/full/full/0/default.jpg",
                            "service": {"@id": "https://images.example.org/iiif/abc"}
                        }
                    }]
                }]
            }]
        }
        self.assertEqual(
            extract_image_services(manifest),
            ["https://images.example.org/iiif/abc"],
        )

    def test_extracts_presentation_v3_image_service(self):
        manifest = {
            "items": [{
                "items": [{
                    "items": [{
                        "body": {
                            "id": "https://images.example.org/iiif/xyz/full/max/0/default.jpg",
                            "service": [{"id": "https://images.example.org/iiif/xyz"}]
                        }
                    }]
                }]
            }]
        }
        self.assertEqual(
            extract_image_services(manifest),
            ["https://images.example.org/iiif/xyz"],
        )

    def test_builds_iiif_full_image_url(self):
        self.assertEqual(
            image_url_for_service("https://images.example.org/iiif/abc", "max"),
            "https://images.example.org/iiif/abc/full/max/0/default.jpg",
        )

    def test_rejects_non_https_image_service(self):
        with self.assertRaises(ValueError):
            image_url_for_service("http://images.example.org/iiif/abc")

    def test_preserves_direct_image_url(self):
        url = "https://images.example.org/source.jpg"
        self.assertEqual(image_url_for_service(url), url)


if __name__ == "__main__":
    unittest.main()
