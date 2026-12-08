"""Curated reference works for script-aware CWSR study and validation.

References identify works and their documentary status. A catalogue entry is
not itself a digitized image, rights clearance, or expert certification.
Prefer museum-hosted images and obey each institution's image-use terms.
"""
from __future__ import annotations

REFERENCE_WORKS = {
    "xingshu_lanting": {
        "script": "xingshu",
        "work": "蘭亭序 (Preface to the Poems Composed at the Orchid Pavilion)",
        "calligrapher": "Wang Xizhi",
        "period": "Eastern Jin; traditionally dated 353",
        "reference_status": "original_lost; study_surviving_copies_and_rubbings",
        "institution": "National Palace Museum, Taiwan",
        "url": "https://south.npm.gov.tw/English/ExhibitionsDetailE003110.aspx?Cond=44394d27-cc5d-42cf-bffa-a967969d4275&State=2&appname=Exhibition3113EN",
        "study_targets": ["character_variation", "running_connections", "line_rhythm", "spacing", "copy_transmission"],
        "caveat": "Do not describe a surviving copy or rubbing as Wang Xizhi's original autograph.",
    },
    "caoshu_guichangshi": {
        "script": "caoshu",
        "work": "蘭亭序草書 (Orchid Pavilion Preface in Cursive Script)",
        "calligrapher": "Gui Changshi",
        "period": "Ming dynasty, 1629",
        "reference_status": "museum_collection_object",
        "institution": "Asian Art Museum, San Francisco",
        "url": "https://searchcollection.asianart.org/objects/19323/orchid-pavilion-preface-lanting-xu-in-cursive-script-caos",
        "study_targets": ["wild_cursive_structure", "abbreviation", "stroke_continuity", "character_rhythm"],
        "caveat": "This is Gui Changshi's kuangcao interpretation, not a work by Wang Xizhi.",
    },
    "kaishu_yanzhenqing": {
        "script": "kaishu",
        "work": "多寶塔碑 (Duobao Pagoda Stele)",
        "calligrapher": "Yan Zhenqing",
        "period": "Tang dynasty, 752",
        "reference_status": "museum_collection_digitized_historical_rubbing",
        "institution": "National Palace Museum, Taipei",
        "url": "https://digitalarchive.npm.gov.tw/Collection/Detail?dep=P&id=1947",
        "image_rights": "CC BY 4.0 download option documented by the museum; retain attribution and verify the selected image tier",
        "catalogue_identifier": "P1947 / 故帖000019",
        "study_edition_note": "Song rubbing of the Duobao Pagoda Stele; the inscription is attributed to Yan Zhenqing. This is a rubbing, not the original brush-written surface.",
        "study_targets": ["stroke_entry_and_finish", "structural_weight", "regular_script_legibility", "character_balance"],
        "caveat": "A rubbing records an inscription and its reproduction history; it is not identical to observing the original brush on paper.",
    },
    "lishu_caoquan": {
        "script": "lishu",
        "work": "曹全碑 (Stele of Cao Quan)",
        "calligrapher": "Unknown; Han dynasty inscription",
        "period": "Eastern Han, 185",
        "reference_status": "historical_stele_inscription; study_multiple_rubbings",
        "institution": "Use a documented museum, library, or scholarly rubbing collection; exact image edition pending",
        "url": "https://www.metmuseum.org/zh/press-releases/the-embodied-image-chinese-calligraphy-from-the-john-b-elliott-collection-2000-exhibitions",
        "study_targets": ["horizontal_stroke_character", "wave_flourish", "clerical_structure", "spacing"],
        "caveat": "The inscription is anonymous; do not attribute it to a named calligrapher.",
    },
    "zhuanshu_qin_small_seal": {
        "script": "zhuanshu",
        "work": "Qin small-seal script tradition associated with Li Si",
        "calligrapher": "Historical attribution varies by inscription; do not assume a surviving autograph by Li Si",
        "period": "Qin dynasty tradition",
        "reference_status": "historical_inscriptions_and_later_copies; choose_named_inscription_before_scoring",
        "institution": "The Metropolitan Museum of Art, Chinese calligraphy overview",
        "url": "https://www.metmuseum.org/ja/essays/chinese-calligraphy",
        "study_targets": ["line_evenness", "rounded_turns", "vertical_horizontal_proportion", "formal_symmetry"],
        "caveat": "This is a tradition-level reference entry, not a single authenticated work or Li Si autograph.",
    },
}

EVALUATION_DIMENSIONS = (
    "stroke_identity_and_convention",
    "entry_travel_turn_and_exit",
    "brush_tip_and_pressure_intent",
    "character_structure_and_balance",
    "script_specific_connections_or_separations",
    "rhythm_and_spacing",
    "historical_tradition_consistency",
)

def get_reference_works(script: str | None = None) -> list[dict]:
    """Return copies of references, optionally filtered by script identifier."""
    import copy
    values = [v for v in REFERENCE_WORKS.values() if script is None or v["script"] == script]
    return copy.deepcopy(values)
