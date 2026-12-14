# -*- coding: utf-8 -*-
"""
Altyazı penceresi + İbranice öğrenme modu.
 - Üstte küçük "Altyazı" düğmesi: altyazıyı gizler/gösterir (düğme hep görünür).
 - Öğrenme modu: Türkçe cümle İbraniceye çevrilir, kelimeler aynı renk ve iplerle eşleştirilir.
   İbranice kelimenin üstüne gelince sesli okunur, anlamı ve okunuşu görünür.
 - Fare altyazının üstündeyken altyazı donar (rahat çalışmak için).
"""
import re, time, threading, asyncio, queue
import tkinter as tk
import numpy as np
import requests
import customtkinter as ctk

def _log(msg):
    try:
        import os
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hata_log.txt"), "a", encoding="utf-8") as f:
            f.write(time.strftime("%H:%M:%S ") + str(msg) + "\n")
    except Exception:
        pass

PALETTE = ["#FF8A80", "#80D8FF", "#B9F6CA", "#FFD180", "#EA80FC", "#A7FFEB",
           "#FFFF8D", "#82B1FF", "#FF80AB", "#CCFF90", "#FFAB91", "#B388FF"]
BG = "#101014"
from dil import LEARN_VOICE_MALE as HE_VOICE, NATIVE, LEARN
SR = 24000

def tr_lower(s):
    return s.replace("I", "ı").replace("İ", "i").lower()

def core(w):
    return re.sub(r"^[^\w֐-׿]+|[^\w֐-׿]+$", "", w)

def _prefix(a, b):
    n = 0
    for x, y in zip(a, b):
        if x != y:
            break
        n += 1
    return n

# ------------------------------------------------------------------ çeviri + eşleştirme
class Learner:
    def __init__(self):
        self.http = requests.Session()
        self.cache = {}
        self.jobs = queue.Queue()
        self.tts_cache = {}
        self.say_q = queue.Queue()
        self.say_token = 0
        self.pre_q = queue.Queue()
        threading.Thread(target=self._worker, daemon=True).start()
        threading.Thread(target=self._pre_worker, daemon=True).start()
        threading.Thread(target=self._say_loop, daemon=True).start()

    def _gtx(self, text, sl, tl, rm=False):
        import ceviri
        if not ceviri.google_busy():
            try:
                return self._gtx1(text, sl, tl, rm)
            except Exception as e:
                if "429" in repr(e):
                    ceviri._cool["gtx"] = time.time() + 90
                _log(f"ÖĞRENME çeviri hata (gtx): {e!r} — yedek deneniyor")
        return ceviri.translate(text, sl, tl), "", ""

    def _gtx1(self, text, sl, tl, rm=False):
        params = {"client": "gtx", "sl": sl, "tl": tl, "dt": ["t", "rm"] if rm else "t", "q": text}
        r = self.http.get("https://translate.googleapis.com/translate_a/single", params=params, timeout=10)
        if r.status_code != 200:
            raise RuntimeError(f"HTTP {r.status_code}")
        j = r.json()
        trans = "".join(p[0] for p in j[0] if p and p[0])
        tgt_rm = src_rm = ""
        for p in j[0]:
            if p and p[0] is None and len(p) >= 3:
                tgt_rm = p[2] or ""
                src_rm = p[3] if len(p) > 3 and p[3] else ""
        return trans, tgt_rm, src_rm

    def dict_lookup(self, word, sl="iw", tl="tr"):
        """Google sözlük modu: tek kelimenin tüm anlamları + kelime türü (ücretsiz)."""
        if not hasattr(self, "_dict"):
            self._dict = {}
        k = (word, sl, tl)
        if k in self._dict:
            return self._dict[k]
        out = {"pos": "", "cands": []}
        try:
            j = self.http.get("https://translate.googleapis.com/translate_a/single",
                              params={"client": "gtx", "sl": sl, "tl": tl, "dt": ["t", "bd"], "q": word},
                              timeout=8).json()
            if len(j) > 1 and isinstance(j[1], list):
                for ent in j[1]:
                    if not ent: continue
                    if not out["pos"] and isinstance(ent[0], str):
                        out["pos"] = ent[0]
                    for t in (ent[1] or []):
                        if isinstance(t, str) and t not in out["cands"]:
                            out["cands"].append(t)
        except Exception:
            pass
        self._dict[k] = out
        return out

    def request(self, tr_text, cb):
        if tr_text in self.cache:
            cb(self.cache[tr_text]); return
        self.jobs.put((tr_text, cb))

    def prefetch(self, tr_text):
        """Cümle daha ekrana gelmeden İbranicesini hazırla (YouTube modunda)."""
        if tr_text and tr_text not in self.cache:
            self.pre_q.put(tr_text)

    def _pre_worker(self):
        while True:
            t = self.pre_q.get()
            if t in self.cache:
                continue
            try:
                self.cache[t] = self.analyze(t)
            except Exception as e:
                _log(f"HATA öğrenme ön-hazırlık: {e!r}")

    def _worker(self):
        while True:
            text, cb = self.jobs.get()
            while not self.jobs.empty():          # sadece en yenisini işle
                text, cb = self.jobs.get()
            try:
                res = self.analyze(text)
                self.cache[text] = res
                cb(res)
            except Exception as e:
                import traceback
                _log("HATA öğrenme analizi: " + traceback.format_exc()[-600:])
                cb({"error": str(e)})

    def analyze(self, tr_text, he=None, deep=False):
        if he:
            he_rm = self._gtx(he, LEARN, NATIVE, rm=True)[2]   # verilen İbranicenin okunuşu
        else:
            he, he_rm, _ = self._gtx(tr_text, NATIVE, LEARN, rm=True)
        he_disp = he.split()
        he_core = [core(w) for w in he_disp]
        rm_words = he_rm.split() if he_rm else []
        if len(rm_words) != len(he_disp):
            rm_words = [""] * len(he_disp)
        # her İbranice kelimenin Türkçe anlamı (tek istekte)
        glosses = [""] * len(he_core)
        idx = [i for i, c in enumerate(he_core) if c]
        if idx:
            try:
                out = self._gtx("\n".join(he_core[i] for i in idx), LEARN, NATIVE)[0].split("\n")
            except Exception:
                out = []
            if len(out) == len(idx):
                for k, i in enumerate(idx):
                    glosses[i] = out[k].strip()
            else:
                for i in idx:
                    try:
                        glosses[i] = self._gtx(he_core[i], LEARN, NATIVE)[0].strip()
                    except Exception:
                        pass
        # elle hazırlanmış sözlükteki kelimeler: okunuş + anlam oradan (daha doğru)
        try:
            from sozluk import LEX
        except Exception:
            LEX = {}
        for i, c in enumerate(he_core):
            e = LEX.get(c)
            if e:
                rm_words[i] = e["rm"]
                glosses[i] = e["tr"]
        # sözlükte olmayan kelimeler için Google sözlük modundan tüm anlam adayları (paralel) -> daha doğru eşleşme
        _cands = {}
        need = [i for i, c in enumerate(he_core) if c and c not in LEX] if deep else []   # altyazıda hız için atla
        if need:
            from concurrent.futures import ThreadPoolExecutor
            with ThreadPoolExecutor(max_workers=6) as ex:
                for i, d in zip(need, ex.map(lambda i: self.dict_lookup(he_core[i]), need)):
                    _cands[i] = d["cands"]
                    if d["cands"] and not glosses[i]:
                        glosses[i] = d["cands"][0]
        tr_disp = tr_text.split()
        tr_norm = [tr_lower(core(w)) for w in tr_disp]
        # eşleştirme: anlamın Türkçe kelimesi cümledeki hangi kelimeyle aynı köke sahip?
        pairs = {}       # he_i -> tr_j
        used = set()
        def score(gt, tw):
            if not gt or not tw:
                return 0
            if gt == tw:
                return 10 + len(gt)
            p = _prefix(gt, tw)
            if p >= 4 or (p >= 3 and min(len(gt), len(tw)) <= 4):
                return p
            return 0
        for reuse in (False, True):
            for i, g in enumerate(glosses):
                if i in pairs or not g:
                    continue
                got = []
                # (adaylardan gelen eşleşmeler en fazla 2 Türkçe kelimeye bağlanır)
                alts = " ".join([re.split(r"[;(]", g)[0]] + _cands.get(i, [])[:6])
                for gt in [tr_lower(core(x)) for x in re.split(r"[\s,/]+", alts) if x and x not in ("…", "-")]:
                    best, bj = 0, None
                    for j, tw in enumerate(tr_norm):
                        if ((j in used) and not reuse) or j in got:
                            continue
                        sc = score(gt, tw)
                        if sc > best:
                            best, bj = sc, j
                    if bj is not None:
                        got.append(bj)
                if got:
                    pairs[i] = got[:3]
                    used.update(got)
        color_of_tr = {}
        for n, i in enumerate(sorted(pairs, key=lambda i: min(pairs[i]))):
            for j in pairs[i]:
                color_of_tr.setdefault(j, PALETTE[n % len(PALETTE)])
        return {"src_tr": tr_text, "tr": tr_disp, "he": he_disp, "he_core": he_core, "rm": rm_words, "gloss": glosses,
                "pairs": pairs, "tcolor": color_of_tr, "he_full": he}

    # ---- dilbilgisi: önce elle hazırlanmış sözlük, yoksa Pealim (ücretsiz İbranice çekim sözlüğü)
    def grammar(self, word):
        if not hasattr(self, "_gram"):
            self._gram = {}
        if word in self._gram:
            return self._gram[word]
        g = ""
        try:
            from sozluk import GRAM
            g = GRAM.get(word, "")
        except Exception:
            pass
        if not g:
            g = self._pealim(word)
        self._gram[word] = g
        return g

    def _pealim(self, word):
        POS = {"verb": "fiil", "noun": "isim", "adjective": "sıfat", "adverb": "zarf", "preposition": "edat",
               "pronoun": "zamir", "conjunction": "bağlaç", "interjection": "ünlem", "numeral": "sayı",
               "particle": "edat", "quantifier": "belirleyici", "participle": "sıfat-fiil"}
        try:
            html = self.http.get("https://www.pealim.com/search/", params={"q": word},
                                 headers={"User-Agent": "Mozilla/5.0"}, timeout=6).text
        except Exception:
            return ""
        for row in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S):
            cells = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", c)).strip()
                     for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
            if len(cells) < 3:
                continue
            pos_cell = next((c for c in cells if any(k in c.lower() for k in POS)), "")
            if not pos_cell:
                continue
            low = pos_cell.lower()
            pos = next(POS[k] for k in POS if k in low)
            extra = []
            for en, tr in (("masculine", "eril"), ("feminine", "dişil"), ("plural", "çoğul")):
                if en in low:
                    extra.append(tr)
            m = re.search(r"(pa'al|pi'el|hif'il|hitpa'el|nif'al|pu'al|huf'al)", low)
            if m:
                extra.insert(0, m.group(1))
            return " · ".join([pos] + extra) + "  (pealim)"
        return ""

    # ---- kelimenin resmi (açık kaynak Twemoji resimleri, Türkçe adlarıyla eşleştirilir)
    def image(self, *words):
        if not hasattr(self, "_imgidx"):
            import json, os
            try:
                d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resim")
                self._imgdir = d
                self._imgidx = json.load(open(os.path.join(d, "dizin.json"), encoding="utf-8"))
            except Exception:
                self._imgidx = {}
        idx = self._imgidx
        for w in words:
            if not w:
                continue
            for part in re.split(r"[;,(]", w)[:1]:
                for tok in [part.strip()] + part.split():
                    t = tr_lower(core(tok))
                    if len(t) < 2:
                        continue
                    for n in range(len(t), 2, -1):        # ek atarak kök ara: kedim -> kedi
                        if t[:n] in idx and (n == len(t) or (n >= 3 and len(t) - n <= 4)):
                            return os.path.join(self._imgdir, idx[t[:n]]) if (os := __import__("os")) else None
        return None

    # ---- kelime kökü (שורש) — Vikisözlük'ten, ücretsiz
    def root(self, word):
        if not hasattr(self, "_roots"):
            self._roots = {}
        if word in self._roots:
            return self._roots[word]
        try:
            from sozluk import LEX
            if word in LEX:
                return LEX[word]["root"] or "— (kökü olmayan görev kelimesi)"
        except Exception:
            pass
        r = ""
        cands = [word]
        if len(word) > 3 and word[0] in "והבלמשכ":
            cands.append(word[1:])
            if len(word) > 4 and word[1] == "ה":
                cands.append(word[2:])
        for w in cands:
            r = self._root_of(w, 0)
            if r:
                break
        self._roots[word] = r
        return r

    def _root_of(self, w, depth):
        try:
            j = self.http.get("https://en.wiktionary.org/w/api.php",
                              params={"action": "parse", "page": w, "prop": "wikitext", "format": "json",
                                      "formatversion": 2, "redirects": 1},
                              headers={"User-Agent": "TurkceDublaj/1.0 (personal use)"}, timeout=6).json()
            wt = j.get("parse", {}).get("wikitext", "")
        except Exception:
            return ""
        i = wt.find("==Hebrew==")
        if i < 0:
            return ""
        wt = wt[i:]
        m = re.search(r"\{\{(?:he-root|root\|he)\|([^}]+)\}\}", wt)
        if m:
            parts = [p.strip() for p in m.group(1).split("|") if p.strip() and "=" not in p]
            if len(parts) == 1 and len(parts[0]) >= 3:
                parts = [c for c in parts[0] if "\u05d0" <= c <= "\u05ea"]
            return "־".join(parts)
        if depth == 0:
            m = re.search(r"\{\{(?:he-)?(?:infl of|form of|inflection of|he-form of)\|(?:he\|)?([^|}]+)", wt)
            if m:
                lemma = re.sub(r"[\u0591-\u05C7]", "", m.group(1)).strip()
                if lemma and lemma != w:
                    return self._root_of(lemma, 1)
        return ""

    # ---- İbranice okuma (dublajı kesmeyen ayrı ses kanalı)
    def prefetch_audio(self, words):
        """Ekrandaki kelimelerin sesini önceden hazırla -> fare üstüne gelince anında çalar."""
        for w in words:
            if w and w not in self.tts_cache:
                self.say_q.put((w, None))

    def say(self, text):
        self.say_token += 1
        self.say_q.put((text, self.say_token))

    def _say_loop(self):
        import edge_tts, miniaudio, sounddevice as sd
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        async def synth(text):
            com = edge_tts.Communicate(text, HE_VOICE, rate="-10%")
            b = bytearray()
            async for ch in com.stream():
                if ch["type"] == "audio":
                    b.extend(ch["data"])
            pcm = miniaudio.decode(bytes(b), output_format=miniaudio.SampleFormat.SIGNED16, nchannels=1, sample_rate=SR)
            return np.frombuffer(pcm.samples, np.int16).astype(np.float32) / 32768.0
        stream = None
        while True:
            text, tok = self.say_q.get()
            if tok is None:                       # sadece önceden hazırlama
                if text not in self.tts_cache and all(t is None for _, t in list(self.say_q.queue)):
                    try:
                        self.tts_cache[text] = loop.run_until_complete(synth(text))
                    except Exception:
                        pass
                continue
            if tok != self.say_token:
                continue
            try:
                a = self.tts_cache.get(text)
                if a is None:
                    a = loop.run_until_complete(synth(text))
                    self.tts_cache[text] = a
                if tok != self.say_token:
                    continue
                if stream is None:
                    stream = sd.OutputStream(samplerate=SR, channels=1, dtype="float32")
                    stream.start()
                for k in range(0, len(a), 2400):          # küçük parçalar: fare başka kelimeye geçince kesilir
                    if tok != self.say_token:
                        break
                    stream.write(a[k:k + 2400].reshape(-1, 1))
            except Exception:
                pass

# ------------------------------------------------------------------ altyazı penceresi
class Subtitle(ctk.CTkToplevel):
    def __init__(self, app):
        super().__init__(app)
        self.app = app
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        self.attributes("-alpha", 0.93)
        self.configure(fg_color=BG)
        self.learner = getattr(app, "learner", None) or Learner()
        app.learner = self.learner
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.W = int(sw * 0.66)
        self.x = (sw - self.W) // 2
        self.bottom = sh - 60
        self.h = 120
        self.visible = bool(app.cfg.get("sub_visible", True))
        self.hover = False
        self.pending = None
        self.cur = ""
        self.cv = tk.Canvas(self, bg=BG, highlightthickness=0, bd=0)
        self.tbtn = ctk.CTkButton(self, text="", width=86, height=22, corner_radius=11, font=("Segoe UI", 11),
                                  fg_color="#2A2A36", hover_color="#3A3A48", command=self.toggle_visible)
        self.tbtn.place(x=6, y=4)
        self.abtn = ctk.CTkButton(self, text="＋ Öğreticiye", width=96, height=22, corner_radius=11,
                                  font=("Segoe UI", 11), fg_color="#2A2A36", hover_color="#3A3A48",
                                  text_color="#B0BEC5", command=self.send_to_study)
        self.abtn.place(x=98, y=4)
        self.rbtn = ctk.CTkButton(self, text="⟳ Toparlan", width=96, height=22, corner_radius=11,
                                  font=("Segoe UI", 11), fg_color="#2A2A36", hover_color="#3A3A48",
                                  text_color="#90CAF9", command=self.recover)
        self.rbtn.place(x=200, y=4)
        self.mbtn = ctk.CTkButton(self, text="", width=96, height=22, corner_radius=11,
                                  font=("Segoe UI", 11), fg_color="#2A2A36", hover_color="#3A3A48",
                                  command=self.toggle_mute)
        self.mbtn.place(x=302, y=4)
        self._apply_mute()
        mk = lambda t, cmd: ctk.CTkButton(self, text=t, width=30, height=22, corner_radius=11, font=("Segoe UI", 12, "bold"),
                                          fg_color="#2A2A36", hover_color="#3A3A48", text_color="#C5CAE9", command=cmd)
        self.sc_minus = mk("A−", lambda: self._bump(-0.1))
        self.sc_plus = mk("A+", lambda: self._bump(+0.1))
        self.sc_lbl = ctk.CTkLabel(self, text="", width=38, height=22, font=("Segoe UI", 11), text_color="#9AA3B5",
                                   fg_color="transparent")
        self.W = int(min(sw * 0.97, sw * 0.66 * (0.55 + 0.45 * self.S)))
        self.x = (sw - self.W) // 2
        self.sc_lbl.configure(text=f"{int(self.S * 100)}%")
        app.listen("sub_scale", lambda v: self.winfo_exists() and self.apply_scale())
        for w in (self, self.cv):
            w.bind("<ButtonPress-1>", self._s)
            w.bind("<B1-Motion>", self._m)
        self.cv.bind("<Enter>", lambda e: self._set_hover(True))
        self.cv.bind("<Leave>", lambda e: self._set_hover(False))
        self._apply_visible()

    # --- görünürlük düğmesi
    def toggle_visible(self):
        self.visible = not self.visible
        self.app.setc("sub_visible", self.visible)
        self._apply_visible()

    def _apply_visible(self):
        self.tbtn.configure(text="● Altyazı" if self.visible else "○ Altyazı",
                            text_color="#FFE082" if self.visible else "#9E9E9E")
        if self.visible:
            self.cv.place(x=0, y=30, relwidth=1, relheight=1, height=-30)
            self.abtn.place(x=98, y=4); self.rbtn.place(x=200, y=4); self.mbtn.place(x=302, y=4)
            self._place_scale_btns()
            self._geom(self.h)
            self.tbtn.lift(); self.abtn.lift(); self.rbtn.lift(); self.mbtn.lift()
        else:
            self.cv.place_forget()
            self.abtn.place_forget(); self.rbtn.place_forget(); self.mbtn.place_forget()
            self._place_scale_btns()
            self.geometry(f"98x30+{self.x}+{self.bottom - 30}")

    def toggle_mute(self):
        m = not self.app.cfg.get("dub_mute", False)
        self.app.setc("dub_mute", m)
        self._apply_mute()
        if m:
            try:
                import sounddevice as sd
                sd.stop()
                self.app.engine.ducker.duck(False)
            except Exception:
                pass

    def _apply_mute(self):
        m = self.app.cfg.get("dub_mute", False)
        self.mbtn.configure(text="🔇 Ses kapalı" if m else "🔊 Dublaj sesi",
                            text_color="#EF9A9A" if m else "#A5D6A7")

    def recover(self):
        yt = getattr(self.app, "yt", None)
        if yt:
            yt.recover()
            self.rbtn.configure(text="… toparlanıyor", text_color="#FFE082")
            self.after(4000, lambda: self.rbtn.configure(text="⟳ Toparlan", text_color="#90CAF9"))

    def send_to_study(self):
        st = getattr(self.app, "study", None)
        if st and self.cur:
            st.add_sentence(self.cur, "sub")
            self.abtn.configure(text="✓ Eklendi", text_color="#81C784")
            self.after(1500, lambda: self.abtn.configure(text="＋ Öğreticiye", text_color="#B0BEC5"))

    # ---- tek ölçek ayarı (app.cfg["sub_scale"]) — genişlik, yazılar, boşluklar hepsi birlikte
    @property
    def S(self):
        return max(0.6, min(1.8, float(self.app.cfg.get("sub_scale", 1.0))))

    def F(self, size, *style):
        return ("Segoe UI", max(7, int(round(size * self.S))), *style)

    def apply_scale(self):
        sw = self.winfo_screenwidth()
        cx = self.x + self.W // 2
        self.W = int(min(sw * 0.97, sw * 0.66 * (0.55 + 0.45 * self.S)))
        self.x = max(0, min(sw - self.W, cx - self.W // 2))
        self.sc_lbl.configure(text=f"{int(self.S * 100)}%")
        self._place_scale_btns()
        if self.cur:
            self.show(self.cur, force=True)
        else:
            self._geom(self.h)

    def _place_scale_btns(self):
        if self.visible:
            self.sc_minus.place(x=self.W - 108, y=4); self.sc_lbl.place(x=self.W - 76, y=4)
            self.sc_plus.place(x=self.W - 36, y=4)
        else:
            for w in (self.sc_minus, self.sc_lbl, self.sc_plus): w.place_forget()

    def _bump(self, d):
        v = round(max(0.6, min(1.8, self.S + d)), 2)
        self.app.setc("sub_scale", v)          # tek kaynak: ayar değişince tüm dinleyiciler güncellenir

    def _geom(self, h):
        self.h = h
        if self.visible:
            self.geometry(f"{self.W}x{h + 30}+{self.x}+{self.bottom - h - 30}")

    # --- sürükleme
    def _s(self, e):
        self._dx, self._dy = e.x_root - self.winfo_x(), e.y_root - self.winfo_y()
    def _m(self, e):
        nx, ny = e.x_root - self._dx, e.y_root - self._dy
        self.x = nx
        self.bottom = ny + self.winfo_height()
        self.geometry(f"+{nx}+{ny}")

    # --- fare üstündeyken don
    def _set_hover(self, v):
        self.hover = v
        if not v and self.pending is not None:
            t, self.pending = self.pending, None
            self.show(t)

    # --- gösterme
    def show(self, tr, force=False):
        if self.hover and self.app.cfg.get("learn_he") and not force:
            self.pending = tr
            return
        self.cur = tr
        if self.app.cfg.get("learn_he"):
            if tr in self.learner.cache:            # hazırsa Türkçe + İbranice birlikte, anında
                self._learn(tr, self.learner.cache[tr])
                return
            # hazır değilse: önceki cümle ekranda kalır, ikisi birlikte gelir (en geç 1 sn olursa Türkçeyi göster)
            self.after(1000, lambda t=tr: (self.cur == t and t not in self.learner.cache) and self._plain(t))
            self.learner.request(tr, lambda res, t=tr: self.app.post(lambda: self._learn(t, res)))
            return
        self._plain(tr)

    def _plain(self, tr):
        cv = self.cv
        cv.delete("all")
        cv.create_text(self.W // 2, 12, text=tr, fill="#FFE082", font=self.F(22, "bold"),
                       width=self.W - 40, justify="center", anchor="n")
        bb = cv.bbox("all") or (0, 0, 0, 60)
        self._geom(bb[3] + 16)

    def _flow(self, words, y, font, rtl, colors, tag):
        """Kelimeleri satır satır diz. Dönüş: her kelimenin bbox'u, alt y."""
        cv = self.cv
        margin, gap = 50, 12
        boxes, line, x = [], [], None
        maxw = self.W - 2 * margin
        lh = 0
        i = 0
        pos = []
        x = 0
        # ölç
        widths = []
        for w in words:
            t = cv.create_text(0, -500, text=w, font=font, anchor="nw")
            b = cv.bbox(t); cv.delete(t)
            widths.append((b[2] - b[0], b[3] - b[1]))
        rows, row, rw = [], [], 0
        for k, (w, h) in enumerate(widths):
            if row and rw + w > maxw:
                rows.append((row, rw)); row, rw = [], 0
            row.append(k); rw += w + gap
        if row:
            rows.append((row, rw))
        out = [None] * len(words)
        for row, rw in rows:
            rh = max(widths[k][1] for k in row)
            start = (self.W - (rw - gap)) // 2
            xx = self.W - start if rtl else start
            for k in row:
                w, h = widths[k]
                x0 = xx - w if rtl else xx
                cv.create_text(x0, y, text=words[k], font=font, fill=colors[k], anchor="nw", tags=(tag, f"{tag}{k}"))
                out[k] = (x0, y, x0 + w, y + h)
                xx = xx - w - gap if rtl else xx + w + gap
            y += rh + int((56 if rtl else 34) * self.S)
        return out, y

    def _learn(self, tr, res):
        if tr != self.cur:
            return
        if "error" in res:
            self._plain(tr); return
        cv = self.cv
        cv.delete("all")
        trf, hef, smf = self.F(20, "bold"), self.F(26, "bold"), self.F(11)
        tcol = [res["tcolor"].get(j, "#9E9E9E") for j in range(len(res["tr"]))]
        hcol = [res["tcolor"].get(res["pairs"][i][0], "#E0E0E0") if i in res["pairs"] else "#E0E0E0"
                for i in range(len(res["he"]))]
        self.learner.prefetch_audio([w for w in res["he_core"] if w])
        tb, y = self._flow(res["tr"], 10, trf, False, tcol, "t")
        y += int(34 * self.S)          # İbranice kelimelerin üstündeki Türkçe anlam için yer
        hb, y2 = self._flow(res["he"], y, hef, True, hcol, "h")
        # her İbranice kelimenin ÜSTÜNDE kısa Türkçe anlamı
        for i, b in enumerate(hb):
            g = (res["gloss"][i] or "") if b else ""
            g = re.split(r"[;,(]", g)[0].strip()
            if g:
                gf = self.F(11, "bold")
                maxw = (b[2] - b[0]) + int(14 * self.S)      # kelime genişliğine sığdır, komşuyla çakışmasın
                t_id = cv.create_text((b[0] + b[2]) // 2, b[1] + 2, text=g, font=gf,
                                      fill=hcol[i] if i in res["pairs"] else "#FFD54F", anchor="s")
                while len(g) > 3:
                    bb = cv.bbox(t_id)
                    if bb[2] - bb[0] <= maxw:
                        break
                    g = g[:-2].rstrip() 
                    cv.itemconfigure(t_id, text=g + "…")
        # okunuş (latin harfli) her İbranice kelimenin altında
        for i, b in enumerate(hb):
            if b and res["rm"][i]:
                cv.create_text((b[0] + b[2]) // 2, b[3] + 1, text=res["rm"][i], font=smf, fill="#8A8A96", anchor="n")
        # tüm cümleyi oku düğmesi
        sp = cv.create_text(16, (hb[0][1] if hb and hb[0] else y) + 4, text="🔊", font=("Segoe UI Emoji", int(18 * self.S)),
                            fill="#FFE082", anchor="nw", tags=("say",))
        cv.tag_bind("say", "<Button-1>", lambda e: self.learner.say(res["he_full"]))
        # üstüne gelince oku + anlamını göster
        tip = {"id": None}
        def enter(i):
            w = res["he_core"][i]
            if w:
                self.learner.say(w)
            if tip["id"]:
                cv.delete(tip["id"])
            b = hb[i]
            txt = res["gloss"][i] or ""
            if res["rm"][i]:
                txt = f"{txt}   [{res['rm'][i]}]"
            tip["id"] = cv.create_text((b[0] + b[2]) // 2, b[1] - 6, text=txt, font=self.F(13, "bold"),
                                       fill="#FFFFFF", anchor="s")
            bb = cv.bbox(tip["id"])
            r = cv.create_rectangle(bb[0] - 6, bb[1] - 2, bb[2] + 6, bb[3] + 2, fill="#33334A", outline=hcol[i])
            cv.tag_lower(r, tip["id"])
            tip["r"] = r
            cv.itemconfigure(f"h{i}", fill="#FFFFFF")
        def leave(i):
            if tip["id"]:
                cv.delete(tip["id"]); cv.delete(tip.get("r")); tip["id"] = None
            cv.itemconfigure(f"h{i}", fill=hcol[i])
        for i in range(len(res["he"])):
            cv.tag_bind(f"h{i}", "<Enter>", lambda e, i=i: enter(i))
            cv.tag_bind(f"h{i}", "<Leave>", lambda e, i=i: leave(i))
        self._geom(int(y2) + 6)
        cv.configure(cursor="hand2")
