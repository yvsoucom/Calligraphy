import unittest

from agents.fetch_iiif_album import (
    _safe_image_url,
    extract_canvas_image_ids,
)


class IIIFAlbumManifestTests(unittest.TestCase):
    def test_extracts_all_iiif_v2_canvas_services(self):
        manifest = {
            "sequences": [{
                "canvases": [
                    {"images": [{"resource": {
                        "service": {"@id": "https://images.example.org/one"}
                    }}]},
                    {"images": [{"resource": {
                        "service": {"@id": "https://images.example.org/two/info.json"}
                    }}]},
                ]
            }]
        }
        self.assertEqual(
            extract_canvas_image_ids(manifest),
            [
                "https://images.example.org/one",
                "https://images.example.org/two/info.json",
            ],
        )

    def test_extracts_iiif_v3_canvas_services(self):
        manifest = {
            "items": [
                {"items": [{"items": [{"body": {
                    "id": "https://images.example.org/three/full/full/0/default.jpg",
                    "service": [{"id": "https://images.example.org/three"}],
                }}]}]},
                {"items": [{"items": [{"body": {
                    "id": "https://images.example.org/four/full/full/0/default.jpg",
                    "service": [{"id": "https://images.example.org/four"}],
                }}]}]},
            ]
        }
        self.assertEqual(
            extract_canvas_image_ids(manifest),
            [
                "https://images.example.org/three",
                "https://images.example.org/four",
            ],
        )

    def test_builds_iiif_image_api_url(self):
        self.assertEqual(
            _safe_image_url("https://images.example.org/item/info.json", "max"),
            "https://images.example.org/item/full/max/0/default.jpg",
        )

    def test_preserves_direct_iiif_image_url(self):
        direct = "https://images.example.org/item/full/full/0/default.jpg"
        self.assertEqual(_safe_image_url(direct, "full"), direct)

    def test_rejects_non_https_image_service(self):
        with self.assertRaises(ValueError):
            _safe_image_url("http://images.example.org/item", "max")


if __name__ == "__main__":
    unittest.main()
