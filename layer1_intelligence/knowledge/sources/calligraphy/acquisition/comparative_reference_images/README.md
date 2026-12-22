<!-- Copyright (c) 2025-2026 Lican Huang. Licensed under the MIT License. -->

# Comparative Reference Image Acquisition

The metadata catalogue is maintained at `catalogues/comparative_exemplars.json` relative to the calligraphy source root.

The downloader requires an explicit asset-level `download_allowed: true` decision in the catalogue. No downloads are performed by this migration. Existing binary assets have been moved to their calligrapher/work directories without modification.

Downloaded assets belong under:
`calligraphers/<calligrapher_id>/works/<work_id>/images/`.

A public URL or catalogue-level rights statement is not sufficient by itself. Verify the exact image asset and retain attribution, applicable license, retrieval date, and SHA-256.
