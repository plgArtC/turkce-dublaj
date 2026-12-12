# -*- coding: utf-8 -*-
"""
Kelime Kartları — öğrenme bilimine göre tasarlandı
 * Aralıklı tekrar (Leitner/SM-2 benzeri): bildiğin kelime giderek daha seyrek, zorlandığın sık gelir.
   Kutu aralıkları: hemen · 1 gün · 3 gün · 7 gün · 16 gün · 35 gün.
 * Aktif hatırlama (testing effect): önce sor, sonra göster.
 * Çift yönlü çalışma: İbranice→Türkçe (Tanı) ve Türkçe→İbranice (Hatırla). Hatırlamak tanımaktan zordur, kalıcıdır.
 * Dinleme: sadece ses (Dinle) — kulak eğitimi.
 * Hızlı test: 4 şıklı (Test).
 * Bağlam: kelimenin geçtiği hazır cümle + aynı kökten kelimeler (kök ailesi) -> anlamlı bağlantı, kalıcılık.
 * Günlük hedef, seri (streak), ilerleme çubuğu -> motivasyon.
Kısayollar: Boşluk = çevir · 1 = Bilemedim · 2 = Zor · 3 = Bildim · → = sonraki
"""
import time, random, datetime, re, threading
import tkinter as tk
import customtkinter as ctk
from kelimeler300 import WORDS
from hazir_cumleler import READY

BG = "#141622"
CARD_F = "#1E2240"
CARD_B = "#1F2A33"
INTERVALS = [0, 60, 86400, 3 * 86400, 7 * 86400, 16 * 86400, 35 * 86400]   # kutu 0..6 (sn)
DAILY_NEW = 15

def blend(c1, c2, a):
    c1 = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    c2 = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(x * a + y * (1 - a)) for x, y in zip(c1, c2))

def today():
    return datetime.date.today().isoformat()

class CardStudy:
    def __init__(self, parent, tab):
        self.tab = tab
        self.app = tab.app
        self.learner = tab.learner
        self.store = tab.store
        d = self.store.d
        d.setdefault("srs", {}); d.setdefault("stats", {}); d.setdefault("new_today", {})
        self.frame = ctk.CTkFrame(parent, corner_radius=16, fg_color=BG)

        bar = ctk.CTkFrame(self.frame, fg_color="transparent"); bar.pack(fill="x", padx=14, pady=(12, 4))
        self.deck = ctk.CTkSegmentedButton(bar, values=["Kartlarım", "Temel 338", "Hepsi"],
                                           selected_color="#3949AB", command=lambda v: self.next())
        self.deck.set("Temel 338" if not d["cards"] else "Kartlarım"); self.deck.pack(side="left")
        self.mode = ctk.CTkSegmentedButton(bar, values=["Tanı", "Hatırla", "Dinle", "Test"],
                                           selected_color="#00897B", command=lambda v: self.render())
        self.mode.set("Tanı"); self.mode.pack(side="left", padx=12)
        self.stat = ctk.CTkLabel(bar, text="", font=("Segoe UI", 12), text_color="#9AA3B5")
        self.stat.pack(side="right")

        self.cv = tk.Canvas(self.frame, bg=BG, highlightthickness=0, bd=0)
        self.cv.pack(fill="both", expand=True, padx=8, pady=4)
        self.cv.bind("<Configure>", lambda e: self.render())

        bb = ctk.CTkFrame(self.frame, fg_color="transparent"); bb.pack(pady=(4, 14))
        self.btn_flip = ctk.CTkButton(bb, text="Çevir  (Boşluk)", width=170, height=42, corner_radius=21,
                                      fg_color="#3949AB", hover_color="#303F9F", font=("Segoe UI", 14, "bold"),
                                      command=self.flip)
        self.btn_bad = ctk.CTkButton(bb, text="✗ Bilemedim  (1)", width=160, height=42, corner_radius=21,
                                     fg_color="#6D2E3A", hover_color="#8A3A49", command=lambda: self.answer(0))
        self.btn_hard = ctk.CTkButton(bb, text="~ Zor  (2)", width=120, height=42, corner_radius=21,
                                      fg_color="#6B5A2A", hover_color="#857038", command=lambda: self.answer(1))
        self.btn_ok = ctk.CTkButton(bb, text="✓ Bildim  (3)", width=150, height=42, corner_radius=21,
                                    fg_color="#2E6B45", hover_color="#3A8657", command=lambda: self.answer(2))
        self.btn_say = ctk.CTkButton(bb, text="🔊", width=46, height=42, corner_radius=21, fg_color="#2A2F45",
                                     hover_color="#3A4060", command=lambda: self.cur and self.learner.say(self.cur["he"]))
        self.btn_add = ctk.CTkButton(bb, text="★ Kartlarıma ekle", width=150, height=42, corner_radius=21,
                                     fg_color="#2A2F45", hover_color="#3A4060", command=self.toggle_mine)
        for b in (self.btn_say, self.btn_flip, self.btn_bad, self.btn_hard, self.btn_ok, self.btn_add):
            b.pack(side="left", padx=5)

        self.cur, self.back, self.anim = None, False, None
        self.test_opts, self.test_done = [], None
        self.bound = False

    # ------------------------------------------------------------ görünür/gizli
    def show(self):
        self.frame.pack(fill="both", expand=True, padx=8, pady=6)
        if not self.bound:
            top = self.app
            top.bind("<space>", lambda e: self._key("flip"))
            top.bind("1", lambda e: self._key(0)); top.bind("2", lambda e: self._key(1)); top.bind("3", lambda e: self._key(2))
            top.bind("<Right>", lambda e: self._key("next"))
            self.bound = True
        self.next()

    def hide(self):
        self.frame.pack_forget()

    def _key(self, k):
        if not self.frame.winfo_ismapped() or isinstance(self.app.focus_get(), (tk.Entry,)):
            return
        if k == "flip": self.flip()
        elif k == "next": self.next()
        elif self.back: self.answer(k)

    # ------------------------------------------------------------ kelime havuzu
    def pool(self):
        d = self.store.d
        deck = self.deck.get()
        mine = [{"he": c["he"], "rm": c.get("rm", ""), "tr": c.get("tr", ""), "root": c.get("root", "")}
                for c in d["cards"].values()] + d.get("words", [])
        if deck == "Kartlarım":
            return mine
        if deck == "Temel 338":
            return WORDS
        seen, out = set(), []
        for w in mine + WORDS:
            if w["he"] not in seen:
                seen.add(w["he"]); out.append(w)
        return out

    def next(self):
        d = self.store.d
        pool = self.pool()
        now = time.time()
        srs = d["srs"]
        due = [w for w in pool if w["he"] in srs and srs[w["he"]]["due"] <= now]
        due.sort(key=lambda w: srs[w["he"]]["due"])
        new_today = d["new_today"].get(today(), 0)
        if due:
            w = due[0]
        else:
            new = [w for w in pool if w["he"] not in srs]
            if new and new_today < DAILY_NEW:
                w = new[0]                      # sıklık sırasıyla (en önemli önce)
            elif pool:
                w = random.choice(pool)        # bugünlük hedef bitti: serbest tekrar
                self.free = True
            else:
                w = None
        if w is not None and len(pool) > 1 and self.cur and w["he"] == self.cur["he"]:
            others = [x for x in (due[1:] or pool) if x["he"] != w["he"]]
            if others: w = others[0] if due[1:] else random.choice(others)
        self.cur, self.back = w, False
        self.test_opts, self.test_done = [], None
        if w and self.mode.get() == "Test":
            others = [x for x in WORDS if x["he"] != w["he"] and x.get("tr")]
            self.test_opts = random.sample(others, 3) + [w]
            random.shuffle(self.test_opts)
        self.render()
        if w and self.mode.get() in ("Tanı", "Dinle", "Test"):
            self.learner.say(w["he"])
        self._stats()

    # ------------------------------------------------------------ cevap
    def answer(self, q):
        w = self.cur
        if not w: return
        d = self.store.d
        srs = d["srs"]
        st = srs.get(w["he"])
        if st is None:
            st = srs[w["he"]] = {"box": 0, "due": 0, "seen": 0, "ok": 0}
            d["new_today"][today()] = d["new_today"].get(today(), 0) + 1
        st["seen"] += 1
        if q == 0:
            st["box"] = 0
        elif q == 1:
            st["box"] = max(1, st["box"])
        else:
            st["box"] = min(6, st["box"] + 1); st["ok"] += 1
        st["due"] = time.time() + INTERVALS[st["box"]] * (0.6 if q == 1 else 1)
        d["stats"][today()] = d["stats"].get(today(), 0) + 1
        self.store.save()
        self.next()

    def toggle_mine(self):
        w = self.cur
        if not w: return
        cards = self.store.d["cards"]
        if w["he"] in cards: cards.pop(w["he"])
        else: cards[w["he"]] = {"he": w["he"], "rm": w.get("rm", ""), "tr": w.get("tr", ""), "root": w.get("root", ""), "box": 1}
        self.store.save(); self.tab._update_cards_btn(); self.render()

    def _stats(self):
        d = self.store.d
        srs = d["srs"]
        n_today = d["stats"].get(today(), 0)
        mastered = sum(1 for s in srs.values() if s["box"] >= 4)
        streak, day = 0, datetime.date.today()
        while d["stats"].get(day.isoformat(), 0) > 0:
            streak += 1; day -= datetime.timedelta(days=1)
        due = sum(1 for s in srs.values() if s["due"] <= time.time())
        self.stat.configure(text=f"Bugün {n_today} tekrar  ·  bekleyen {due}  ·  yeni {d['new_today'].get(today(), 0)}/{DAILY_NEW}"
                                 f"  ·  ustalaşılan {mastered}  ·  🔥 seri {streak} gün")
        self.btn_add.configure(text="★ Kartlarımda" if self.cur and self.cur["he"] in d["cards"] else "☆ Kartlarıma ekle")

    # ------------------------------------------------------------ çevirme animasyonu
    def flip(self):
        if not self.cur or self.anim or self.mode.get() == "Test":
            return
        steps = [1.0, 0.8, 0.55, 0.3, 0.08]
        def run(k=0, phase=0):
            if phase == 0:
                if k < len(steps):
                    self.render(scale=steps[k]); self.anim = self.cv.after(16, lambda: run(k + 1, 0))
                else:
                    self.back = not self.back
                    if self.back and self.mode.get() == "Hatırla":
                        self.learner.say(self.cur["he"])
                    run(len(steps) - 1, 1)
            else:
                if k >= 0:
                    self.render(scale=steps[k]); self.anim = self.cv.after(16, lambda: run(k - 1, 1))
                else:
                    self.anim = None; self.render()
        run()

    # ------------------------------------------------------------ yardımcılar
    def _rrect(self, x0, y0, x1, y1, r, **kw):
        pts = [x0 + r, y0, x1 - r, y0, x1, y0, x1, y0 + r, x1, y1 - r, x1, y1, x1 - r, y1,
               x0 + r, y1, x0, y1, x0, y1 - r, x0, y0 + r, x0, y0]
        return self.cv.create_polygon(pts, smooth=True, **kw)

    def _example(self, he):
        for u, tr, h, n in READY:
            toks = [re.sub(r"[^א-ת']", "", t) for t in h.split()]
            for t in toks:
                if t == he or (len(he) >= 3 and t.endswith(he) and len(t) - len(he) <= 2):
                    return tr, h
        return None

    def _family(self, w):
        r = w.get("root")
        if not r: return []
        try:
            from sozluk import LEX
        except Exception:
            LEX = {}
        out = []
        for x in WORDS:
            if x.get("root") == r and x["he"] != w["he"]:
                out.append(f"{x['he']} ({x['tr'].split(',')[0]})")
        for k, v in LEX.items():
            if v.get("root") == r and k != w["he"] and len(out) < 6 and not any(o.startswith(k + " ") for o in out):
                out.append(f"{k} ({v['tr'].split(';')[0].split(',')[0]})")
        return out[:5]

    def _image(self, w):
        p = self.learner.image(w.get("tr", ""))
        if not p: return None
        try:
            im = tk.PhotoImage(file=p)
            self._img = im
            return im
        except Exception:
            return None

    # ------------------------------------------------------------ çizim
    def render(self, scale=1.0):
        cv = self.cv
        cv.delete("all")
        W, H = max(cv.winfo_width(), 600), max(cv.winfo_height(), 360)
        w = self.cur
        # ilerleme çubuğu (günlük hedef: 30 tekrar)
        n_today = self.store.d["stats"].get(today(), 0)
        goal = 30
        pw = min(520, W - 80); px = (W - pw) // 2
        self._rrect(px, 14, px + pw, 22, 4, fill="#252A40", outline="")
        if n_today:
            self._rrect(px, 14, px + max(10, int(pw * min(1, n_today / goal))), 22, 4, fill="#26A69A", outline="")
        cv.create_text(W // 2, 34, text=f"günlük hedef {min(n_today, goal)}/{goal}", font=("Segoe UI", 10), fill="#6B7390", anchor="n")
        if not w:
            cv.create_text(W // 2, H // 2, text="Bu destede kelime yok.\nCümlelerde '＋ kart' ile ya da '＋ Kelime' ile ekle.",
                           font=("Segoe UI", 16), fill="#9AA3B5", justify="center")
            return
        cw, ch = min(700, W - 80), min(430, H - 80)
        cw2 = max(6, int(cw * scale))
        x0, y0 = (W - cw2) // 2, 56
        mode = self.mode.get()
        back = self.back
        fill = CARD_B if back else CARD_F
        # gölge + kart
        self._rrect(x0 + 6, y0 + 8, x0 + cw2 + 6, y0 + ch + 8, 22, fill="#0B0C14", outline="")
        self._rrect(x0, y0, x0 + cw2, y0 + ch, 22, fill=fill, outline=blend("#7986CB", fill, 0.5), width=1)
        if scale < 0.95:
            return
        cx = W // 2
        box = self.store.d["srs"].get(w["he"], {}).get("box", None)
        dots = "".join("●" if box is not None and i < box else "○" for i in range(6))
        cv.create_text(x0 + 22, y0 + 18, text=("YENİ KELİME" if box is None else f"seviye {dots}"),
                       font=("Segoe UI", 10, "bold"), fill="#7E87B0" if box is not None else "#FFB74D", anchor="nw")
        cv.create_text(x0 + cw - 22, y0 + 18, text={"Tanı": "İbranice → Türkçe", "Hatırla": "Türkçe → İbranice",
                                                     "Dinle": "Dinle ve anla", "Test": "Doğru anlamı seç"}[mode],
                       font=("Segoe UI", 10), fill="#7E87B0", anchor="ne")
        img = self._image(w)

        if mode == "Test":
            cv.create_text(cx, y0 + 100, text=w["he"], font=("Segoe UI Semibold", 54), fill="#F5F7FA")
            ow, oh = (cw - 80) // 2, 54
            for k, o in enumerate(self.test_opts):
                ox = x0 + 30 + (k % 2) * (ow + 20); oy = y0 + 190 + (k // 2) * (oh + 16)
                col = "#2A3050"
                if self.test_done is not None:
                    if o is w: col = "#2E6B45"
                    elif k == self.test_done: col = "#6D2E3A"
                tag = f"opt{k}"
                self._rrect(ox, oy, ox + ow, oy + oh, 14, fill=col, outline="#4A5280", tags=(tag,))
                cv.create_text(ox + ow // 2, oy + oh // 2, text=o["tr"].split(";")[0], font=("Segoe UI", 15, "bold"),
                               fill="#ECEFF4", tags=(tag,), width=ow - 16)
                cv.tag_bind(tag, "<Button-1>", lambda e, k=k: self._pick(k))
            if self.test_done is not None:
                cv.create_text(cx, y0 + ch - 28, text=f"[{w.get('rm', '')}]   kök {w.get('root') or '—'}",
                               font=("Segoe UI", 13), fill="#9FA8DA")
            return

        front = not back
        if front:
            if mode == "Tanı":
                cv.create_text(cx, y0 + ch // 2 - 10, text=w["he"], font=("Segoe UI Semibold", 72), fill="#F5F7FA")
                cv.create_text(cx, y0 + ch - 40, text="anlamını hatırla, sonra çevir", font=("Segoe UI", 12), fill="#6B7390")
            elif mode == "Hatırla":
                if img:
                    cv.create_image(cx, y0 + 110, image=img)
                cv.create_text(cx, y0 + (200 if img else ch // 2 - 10), text=w["tr"], font=("Segoe UI", 34, "bold"),
                               fill="#FFD54F", width=cw - 60, justify="center")
                cv.create_text(cx, y0 + ch - 40, text="İbranicesini aklından söyle, sonra çevir", font=("Segoe UI", 12), fill="#6B7390")
            else:  # Dinle
                self._rrect(cx - 60, y0 + ch // 2 - 70, cx + 60, y0 + ch // 2 + 50, 60, fill="#2A3050", outline="#5C6BC0", tags=("ear",))
                cv.create_text(cx, y0 + ch // 2 - 10, text="🔊", font=("Segoe UI Emoji", 46), fill="#FFE082", tags=("ear",))
                cv.tag_bind("ear", "<Button-1>", lambda e: self.learner.say(w["he"]))
                cv.create_text(cx, y0 + ch - 40, text="dinle (tekrar için tıkla) — ne demek?", font=("Segoe UI", 12), fill="#6B7390")
            return

        # ---- arka yüz: her şey, düzenli bloklar halinde
        tx = x0 + 40
        if img:
            self._rrect(x0 + 30, y0 + 48, x0 + 130, y0 + 148, 18, fill="#2B3A48", outline="")
            cv.create_image(x0 + 80, y0 + 98, image=img)
            tx = x0 + 156
        cv.create_text(x0 + cw - 40, y0 + 44, text=w["he"], font=("Segoe UI Semibold", 50), fill="#F5F7FA", anchor="ne",
                       tags=("he",))
        cv.tag_bind("he", "<Enter>", lambda e: self.learner.say(w["he"]))
        cv.create_text(tx, y0 + 52, text=w.get("rm", ""), font=("Segoe UI", 18, "italic"), fill="#9FA8DA", anchor="nw")
        cv.create_text(tx, y0 + 86, text=w.get("tr", ""), font=("Segoe UI", 24, "bold"), fill="#FFD54F", anchor="nw",
                       width=cw - (tx - x0) - 230)
        y = y0 + 168
        g = ""
        try:
            from sozluk import GRAM
            g = GRAM.get(w["he"], "")
        except Exception:
            pass
        if w.get("root") or g:
            from study import root_text
            line = (f"kök  {root_text(w['root'])}" if w.get("root") else "") + ("     ·     " if w.get("root") and g else "") + g
            t = cv.create_text(x0 + 40, y, text=line, font=("Segoe UI", 13), fill="#80CBC4", anchor="nw", width=cw - 80)
            y = cv.bbox(t)[3] + 10
        fam = self._family(w)
        if fam:
            t = cv.create_text(x0 + 40, y, text="aynı kökten:  " + "   ·   ".join(fam), font=("Segoe UI", 12),
                               fill="#B0BEC5", anchor="nw", width=cw - 80)
            y = cv.bbox(t)[3] + 8
        ex = self._example(w["he"])
        if ex:
            self._rrect(x0 + 30, y + 4, x0 + cw - 30, y + 84, 14, fill=blend("#000000", fill, 0.18), outline="", tags=("ex",))
            cv.create_text(x0 + cw - 46, y + 14, text=ex[1], font=("Segoe UI", 17), fill="#E8EAF6", anchor="ne", tags=("ex",))
            cv.create_text(x0 + 46, y + 52, text=ex[0], font=("Segoe UI", 13, "italic"), fill="#B0BEC5", anchor="nw", tags=("ex",))
            cv.create_text(x0 + 46, y + 14, text="▶ örnek", font=("Segoe UI", 10, "bold"), fill="#7E87B0", anchor="nw", tags=("ex",))
            cv.tag_bind("ex", "<Button-1>", lambda e, h=ex[1]: self.learner.say(h))

    def _pick(self, k):
        if self.test_done is not None:
            return
        self.test_done = k
        ok = self.test_opts[k] is self.cur
        self.render()
        self.learner.say(self.cur["he"])
        self.cv.after(1300 if ok else 2200, lambda: self.answer(2 if ok else 0))
