# -*- coding: utf-8 -*-
"""🗂 Alıntı arşivi.
 - Her ekran alıntısı (görüntü + yazı + çeviri) önce 'Son alıntılar'a düşer. Bunlar sınırlıdır:
   en çok 40 tane ve 3 günden eskiler kendiliğinden silinir (bellek / disk şişmesin).
 - 📌 'Arşive at' dediklerin 'Arşiv'e taşınır ve sen silene kadar kalır.
Dosyalar: program klasöründe alintilar/son ve alintilar/arsiv (her kayıt: .jpg + .json)."""
import os, json, time, shutil, threading
import tkinter as tk
import customtkinter as ctk
import tema as T

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "alintilar")
SON = os.path.join(BASE, "son")
ARSIV = os.path.join(BASE, "arsiv")
MAX_SON = 40
MAX_GUN = 3
_lock = threading.Lock()
LANG = {"en": "İngilizce", "iw": "İbranice", "he": "İbranice", "tr": "Türkçe", "auto": "?"}

def _ensure():
    os.makedirs(SON, exist_ok=True)
    os.makedirs(ARSIV, exist_ok=True)

def save(im, res):
    """Görüntüyü küçültüp (en çok 1400 px) JPEG olarak kaydet. Dönüş: kayıt no."""
    _ensure()
    rid = time.strftime("%Y%m%d-%H%M%S") + f"-{int(time.time() * 1000) % 1000:03d}"
    img = im.convert("RGB")
    w, h = img.size
    k = min(1.0, 1400 / max(w, h))
    if k < 1:
        from PIL import Image
        img = img.resize((int(w * k), int(h * k)), Image.LANCZOS)
    with _lock:
        img.save(os.path.join(SON, rid + ".jpg"), "JPEG", quality=85)
        meta = {k2: res.get(k2) for k2 in ("text", "tr", "src", "dst", "rm", "origin")}
        meta["t"] = time.time()
        with open(os.path.join(SON, rid + ".json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False)
    prune()
    return rid

def prune():
    """Son alıntılar: 40'tan fazlası ve 3 günden eskiler silinir (arşivdekilere dokunulmaz)."""
    _ensure()
    with _lock:
        ids = sorted({f.rsplit(".", 1)[0] for f in os.listdir(SON)}, reverse=True)
        cutoff = time.time() - MAX_GUN * 86400
        for n, rid in enumerate(ids):
            p = os.path.join(SON, rid)
            try:
                old = os.path.getmtime(p + ".json") < cutoff if os.path.exists(p + ".json") else True
            except Exception:
                old = True
            if n >= MAX_SON or old:
                for ext in (".jpg", ".json"):
                    try:
                        os.remove(p + ext)
                    except Exception:
                        pass

def pin(rid):
    """Son alıntılardan arşive taşı."""
    _ensure()
    with _lock:
        ok = False
        for ext in (".jpg", ".json"):
            a, b = os.path.join(SON, rid + ext), os.path.join(ARSIV, rid + ext)
            if os.path.exists(a):
                shutil.move(a, b); ok = True
        return ok or os.path.exists(os.path.join(ARSIV, rid + ".json"))

def delete(rid, where):
    with _lock:
        for ext in (".jpg", ".json"):
            try:
                os.remove(os.path.join(where, rid + ext))
            except Exception:
                pass

def items(where, limit=60):
    _ensure()
    out = []
    ids = sorted({f.rsplit(".", 1)[0] for f in os.listdir(where) if f.endswith(".json")}, reverse=True)[:limit]
    for rid in ids:
        try:
            with open(os.path.join(where, rid + ".json"), encoding="utf-8") as f:
                m = json.load(f)
            m["id"] = rid
            m["img"] = os.path.join(where, rid + ".jpg")
            out.append(m)
        except Exception:
            pass
    return out

def size_mb():
    tot = 0
    for d in (SON, ARSIV):
        try:
            tot += sum(os.path.getsize(os.path.join(d, f)) for f in os.listdir(d))
        except Exception:
            pass
    return tot / 2**20


class ArchiveTab:
    """Galeri sekmesi: Son alıntılar (geçici) | Arşiv (kalıcı)."""
    def __init__(self, parent, app):
        self.app = app
        self.parent = parent
        self.where = SON
        self._imgs = []
        top = ctk.CTkFrame(parent, fg_color="transparent")
        top.pack(fill="x", padx=10, pady=(8, 4))
        ctk.CTkLabel(top, text="Alıntı arşivi", font=T.f(17, "bold"), text_color=T.TEXT).pack(side="left")
        self.seg = ctk.CTkSegmentedButton(top, values=["Son alıntılar", "📌 Arşiv"], selected_color=T.ACCENT,
                                          command=self._switch)
        self.seg.set("Son alıntılar")
        self.seg.pack(side="left", padx=14)
        ctk.CTkButton(top, text="✂  Yeni alıntı (F8)", height=30, corner_radius=10, font=T.f(12, "bold"),
                      fg_color="#22304A", hover_color="#2C3E5E", text_color="#9FD0FF",
                      command=app.snip).pack(side="right")
        self.info = ctk.CTkLabel(parent, text="", font=T.f(11), text_color=T.SUB, anchor="w")
        self.info.pack(fill="x", padx=16)
        self.box = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        self.box.pack(fill="both", expand=True, padx=6, pady=(4, 8))
        for c in range(3):
            self.box.grid_columnconfigure(c, weight=1, uniform="a")
        try:
            prune()
        except Exception:
            pass
        self.refresh()

    def _switch(self, v):
        self.where = ARSIV if "Arşiv" in v else SON
        self.refresh()

    def refresh(self):
        for w in self.box.winfo_children():
            w.destroy()
        self._imgs = []
        try:
            data = items(self.where)
        except Exception:
            data = []
        son = self.where == SON
        self.info.configure(text=(f"Son {MAX_SON} alıntı, {MAX_GUN} günden eskiler kendiliğinden silinir. "
                                  "Saklamak istediğini 📌 ile arşive at." if son else
                                  "Arşivdekiler sen silene kadar kalır.") + f"   ·   toplam {size_mb():.1f} MB")
        if not data:
            ctk.CTkLabel(self.box, text="Henüz alıntı yok. ✂ / F8 ile ya da tarayıcıda Alt + sürükle ile alıntı yap.",
                         font=T.f(13), text_color=T.SUB).grid(row=0, column=0, columnspan=3, pady=40)
            return
        try:
            from PIL import Image
        except Exception:
            Image = None
        for n, m in enumerate(data):
            card = ctk.CTkFrame(self.box, fg_color=T.CARD, corner_radius=12)
            card.grid(row=n // 3, column=n % 3, sticky="nsew", padx=5, pady=5)
            if Image is not None and os.path.exists(m["img"]):
                try:
                    im = Image.open(m["img"])
                    im.thumbnail((300, 150))
                    ci = ctk.CTkImage(light_image=im, dark_image=im, size=im.size)
                    self._imgs.append(ci)
                    lb = ctk.CTkLabel(card, image=ci, text="", cursor="hand2")
                    lb.pack(padx=8, pady=(8, 4))
                    lb.bind("<Button-1>", lambda e, p=m["img"]: self._open(p))
                except Exception:
                    pass
            d = f"{LANG.get(m.get('src'), m.get('src') or '?')} → {LANG.get(m.get('dst'), m.get('dst') or '?')}   ·   " + \
                time.strftime("%d.%m %H:%M", time.localtime(m.get("t", 0)))
            ctk.CTkLabel(card, text=d, font=T.f(10), text_color=T.SUB, anchor="w").pack(fill="x", padx=10)
            tr = (m.get("tr") or "")
            ctk.CTkLabel(card, text=tr[:180] + ("…" if len(tr) > 180 else ""), font=T.f(12, "bold"), text_color=T.TEXT,
                         anchor="e" if m.get("dst") == "iw" else "w", justify="right" if m.get("dst") == "iw" else "left",
                         wraplength=300).pack(fill="x", padx=10, pady=(2, 2))
            row = ctk.CTkFrame(card, fg_color="transparent"); row.pack(fill="x", padx=8, pady=(2, 8))
            mk = lambda t, cmd, fg="#2A2C38": ctk.CTkButton(row, text=t, width=10, height=24, corner_radius=8, font=T.f(11),
                                                            fg_color=fg, hover_color="#363948", command=cmd)
            mk("🔊", lambda m=m: self._say(m)).pack(side="left", padx=2)
            mk("⧉ çeviri", lambda m=m: self._copy_text(m)).pack(side="left", padx=2)
            mk("🖼 resim", lambda m=m: self._copy_img(m)).pack(side="left", padx=2)
            if son:
                mk("📌 arşive", lambda m=m: (pin(m["id"]), self.refresh()), "#3A3220").pack(side="left", padx=2)
            mk("🗑", lambda m=m: (delete(m["id"], self.where), self.refresh())).pack(side="right", padx=2)

    def _open(self, p):
        try:
            os.startfile(p)
        except Exception:
            pass

    def _say(self, m):
        try:
            import ekran
            ekran._speak(self.app, {"tr": m.get("tr", ""), "dst": m.get("dst", "tr")}, force=True)
        except Exception:
            pass

    def _copy_text(self, m):
        self.app.clipboard_clear()
        self.app.clipboard_append(m.get("tr", ""))

    def _copy_img(self, m):
        try:
            from PIL import Image
            import ekran
            ekran.copy_image(Image.open(m["img"]))
        except Exception:
            pass
