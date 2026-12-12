# -*- coding: utf-8 -*-
"""
Kelime Kartları — kategorili, büyük ve tıklanabilir kartlar
 * Kategoriler: kelime türü (fiil, zamir, edat, sıfat, zarf, soru) + konu (aile, beden, ev, yiyecek...).
 * Aralıklı tekrar (Leitner): bildiğin seyrek, zorlandığın sık gelir. Aralıklar: hemen · 1 gün · 3 · 7 · 16 · 35 gün.
 * Aktif hatırlama: önce sor, sonra göster. 4 mod: Tanı (İbr→Tür), Hatırla (Tür→İbr), Dinle, Test.
 * Karta tıkla: çevrilir + sesli okur + sonucu gösterir. Seçenekler: otomatik sesli okuma, kartlar açık gelsin.
 * Bağlam: kök ailesi, cinsiyet/çekim notu, örnek cümle.
Kısayollar: Boşluk/tıklama = çevir · 1 Bilemedim · 2 Zor · 3 Bildim · ← → önceki/sonraki
"""
import time, random, datetime, re
import tkinter as tk
import customtkinter as ctk
from kelimeler import WORDS, KATEGORILER
from hazir_cumleler import READY

BG = "#141622"
CARD_F = "#1E2240"
CARD_B = "#1C2B33"
INTERVALS = [0, 60, 86400, 3 * 86400, 7 * 86400, 16 * 86400, 35 * 86400]
DAILY_NEW = 15
ALL = "Hepsi (karışık)"
MINE = "★ Kartlarım"

def blend(c1, c2, a):
    c1 = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    c2 = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(x * a + y * (1 - a)) for x, y in zip(c1, c2))

def today():
    return datetime.date.today().isoformat()

CAT_COLOR = {"Fiiller": "#4FC3F7", "Sıfatlar": "#FFB74D", "Zamirler": "#BA68C8", "Edat ve bağlaçlar": "#90A4AE",
             "Zarflar": "#AED581", "Soru kelimeleri": "#F06292", "Selamlaşma ve kalıplar": "#4DB6AC"}

class CardStudy:
    def __init__(self, parent, tab):
        self.tab, self.app, self.learner, self.store = tab, tab.app, tab.learner, tab.store
        d = self.store.d
        for k in ("srs", "stats", "new_today"):
            d.setdefault(k, {})
        d.setdefault("card_opts", {"say": True, "open": False, "cat": ALL, "mode": "Tanı"})
        self.opts = d["card_opts"]
        self.frame = ctk.CTkFrame(parent, corner_radius=16, fg_color=BG)

        bar = ctk.CTkFrame(self.frame, fg_color="transparent"); bar.pack(fill="x", padx=14, pady=(12, 2))
        cats = [ALL, MINE] + KATEGORILER
        self.cat = ctk.CTkOptionMenu(bar, values=cats, width=230, fg_color="#2A2F45", button_color="#3949AB",
                                     button_hover_color="#303F9F", dropdown_fg_color="#1E2240",
                                     command=self.set_cat)
        self.cat.set(self.opts.get("cat", ALL)); self.cat.pack(side="left")
        self.mode = ctk.CTkSegmentedButton(bar, values=["Tanı", "Hatırla", "Dinle", "Test"], selected_color="#00897B",
                                           command=lambda v: (self._opt("mode", v), self.next(fresh=True)))
        self.mode.set(self.opts.get("mode", "Tanı")); self.mode.pack(side="left", padx=10)
        self.sayv = ctk.BooleanVar(value=self.opts.get("say", True))
        self.openv = ctk.BooleanVar(value=self.opts.get("open", False))
        ctk.CTkSwitch(bar, text="Sesli oku", variable=self.sayv, progress_color="#00897B",
                      command=lambda: self._opt("say", self.sayv.get())).pack(side="left", padx=(6, 4))
        ctk.CTkSwitch(bar, text="Açık gelsin", variable=self.openv, progress_color="#00897B",
                      command=lambda: (self._opt("open", self.openv.get()), self.next(fresh=True))).pack(side="left", padx=4)
        chips = ctk.CTkFrame(self.frame, fg_color="transparent"); chips.pack(fill="x", padx=14, pady=(6, 0))
        self.chip_btns = {}
        for c in [ALL, MINE, "Fiiller", "Zamirler", "Edat ve bağlaçlar", "Sıfatlar", "Zarflar", "Soru kelimeleri",
                  "Selamlaşma ve kalıplar"]:
            label = {"Edat ve bağlaçlar": "Edat/Bağlaç", "Selamlaşma ve kalıplar": "Kalıplar", ALL: "Hepsi",
                     "Soru kelimeleri": "Soru"}.get(c, c)
            b = ctk.CTkButton(chips, text=label, height=28, width=10, corner_radius=14, font=("Segoe UI", 12, "bold"),
                              fg_color="#2A2F45", hover_color="#3A4060",
                              command=lambda c=c: self.set_cat(c))
            b.pack(side="left", padx=3)
            self.chip_btns[c] = b
        self.stat = ctk.CTkLabel(self.frame, text="", font=("Segoe UI", 12), text_color="#9AA3B5")
        self.stat.pack(fill="x", padx=16)

        self.cv = tk.Canvas(self.frame, bg=BG, highlightthickness=0, bd=0)
        self.cv.pack(fill="both", expand=True, padx=6, pady=(2, 8))
        self.cv.bind("<Configure>", lambda e: self.render())

        self.cur, self.back, self.anim = None, False, None
        c0 = self.opts.get("cat", ALL)
        for k, b in self.chip_btns.items():
            b.configure(fg_color=CAT_COLOR.get(k, "#3949AB") if k == c0 else "#2A2F45",
                        text_color="#101218" if k == c0 else "#ECEFF4")
        self.hist, self.hpos = [], -1
        self.test_opts, self.test_done = [], None
        self.bound = False

    def set_cat(self, c):
        self.cat.set(c)
        self._opt("cat", c)
        for k, b in getattr(self, "chip_btns", {}).items():
            b.configure(fg_color=CAT_COLOR.get(k, "#3949AB") if k == c else "#2A2F45",
                        text_color="#101218" if k == c else "#ECEFF4")
        self.hist, self.hpos = [], -1
        self.next(fresh=True)

    def _opt(self, k, v):
        self.opts[k] = v
        self.store.save()

    # ------------------------------------------------------------ görünür/gizli
    def show(self):
        self.frame.pack(fill="both", expand=True, padx=8, pady=6)
        if not self.bound:
            a = self.app
            a.bind("<space>", lambda e: self._key("flip"))
            for k, q in (("1", 0), ("2", 1), ("3", 2)):
                a.bind(k, lambda e, q=q: self._key(q))
            a.bind("<Right>", lambda e: self._key("next"))
            a.bind("<Left>", lambda e: self._key("prev"))
            self.bound = True
        self.next(fresh=True)

    def hide(self):
        self.frame.pack_forget()

    def _key(self, k):
        if not self.frame.winfo_ismapped() or isinstance(self.app.focus_get(), tk.Entry):
            return
        if k == "flip": self.flip()
        elif k == "next": self.next()
        elif k == "prev": self.prev()
        elif self.back: self.answer(k)

    # ------------------------------------------------------------ havuz
    def mine(self):
        d = self.store.d
        out = [{"cat": "Kartlarım", "he": c["he"], "rm": c.get("rm", ""), "tr": c.get("tr", ""), "root": c.get("root", ""),
                "note": c.get("note", "")} for c in d["cards"].values()]
        return out + [dict(w, cat=w.get("cat", "Kartlarım")) for w in d.get("words", [])]

    def pool(self):
        c = self.cat.get()
        if c == MINE:
            return self.mine()
        if c == ALL:
            seen, out = set(), []
            for w in self.mine() + WORDS:
                if w["he"] not in seen:
                    seen.add(w["he"]); out.append(w)
            return out
        return [w for w in WORDS if w["cat"] == c]

    def _pick(self):
        """Sıradaki kart: önce vadesi gelen tekrarlar, sonra yeni kelimeler (sırayla), sonra serbest tekrar.
        Şu anki ve son görülen kartlar tekrar seçilmez -> ▶ her zaman yeni karta geçer."""
        d = self.store.d
        pool, srs, now = self.pool(), d["srs"], time.time()
        if not pool:
            return None
        recent = {w["he"] for w in self.hist[-min(len(pool) - 1, 12):]} if len(pool) > 1 else set()
        fresh = [w for w in pool if w["he"] not in recent] or [w for w in pool if not self.cur or w["he"] != self.cur["he"]] or pool
        due = sorted([w for w in fresh if w["he"] in srs and srs[w["he"]]["due"] <= now], key=lambda w: srs[w["he"]]["due"])
        if due:
            return due[0]
        new = [w for w in fresh if w["he"] not in srs]
        if new and d["new_today"].get(today(), 0) < DAILY_NEW:
            if self.cat.get() == ALL:
                return random.choice(new[:40])
            # kategori sırasında, şu anki kelimeden sonraki ilk yeni kelime
            if self.cur and self.cur in pool:
                i = pool.index(self.cur)
                after = [w for w in pool[i + 1:] + pool[:i] if w in new]
                if after:
                    return after[0]
            return new[0]
        return random.choice(fresh)

    def _set(self, w):
        self.cur = w
        self.back = bool(self.openv.get())
        self.test_opts, self.test_done = [], None
        if w and self.mode.get() == "Test":
            same = [x for x in WORDS if x["he"] != w["he"] and x.get("cat") == w.get("cat")]
            others = same if len(same) >= 3 else [x for x in WORDS if x["he"] != w["he"]]
            self.test_opts = random.sample(others, 3) + [w]
            random.shuffle(self.test_opts)
            self.back = False
        self.render()
        if w and self.sayv.get() and (self.mode.get() in ("Tanı", "Dinle", "Test") or self.back):
            self.learner.say(w["he"])
        self._stats()

    def next(self, fresh=False):
        if not fresh and self.hpos < len(self.hist) - 1:
            self.hpos += 1
            return self._set(self.hist[self.hpos])
        w = self._pick()
        if w:
            self.hist = self.hist[: self.hpos + 1] + [w]
            self.hpos = len(self.hist) - 1
        self._set(w)

    def prev(self):
        if self.hpos > 0:
            self.hpos -= 1
            self._set(self.hist[self.hpos])

    # ------------------------------------------------------------ cevap
    def answer(self, q):
        w = self.cur
        if not w: return
        d = self.store.d
        st = d["srs"].get(w["he"])
        if st is None:
            st = d["srs"][w["he"]] = {"box": 0, "due": 0, "seen": 0, "ok": 0}
            d["new_today"][today()] = d["new_today"].get(today(), 0) + 1
        st["seen"] += 1
        if q == 0: st["box"] = 0
        elif q == 1: st["box"] = max(1, st["box"])
        else: st["box"] = min(6, st["box"] + 1); st["ok"] += 1
        st["due"] = time.time() + INTERVALS[st["box"]] * (0.6 if q == 1 else 1)
        d["stats"][today()] = d["stats"].get(today(), 0) + 1
        self.store.save()
        self.next(fresh=True)

    def toggle_mine(self):
        w = self.cur
        if not w: return
        cards = self.store.d["cards"]
        if w["he"] in cards: cards.pop(w["he"])
        else:
            cards[w["he"]] = {"he": w["he"], "rm": w.get("rm", ""), "tr": w.get("tr", ""), "root": w.get("root", ""),
                              "note": w.get("note", ""), "box": 1}
        self.store.save(); self.tab._update_cards_btn(); self.render()

    def _stats(self):
        d = self.store.d
        srs = d["srs"]
        mastered = sum(1 for s in srs.values() if s["box"] >= 4)
        streak, day = 0, datetime.date.today()
        while d["stats"].get(day.isoformat(), 0) > 0:
            streak += 1; day -= datetime.timedelta(days=1)
        pool = self.pool()
        seen = sum(1 for w in pool if w["he"] in srs)
        due = sum(1 for w in pool if w["he"] in srs and srs[w["he"]]["due"] <= time.time())
        self.stat.configure(text=f"{self.cat.get()}: {len(pool)} kelime · görülen {seen} · tekrar bekleyen {due}   |   "
                                 f"bugün {d['stats'].get(today(), 0)} tekrar · yeni {d['new_today'].get(today(), 0)}/{DAILY_NEW}"
                                 f" · ustalaşılan {mastered} · 🔥 {streak} gün")

    # ------------------------------------------------------------ çevirme
    def flip(self):
        if not self.cur or self.anim or self.mode.get() == "Test":
            return
        steps = [1.0, 0.75, 0.45, 0.15]
        def run(k=0, phase=0):
            if phase == 0 and k < len(steps):
                self.render(scale=steps[k]); self.anim = self.cv.after(15, lambda: run(k + 1, 0)); return
            if phase == 0:
                self.back = not self.back
                if self.back:
                    self.learner.say(self.cur["he"])      # karta tıklayınca: çevir + sesli oku + sonucu göster
                return run(len(steps) - 1, 1)
            if k >= 0:
                self.render(scale=steps[k]); self.anim = self.cv.after(15, lambda: run(k - 1, 1)); return
            self.anim = None; self.render()
        run()

    # ------------------------------------------------------------ yardımcılar
    def _rrect(self, x0, y0, x1, y1, r, **kw):
        pts = [x0 + r, y0, x1 - r, y0, x1, y0, x1, y0 + r, x1, y1 - r, x1, y1, x1 - r, y1,
               x0 + r, y1, x0, y1, x0, y1 - r, x0, y0 + r, x0, y0]
        return self.cv.create_polygon(pts, smooth=True, **kw)

    def _btn(self, x, y, w, h, text, fill, cmd, font, tag, fg="#ECEFF4"):
        cv = self.cv
        self._rrect(x, y, x + w, y + h, h // 2, fill=fill, outline=blend("#FFFFFF", fill, 0.18), tags=(tag, "btn"))
        cv.create_text(x + w / 2, y + h / 2, text=text, font=font, fill=fg, tags=(tag, "btn"))
        cv.tag_bind(tag, "<Button-1>", lambda e: cmd())
        cv.tag_bind(tag, "<Enter>", lambda e: cv.configure(cursor="hand2"))
        cv.tag_bind(tag, "<Leave>", lambda e: cv.configure(cursor=""))

    def _example(self, he):
        core = he.replace("-", "")
        for u, tr, h, n in READY:
            for t in (re.sub(r"[^א-ת']", "", x) for x in h.split()):
                if t == core or (len(core) >= 3 and t.endswith(core) and len(t) - len(core) <= 2):
                    return tr, h
        return None

    def _family(self, w):
        r = w.get("root")
        if not r: return []
        seen, out = {w["he"]}, []
        for x in WORDS:
            if x.get("root") == r and x["he"] not in seen:
                seen.add(x["he"]); out.append(f"{x['he']} ({x['tr'].split(';')[0].split(',')[0]})")
        return out[:5]

    def _image(self, w):
        p = self.learner.image(w.get("tr", ""))
        if not p: return None
        try:
            im = tk.PhotoImage(file=p)
            if self.k < 0.9:
                im = im.subsample(2)
            elif self.k > 1.5:
                im = im.zoom(2)
            self._img = im
            return im
        except Exception:
            return None

    # ------------------------------------------------------------ çizim
    def render(self, scale=1.0):
        cv = self.cv
        cv.delete("all")
        W, H = max(cv.winfo_width(), 600), max(cv.winfo_height(), 380)
        w = self.cur
        if not w:
            cv.create_text(W // 2, H // 2, text="Bu kategoride kelime yok.\nCümlelerde '＋ kart' ya da '＋ Kelime' ile ekleyebilirsin.",
                           font=("Segoe UI", 16), fill="#9AA3B5", justify="center")
            return
        # kart boyutu ekrana göre; tüm yazılar kartla orantılı büyür
        strip = 96 if H > 520 else 0                     # alttaki küçük kartlar şeridi
        cw = int(min(W - 200, 980)); ch = int(min(H - 40 - strip, 600))
        self.k = k = max(0.75, min(1.9, ch / 420))
        F = lambda s, *st: ("Segoe UI", max(8, int(s * k)), *st)
        FS = lambda s: ("Segoe UI Semibold", max(10, int(s * k)))
        cw2 = max(8, int(cw * scale))
        x0, y0 = (W - cw2) // 2, 12
        mode, back = self.mode.get(), self.back
        fill = CARD_B if back else CARD_F
        self._rrect(x0 + 7, y0 + 9, x0 + cw2 + 7, y0 + ch + 9, 26, fill="#0A0B12", outline="")
        self._rrect(x0, y0, x0 + cw2, y0 + ch, 26, fill=fill, outline=blend("#7986CB", fill, 0.45), width=1, tags=("card",))
        if scale < 0.95:
            return
        cx = W // 2
        cat = w.get("cat", "")
        cc = CAT_COLOR.get(cat, "#80CBC4")
        # üst satır: kategori · seviye · ses · kartlarım
        cv.create_text(x0 + 24, y0 + 22, text=cat.replace("i", "İ").upper(), font=F(10, "bold"), fill=cc, anchor="w", tags=("card",))
        box = self.store.d["srs"].get(w["he"], {}).get("box")
        dots = "YENİ" if box is None else "seviye " + "".join("●" if i < box else "○" for i in range(6))
        cv.create_text(x0 + 24, y0 + 22 + int(18 * k), text=dots, font=F(9), fill="#FFB74D" if box is None else "#7E87B0",
                       anchor="w", tags=("card",))
        bh = int(30 * k)
        self._btn(x0 + cw - int(52 * k) - 16, y0 + 12, int(52 * k), bh, "🔊", "#2A3050",
                  lambda: self.learner.say(w["he"]), F(13), "say")
        inmine = w["he"] in self.store.d["cards"]
        self._btn(x0 + cw - int(52 * k) - 24 - int(150 * k), y0 + 12, int(150 * k), bh,
                  "★ Kartlarımda" if inmine else "☆ Kartlarıma ekle", "#3A3420" if inmine else "#2A3050",
                  self.toggle_mine, F(10), "mine", fg="#FFD54F" if inmine else "#C5CAE9")
        # yan oklar
        self._btn(x0 - int(70 * k), y0 + ch // 2 - int(28 * k), int(54 * k), int(56 * k), "◀", "#22263A", self.prev, F(16), "prev")
        self._btn(x0 + cw + int(16 * k), y0 + ch // 2 - int(28 * k), int(54 * k), int(56 * k), "▶", "#22263A", self.next, F(16), "next")
        cv.tag_bind("card", "<Button-1>", lambda e: self.flip())
        if strip:
            self._strip(W, y0 + ch + 22, w)
        img = self._image(w)
        top = y0 + int(70 * k)

        if mode == "Test":
            cv.create_text(cx, top + int(60 * k), text=w["he"], font=FS(60), fill="#F5F7FA", tags=("card",))
            ow, oh = (cw - 100) // 2, int(64 * k)
            for i, o in enumerate(self.test_opts):
                ox = x0 + 40 + (i % 2) * (ow + 20); oy = top + int(150 * k) + (i // 2) * (oh + 18)
                col = "#2A3050"
                if self.test_done is not None:
                    if o is w: col = "#2E6B45"
                    elif i == self.test_done: col = "#6D2E3A"
                self._btn(ox, oy, ow, oh, o["tr"].split(";")[0], col, lambda i=i: self._pick_opt(i), F(15, "bold"), f"opt{i}")
            if self.test_done is not None:
                cv.create_text(cx, y0 + ch - int(30 * k), text=f"[{w.get('rm', '')}]   {w.get('note', '')}",
                               font=F(13), fill="#9FA8DA", tags=("card",))
            return

        if not back:
            if mode == "Tanı":
                cv.create_text(cx, y0 + ch // 2, text=w["he"], font=FS(78), fill="#F5F7FA", tags=("card",))
            elif mode == "Hatırla":
                if img:
                    cv.create_image(cx, y0 + ch // 2 - int(70 * k), image=img, tags=("card",))
                cv.create_text(cx, y0 + ch // 2 + (int(40 * k) if img else 0), text=w["tr"], font=F(36, "bold"),
                               fill="#FFD54F", width=cw - 80, justify="center", tags=("card",))
            else:
                self._btn(cx - int(70 * k), y0 + ch // 2 - int(70 * k), int(140 * k), int(140 * k), "🔊", "#2A3050",
                          lambda: self.learner.say(w["he"]), ("Segoe UI Emoji", int(48 * k)), "ear", fg="#FFE082")
            cv.create_text(cx, y0 + ch - int(26 * k), text="karta tıkla → çevir, sesli oku, sonucu gör   (Boşluk)",
                           font=F(11), fill="#6B7390", tags=("card",))
        else:
            # arka yüz: kelime (sağda, büyük) — okunuş + anlam (solda) — dilbilgisi, kök ailesi, örnek
            cv.create_text(x0 + cw - 40, top, text=w["he"], font=FS(58), fill="#F5F7FA", anchor="ne", tags=("card", "he"))
            tx = x0 + 40
            if img:
                self._rrect(tx - 6, top - 4, tx + int(100 * k), top + int(100 * k), 16, fill="#26384A", outline="", tags=("card",))
                cv.create_image(tx + int(47 * k), top + int(48 * k), image=img, tags=("card",))
                tx += int(118 * k)
            cv.create_text(tx, top, text=w.get("rm", ""), font=F(20, "italic"), fill="#9FA8DA", anchor="nw", tags=("card",))
            t = cv.create_text(tx, top + int(36 * k), text=w.get("tr", ""), font=F(26, "bold"), fill="#FFD54F",
                               anchor="nw", width=cw - (tx - x0) - int(300 * k), tags=("card",))
            y = max(cv.bbox(t)[3], top + int(110 * k)) + int(14 * k)
            info = []
            if w.get("note"): info.append(("not", w["note"], "#E0E0E0"))
            if w.get("root"):
                from study import root_text
                info.append(("kök", root_text(w["root"]), "#80CBC4"))
            fam = self._family(w)
            if fam: info.append(("aynı kökten", "   ·   ".join(fam), "#B0BEC5"))
            for lab, val, col in info:
                cv.create_text(x0 + 40, y, text=lab, font=F(10, "bold"), fill="#6B7390", anchor="nw", tags=("card",))
                t = cv.create_text(x0 + 40 + int(110 * k), y, text=val, font=F(13), fill=col, anchor="nw",
                                   width=cw - int(190 * k), tags=("card",))
                y = cv.bbox(t)[3] + int(8 * k)
            ex = self._example(w["he"])
            if ex and y < y0 + ch - int(120 * k):
                self._rrect(x0 + 30, y + 4, x0 + cw - 30, y + int(78 * k), 14, fill=blend("#000000", fill, 0.2),
                            outline="", tags=("ex",))
                cv.create_text(x0 + cw - 46, y + int(14 * k), text=ex[1], font=F(17), fill="#E8EAF6", anchor="ne", tags=("ex",))
                cv.create_text(x0 + 46, y + int(46 * k), text=ex[0], font=F(12, "italic"), fill="#B0BEC5", anchor="nw", tags=("ex",))
                cv.create_text(x0 + 46, y + int(14 * k), text="▶ örnek", font=F(9, "bold"), fill="#7E87B0", anchor="nw", tags=("ex",))
                cv.tag_bind("ex", "<Button-1>", lambda e, h=ex[1]: self.learner.say(h))
            # cevap düğmeleri kartın altında, ortada
            bw, bh2, gap = int(170 * k), int(44 * k), int(14 * k)
            bx = cx - (3 * bw + 2 * gap) // 2; by = y0 + ch - bh2 - int(18 * k)
            self._btn(bx, by, bw, bh2, "✗ Bilemedim  1", "#6D2E3A", lambda: self.answer(0), F(13, "bold"), "a0")
            self._btn(bx + bw + gap, by, bw, bh2, "~ Zor  2", "#6B5A2A", lambda: self.answer(1), F(13, "bold"), "a1")
            self._btn(bx + 2 * (bw + gap), by, bw, bh2, "✓ Bildim  3", "#2E6B45", lambda: self.answer(2), F(13, "bold"), "a2")

    def _strip(self, W, y, w):
        """Alttaki küçük kartlar: aynı kategoriden sıradaki kelimeler. Tıkla -> büyük kartta aç."""
        cv = self.cv
        pool = self.pool()
        if len(pool) < 2:
            return
        i = pool.index(w) if w in pool else 0
        items = [pool[(i + k) % len(pool)] for k in range(-3, 6) if len(pool) > 1][:9]
        mw, mh, gap = 138, 70, 10
        n = min(len(items), max(3, (W - 40) // (mw + gap)))
        items = items[:n]
        x = (W - (n * mw + (n - 1) * gap)) // 2
        srs = self.store.d["srs"]
        for k, it in enumerate(items):
            cur = it is w
            fill = "#2E3560" if cur else "#1E2238"
            tag = f"mini{k}"
            self._rrect(x, y, x + mw, y + mh, 12, fill=fill, outline=CAT_COLOR.get(it.get("cat"), "#5C6BC0") if cur else "#2F3550",
                        width=2 if cur else 1, tags=(tag,))
            cv.create_text(x + mw / 2, y + 22, text=it["he"], font=("Segoe UI Semibold", 17), fill="#F5F7FA", tags=(tag,))
            cv.create_text(x + mw / 2, y + 50, text=it["tr"].split(";")[0][:18], font=("Segoe UI", 10), fill="#FFD54F",
                           tags=(tag,))
            st = srs.get(it["he"])
            if st:
                cv.create_text(x + mw - 8, y + 8, text="●" * min(3, 1 + st["box"] // 2), font=("Segoe UI", 7),
                               fill="#81C784", anchor="ne", tags=(tag,))
            cv.tag_bind(tag, "<Button-1>", lambda e, it=it: self._goto(it))
            cv.tag_bind(tag, "<Enter>", lambda e: cv.configure(cursor="hand2"))
            cv.tag_bind(tag, "<Leave>", lambda e: cv.configure(cursor=""))
            x += mw + gap

    def _goto(self, it):
        self.hist = self.hist[: self.hpos + 1] + [it]
        self.hpos = len(self.hist) - 1
        self._set(it)

    def _pick_opt(self, i):
        if self.test_done is not None:
            return
        self.test_done = i
        ok = self.test_opts[i] is self.cur
        self.render()
        self.learner.say(self.cur["he"])
        self.cv.after(1200 if ok else 2200, lambda: self.answer(2 if ok else 0))
