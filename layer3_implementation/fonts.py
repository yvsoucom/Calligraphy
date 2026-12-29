# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont

from config import CJK_FONT


def register_fonts():
    """Register the configured ReportLab built-in CJK CID font exactly once."""
    if CJK_FONT not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(UnicodeCIDFont(CJK_FONT))
