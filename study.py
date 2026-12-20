# -*- coding: utf-8 -*-
"""
İbranice Çalışma sekmesi
 - Cümle listeleri: Hazır 100 (dilbilim ilkelerine göre seçilmiş) / Eklediklerim / Favoriler / Karışık
 - Türkçe veya İbranice cümle ekleme; altyazıdan "Öğreticiye at"
 - Kelime eşleştirme: aynı renk + soluk ip. Fare üstüne gelince ip parlar, eş kelime yanıp söner,
   İbranice kelime sesli okunur (Türkçe kelimeye gelince de eşinin İbranicesi okunur).
 - Her İbranice kelimenin altında kart kutusu (☐ / ☑). Kartlarım: Leitner kutulu tekrar.
Tasarım ilkeleri (öğrenme araştırmasından):
 * Çift kodlama + çoklu ortam (Paivio, Mayer): yazı + ses aynı anda, eşleşme renkle.
 * Koyu zeminde saf beyaz yerine kırık beyaz (#ECEFF4): göz yorgunluğu ve parlama azalır.
 * İbranice harfler Latin harflerden küçük görünür -> İbranice ~1.5 kat büyük yazılır.
 * Eş parlaklıkta pastel renkler: hiçbir kelime diğerini bastırmaz, sadece eşleşme vurgulanır.
 * Aktif hatırlama + aralıklı tekrar (testing effect, Leitner): kartlarda önce sor, sonra göster.
"""
import os, json, re, time, random, threading, types
import tema as T
import tkinter as tk
import customtkinter as ctk
from learn import core, PALETTE, _log
from dil import NATIVE, LEARN, LEARN_SCRIPT
from hazir_cumleler import READY
from kelimeler import WORDS

BG = "#15161D"
TXT = "#ECEFF4"
DIM = "#8A8F98"
ACCENT = "#E53935"
# kaynağa göre şeffaf (zemine karışmış) kart renkleri + rozet rengi
TINT = {"ready": ("#1A1E33", "#7C8CFF", "Hazır cümle"),
        "user": ("#13282A", "#4DD0C4", "Benim eklediğim"),
        "sub": ("#2A2214", "#FFB74D", "Altyazıdan"),
        "screen": ("#2A1630", "#CE93D8", "Ekrandan")}
HE_FONT = ("Segoe UI Semibold", 40)
TR_FONT = (T.UI, 24)
RM_FONT = (T.UI, 12)

def blend(c1, c2, a):
    c1 = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    c2 = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(x * a + y * (1 - a)) for x, y in zip(c1, c2))

ROOT_LAT = {"א": "ʼ", "ב": "b", "ג": "g", "ד": "d", "ה": "h", "ו": "v", "ז": "z", "ח": "ḥ", "ט": "t", "י": "y",
            "כ": "k", "ך": "k", "ל": "l", "מ": "m", "ם": "m", "נ": "n", "ן": "n", "ס": "s", "ע": "ʻ", "פ": "p",
            "ף": "p", "צ": "ts", "ץ": "ts", "ק": "k", "ר": "r", "ש": "ş", "ת": "t"}

def root_text(r):
    """'י־ד־ע' -> 'י־ד־ע  (y-d-ʻ)'"""
    if not r or not any("\u05d0" <= c <= "\u05ea" for c in r):
        return r
    lat = "-".join(ROOT_LAT.get(c, "") for c in r if "\u05d0" <= c <= "\u05ea")
    return f"{r}   ({lat})"

def is_hebrew(t):
    return len(re.findall(r"[֐-׿]", t)) > len(t) * 0.3

class Store:
    def __init__(self, path):
        self.path = path
        self.d = {"mine": [], "fav": [], "cards": {}, "an": {}}
        try:
            with open(path, "r", encoding="utf-8") as f:
                self.d.update(json.load(f))
        except Exception:
            pass
        self.lock = threading.Lock()
    def save(self):
        with self.lock:
            try:
                tmp = self.path + ".tmp"
                with open(tmp, "w", encoding="utf-8") as f:
                    json.dump(self.d, f, ensure_ascii=False)
                os.replace(tmp, self.path)
            except Exception:
                pass
    # analiz önbelleği (JSON'da sözlük anahtarları yazıya döner -> geri çevir)
    def get_an(self, key):
        a = self.d["an"].get(key)
        if a and isinstance(a.get("pairs"), dict):
            a = dict(a); a["pairs"] = {int(k): v for k, v in a["pairs"].items()}
            a["tcolor"] = {int(k): v for k, v in a["tcolor"].items()}
        return a
    def put_an(self, key, a):
        self.d["an"][key] = a
        self.save()

class StudyTab:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.learner = app.learner
        self.store = Store(os.path.join(app_dir(), "ogrenme.json"))
        self.ready = [{"id": f"r{i}", "tr": t, "he": h, "src": "ready", "unit": u, "note": n}
                      for i, (u, t, h, n) in enumerate(READY)]
        self.list_name = "Hazır 100"
        self.items, self.pos = [], 0
        self.res = None
        self.blink_job = None
        self.tip_items = []
        self.tip_info = None

        top = ctk.CTkFrame(parent, fg_color="transparent"); top.pack(fill="x", padx=8, pady=(6, 4))
        self.seg = ctk.CTkSegmentedButton(top, values=["Hazır 100", "Eklediklerim", "Ekrandan", "Favoriler", "Karışık"],
                                          selected_color=ACCENT, command=self.set_list)
        self.seg.set(self.list_name); self.seg.pack(side="left")
        self.cards_btn = ctk.CTkButton(top, text="🃏 Kelime Kartları", width=130, fg_color="#2A2A36",
                                       hover_color="#3A3A48", command=self.toggle_cards)
        self.cards_btn.pack(side="right")

        add = ctk.CTkFrame(parent, fg_color="transparent"); add.pack(fill="x", padx=8, pady=(0, 6))
        self.entry = ctk.CTkEntry(add, placeholder_text="Türkçe ya da İbranice yaz → '＋ Cümle' derse dönüştürür, '＋ Kelime' kelime kartlarına ekler",
                                  height=36, font=(T.UI, 14))
        self.entry.pack(side="left", fill="x", expand=True)
        self.entry.bind("<Return>", lambda e: self.add_from_entry())
        ctk.CTkButton(add, text="＋ Cümle", width=96, height=36, fg_color=ACCENT, hover_color="#C62828",
                      command=self.add_from_entry).pack(side="left", padx=(6, 0))
        ctk.CTkButton(add, text="＋ Kelime", width=96, height=36, fg_color="#3949AB", hover_color="#303F9F",
                      command=self._add_word_entry).pack(side="left", padx=(6, 0))

        # --- cümle kartı
        self.card = ctk.CTkFrame(parent, corner_radius=16, fg_color=TINT["ready"][0], border_width=1,
                                 border_color=TINT["ready"][1])
        self.card.pack(fill="both", expand=True, padx=8, pady=4)
        head = ctk.CTkFrame(self.card, fg_color="transparent"); head.pack(fill="x", padx=14, pady=(10, 0))
        self.badge = ctk.CTkLabel(head, text="", font=(T.UI, 12, "bold"))
        self.badge.pack(side="left")
        self.note = ctk.CTkLabel(head, text="", font=(T.UI, 12), text_color=DIM)
        self.note.pack(side="left", padx=12)
        self.del_btn = ctk.CTkButton(head, text="🗑", width=34, fg_color="transparent", hover_color="#3A2A2A",
                                     command=self.delete_current)
        self.del_btn.pack(side="right")
        self.fav_btn = ctk.CTkButton(head, text="☆ Favori", width=90, fg_color="transparent", hover_color="#33334A",
                                     command=self.toggle_fav)
        self.fav_btn.pack(side="right")
        self.cv = T.Canvas(self.card, bg=TINT["ready"][0], highlightthickness=0, bd=0)
        self.cv.pack(fill="both", expand=True, padx=6, pady=6)
        self.cv.bind("<Configure>", lambda e: self.redraw())

        nav = ctk.CTkFrame(parent, fg_color="transparent"); nav.pack(fill="x", padx=8, pady=(2, 6))
        ctk.CTkButton(nav, text="◀  Önceki", width=110, fg_color="#2A2A36", hover_color="#3A3A48",
                      command=lambda: self.move(-1)).pack(side="left")
        self.count = ctk.CTkLabel(nav, text="", font=(T.UI, 13), text_color=DIM)
        self.count.pack(side="left", expand=True)
        ctk.CTkButton(nav, text="Sonraki  ▶", width=110, fg_color="#2A2A36", hover_color="#3A3A48",
                      command=lambda: self.move(1)).pack(side="right")

        # --- kart çalışma alanı (gizli başlar)
        self.fc = ctk.CTkFrame(parent, corner_radius=16, fg_color="#1B1B26")
        self.fc_word = ctk.CTkLabel(self.fc, text="", font=("Segoe UI Semibold", 64), text_color=TXT)
        self.fc_word.pack(pady=(40, 6))
        self.fc_rm = ctk.CTkLabel(self.fc, text="", font=(T.UI, 18), text_color=DIM)
        self.fc_rm.pack()
        self.fc_mean = ctk.CTkLabel(self.fc, text="", font=(T.UI, 26, "bold"), text_color="#FFE082")
        self.fc_mean.pack(pady=(14, 2))
        self.fc_ex = ctk.CTkLabel(self.fc, text="", font=(T.UI, 14), text_color=DIM, wraplength=700)
        self.fc_ex.pack()
        b = ctk.CTkFrame(self.fc, fg_color="transparent"); b.pack(side="bottom", pady=20)
        ctk.CTkButton(b, text="🔊", width=50, fg_color="#2A2A36", command=lambda: self.fc_cur and self.learner.say(self.fc_cur["he"])).pack(side="left", padx=6)
        self.fc_show = ctk.CTkButton(b, text="Anlamını göster", width=160, fg_color="#3949AB", command=self.fc_reveal)
        self.fc_show.pack(side="left", padx=6)
        ctk.CTkButton(b, text="✗ Bilemedim", width=130, fg_color="#5D2A2A", hover_color="#7A3333",
                      command=lambda: self.fc_answer(False)).pack(side="left", padx=6)
        ctk.CTkButton(b, text="✓ Bildim", width=130, fg_color="#2E5D3A", hover_color="#3B7A4B",
                      command=lambda: self.fc_answer(True)).pack(side="left", padx=6)
        ctk.CTkButton(b, text="Kartı sil", width=90, fg_color="transparent", hover_color="#3A2A2A",
                      command=self.fc_delete).pack(side="left", padx=6)
        self.fc_info = ctk.CTkLabel(self.fc, text="", font=(T.UI, 12), text_color=DIM)
        self.fc_info.pack(side="bottom")
        self.fc_cur = None
        self.in_cards = False
        self._parts = (top, add, self.card, nav)

        self.wc = [None, None, None, None]     # köşelerdeki kelime kartları
        self.wc_turn = 0
        self.set_list(self.list_name)
        self._update_cards_btn()
        self.cv.after(2000, self._wc_tick)

    # ---------------------------------------------------------------- listeler
    def all_items(self):
        mine = self.store.d["mine"]
        return self.ready + mine

    def set_list(self, name):
        self.list_name = name
        favs = set(self.store.d["fav"])
        if name == "Hazır 100":
            self.items = list(self.ready)
        elif name == "Eklediklerim":
            self.items = [x for x in reversed(self.store.d["mine"]) if x.get("src") != "screen"]
        elif name == "Ekrandan":
            self.items = [x for x in reversed(self.store.d["mine"]) if x.get("src") == "screen"]
        elif name == "Favoriler":
            self.items = [x for x in self.all_items() if x["id"] in favs]
        else:
            self.items = self.all_items()[:]
            random.shuffle(self.items)
        self.pos = 0
        self.show()

    def move(self, d):
        if self.items:
            self.pos = (self.pos + d) % len(self.items)
            self.show()

    # ---------------------------------------------------------------- ekleme
    def add_sentence(self, text, src="user"):
        text = (text or "").strip()
        if not text:
            return
        for x in self.store.d["mine"]:
            if x["tr"] == text or x.get("he") == text:
                return x
        it = {"id": f"m{int(time.time() * 1000)}", "src": src, "added": time.time()}
        if is_hebrew(text):
            it["he"], it["tr"] = text, None
        else:
            it["tr"], it["he"] = text, None
        self.store.d["mine"].append(it)
        self.store.save()
        threading.Thread(target=self._analyze, args=(it,), daemon=True).start()   # arkada hazırla
        return it

    def add_screen_word(self, info):
        """Tarayıcıda çift tıklanan kelime: 'Ekrandan' listesine + kelime kartı havuzuna."""
        it = None
        if not any(x.get("he") == info["he"] for x in self.store.d["mine"]):
            it = {"id": f"m{int(time.time() * 1000)}", "src": "screen", "added": time.time(),
                  "tr": info.get("tr") or info.get("src"), "he": info["he"], "orig": info.get("src")}
            self.store.d["mine"].append(it)
            threading.Thread(target=self._try, args=(it,), daemon=True).start()
        words = self.store.d.setdefault("words", [])
        if not any(w["he"] == info["he"] for w in words):
            words.append({"he": info["he"], "rm": info.get("rm", ""), "tr": info.get("tr", ""),
                          "root": info.get("root", ""), "from": "screen"})
        self.store.save()
        if self.list_name == "Ekrandan":
            self.set_list("Ekrandan")
        return it

    def _add_word_entry(self):
        t = self.entry.get().strip()
        if t:
            self.entry.delete(0, "end")
            self.add_word(t)

    def add_from_entry(self):
        t = self.entry.get().strip()
        if not t:
            return
        self.entry.delete(0, "end")
        self.add_sentence(t, "user")
        self.seg.set("Eklediklerim"); self.set_list("Eklediklerim")

    def delete_current(self):
        it = self.cur_item()
        if not it or it["src"] == "ready":
            return
        self.store.d["mine"] = [x for x in self.store.d["mine"] if x["id"] != it["id"]]
        self.store.save()
        self.set_list(self.list_name)

    def toggle_fav(self):
        it = self.cur_item()
        if not it:
            return
        f = self.store.d["fav"]
        if it["id"] in f: f.remove(it["id"])
        else: f.append(it["id"])
        self.store.save()
        self._head(it)

    def cur_item(self):
        return self.items[self.pos] if self.items else None

    # ---------------------------------------------------------------- analiz
    def _key(self, it):
        return "v2:" + it["id"]

    def _analyze(self, it):
        a = self.store.get_an(self._key(it))
        if a:
            return a
        tr, he = it.get("tr"), it.get("he")
        if not tr and he:
            tr = self.learner._gtx(he, LEARN, NATIVE)[0]
            it["tr"] = tr
        a = self.learner.analyze(tr, he=he, deep=True)
        it["he"] = it.get("he") or a.get("he_full")
        self.store.put_an(self._key(it), a)
        return a

    def show(self):
        if self.in_cards:
            return
        it = self.cur_item()
        self.count.configure(text=f"{self.list_name}  •  {self.pos + 1} / {len(self.items)}" if self.items else "Bu listede cümle yok")
        self.res = None
        self._say_mode = None
        self.cv.delete("all")
        if not it:
            self.cv.create_text(20, 20, anchor="nw", fill=DIM, font=(T.UI, 15),
                                text="Burada henüz cümle yok.\nYukarıdan cümle yaz ya da altyazıdaki '＋ Öğreticiye' düğmesini kullan.")
            self._head(None); return
        self._head(it)
        a = self.store.get_an(self._key(it))
        if a:
            self.res = a; self._drawn = None; self.redraw()
        else:
            self.cv.create_text(20, 20, anchor="nw", fill=DIM, font=(T.UI, 15), text="Hazırlanıyor…")
            def work(it=it):
                try:
                    a = self._analyze(it)
                except Exception as e:
                    a = {"error": str(e)}
                self.app.post(lambda: self._ready(it, a))
            threading.Thread(target=work, daemon=True).start()
        # sıradakini önceden hazırla
        if len(self.items) > 1:
            nxt = self.items[(self.pos + 1) % len(self.items)]
            if not self.store.get_an(self._key(nxt)):
                threading.Thread(target=lambda: self._try(nxt), daemon=True).start()

    def _try(self, it):
        try: self._analyze(it)
        except Exception: pass

    def _ready(self, it, a):
        if it is not self.cur_item():
            return
        if "error" in a:
            self.cv.delete("all")
            self.cv.create_text(20, 20, anchor="nw", fill="#FF8A80", font=(T.UI, 14),
                                text=f"Çeviri alınamadı (internet?): {a['error']}")
            return
        self.res = a
        self._drawn = None
        self.redraw()

    def _head(self, it):
        src = it["src"] if it else "ready"
        tint, col, label = TINT.get(src, TINT["user"])
        self.card.configure(fg_color=tint, border_color=col)
        self.cv.configure(bg=tint)
        if not it:
            self.badge.configure(text=""); self.note.configure(text=""); return
        lab = f"●  {label}" + (f"  ·  Ünite {it['unit']}" if it.get("unit") else "")
        self.badge.configure(text=lab, text_color=col)
        self.note.configure(text=("Kalıp: " + it["note"]) if it.get("note") else "")
        fav = it["id"] in self.store.d["fav"]
        self.fav_btn.configure(text="★ Favori" if fav else "☆ Favori", text_color="#FFD54F" if fav else DIM)
        if it["src"] == "ready": self.del_btn.pack_forget()
        else: self.del_btn.pack(side="right")

    # ---------------------------------------------------------------- çizim
    def _measure(self, words, font):
        out = []
        for w in words:
            t = self.cv.create_text(0, -2000, text=w, font=font, anchor="nw")
            b = self.cv.bbox(t); self.cv.delete(t)
            out.append((b[2] - b[0], b[3] - b[1]))
        return out

    def _rows(self, sizes, W, gap):
        rows, row, rw = [], [], 0
        for k, (w, h) in enumerate(sizes):
            if row and rw + w > W - 140:
                rows.append((row, rw - gap)); row, rw = [], 0
            row.append(k); rw += w + gap
        if row: rows.append((row, rw - gap))
        return rows

    def _place(self, words, sizes, rows, y, rtl, colors, font, tag, W, gap, row_gap):
        out = [None] * len(words)
        cv = self.cv
        for row, rw in rows:
            rh = max(sizes[k][1] for k in row)
            start = (W - rw) // 2
            xx = W - start if rtl else start
            for k in row:
                w, h = sizes[k]
                x0 = xx - w if rtl else xx
                cx, cy = x0 + w / 2, y + h / 2
                cv.create_text(cx, cy, text=words[k], font=font, fill=colors[k], anchor="center",
                               tags=(tag, f"{tag}{k}"))
                out[k] = (x0, y, x0 + w, y + h)
                xx = xx - w - gap if rtl else xx + w + gap
            y += rh + row_gap
        return out, y

    def _rrect(self, x0, y0, x1, y1, r, **kw):
        pts = [x0 + r, y0, x1 - r, y0, x1, y0, x1, y0 + r, x1, y1 - r, x1, y1, x1 - r, y1,
               x0 + r, y1, x0, y1, x0, y1 - r, x0, y0 + r, x0, y0]
        return self.cv.create_polygon(pts, smooth=True, **kw)

    def redraw(self):
        res = self.res
        if not res:
            return
        cv = self.cv
        W, H = max(cv.winfo_width(), 600), max(cv.winfo_height(), 300)
        if getattr(self, "_drawn", None) == (id(res), W, H):
            return
        self._drawn = (id(res), W, H)
        cv.delete("all")
        self.hide_tip()
        self._hv_cur = None
        bg = cv.cget("bg")
        self.bg = bg
        cards = self.store.d["cards"]
        pairs = res["pairs"]
        tcol = [res["tcolor"].get(j, DIM) for j in range(len(res["tr"]))]
        hcol = [res["tcolor"].get(pairs[i][0], TXT) if i in pairs else TXT for i in range(len(res["he"]))]
        self.tcol, self.hcol = tcol, hcol
        small = H < 560                   # pencere kısaysa yazılar biraz küçülür, her şey sığar
        self.hef = (HE_FONT[0], 32 if small else HE_FONT[1])
        self.trf = (TR_FONT[0], 20 if small else TR_FONT[1])
        ts = self._measure(res["tr"], self.trf)
        hs = self._measure(res["he"], self.hef)
        tr_rows, he_rows = self._rows(ts, W, 18), self._rows(hs, W, 30)
        HE_EXTRA = 58 if small else 62    # İbranice kelimenin ALTINDA: Türkçe anlamı + okunuş + kart düğmesi
        tr_h = sum(max(ts[k][1] for k in r) for r, _ in tr_rows) + 10 * (len(tr_rows) - 1)
        he_h = sum(max(hs[k][1] for k in r) for r, _ in he_rows) + HE_EXTRA * len(he_rows) + 8 * (len(he_rows) - 1)
        top = 22 + 150 + (12 if small else 22)                # bilgi kutusunun altı
        gap = 52 if H - top - tr_h - he_h > 70 else 26        # Türkçe ile İbranice arası (yakın)
        total = tr_h + gap + he_h
        y0 = top + max(0, (H - top - total - 16) // 2)
        tb, y = self._place(res["tr"], ts, tr_rows, y0, False, tcol, self.trf, "t", W, 18, 10)
        hb, y2 = self._place(res["he"], hs, he_rows, y + gap, True, hcol, self.hef, "h", W, 30, HE_EXTRA + 8)
        self.tb, self.hb = tb, hb
        # önce cümlenin tamamı, sonra kelimeler: "dinle"ye basınca beklemeden çalsın
        self.learner.prefetch_audio([w for w in res["he_core"] if w], first=res.get("he_full"))
        # her İbranice kelimenin hemen altında: Türkçe anlamı, okunuşu, kart düğmesi (birbirine yakın, tek blok)
        for i, b in enumerate(hb):
            if not b: continue
            cx = (b[0] + b[2]) // 2
            yy = b[3] - 4
            g = re.split(r"[;,(]", res["gloss"][i] or "")[0].strip()
            if g:
                cv.create_text(cx, yy, text=g[:24], font=(T.UI, 13, "bold"),
                               fill=self.hcol[i] if i in pairs else "#FFD54F", anchor="n")
            if res["rm"][i]:
                cv.create_text(cx, yy + 20, text=res["rm"][i], font=RM_FONT, fill="#9AA3B5", anchor="n")
            c = res["he_core"][i]
            if c:
                on = c in cards
                cv.create_text(cx, yy + 40, text="★ kartta" if on else "＋ kart", font=(T.UI, 10),
                               fill="#81C784" if on else "#596072", anchor="n", tags=(f"c{i}",))
                cv.tag_bind(f"c{i}", "<Button-1>", lambda e, i=i: self.toggle_card(i))
                cv.tag_bind(f"c{i}", "<Enter>", lambda e, i=i: cv.itemconfigure(f"c{i}", fill="#C5CAE9"))
                cv.tag_bind(f"c{i}", "<Leave>", lambda e, i=i, on=on: cv.itemconfigure(
                    f"c{i}", fill="#81C784" if on else "#596072"))
        # eşleşme çizgisi: Türkçe kelimenin altından inip yatay gidip İbranice kelimenin üstüne inen tek,
        # ince, köşeleri yuvarlak bir çizgi. Karışıklık olmasın diye sadece kelimenin üstüne gelince görünür.
        self.ropes = {}
        trB = max((b[3] for b in tb if b), default=0)
        heT = min((b[1] for b in hb if b), default=trB + 40)
        lane = trB + max(10, (heT + 10 - trB) * 0.45)
        for i, js in pairs.items():
            for j in js:
                if hb[i] and tb[j]:
                    col = res["tcolor"][j]
                    x1, y1 = (tb[j][0] + tb[j][2]) / 2, tb[j][3] - 3
                    x2, y2 = (hb[i][0] + hb[i][2]) / 2, hb[i][1] + 9
                    pts = self._elbow(x1, y1, x2, y2, lane)
                    ln = cv.create_line(*pts, fill=col, width=1.6, capstyle="round", joinstyle="round",
                                        state="hidden")
                    d1 = cv.create_oval(x1 - 2.5, y1 - 2.5, x1 + 2.5, y1 + 2.5, fill=col, outline="", state="hidden")
                    d2 = cv.create_oval(x2 - 3, y2 - 3, x2 + 3, y2 + 3, fill=col, outline="", state="hidden")
                    for it in (ln, d1, d2):
                        cv.tag_lower(it)
                    self.ropes.setdefault(i, []).append(((ln, d1, d2), col, j))
        # cümleyi baştan sona oku (solda)
        cy = (hb[0][1] + hb[0][3]) // 2 if hb and hb[0] else y2
        self._rrect(22, cy - 26, 74, cy + 26, 26, fill="#262A3E", outline="#3F4766", tags=("say", "say_bg"))
        cv.create_text(48, cy, text="▶", font=(T.UI, 17), fill="#FFE082", tags=("say", "say_ic"))
        cv.create_text(48, cy + 40, text="dinle", font=(T.UI, 10), fill="#596072", tags=("say_lb",))
        cv.tag_bind("say", "<Button-1>", lambda e: self.say_click())
        cv.tag_bind("say", "<Enter>", lambda e: cv.itemconfigure("say_bg", fill="#323750"))
        cv.tag_bind("say", "<Leave>", lambda e: cv.itemconfigure("say_bg", fill="#262A3E"))
        self._say_show()
        for i in range(len(res["he"])):
            cv.tag_bind(f"h{i}", "<Enter>", lambda e, i=i: self.hover_he(i, True, e))
            cv.tag_bind(f"h{i}", "<Leave>", lambda e, i=i: self.hover_he(i, False))
        for j in range(len(res["tr"])):
            cv.tag_bind(f"t{j}", "<Enter>", lambda e, j=j: self.hover_tr(j, True, e))
            cv.tag_bind(f"t{j}", "<Leave>", lambda e, j=j: self.hover_tr(j, False))
        cv.configure(cursor="hand2")
        self._panel_idle()
        for n in range(4):
            self._wc_draw(n, 1.0)

    # ---------------------------------------------------------------- köşe kelime kartları
    def word_pool(self):
        return WORDS + self.store.d.get("words", [])

    def _wc_pos(self, n):
        W, H = self.cv.winfo_width(), self.cv.winfo_height()
        cw, ch = 250, 128
        return [(34, 26), (W - cw - 34, 26), (34, H - ch - 26), (W - cw - 34, H - ch - 26)][n] + (cw, ch)

    def _wc_draw(self, n, a):
        cv = self.cv
        cv.delete(f"wc{n}")
        W = cv.winfo_width()
        if W < 1250 or self.in_cards:
            return
        if self.wc[n] is None:
            pool = self.word_pool()
            used = {id(x) for x in self.wc if x}
            self.wc[n] = random.choice([w for w in pool if id(w) not in used] or pool)
        w = self.wc[n]
        bg = self.bg if hasattr(self, "bg") else cv.cget("bg")
        x, y, cw, ch = self._wc_pos(n)
        f = lambda c, k=1.0: blend(c, bg, a * k)
        self._rrect(x, y, x + cw, y + ch, 14, fill=f("#262B4A", 0.55), outline=f("#5C6BC0", 0.5), width=1,
                    tags=(f"wc{n}", "wc"))
        cx = x + cw // 2
        cv.create_text(cx, y + 14, text=w["he"], font=("Segoe UI Semibold", 26), fill=f("#F5F7FA"), anchor="n",
                       tags=(f"wc{n}", "wc"))
        cv.create_text(cx, y + 58, text=w.get("rm", ""), font=(T.UI, 12, "italic"), fill=f("#9FA8DA"),
                       anchor="n", tags=(f"wc{n}", "wc"))
        cv.create_text(cx, y + 79, text=w.get("tr", ""), font=(T.UI, 14, "bold"), fill=f("#FFD54F"),
                       anchor="n", tags=(f"wc{n}", "wc"), width=cw - 20)
        if w.get("root"):
            cv.create_text(x + cw - 10, y + ch - 8, text=w["root"], font=(T.UI, 10), fill=f("#80CBC4", 0.8),
                           anchor="se", tags=(f"wc{n}", "wc"))
        cv.tag_bind(f"wc{n}", "<Enter>", lambda e, w=w: self.learner.say(w["he"]))

    def _wc_tick(self):
        """Her ~2 sn'de bir kart değişir -> her kart ~8 sn ekranda kalır. Yumuşak sönüp yeniden belirir."""
        try:
            n = self.wc_turn % 4
            self.wc_turn += 1
            steps = list(range(10, -1, -1))
            def fade_out(k=0):
                if k < len(steps):
                    self._wc_draw(n, steps[k] / 10); self.cv.after(35, lambda: fade_out(k + 1))
                else:
                    self.wc[n] = None
                    fade_in(0)
            def fade_in(k):
                if k <= 10:
                    self._wc_draw(n, k / 10); self.cv.after(45, lambda: fade_in(k + 1))
            fade_out()
        finally:
            self.cv.after(2000, self._wc_tick)

    def add_word(self, text):
        """Kendi kelimeni ekle (Türkçe ya da İbranice) -> çevirip kartlara ve kelime havuzuna katar."""
        text = text.strip()
        if not text:
            return
        def work():
            try:
                if is_hebrew(text):
                    he = text
                    tr, _, rm = self.learner._gtx(he, LEARN, NATIVE, rm=True)
                else:
                    tr = text
                    he, rm, _ = self.learner._gtx(tr, NATIVE, LEARN, rm=True)
                root = self.learner.root(core(he)) if " " not in he.strip() else ""
            except Exception as e:
                self.app.post(lambda: self.app.log_sys(f"Kelime eklenemedi: {e}")); return
            w = {"he": he, "rm": rm, "tr": tr, "root": root if root and "—" not in root else "", "mine": True}
            self.store.d.setdefault("words", []).append(w)
            self.store.save()
            def done():
                self.wc[self.wc_turn % 4] = w
                self._wc_draw(self.wc_turn % 4, 1.0)
                self.entry.configure(placeholder_text=f"Kelime eklendi: {he} = {tr}")
            self.app.post(done)
        threading.Thread(target=work, daemon=True).start()

    # ---------------------------------------------------------------- üst bilgi çerçevesi
    def _panel_box(self):
        cv = self.cv
        cv.delete("panel")
        W = cv.winfo_width()
        pw, ph = min(640, W - 160), 150
        x0, y0 = (W - pw) // 2, 22
        self._rrect(x0, y0, x0 + pw, y0 + ph, 16, fill=blend("#2A2F55", self.bg, 0.30),
                    outline=blend("#7986CB", self.bg, 0.45), width=1, tags=("panel",))
        return x0, y0, pw, ph

    def _panel_idle(self):
        x0, y0, pw, ph = self._panel_box()
        self.cv.create_text(x0 + pw // 2, y0 + ph // 2, text="Bir kelimenin üstüne gel:\nkelime türü, cinsiyet, zaman, kök ve resmi burada görünür",
                            font=(T.UI, 12), fill="#5E6680", justify="center", tags=("panel",))

    def show_panel(self, he, rm, mean, gram, root, img_words):
        cv = self.cv
        x0, y0, pw, ph = self._panel_box()
        tx = x0 + 22
        path = self.learner.image(*img_words)
        if path:
            try:
                cache = self.__dict__.setdefault("_img_cache", {})
                im = cache.get(path)
                if im is None:
                    if len(cache) > 60:
                        cache.clear()
                    im = cache[path] = tk.PhotoImage(file=path)
                self._panel_img = im
                self._rrect(x0 + 16, y0 + 23, x0 + 120, y0 + 127, 14, fill=blend("#FFFFFF", self.bg, 0.07),
                            outline="", tags=("panel",))
                cv.create_image(x0 + 68, y0 + 75, image=im, tags=("panel",))
                tx = x0 + 140
            except Exception:
                pass
        cv.create_text(tx, y0 + 16, text=he, font=("Segoe UI Semibold", 28), fill="#FFFFFF", anchor="nw", tags=("panel",))
        b = cv.bbox(cv.find_withtag("panel")[-1])
        if rm:
            cv.create_text(b[2] + 12, b[3] - 8, text=f"[{rm}]", font=(T.UI, 13), fill="#9AA3B5", anchor="sw", tags=("panel",))
        y = b[3] + 4
        if mean:
            cv.create_text(tx, y, text=mean, font=(T.UI, 14, "bold"), fill="#FFE082", anchor="nw", tags=("panel",))
            y += 24
        if gram:
            cv.create_text(tx, y, text=gram, font=(T.UI, 12), fill="#C5CAE9", anchor="nw", tags=("panel",),
                           width=pw - (tx - x0) - 16)
            y += 22
        self._panel_root = cv.create_text(tx, y, text=(f"kök  {root_text(root)}" if root else "kök  …"),
                                          font=("Segoe UI Semibold", 12), fill="#80CBC4", anchor="nw", tags=("panel",))

    def _fill_panel_for(self, i=None, tr_word=None, he=None, rm=None):
        res = self.res
        token = object(); self._panel_tok = token
        if i is not None:
            c = res["he_core"][i]
            g = self.learner.grammar(c) if c in __import__("sozluk").GRAM else ""
            mean = res["gloss"][i]
            self.show_panel(c, res["rm"][i], mean, g or "…", None, [mean, tr_word])
            def work():
                gg = g or self.learner.grammar(c)
                r = self.learner.root(c)
                self.app.post(lambda: self._panel_tok is token and
                              self.show_panel(c, res["rm"][i], mean, gg, r, [mean, tr_word]))
            threading.Thread(target=work, daemon=True).start()
        elif he:
            c = core(he)
            self.show_panel(he, rm, tr_word, "…", None, [tr_word])
            def work():
                gg = self.learner.grammar(c) if " " not in he.strip() else ""
                r = self.learner.root(c) if " " not in he.strip() else ""
                self.app.post(lambda: self._panel_tok is token and self.show_panel(he, rm, tr_word, gg, r, [tr_word]))
            threading.Thread(target=work, daemon=True).start()

    # --- "dinle": tıkla -> çal; çalarken / hazırlanırken tekrar tıkla -> dur
    def say_click(self):
        res = self.res
        if not res or not res.get("he_full"):
            return
        if getattr(self, "_say_mode", None):
            self._say_mode = None
            self.learner.say_stop()
            self._say_show()
            return
        self._say_mode = "load"
        self._say_show()
        my = object()
        self._say_tok = my
        def started(sec):
            self.app.post(lambda: self._say_tok is my and self._say_playing())
        def failed():
            self.app.post(lambda: self._say_tok is my and self._say_end())
        self.learner.say(res["he_full"], on_start=started, on_end=failed)
        self._say_ltok = self.learner.say_token
        self._say_show()

    def _say_playing(self):
        if self._say_mode is None:
            return
        self._say_mode = "play"
        self._say_show()
        my = self._say_tok
        def poll():
            if self._say_tok is not my or self._say_mode != "play":
                return
            # başka bir ses (kelimenin üstüne gelme) başladıysa ya da bittiyse düğme eski haline döner
            if self.learner.say_token != self._say_ltok or self.learner.say_left() <= 0.02:
                self._say_end()
            else:
                self.cv.after(150, poll)
        self.cv.after(150, poll)

    def _say_end(self):
        self._say_mode = None
        self._say_show()

    def _say_show(self):
        m = getattr(self, "_say_mode", None)
        ic, lb = {"load": ("…", "hazırlanıyor"), "play": ("■", "durdur")}.get(m, ("▶", "dinle"))
        try:
            self.cv.itemconfigure("say_ic", text=ic)
            self.cv.itemconfigure("say_lb", text=lb, fill="#8E96B0" if m else "#596072")
        except Exception:
            pass

    @staticmethod
    def _elbow(x1, y1, x2, y2, lane):
        """(x1,y1)'den aşağı -> lane hizasında yatay -> (x2,y2)'ye aşağı; köşeler yumuşak."""
        import math
        dx = x2 - x1
        if abs(dx) < 4:
            return [x1, y1, x1, (y1 + y2) / 2, x2, y2]
        sgn = 1 if dx > 0 else -1
        r = max(0.0, min(9.0, abs(dx) / 2, (lane - y1) * 0.8, (y2 - lane) * 0.8))
        pts = [x1, y1]
        for k in range(7):                      # 1. köşe: aşağı -> yana
            t = math.pi / 2 * k / 6
            pts += [x1 + sgn * r * (1 - math.cos(t)), lane - r + r * math.sin(t)]
        for k in range(7):                      # 2. köşe: yana -> aşağı
            t = math.pi / 2 * k / 6
            pts += [x2 - sgn * r + sgn * r * math.sin(t), lane + r - r * math.cos(t)]
        pts += [x2, y2]
        return pts

    # ---------------------------------------------------------------- etkileşim
    def _reset_fx(self):
        cv = self.cv
        if self.blink_job:
            cv.after_cancel(self.blink_job); self.blink_job = None
        cv.delete("fx")
        hef, trf = getattr(self, "hef", HE_FONT), getattr(self, "trf", TR_FONT)
        for k, c in enumerate(self.hcol): cv.itemconfigure(f"h{k}", fill=c, font=hef)
        for k, c in enumerate(self.tcol): cv.itemconfigure(f"t{k}", fill=c, font=trf)
        for lst in getattr(self, "ropes", {}).values():
            for ids, col, j in lst:
                for it in ids:
                    cv.itemconfigure(it, state="hidden")

    def _light(self, i, on, speak=True):
        res, cv = self.res, self.cv
        if not res: return
        self._reset_fx()
        if not on:
            self.hide_tip(); return
        if speak and res["he_core"][i]:
            self.learner.say(res["he_core"][i])
        js = [j for _, _, j in self.ropes.get(i, [])]
        col = self.hcol[i]
        # eşleşme çizgisi görünür (ince, zarif)
        for ids, c, j in self.ropes.get(i, []):
            for it in ids:
                cv.itemconfigure(it, state="normal")
                cv.tag_raise(it)
        # eşleşen kelimeler hafif büyür ve parlar
        hef, trf = getattr(self, "hef", HE_FONT), getattr(self, "trf", TR_FONT)
        big_he = (hef[0], hef[1] + 4)
        big_tr = (trf[0], trf[1] + 2)
        cv.itemconfigure(f"h{i}", font=big_he, fill="#FFFFFF")
        for j in js:
            cv.itemconfigure(f"t{j}", font=big_tr, fill="#FFFFFF")
        boxes = [self.hb[i]] + [self.tb[j] for j in js]
        halos = []
        for (x0, y0, x1, y1) in boxes:
            h = self._rrect(x0 - 12, y0 - 6, x1 + 12, y1 + 6, 14, fill=blend(col, self.bg, 0.16),
                            outline=blend(col, self.bg, 0.55), width=1, tags=("fx",))
            cv.tag_lower(h, f"h{i}"); halos.append(h)
        for t in [f"h{i}"] + [f"t{j}" for j in js]:
            cv.tag_raise(t)
        # yumuşak nabız: hale 3 kez açılıp kapanır
        def pulse(n=0):
            a = (0.16, 0.30)[n % 2]
            for h in halos:
                cv.itemconfigure(h, fill=blend(col, self.bg, a))
            if n < 5:
                self.blink_job = cv.after(220, lambda: pulse(n + 1))
            else:
                self.blink_job = None
        pulse()

    # --- fare kelimelerin üstünde gezerken iş birikmesin (eskiden donmanın bir sebebi buydu):
    # aynı kelimeye tekrar girişte hiçbir şey yapılmaz; çıkışta 70 ms beklenir (başka kelimeye geçildiyse
    # doğrudan ona geçilir); hızlıca üstünden geçilen kelimeler için hiç iş yapılmaz.
    def hover_he(self, i, on, e=None):
        self._hover(("h", i), on, e)

    def hover_tr(self, j, on, e=None):
        self._hover(("t", j), on, e)

    def _hover(self, key, on, e):
        cv = self.cv
        if getattr(self, "_hv_leave", None):
            cv.after_cancel(self._hv_leave); self._hv_leave = None
        if getattr(self, "_hv_job", None):
            cv.after_cancel(self._hv_job); self._hv_job = None
        if on:
            if getattr(self, "_hv_cur", None) == key:
                return
            ev = types.SimpleNamespace(x=e.x, y=e.y) if e is not None else None
            self._hv_job = cv.after(20, lambda: self._hover_apply(key, ev))
        else:
            self._hv_leave = cv.after(70, self._hover_clear)

    def _hover_apply(self, key, ev):
        self._hv_job = None
        if not self.res:
            return
        self._hv_cur = key
        t0 = time.perf_counter()
        try:
            (self._hover_he_do if key[0] == "h" else self._hover_tr_do)(key[1], True, ev)
        finally:
            dt = time.perf_counter() - t0
            if dt > 0.3:
                _log(f"YAVAŞ: kelime üstüne gelme {dt * 1000:.0f} ms ({key[0]}{key[1]})")

    def _hover_clear(self):
        self._hv_leave = None
        if getattr(self, "_hv_cur", None) is not None:
            self._hv_cur = None
            self._reset_fx(); self.hide_tip()

    def _hover_he_do(self, i, on, e=None):
        # Bilgi sadece üstteki kutuda gösterilir. (Eskiden imlecin yanında ikinci bir kutu da çıkıyordu:
        # aynı bilgiyi tekrar ediyor, kelimenin üstüne binip fareyi kelimeden "çıkarıyor", iki kutu
        # sırayla öne geçip titriyordu.)
        self._light(i, on)
        if on and e is not None:
            js = self.res["pairs"].get(i, [])
            self._fill_panel_for(i=i, tr_word=self.res["tr"][js[0]] if js else None)

    def _hover_tr_do(self, j, on, e=None):
        res = self.res
        if not res: return
        hs = [i for i, js in res["pairs"].items() if j in js]
        if not on:
            self._reset_fx(); self.hide_tip(); return
        if hs:
            self._light(hs[0], True)
            if e is not None:
                self._fill_panel_for(i=hs[0], tr_word=res["tr"][j])
        elif e is not None:
            self._reset_fx()
            w = core(res["tr"][j])
            self.show_panel(w, "", "çevriliyor…", "", "", [w])
            def work():
                try:
                    he, rm, _ = self.learner._gtx(w, NATIVE, LEARN, rm=True)
                except Exception:
                    return
                self.learner.say(he)
                self.app.post(lambda: self._hv_cur == ("t", j) and self._fill_panel_for(tr_word=w, he=he, rm=rm))
            threading.Thread(target=work, daemon=True).start()

    # --- imlecin hemen üstünde şık bilgi kutusu (yazıyı kapatmaz)
    def show_tip(self, e, i, tr_word=None):
        res = self.res
        self.tip_info = {"i": i, "tr": core(tr_word) if tr_word else None}
        top = e.y
        try:
            ids = self.cv.find_overlapping(e.x - 1, e.y - 1, e.x + 1, e.y + 1)
            bbs = [self.cv.bbox(k) for k in ids if "t" in self.cv.gettags(k) or "h" in self.cv.gettags(k)]
            if bbs:
                top = min(b[1] for b in bbs)
        except Exception:
            pass
        bottom = e.y
        try:
            bottom = max(b[3] for b in bbs) if bbs else e.y
        except Exception:
            pass
        self.tip_below = tr_word is None          # İbranice kelime: bilgi kutusu altta (ip üstten gelir)
        self.tip_xy = (e.x, bottom + 58 if self.tip_below else top)
        if i is None:
            self._fill_tip([("…", "he"), ("", "rm"), (tr_word or "", "mean")])
            return
        c = res["he_core"][i]
        base = [(c, "he"), (f"[{res['rm'][i]}]" if res["rm"][i] else "", "rm"), (res["gloss"][i] or "", "mean")]
        self._fill_tip(base + [("kök  …", "root")])
        def work(c=c, i=i):
            r = self.learner.root(c)
            self.app.post(lambda: self.tip_info and self.tip_info.get("i") == i and
                          self._fill_tip(base + [(f"kök  {root_text(r)}" if r else "kök bulunamadı", "root")]))
        threading.Thread(target=work, daemon=True).start()

    def _fill_tip(self, lines):
        cv = self.cv
        cv.delete("tip")
        x, y = self.tip_xy
        fonts = {"he": ("Segoe UI Semibold", 22), "rm": (T.UI, 11), "mean": (T.UI, 13, "bold"),
                 "root": ("Segoe UI Semibold", 12)}
        colors = {"he": "#FFFFFF", "rm": "#9AA3B5", "mean": "#FFE082", "root": "#80CBC4"}
        lines = [(t, k) for t, k in lines if t]
        if not lines: return
        sizes = self._measure([t for t, _ in lines], None) if False else None
        ids, hh, ww = [], 0, 0
        for t, k in lines:
            it = cv.create_text(0, -2000, text=t, font=fonts[k], anchor="n", fill=colors[k], tags=("tip",))
            b = cv.bbox(it); ids.append((it, b[2] - b[0], b[3] - b[1])); hh += b[3] - b[1] + 2
            ww = max(ww, b[2] - b[0])
        w, h = ww + 32, hh + 18
        W = cv.winfo_width()
        bx = min(max(8, x - w // 2), W - w - 8)
        H = cv.winfo_height()
        if getattr(self, "tip_below", False):
            by = min(y + 4, H - h - 4)                 # İbranice: okunuşun altına
        else:
            by = y - h - 12                            # Türkçe: kelimenin hemen üstüne
            if by < 4:
                by = 4
        # yarı saydam görünüm: zemin rengine karışmış dolgu + noktalı doku
        self._rrect(bx, by, bx + w, by + h, 12, fill=blend("#2A2F55", self.bg, 0.4), outline=blend("#7986CB", self.bg, 0.7),
                    width=1, tags=("tip",))
        yy = by + 9
        for it, iw, ih in ids:
            cv.coords(it, bx + w / 2, yy); cv.tag_raise(it); yy += ih + 2

    def hide_tip(self):
        self.cv.delete("tip")
        self.tip_info = None

    def toggle_card(self, i):
        res = self.res
        c = res["he_core"][i]
        cards = self.store.d["cards"]
        if c in cards:
            del cards[c]
        else:
            cards[c] = {"he": c, "rm": res["rm"][i], "tr": res["gloss"][i],
                        "ex_he": res.get("he_full", ""), "ex_tr": " ".join(res["tr"]), "box": 1, "seen": 0}
        self.store.save()
        self._update_cards_btn()
        self._drawn = None
        self.redraw()

    def _update_cards_btn(self):
        self.cards_btn.configure(text=f"🃏 Kelime Kartları  ({len(self.store.d['cards'])} kartım)")

    # ---------------------------------------------------------------- kartlar (Leitner)
    def toggle_cards(self):
        self.in_cards = not self.in_cards
        top, add, card, nav = self._parts
        if not hasattr(self, "cs"):
            from cards import CardStudy
            self.cs = CardStudy(self.parent, self)
        if self.in_cards:
            add.pack_forget(); card.pack_forget(); nav.pack_forget()
            self.cs.show()
            self.cards_btn.configure(text="← Cümlelere dön")
        else:
            self.cs.hide()
            add.pack(fill="x", padx=8, pady=(0, 6)); card.pack(fill="both", expand=True, padx=8, pady=4)
            nav.pack(fill="x", padx=8, pady=(2, 6))
            self._update_cards_btn()
            self._drawn = None
            self.show()

    def fc_next(self):
        cards = list(self.store.d["cards"].values())
        if not cards:
            self.fc_cur = None
            self.fc_word.configure(text="Henüz kart yok")
            self.fc_rm.configure(text=""); self.fc_mean.configure(text="")
            self.fc_ex.configure(text="Cümlelerde İbranice kelimenin altındaki '☐ karta ekle'ye bas.")
            self.fc_info.configure(text="")
            return
        low = min(c["box"] for c in cards)
        pool = [c for c in cards if c["box"] <= low + 1]
        c = random.choice(pool)
        if self.fc_cur and len(pool) > 1 and c is self.fc_cur:
            c = random.choice([x for x in pool if x is not c])
        self.fc_cur = c
        self.fc_word.configure(text=c["he"])
        self.fc_rm.configure(text=""); self.fc_mean.configure(text=""); self.fc_ex.configure(text="")
        self.fc_info.configure(text=f"Kutu {c['box']} / 5   •   toplam {len(cards)} kart   •   önce kendin hatırlamaya çalış")
        self.learner.say(c["he"])

    def fc_reveal(self):
        c = self.fc_cur
        if not c: return
        self.fc_rm.configure(text=c.get("rm") or "")
        self.fc_mean.configure(text=c.get("tr") or "")
        self.fc_ex.configure(text=f"{c.get('ex_he', '')}\n{c.get('ex_tr', '')}")

    def fc_answer(self, ok):
        c = self.fc_cur
        if not c: return
        c["box"] = min(5, c["box"] + 1) if ok else 1
        c["seen"] = c.get("seen", 0) + 1
        self.store.save()
        self.fc_next()

    def fc_delete(self):
        c = self.fc_cur
        if c:
            self.store.d["cards"].pop(c["he"], None)
            self.store.save()
            self.fc_next()

def app_dir():
    return os.path.dirname(os.path.abspath(__file__))
