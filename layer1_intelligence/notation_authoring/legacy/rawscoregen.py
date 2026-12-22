# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.


from layer3_implementation.real_calligraphy.generate_real_calligraphy import render_real_calligraphy_pages_svg
from layer1_intelligence.notation_authoring.legacy.score_json.generate_score import generate_notes_from_templates_with_lines
from layer3_implementation.real_calligraphy.legacy_ai_artist import AI_Artist
 
from config import *
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import json, os
from layer3_implementation.fonts import register_fonts
register_fonts()
 
def save_pdf_from_json(json_data, pdf_file_path):
    """
    Save JSON to PDF preserving exact indentation and Chinese characters.
    """
    FONT = "STSong-Light"   # already registered by register_fonts()

    c = canvas.Canvas(pdf_file_path, pagesize=A4)
    font_size = 10
    c.setFont(FONT, font_size)

    json_text = json.dumps(json_data, ensure_ascii=False, indent=2)
    lines = json_text.splitlines()

    x_margin = 28
    y_start = A4[1] - 28
    y = y_start
    line_height = font_size * 1.2

    for line in lines:
        if y < 28:
            c.showPage()
            c.setFont(FONT, font_size)
            y = y_start
        c.drawString(x_margin, y, line)
        y -= line_height

    c.save()
    print("PDF saved with exact JSON formatting to:", pdf_file_path) 

def save_score(score_json, base_dir=None,output_prefix="shu_dao_score"):
    """
    Save Shu Dao score JSON to both JSON file and a PDF placeholder.

    Args:
        score_json (dict): The JSON structure of the score.
        base_dir (str, optional): Directory to save files. Defaults to current directory.
    """
    if base_dir is None:
        base_dir = os.path.dirname(os.path.abspath(__file__))

    # --- Save JSON ---
    json_path = os.path.join(base_dir, f"{output_prefix}.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(score_json, f, ensure_ascii=False, indent=2)
    print("JSON saved to:", json_path)

    
    # --- Call sub-function ---
    pdf_path = os.path.join(base_dir, f"{output_prefix}.json.pdf")
    save_pdf_from_json(score_json, pdf_path)
    print("JSON pdf saved to:", pdf_path)

# MAIN PIPELINE
# -----------------------------
if __name__ == "__main__":
    
      # Save JSON for reference
    import os, json

    PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
    CALLI_FIGURE_DIR = os.path.join(PROJECT_ROOT, "layer1_intelligence", "knowledge", "reference_data")
    os.makedirs(CALLI_FIGURE_DIR, exist_ok=True)  

    RAW_BASE_DIR  = os.path.join(PROJECT_ROOT, "layer2_notation", "notation_instance", "shu_dao_score", "raw_shu_dao_score1")

    SHUDAO_BASE_DIR = os.path.join(PROJECT_ROOT, "layer2_notation", "notation_instance", "shu_dao_score")


    os.makedirs(RAW_BASE_DIR, exist_ok=True)
    os.makedirs(SHUDAO_BASE_DIR, exist_ok=True)

    from layer1_intelligence.notation_authoring.legacy.raw_score_gen.raw_score_generate import extract_strokes
    examplestrokes= extract_strokes(os.path.join(CALLI_FIGURE_DIR, "934675221.jpg"), grid_size=9, debug=False)
    print("Extracted strokes (mapped to grid):", examplestrokes)
     
