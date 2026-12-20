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


# ---------------------------------------------------------------- kalıcı yazı tipleri (v3.5)
# Tuval yazılarına font=("Segoe UI", 14) gibi verilince Tk, o yazı silinince yazı tipini de atıyor ve
# bir sonrakinde Windows'tan baştan arıyor (İbranice için yedek yazı tipi taraması dahil). Fare kelimeden
# kelimeye geçtikçe bu yüzlerce kez oluyor ve pencere donuyordu. Burada her yazı tipi BİR kez oluşur, saklanır.
import tkinter as _tk
_fc = {}

def ft(spec):
    if not isinstance(spec, tuple) or len(spec) < 2:
        return spec
    f = _fc.get(spec)
    if f is None:
        import tkinter.font as tkfont
        st = spec[2:]
        f = tkfont.Font(family=spec[0], size=int(spec[1]), weight="bold" if "bold" in st else "normal",
                        slant="italic" if "italic" in st else "roman")
        _fc[spec] = f
    return f

class Canvas(_tk.Canvas):
    """tk.Canvas ile aynı; sadece yazı tiplerini kalıcı nesnelerden verir."""
    def create_text(self, *a, **kw):
        if "font" in kw:
            kw["font"] = ft(kw["font"])
        return super().create_text(*a, **kw)

    def itemconfigure(self, tagOrId, cnf=None, **kw):
        if "font" in kw:
            kw["font"] = ft(kw["font"])
        return super().itemconfigure(tagOrId, cnf, **kw)
    itemconfig = itemconfigure
