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
from collections import OrderedDict
import onbellek

class BoundedDict(OrderedDict):
    """Sınırlı sözlük: dolunca en eskiyi atar (bellek şişmesin)."""
    def __init__(self, maxlen=500):
        super().__init__(); self.maxlen = maxlen
    def __setitem__(self, k, v):
        super().__setitem__(k, v)
        self.move_to_end(k)
        while len(self) > self.maxlen:
            self.popitem(last=False)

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
        import ceviri
        self.http = ceviri._http          # ortak, açık tutulan bağlantı
        self.cache = BoundedDict(600)
        self.jobs = queue.Queue()
        self.tts_cache = BoundedDict(150)
        self.say_token = 0
        import ses
        self.player = ses.Player(SR)           # dublajdan ayrı, hep açık ses kanalı
        self._aloop = asyncio.new_event_loop()
        self._pre_sem = asyncio.Semaphore(2)
        self._inflight = {}
        self._pre_gen = 0
        self._edge_fail, self._edge_off = 0, 0.0
        self.pre_q = queue.Queue()
        threading.Thread(target=self._worker, daemon=True).start()
        threading.Thread(target=self._pre_worker, daemon=True).start()
        threading.Thread(target=self._say_loop, daemon=True).start()

    def _gtx(self, text, sl, tl, rm=False):
        import ceviri
        k = onbellek.key("L", sl, tl, int(bool(rm)), text)
        v = onbellek.get(k)
        if v is not None:
            return tuple(v)
        if not ceviri.google_busy():
            try:
                out = self._gtx1(text, sl, tl, rm)
                if out and out[0]:
                    onbellek.put(k, list(out))
                return out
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
            self._dict = BoundedDict(3000)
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
    # v3.5: ses üretimi ayrı bir asyncio döngüsünde, aynı anda birkaç tane. "dinle"ye basınca önceden
    # hazırlanan kelime sesleri sırada beklemez; cümle sesi kart açılınca önceden hazırlanır -> anında çalar.
    # Çalma: hep açık tek ses kanalı (her seferinde ses aygıtı yeniden açılmaz). Edge sesi gelmezse 6 sn'de
    # vazgeçip Google / Windows sesine geçer -> hiçbir zaman takılı kalmaz.
    def prefetch_audio(self, words, first=None):
        """Ekrandaki cümlenin ve kelimelerin sesini önceden hazırla. first: önce hazırlanacak (cümlenin tamamı)."""
        self._pre_gen += 1
        g = self._pre_gen
        seen = set()
        for w in ([first] if first else []) + list(words):
            if w and w not in seen:
                seen.add(w)
                self._submit(self._fetch(w, HE_VOICE, "-10%", pre=g))

    def say(self, text, voice=None, rate="-10%", on_start=None, on_end=None):
        """Sesli oku (varsayılan: İbranice ses). Yeni bir 'say' eskisini keser.
        on_start(saniye) / on_end(): ses başlayınca / üretilemeyince (arka plan iş parçacığından çağrılır)."""
        self.say_token += 1
        if text:
            self._submit(self._play(text, self.say_token, voice or HE_VOICE, rate, on_start, on_end))

    def say_stop(self):
        self.say_token += 1
        try:
            self.player.stop()
        except Exception:
            pass

    def say_left(self):
        """Çalan sesin kalan süresi (sn)."""
        try:
            return self.player.remaining()
        except Exception:
            return 0.0

    def _submit(self, coro):
        try:
            asyncio.run_coroutine_threadsafe(coro, self._aloop)
        except Exception:
            coro.close()

    def _say_loop(self):
        asyncio.set_event_loop(self._aloop)
        try:
            import edge_tts, miniaudio          # noqa: F401  (ilk tıklamada yükleme beklemesin)
        except Exception as e:
            _log(f"SES modülleri yüklenemedi: {e!r}")
        self._aloop.run_forever()

    async def _synth(self, text, voice, rate):
        loop = asyncio.get_running_loop()
        def decode(b):
            import miniaudio
            pcm = miniaudio.decode(b, output_format=miniaudio.SampleFormat.SIGNED16, nchannels=1, sample_rate=SR)
            return np.frombuffer(pcm.samples, np.int16).astype(np.float32) / 32768.0
        async def edge():
            import edge_tts
            com = edge_tts.Communicate(text, voice, rate=rate)
            b = bytearray()
            async for ch in com.stream():
                if ch["type"] == "audio":
                    b.extend(ch["data"])
            return bytes(b)
        if time.time() > self._edge_off:
            for k in range(2):
                try:
                    b = await asyncio.wait_for(edge(), 6 + 3 * k)
                    if b:
                        self._edge_fail = 0
                        return await loop.run_in_executor(None, decode, b)
                except Exception as e:
                    _log(f"ÖĞRENME ses (Edge) {k + 1}. deneme olmadı: {e!r}")
            self._edge_fail += 1
            if self._edge_fail >= 2:              # Edge üst üste gelmiyor: 1 dk yedek sesle devam
                self._edge_off = time.time() + 60
                self._edge_fail = 0
        import ses
        a, who = await loop.run_in_executor(None, ses.fallback_tts, text, (voice or "he")[:2])
        if a is not None:
            _log(f"ÖĞRENME ses: yedek ({who}) kullanıldı")
        return a

    async def _fetch(self, text, voice, rate, pre=None):
        ck = (text, voice)
        if pre is not None:                       # önceden hazırlama: en fazla 2 tane aynı anda, eski kart iptal
            if ck in self.tts_cache or ck in self._inflight:
                return None
            async with self._pre_sem:
                if pre != self._pre_gen:
                    return None
                return await self._fetch(text, voice, rate)
        a = self.tts_cache.get(ck)
        if a is not None:
            return a
        t = self._inflight.get(ck)
        if t is None:
            t = asyncio.ensure_future(self._synth(text, voice, rate))
            self._inflight[ck] = t
            def done(f, ck=ck, n=len(text)):
                self._inflight.pop(ck, None)
                try:
                    r = f.result()
                    if r is not None and len(r) and n < 400:
                        self.tts_cache[ck] = r
                except BaseException:
                    pass
            t.add_done_callback(done)
        try:
            return await asyncio.shield(t)
        except Exception:
            return None

    async def _play(self, text, tok, voice, rate, on_start, on_end):
        a = await self._fetch(text, voice, rate)
        if tok != self.say_token:
            return
        ok = False
        if a is not None and len(a):
            try:
                self.player.play(a)
                ok = True
            except Exception as e:
                _log(f"ÖĞRENME ses çalınamadı: {e!r}")
        try:
            if ok and on_start:
                on_start(len(a) / SR)
            elif not ok and on_end:
                on_end()
        except Exception:
            pass

# ------------------------------------------------------------------ altyazı penceresi (v3.1)
import tkinter.font as tkfont

KEY = "#010203"          # pencerenin görünmez rengi: köşeler yuvarlak, boşluklar tıklamayı geçirir
PANEL = "#101117"
EDGE = "#2A2C38"
TXT = "#FFFFFF"
TXT2 = "#E4E6EE"         # Türkçe cümle
MUTED = "#A9ADBE"
FAINT = "#8A8FA3"
PILL = "#1F212B"
PILL_H = "#2D3040"
SHADOW = "#000000"
# eşleşme renkleri: koyu zeminde net okunan, doygun ama yumuşak tonlar
SOFT = ["#FF8F8F", "#6FC8FF", "#7FE0A8", "#FFC062", "#D99BFF", "#5FE0CF",
        "#F2E25C", "#8FAEFF", "#FF8CC0", "#B5EE7A", "#FFA47F", "#AE96FF"]
SOFT_OF = dict(zip(PALETTE, SOFT))
ALPHAS = [1.0, 0.85, 0.7, 0.55, 0.4]

def _mix(a, b, t):
    a, b = a.lstrip("#"), b.lstrip("#")
    ca = [int(a[i:i + 2], 16) for i in (0, 2, 4)]
    cb = [int(b[i:i + 2], 16) for i in (0, 2, 4)]
    return "#%02x%02x%02x" % tuple(int(x + (y - x) * t) for x, y in zip(ca, cb))

def _family(root, *names):
    try:
        fam = set(tkfont.families(root))
    except Exception:
        return names[-1]
    for n in names:
        if n in fam:
            return n
    return names[-1]

def _rr_pts(x0, y0, x1, y1, r):
    r = max(1, min(r, (x1 - x0) // 2, (y1 - y0) // 2))
    return [x0 + r, y0, x1 - r, y0, x1, y0, x1, y0 + r, x1, y1 - r, x1, y1,
            x1 - r, y1, x0 + r, y1, x0, y1, x0, y1 - r, x0, y0 + r, x0, y0]


class Subtitle(tk.Toplevel):
    """Altyazı penceresi.
    - Araç çubuğu sadece fare üstündeyken görünür; ✂ her zaman elinin altında.
    - Öğrenme modu: her İbranice kelimenin hemen altında Türkçe anlamı ve okunuşu, altta cümlenin Türkçesi.
    - Ayarlar (programdaki Ayarlar ile aynı ayarlar, ikisi birbirini günceller):
      Renkli/Beyaz yazı, saydamlık, arka plan kutusu, boyut.
    - Küçültünce tutamaklı mini çubuk kalır; yeri hatırlanır."""

    def __init__(self, app):
        super().__init__(app)
        self.app = app
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        self.configure(bg=KEY)
        try:
            self.attributes("-transparentcolor", KEY)
        except tk.TclError:
            pass
        self.attributes("-alpha", 0.0)
        self.learner = getattr(app, "learner", None) or Learner()
        app.learner = self.learner
        self.d = max(1.0, self.winfo_fpixels("1i") / 96.0)
        self.UI = _family(self, "Segoe UI Variable Text", "Segoe UI")
        self.UIB = _family(self, "Segoe UI Semibold", "Segoe UI Variable Display Semib", "Segoe UI")
        self.sw, self.sh = self.winfo_screenwidth(), self.winfo_screenheight()
        pos = app.cfg.get("sub_pos")
        if isinstance(pos, (list, tuple)) and len(pos) == 2 and 0 <= pos[0] <= self.sw and 40 <= pos[1] <= self.sh + 40:
            self.cx, self.bottom = int(pos[0]), int(pos[1])
        else:
            self.cx, self.bottom = self.sw // 2, self.sh - int(64 * self.d)
        self.hover = False
        self.pending = None
        self.cur = ""
        self.res = None
        self.tb_until = time.time() + 5          # açılışta araç çubuğu birkaç sn görünsün
        self.flash = {}
        self.W = self.H = 0
        self._fonts = {}
        self._tok = 0
        self._press_info = None
        self.cv = __import__("tema").Canvas(self, bg=KEY, highlightthickness=0, bd=0)
        self.cv.pack(fill="both", expand=True)
        self.cv.bind("<ButtonPress-1>", self._press)
        self.cv.bind("<B1-Motion>", self._drag)
        self.cv.bind("<ButtonRelease-1>", self._release)
        self.cv.bind("<Enter>", lambda e: self._set_hover(True))
        self.cv.bind("<Leave>", lambda e: self.after(350, self._leave_check))
        self.cv.bind("<MouseWheel>", lambda e: self._bump(0.05 if e.delta > 0 else -0.05) if e.state & 0x4 else None)
        for k in ("sub_scale", "sub_visible", "sub_bg", "sub_color", "learn_he", "sub_bright"):
            app.listen(k, lambda v: self.winfo_exists() and self.render(animate=False))
        app.listen("sub_alpha", lambda v: self.winfo_exists() and self.attributes("-alpha", self.alpha))
        self.render(animate=False)
        self._fade_window(self.alpha)
        self.after(5200, lambda: self.winfo_exists() and not self.hover and self.render(animate=False))
        self.after(1500, self._keep_on_top)

    def reassert(self):
        """Başka bir pencere (alıntı kartı vb.) kapanınca altyazı arkada kalmasın / kaybolmasın."""
        if not self.winfo_exists():
            return
        try:
            if self.state() != "normal":
                self.deiconify()
            self.attributes("-topmost", True)
            self.lift()
            self.attributes("-alpha", self.alpha)
        except tk.TclError:
            pass

    def _keep_on_top(self):
        """Windows bazen her zaman üstte duran pencereyi arkaya atar: 1.5 sn'de bir sessizce öne al
        (ekran alıntısı seçilirken ya da kart açıkken dokunma)."""
        if not self.winfo_exists():
            return
        try:
            import ekran
            busy = ekran.Snipper.active is not None or ekran.ResultCard.current is not None
        except Exception:
            busy = False
        if not busy and not self._press_info:
            self.reassert()
        self.after(1500, self._keep_on_top)

    # ------------------------------------------------ ayarlar (tek kaynak: app.cfg)
    @property
    def S(self):
        return max(0.6, min(1.8, float(self.app.cfg.get("sub_scale", 1.0))))

    @property
    def visible(self):
        return bool(self.app.cfg.get("sub_visible", True))

    @property
    def alpha(self):
        return max(0.3, min(1.0, float(self.app.cfg.get("sub_alpha", 0.95))))

    @property
    def boxed(self):
        return bool(self.app.cfg.get("sub_bg", True))

    @property
    def colored(self):
        return bool(self.app.cfg.get("sub_color", True))

    @property
    def mode(self):
        return "learn" if self.app.cfg.get("learn_he") else "plain"

    @property
    def bright(self):
        return max(0.4, min(1.0, float(self.app.cfg.get("sub_bright", 1.0))))

    def B(self, col):
        """Yazı parlaklığı ayarı (Ayarlar > Yazı parlaklığı)."""
        b = self.bright
        return col if b >= 0.999 else _mix("#000000", col, b)

    def F(self, size, bold=False, italic=False, scale=True, minpx=11):
        px = max(minpx, int(round(size * (self.S if scale else 1.0) * self.d)))
        return (self.UIB if bold else self.UI, -px) + (("italic",) if italic else ())

    def font(self, f):
        o = self._fonts.get(f)
        if o is None:
            o = self._fonts[f] = tkfont.Font(root=self, font=f)
        return o

    def _fade_window(self, target, steps=6):
        try:
            a0 = float(self.attributes("-alpha"))
        except Exception:
            a0 = 0.0
        def step(k=1):
            if not self.winfo_exists():
                return
            self.attributes("-alpha", a0 + (target - a0) * k / steps)
            if k < steps:
                self.after(16, lambda: step(k + 1))
        step()

    # ------------------------------------------------ yazı (kutusuzken dış hatlı, her zeminde okunur)
    def _text(self, x, y, text, font, fill, anchor="n", tags=("c",), **kw):
        cv = self.cv
        stags = tuple(t if t == "c" else t + "_s" for t in tags)      # gölgeler vurgulanınca beyaza dönmesin
        if not self.boxed:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (1, 1), (-1, 1)):
                cv.create_text(x + dx, y + dy, text=text, font=font, fill=SHADOW, anchor=anchor, tags=stags, **kw)
        else:
            cv.create_text(x + 1, y + 1, text=text, font=font, fill=SHADOW, anchor=anchor, tags=stags, **kw)
        return cv.create_text(x, y, text=text, font=font, fill=self.B(fill), anchor=anchor, tags=tags, **kw)

    # ------------------------------------------------ düğmeler (araç çubuğu)
    def _toolbar_spec(self):
        mute = self.app.cfg.get("dub_mute", False)
        L = [("grip", "⠿", None, FAINT),
             ("vis", ("●  Altyazı" if self.visible else "○  Altyazı"), self.toggle_visible,
              "#FFD27A" if self.visible else MUTED),
             ("snip", "✂  Çevir", self.snip, "#9FD0FF"),
             ("mute", "🔇  Ses kapalı" if mute else "🔊  Dublaj", self.toggle_mute, "#FF8F8F" if mute else "#7FE0A8")]
        if self.visible:
            L += [("study", self.flash.get("study", "＋  Öğreticiye"), self.send_to_study, "#D6D9E4"),
                  ("rec", self.flash.get("rec", "⟳  Toparlan"), self.recover, "#8FAEFF")]
        else:                                   # küçük çubukta da toparlan elinin altında
            L.append(("rec", self.flash.get("rec", "⟳"), self.recover, "#8FAEFF"))
            if self.res and self.mode == "learn":
                L.append(("say", "▶  Oku", lambda: self.learner.say(self.res["he_full"]), "#FFD27A"))
        R = []
        if self.visible:
            R = [("color", "🎨  Renkli" if self.colored else "⬜  Beyaz", self.toggle_color, "#D6D9E4"),
                 ("alpha", ("◐  %" + str(int(round(self.alpha * 100)))) if self.boxed else "◌  Kutusuz",
                  self.cycle_alpha, "#D6D9E4"),
                 ("minus", "A−", lambda: self._bump(-0.1), "#D6D9E4"),
                 ("pct", f"{int(self.S * 100)}%", None, MUTED),
                 ("plus", "A+", lambda: self._bump(+0.1), "#D6D9E4")]
        return L, R

    def _pill_w(self, text):
        return self.font(self.F(11.5, bold=True, scale=False)).measure(text) + int(18 * self.d)

    def _draw_pill(self, x, y, h, key, text, cmd, fg):
        cv = self.cv
        f = self.F(11.5, bold=True, scale=False)
        w = self._pill_w(text)
        tag = "b_" + key
        bg = PILL if key not in ("grip", "pct") else PANEL
        cv.create_polygon(_rr_pts(x, y, x + w, y + h, h // 2), smooth=True, fill=bg, outline="",
                          tags=("tb", "btn", tag, tag + "_bg"))
        cv.create_text(x + w // 2, y + h // 2, text=text, fill=fg, font=f, tags=("tb", "btn", tag))
        if cmd:
            self._cmds[tag] = cmd
            cv.tag_bind(tag, "<Enter>", lambda e: cv.itemconfigure(tag + "_bg", fill=PILL_H))
            cv.tag_bind(tag, "<Leave>", lambda e: cv.itemconfigure(tag + "_bg", fill=bg))
        if key == "grip":
            cv.tag_bind(tag, "<Enter>", lambda e: cv.configure(cursor="fleur"))
            cv.tag_bind(tag, "<Leave>", lambda e: cv.configure(cursor=""))
        return w

    # ------------------------------------------------ çizim
    def render(self, animate=True):
        if not self.winfo_exists():
            return
        self._tok += 1
        tok = self._tok
        cv, d = self.cv, self.d
        cv.delete("all")
        self._cmds = {}
        has = bool(self.cur) and self.visible
        show_tb = (not has) or self.hover or time.time() < self.tb_until
        ph = int(26 * d)
        gap = int(6 * d)
        L, R = self._toolbar_spec()
        lw = sum(self._pill_w(t) for _, t, _, _ in L) + gap * (len(L) - 1)
        rw = (sum(self._pill_w(t) for _, t, _, _ in R) + gap * (len(R) - 1)) if R else 0
        tbw = lw + (rw + int(20 * d) if R else 0)
        tbh = ph + 2 * int(7 * d)
        pad_x, pad_y = int(22 * d), int(10 * d)
        maxw = int(self.sw * (0.30 + 0.22 * self.S))
        content = None
        cw = ch = 0
        if has:
            content = self._layout_learn(maxw) if (self.mode == "learn" and self.res) else self._layout_plain(maxw)
            cw, ch = content["w"], content["h"]
        side = self._pill_w("✂") + gap if (has and not show_tb) else 0      # makas hep elinin altında
        W = max(int(220 * d), (cw + 2 * pad_x + 2 * side) if has else 0, (tbw + 2 * int(8 * d)) if show_tb else 0)
        H = (tbh if show_tb else 0) + ((ch + 2 * pad_y) if has else 0)
        W = min(W, self.sw - 8)
        x = max(0, min(self.sw - W, self.cx - W // 2))
        y = max(0, min(self.sh - H, self.bottom - H))
        oldW, oldH = self.W, self.H
        self.W, self.H = W, H
        self.geometry(f"{W}x{H}+{x}+{y}")
        r = int(14 * d)
        boxed = self.boxed or show_tb or not has
        panel = None
        if boxed:
            panel = cv.create_polygon(_rr_pts(1, 1, W - 1, H - 1, r), smooth=True, fill=PANEL, outline=EDGE, width=1,
                                      tags=("panel",))
        if show_tb:
            ty = int(7 * d)
            xx = int(8 * d)
            for key, text, cmd, fg in L:
                xx += self._draw_pill(xx, ty, ph, key, text, cmd, fg) + gap
            if R:
                xr = W - int(8 * d) - rw
                for key, text, cmd, fg in R:
                    xr += self._draw_pill(xr, ty, ph, key, text, cmd, fg) + gap
            if has:
                cv.create_line(int(14 * d), tbh - 1, W - int(14 * d), tbh - 1, fill="#22242F", tags=("tb",))
        fade = []
        if has:
            top = (tbh if show_tb else 0) + pad_y
            fade = content["draw"](W, top)
            if side:
                self._draw_pill(W - int(8 * d) - self._pill_w("✂"), (H - ph) // 2, ph, "snip", "✂", self.snip, "#9FD0FF")
        # yumuşak geçiş: panel büyüyorsa alttan yukarı açılır; yazılar belirerek gelir
        if not animate:
            return
        if panel and oldH and (H > oldH + 2 or W > oldW + 2):
            cv.itemconfigure("c", state="hidden")
            fr = [0.45, 0.75, 0.92, 1.0]
            w0, h0 = min(oldW, W), min(oldH, H)
            def step(k=0):
                if tok != self._tok or not self.winfo_exists():
                    return
                try:
                    t = fr[k]
                    pw, phh = int(w0 + (W - w0) * t), int(h0 + (H - h0) * t)
                    x0 = (W - pw) // 2
                    cv.coords(panel, *_rr_pts(x0 + 1, H - phh + 1, x0 + pw - 1, H - 1, r))
                except tk.TclError:
                    return
                if k + 1 < len(fr):
                    self.after(14, lambda: step(k + 1))
                else:
                    cv.itemconfigure("c", state="normal")
                    self._fade_in(fade, tok)
            step()
        else:
            self._fade_in(fade, tok)

    def _fade_in(self, items, tok):
        """Yazılar son renkleriyle çizilir; burada sadece kısa bir belirme efekti uygulanır.
        Yarıda kesilirse (yeni çizim) eski öğeler zaten silinmiştir -> yazı asla görünmez kalmaz."""
        steps = [0.35, 0.65, 0.88, 1.0]
        def step(k=0):
            if tok != self._tok or not self.winfo_exists():
                return
            a = steps[k]
            for it, col in items:
                try:
                    self.cv.itemconfigure(it, fill=_mix(PANEL, self.B(col), a))
                except tk.TclError:
                    pass
            if k + 1 < len(steps):
                self.after(16, lambda: step(k + 1))
        step()

    # --- düz altyazı (tek dil)
    def _layout_plain(self, maxw):
        f = self.F(20, bold=True, minpx=14)
        t = self.cv.create_text(0, -2000, text=self.cur, font=f, width=maxw, justify="center", anchor="n")
        bb = self.cv.bbox(t)
        self.cv.delete(t)
        w, h = bb[2] - bb[0], bb[3] - bb[1]
        def draw(W, top):
            m = self._text(W // 2, top, self.cur, f, TXT, width=maxw, justify="center")
            return [(m, TXT)]
        return {"w": w, "h": h, "draw": draw}

    # --- öğrenme altyazısı: İbranice kelime / altında Türkçe anlamı / okunuşu (sütun sütun), altta Türkçe cümle
    def _layout_learn(self, maxw):
        res = self.res
        d = self.d
        colored = self.colored
        fhe = self.F(23, bold=True, minpx=16)
        fgl = self.F(12.5, bold=True, minpx=12)
        frm = self.F(10.5, italic=True, minpx=10)
        ftr = self.F(15, minpx=13)
        Fhe, Fgl, Frm, Ftr = self.font(fhe), self.font(fgl), self.font(frm), self.font(ftr)
        he, rm = res["he"], res["rm"]
        n = len(he)
        pair_col = [SOFT_OF.get(res["tcolor"].get(res["pairs"][i][0]), None) if i in res["pairs"] else None
                    for i in range(n)]
        # renkler: İbranice her zaman beyaz (en okunaklı); anlam renkli (ya da düz beyaz modda açık gri)
        he_col = [TXT] * n
        gl_col = [(pair_col[i] or "#FFE08A") if colored else "#E8EAF2" for i in range(n)]
        gl = []
        for i in range(n):
            g = re.split(r"[;,(]", res["gloss"][i] or "")[0].strip()
            limit = max(Fhe.measure(he[i]) + int(26 * d), int(80 * d))
            while g and Fgl.measure(g) > limit and len(g) > 3:
                g = g[:-2].rstrip() + "…" if not g.endswith("…") else g[:-3].rstrip() + "…"
            gl.append(g)
        colw = [max(Fhe.measure(he[i]), Fgl.measure(gl[i]), Frm.measure(rm[i] or "")) for i in range(n)]
        cg = int(18 * d)
        rows, row, rw = [], [], 0
        for i in range(n):
            if row and rw + colw[i] > maxw:
                rows.append((row, rw - cg)); row, rw = [], 0
            row.append(i); rw += colw[i] + cg
        if row:
            rows.append((row, rw - cg))
        lhe, lgl, lrm = Fhe.metrics("linespace"), Fgl.metrics("linespace"), Frm.metrics("linespace")
        colh = lhe + lgl + lrm - int(6 * d)
        rowgap = int(6 * d)
        trw = [Ftr.measure(w) for w in res["tr"]]
        sp = Ftr.measure(" ") + int(3 * d)
        trows, row, rw = [], [], 0
        for j, w in enumerate(trw):
            if row and rw + w > maxw:
                trows.append((row, rw - sp)); row, rw = [], 0
            row.append(j); rw += w + sp
        if row:
            trows.append((row, rw - sp))
        ltr = Ftr.metrics("linespace")
        sep = int(8 * d)
        width = max([r[1] for r in rows] + [r[1] for r in trows] + [0])
        height = len(rows) * colh + (len(rows) - 1) * rowgap + sep + len(trows) * ltr
        tcol = {j: SOFT_OF.get(c, c) for j, c in res["tcolor"].items()}
        def tr_color(j):
            return (tcol.get(j) or TXT2) if colored else TXT2

        def draw(W, top):
            cv = self.cv
            fade = []
            boxes = {}
            y = top
            for row, rw in rows:
                xx = W // 2 + rw // 2                      # sağdan sola
                for i in row:
                    w = colw[i]
                    cx = xx - w // 2
                    a = self._text(cx, y, he[i], fhe, he_col[i], tags=("c", f"h{i}"))
                    b = self._text(cx, y + lhe - int(4 * d), gl[i], fgl, gl_col[i], tags=("c", f"h{i}"))
                    fade += [(a, he_col[i]), (b, gl_col[i])]
                    if rm[i]:
                        c = self._text(cx, y + lhe + lgl - int(7 * d), rm[i], frm, FAINT, tags=("c", f"h{i}"))
                        fade.append((c, FAINT))
                    boxes[i] = (xx - w, y, xx, y + colh)
                    xx -= w + cg
                y += colh + rowgap
            y += sep - rowgap
            for row, rw in trows:
                xx = W // 2 - rw // 2
                for j in row:
                    c = tr_color(j)
                    t = self._text(xx, y, res["tr"][j], ftr, c, anchor="nw", tags=("c", f"t{j}"))
                    fade.append((t, c))
                    xx += trw[j] + sp
                y += ltr
            self._hover_bind(boxes, pair_col, gl, tr_color)
            return fade
        return {"w": width, "h": height, "draw": draw}

    def _hover_bind(self, boxes, pair_col, gl, tr_color):
        cv = self.cv
        res = self.res
        st = {"ids": []}
        def enter(i):
            for k in st["ids"]:
                cv.delete(k)
            st["ids"] = []
            w = res["he_core"][i]
            if w:
                self.learner.say(w)
            x0, y0, x1, y1 = boxes[i]
            p = int(5 * self.d)
            hl = cv.create_polygon(_rr_pts(x0 - p, y0 - p // 2, x1 + p, y1 + p // 2, int(9 * self.d)), smooth=True,
                                   fill="#1C1E2A", outline=pair_col[i] or "#FFE08A", tags=("hl",))
            cv.tag_lower(hl)
            if cv.find_withtag("panel"):
                cv.tag_raise(hl, "panel")
            st["ids"].append(hl)
            for j in res["pairs"].get(i, []):
                cv.itemconfigure(f"t{j}", fill="#FFFFFF")
            full = (res["gloss"][i] or "").strip()
            if full and len(full) > 1 and full != gl[i]:          # kısaltılmışsa tamamını göster
                t = cv.create_text((x0 + x1) // 2, y0 - p - 2, text=full, font=self.F(12.5, bold=True), fill="#FFFFFF",
                                   anchor="s", tags=("tip",))
                bb = cv.bbox(t)
                if bb[1] < 2:
                    cv.coords(t, (x0 + x1) // 2, y1 + p + 2); cv.itemconfigure(t, anchor="n"); bb = cv.bbox(t)
                bx0, bx1 = bb[0] - 8, bb[2] + 8
                sh = max(0, bx1 - self.W + 4) - max(0, 4 - bx0)
                if sh:
                    cv.move(t, -sh, 0); bb = cv.bbox(t); bx0, bx1 = bb[0] - 8, bb[2] + 8
                bg = cv.create_polygon(_rr_pts(bx0, bb[1] - 3, bx1, bb[3] + 3, int(8 * self.d)), smooth=True,
                                       fill="#262938", outline=pair_col[i] or "#FFE08A")
                cv.tag_lower(bg, t)
                st["ids"] += [t, bg]
        def leave(i):
            for k in st["ids"]:
                cv.delete(k)
            st["ids"] = []
            for j in res["pairs"].get(i, []):
                cv.itemconfigure(f"t{j}", fill=self.B(tr_color(j)))
        self._hover_fns = (enter, leave)
        for i in boxes:
            cv.tag_bind(f"h{i}", "<Enter>", lambda e, i=i: enter(i))
            cv.tag_bind(f"h{i}", "<Leave>", lambda e, i=i: leave(i))

    # ------------------------------------------------ fare: sürükleme, düğmeler, üstündeyken donma
    def _tag_under(self):
        cur = self.cv.find_withtag("current")
        if not cur:
            return None
        for t in self.cv.gettags(cur[0]):
            if t.startswith("b_"):
                return t
        return None

    def _press(self, e):
        tag = self._tag_under()
        self._press_info = {"tag": tag, "dx": e.x_root - self.winfo_x(), "dy": e.y_root - self.winfo_y(), "moved": False}

    def _drag(self, e):
        p = self._press_info
        if not p or (p["tag"] and p["tag"] in self._cmds):
            return
        nx, ny = e.x_root - p["dx"], e.y_root - p["dy"]
        p["moved"] = True
        self.geometry(f"+{nx}+{ny}")
        self.cx, self.bottom = nx + self.W // 2, ny + self.H

    def _release(self, e):
        p, self._press_info = self._press_info, None
        if not p:
            return
        if p["moved"]:
            self.app.setc("sub_pos", [int(self.cx), int(self.bottom)])
            return
        tag = p["tag"]
        if tag and tag == self._tag_under() and tag in self._cmds:
            try:
                self._cmds[tag]()
            except Exception as ex:
                _log(f"HATA altyazı düğmesi {tag}: {ex!r}")

    def _set_hover(self, v):
        if v == self.hover:
            return
        self.hover = v
        if v:
            if self.cur and self.visible:
                self.render(animate=False)
        else:
            if self.pending is not None:
                t, self.pending = self.pending, None
                self.show(t)
            else:
                self.render(animate=False)

    def _leave_check(self):
        if not self.winfo_exists():
            return
        try:
            px, py = self.winfo_pointerxy()
            inside = self.winfo_rootx() <= px < self.winfo_rootx() + self.W and \
                self.winfo_rooty() <= py < self.winfo_rooty() + self.H
        except Exception:
            inside = False
        if not inside and not self._press_info:
            self._set_hover(False)

    # ------------------------------------------------ eylemler (ayarlar programla ortak)
    def toggle_visible(self):
        self.app.setc("sub_visible", not self.visible)

    def toggle_color(self):
        self.app.setc("sub_color", not self.colored)

    def cycle_alpha(self):
        """◐ düğmesi: %100 → %85 → %70 → %55 → %40 → kutusuz (sadece yazı) → %100"""
        if not self.boxed:
            self.app.setc("sub_bg", True); self.app.setc("sub_alpha", 1.0)
            return
        a = self.alpha
        nxt = [x for x in ALPHAS if x < a - 0.02]
        if nxt:
            self.app.setc("sub_alpha", nxt[0])
        else:
            self.app.setc("sub_alpha", 1.0); self.app.setc("sub_bg", False)

    def toggle_mute(self):
        m = not self.app.cfg.get("dub_mute", False)
        self.app.setc("dub_mute", m)
        if m:
            try:
                import sounddevice as sd
                sd.stop()
                pl = getattr(self.app.engine, "_player", None)
                if pl is not None:
                    pl.stop()
                self.app.engine.ducker.duck(False)
            except Exception:
                pass
        self.render(animate=False)

    def snip(self):
        fn = getattr(self.app, "snip", None)
        if fn:
            fn()

    def _flash(self, key, text):
        self.flash[key] = text
        self.render(animate=False)
        def back():
            self.flash.pop(key, None)
            if self.winfo_exists():
                self.render(animate=False)
        self.after(1800, back)

    def recover(self):
        yt = getattr(self.app, "yt", None)
        if yt:
            yt.recover()
            self._flash("rec", "…  toparlanıyor" if self.visible else "…")

    def send_to_study(self):
        st = getattr(self.app, "study", None)
        if st and self.cur:
            st.add_sentence(self.cur, "sub")
            self._flash("study", "✓  Eklendi")

    def apply_scale(self):
        self.render()

    def _bump(self, dv):
        v = round(max(0.6, min(1.8, self.S + dv)), 2)
        self.app.setc("sub_scale", v)

    # ------------------------------------------------ gösterme
    def show(self, tr, force=False):
        if self.hover and self.app.cfg.get("learn_he") and not force:
            self.pending = tr
            return
        self.cur = tr
        if self.app.cfg.get("learn_he"):
            if tr in self.learner.cache:
                self._learn(tr, self.learner.cache[tr])
                return
            self.after(900, lambda t=tr: (self.cur == t and t not in self.learner.cache) and self._plain(t))
            self.learner.request(tr, lambda res, t=tr: self.app.post(lambda: self._learn(t, res)))
            return
        self._plain(tr)

    def _plain(self, tr):
        self.res = None
        self.cur = tr
        self.render()

    def _learn(self, tr, res):
        if tr != self.cur or not self.winfo_exists():
            return
        if "error" in res:
            self._plain(tr)
            return
        self.res = res
        self.learner.prefetch_audio([w for w in res["he_core"] if w])
        self.render()
