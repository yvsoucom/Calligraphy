# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT

import os

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from config import CJK_FONT 
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics

def register_fonts():
    """
    Register CJK fonts exactly once.
    Safe to call multiple times.
    """
    if CJK_FONT not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(UnicodeCIDFont(CJK_FONT))        

   

# Get directory of the current script
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Build path to the fonts folder
font_path = os.path.join(BASE_DIR, "assets", "fonts", "DejaVuSans.ttf")

# Register font
pdfmetrics.registerFont(TTFont('DejaVuSans', font_path))

 