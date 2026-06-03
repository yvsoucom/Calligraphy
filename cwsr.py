
from score_symbolic.generate_symbolic_score import render_score_pdf_with_char_left
from real_calligraphy.generate_real_calligraphy import CalligraphyRenderer
from score_json.generate_score import generate_notes_from_templates_with_lines
from calligraphy_agent.gen_score_agent import AI_Artist
 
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

    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
   

    RAW_BASE_DIR  = os.path.join(BASE_DIR, "raw_score")

    SHUDAO_BASE_DIR = os.path.join(BASE_DIR, "shu_dao_score")


    os.makedirs(RAW_BASE_DIR, exist_ok=True)
    os.makedirs(SHUDAO_BASE_DIR, exist_ok=True)

    # Example usage
    from raw_score.eaxmple_strokes2  import example_strokes_characters , SCORE_METADATA
    name = SCORE_METADATA.get("name", [])
    
    score_json = generate_notes_from_templates_with_lines( example_strokes_characters, SCORE_METADATA)
    SHUDAO_SCORE_DIR = os.path.join(SHUDAO_BASE_DIR, name)
    os.makedirs(SHUDAO_SCORE_DIR, exist_ok=True)
    save_score(score_json, base_dir=SHUDAO_SCORE_DIR, output_prefix="shu_dao_score")
       
    # Render PDF score
    out_path = os.path.join(SHUDAO_SCORE_DIR, "shu_dao_score.pdf")
 
    render_score_pdf_with_char_left(score_json,output_pdf=out_path )
    # Render SVG score
    #out_path = os.path.join(BASE_DIR, "shu_dao_real_calligraphy.svg")
 
    # List of AI artists you want to simulate
    artists = [
        AI_Artist(artist_name="Wang_Xizhi", style="Running Script"),
        AI_Artist(artist_name="Yan_Zhenqing", style="Regular Script"),
        AI_Artist(artist_name="Zhao_Mengfu", style="Semi-Cursive")
    ]

    # Base directory for saving JSONs and renders
    AI_BASE_DIR  = os.path.join(SHUDAO_SCORE_DIR, "ai_scores")
     
    os.makedirs(AI_BASE_DIR, exist_ok=True)
        
    for artist in artists:
        # Prefix the output filename with artist name
        
        AI_ARTIST_BASE_DIR  = os.path.join(AI_BASE_DIR,  f"{artist.artist_name}")
        AI_RENDER_DIR = os.path.join(AI_ARTIST_BASE_DIR, "renders")

        os.makedirs(AI_BASE_DIR, exist_ok=True)
        os.makedirs(AI_RENDER_DIR, exist_ok=True)


        ai_score_file = f"{artist.artist_name}_shu_dao_ai_score.json"

        # Generate AI score JSON for this artist
        ai_score_json = artist.generate_ai_score(score_json, AI_ARTIST_BASE_DIR, output_file=ai_score_file)
        #ai_jason_score_pdf_path = os.path.join(AI_ARTIST_BASE_DIR, f"{artist.artist_name}_shu_dao.pdf")
        save_score(ai_score_json, base_dir=AI_ARTIST_BASE_DIR, output_prefix=f"{artist.artist_name}_shu_dao_ai_score")
        # Render the calligraphy pages
        ai_out_path = os.path.join(AI_RENDER_DIR, f"{artist.artist_name}_shu_dao.svg")
        renderer = CalligraphyRenderer(ai_score_json)
        renderer.render(output=ai_out_path, orientation="vertical")
        
        print(f"[{artist.artist_name}] AI score and rendering done: {ai_out_path}")
