# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT


from layer1_intelligence.notation_authoring.rendering.pdf.legacy_symbolic.generate_symbolic_score import render_score_pdf_with_char_left
from layer3_implementation.real_calligraphy.generate_real_calligraphy import CalligraphyRenderer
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

def setup_dirs():

    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

    raw_base_dir = os.path.join(BASE_DIR, "layer2_notation", "notation_instance", "shu_dao_score", "raw_shu_dao_score1")
    shudao_base_dir = os.path.join(BASE_DIR, "layer2_notation", "notation_instance", "shu_dao_score")

    os.makedirs(raw_base_dir, exist_ok=True)
    os.makedirs(shudao_base_dir, exist_ok=True)

    return raw_base_dir, shudao_base_dir

def generate_shudao_score(score_metadata, shudao_base_dir):

    name = score_metadata.get("name", "untitled")

    score_json = generate_notes_from_templates_with_lines(
        score_metadata
    )

    score_dir = os.path.join(shudao_base_dir, name)

    os.makedirs(score_dir, exist_ok=True)

    save_score(
        score_json,
        base_dir=score_dir,
        output_prefix="shu_dao_score"
    )

    return score_json, score_dir


def render_shudao_score(score_json, score_dir):

    pdf_path = os.path.join(
        score_dir,
        "shu_dao_score.pdf"
    )

    render_score_pdf_with_char_left(
        score_json,
        output_pdf=pdf_path
    )

    svg_path = os.path.join(
        score_dir,
        "shu_dao_score.svg"
    )

    renderer = CalligraphyRenderer(score_json)
    renderer.render(
        output=svg_path,
        orientation="vertical"
    )

    return pdf_path, svg_path


def render_calligraphy_svg(
    score_json,
    svg_path,
    orientation="vertical"
):
    renderer = CalligraphyRenderer(score_json)

    renderer.render(
        output=svg_path,
        orientation=orientation
    )

    return svg_path         


def generate_ai_scores(
    score_json,
    score_dir,
    artists
):

    ai_base_dir = os.path.join(
        score_dir,
        "ai_scores"
    )

    os.makedirs(ai_base_dir, exist_ok=True)

    for artist in artists:

        artist_dir = os.path.join(
            ai_base_dir,
            artist.artist_name
        )

        render_dir = os.path.join(
            artist_dir,
            "renders"
        )

        os.makedirs(artist_dir, exist_ok=True)
        os.makedirs(render_dir, exist_ok=True)

        ai_score_file = (
            f"{artist.artist_name}_shu_dao_ai_score.json"
        )

        ai_score_json = artist.generate_ai_score(
            score_json,
            artist_dir,
            output_file=ai_score_file
        )

        save_score(
            ai_score_json,
            base_dir=artist_dir,
            output_prefix=f"{artist.artist_name}_shu_dao_ai_score"
        )

        svg_path = os.path.join(
            render_dir,
            f"{artist.artist_name}_shu_dao.svg"
        )
        render_calligraphy_svg(ai_score_json, svg_path, orientation="vertical")
         
        print(f"[{artist.artist_name}] AI score and rendering done: {svg_path}")
  

def load_score_metadata_from_json(json_file):
    json_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "layer2_notation", "notation_instance", "shu_dao_score", "raw_shu_dao_score1", json_file)

    with open(json_path, "r", encoding="utf-8") as f:
        score_metadata = json.load(f)
    return score_metadata
# MAIN PIPELINE
# -----------------------------

if __name__ == "__main__":

    
    SCORE_METADATA = load_score_metadata_from_json(
        "example_strokes.json"
    )

    _, shudao_base_dir = setup_dirs()

    score_json, score_dir = generate_shudao_score(
        SCORE_METADATA,
        shudao_base_dir
    )

    render_shudao_score(
        score_json,
        score_dir
    )

    artists = [
        AI_Artist(
            artist_name="Wang_Xizhi",
            style="Running Script"
        ),
        AI_Artist(
            artist_name="Yan_Zhenqing",
            style="Regular Script"
        ),
        AI_Artist(
            artist_name="Zhao_Mengfu",
            style="Semi-Cursive"
        )
    ]

    generate_ai_scores(
        score_json,
        score_dir,
        artists
    )
 