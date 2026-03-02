from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfbase.ttfonts import TTFont

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont

pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))

def register_fonts():
    """
    Register all fonts exactly once.
    Safe to call multiple times.
    """
    if "STSong-Light" not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))

    if "STHeiti" not in pdfmetrics.getRegisteredFontNames():
        try:
            pdfmetrics.registerFont(
                TTFont("STHeiti", "/System/Library/Fonts/STHeiti Medium.ttc")
            )
        except:
            pass
        