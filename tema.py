# -*- coding: utf-8 -*-
"""v3 ortak görünüm: yazı tipi ve renkler (tek yerden)."""
UI = "Segoe UI"            # App açılınca Windows 11'deki "Segoe UI Variable" varsa ona geçer
UIB = "Segoe UI Semibold"
BG = "#0F1015"
CARD = "#181A22"
CARD2 = "#1E2029"
INK = "#14151C"
LINE = "#2A2C38"
TEXT = "#ECEEF4"
SUB = "#8B8FA3"
ACCENT = "#E5484D"
ACCENT_H = "#CC3B40"
BLUE = "#8FC8FF"
GREEN = "#8BE3A8"
AMBER = "#FFD27A"

def init(root):
    global UI, UIB
    try:
        import tkinter.font as tkfont
        fam = set(tkfont.families(root))
        if "Segoe UI Variable Text" in fam:
            UI = "Segoe UI Variable Text"
        if "Segoe UI Semibold" not in fam:
            UIB = UI
    except Exception:
        pass

def f(size, *style):
    """Yazı tipi: 'bold' istenirse yarı kalın aileyi kullanır (daha kibar görünür)."""
    if "bold" in style:
        rest = tuple(s for s in style if s != "bold")
        return (UIB, size) + rest if UIB != UI else (UI, size, "bold") + rest
    return (UI, size) + style
