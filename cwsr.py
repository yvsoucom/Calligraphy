 

 
from score_symbolic.generate_symbolic_score import render_score_pdf_with_char_left
from real_calligraphy.generate_real_calligraphy import   render_real_calligraphy_pages_svg
from score_json.generate_score import generate_notes_from_templates_with_lines
from raw_score.eaxmple_strokes   import example_strokes_characters 
from config import *
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import json, os
from fonts import register_fonts
register_fonts()

def save_pdf_from_json(json_data, pdf_file_path):
    """
    Save JSON to PDF preserving exact indentation and Chinese characters.
    """
    # --- Register a Unicode font ---
    font_path = "/System/Library/Fonts/STHeiti Medium.ttc"  # macOS example
    font_name = "STHeiti"
    pdfmetrics.registerFont(TTFont(font_name, font_path))

    c = canvas.Canvas(pdf_file_path, pagesize=A4)
    font_size = 10
    c.setFont(font_name, font_size)

    json_text = json.dumps(json_data, ensure_ascii=False, indent=2)
    lines = json_text.splitlines()

    x_margin = 28  # left margin
    y_start = A4[1] - 28  # start from top
    y = y_start
    line_height = font_size * 1.2

    for line in lines:
        if y < 28:
            c.showPage()
            c.setFont(font_name, font_size)
            y = y_start
        c.drawString(x_margin, y, line)
        y -= line_height

    c.showPage()
    c.save()
    print("PDF saved with exact JSON formatting to:", pdf_file_path) 

def save_score(score_json, base_dir=None):
    """
    Save Shu Dao score JSON to both JSON file and a PDF placeholder.

    Args:
        score_json (dict): The JSON structure of the score.
        base_dir (str, optional): Directory to save files. Defaults to current directory.
    """
    if base_dir is None:
        base_dir = os.path.dirname(os.path.abspath(__file__))

    # --- Save JSON ---
    json_path = os.path.join(base_dir, "shu_dao_score.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(score_json, f, ensure_ascii=False, indent=2)
    print("JSON saved to:", json_path)

    
    # --- Call sub-function ---
    pdf_path = os.path.join(base_dir, "shu_dao_score_json.pdf")
    save_pdf_from_json(score_json, pdf_path)

# MAIN PIPELINE
# -----------------------------
if __name__ == "__main__":
    paragraph = ["永和", "九年"]
    score_json = generate_notes_from_templates_with_lines(paragraph, example_strokes_characters)
    # Save JSON for reference
    import os, json

    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    out_path = os.path.join(BASE_DIR, "shu_dao_score.json")
    # Example usage
    save_score(score_json)
       
    # Render PDF score
    out_path = os.path.join(BASE_DIR, "shu_dao_score.pdf")
 
    render_score_pdf_with_char_left(score_json,output_pdf=out_path )
    # Render SVG score
    out_path = os.path.join(BASE_DIR, "shu_dao_real_calligraphy.svg")
    render_real_calligraphy_pages_svg(score_json, output= out_path)
    # Render cartography
    
