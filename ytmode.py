# -*- coding: utf-8 -*-
"""
YouTube altyazı modu: Brave eklentisi video no + oynatma saniyesini bildirir,
program altyazıyı çeker, Türkçeye çevirir, ÖNCEDEN seslendirir ve
her cümleyi videoda başladığı anda okur (bekleme yok).
"""
import json, re, time, threading, asyncio, html
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import numpy as np
from dil import NATIVE, LEARN, LEARN_SCRIPT, NATIVE_VOICE_MALE, NATIVE_VOICE_FEMALE, LEARN_VOICE_MALE, LEARN_VOICE_FEMALE
import requests

PORT = 47321
import os, traceback, io, base64
LOG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hata_log.txt")

def log(msg):
    """Tanı günlüğü: program klasöründeki hata_log.txt (sorun çözmek için)"""
    try:
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(time.strftime("%H:%M:%S ") + str(msg) + "\n")
    except Exception:
        pass

def _rotate_log(limit=1_500_000, keep=300_000):
    """Günlük büyüyüp durmasın: 1,5 MB'ı geçince son ~300 KB kalır."""
    try:
        if os.path.getsize(LOG_PATH) > limit:
            with open(LOG_PATH, "rb") as f:
                f.seek(-keep, 2)
                tail = f.read()
            tail = tail[tail.find(b"\n") + 1:]
            with open(LOG_PATH, "wb") as f:
                f.write(tail)
    except Exception:
        pass
_rotate_log()
TTS_SR = 24000

# ------------------------------------------------------------------ altyazı çekme
SPK = re.compile(r"(?:speaker|konuşmacı|speaker_)\s*(\d+)\s*:", re.I)
NOISE = re.compile(r"(?:speaker|konuşmacı)\s*\d+\s*:|\[[^\]]*\]|\([^)]*(music|müzik|applause|alkış|laughter|kahkaha)[^)]*\)|♪+|>>+", re.I)

def _clean(t):
    t = html.unescape(t.replace("\n", " "))
    t = NOISE.sub(" ", t)
    return re.sub(r"\s+", " ", t).strip()

def _pick_lang_order(src_pref):
    if src_pref == "İngilizce":
        return ["en"]
    if src_pref == "İbranice":
        return ["he", "iw"]
    return ["en", "he", "iw"]

def fetch_with_api(vid, src_pref):
    """youtube-transcript-api ile. Dönüş: (snippets, açıklama, zaten_türkçe)"""
    from youtube_transcript_api import YouTubeTranscriptApi
    ytt = YouTubeTranscriptApi()
    tl = list(ytt.list(vid))
    if not tl:
        raise RuntimeError("altyazı yok")
    def code(t): return t.language_code.split("-")[0].lower()
    # videonun KONUŞULAN dili = otomatik (asr) altyazının dili. Türkçe altyazı sadece video gerçekten Türkçeyse kullanılır
    spoken = next((code(t) for t in tl if t.is_generated), None)
    if spoken == "tr" or (spoken is None and all(code(t) == "tr" for t in tl)):
        trs = sorted([t for t in tl if code(t) == "tr"], key=lambda t: t.is_generated)
        t = trs[0]
        return [(s.start, s.duration, s.text) for s in t.fetch()], "Türkçe altyazı", True
    order = _pick_lang_order(src_pref)
    if spoken and spoken not in order and spoken != "tr":
        order = order + [spoken]
    cands = [t for t in tl if code(t) in order]
    cands.sort(key=lambda t: (t.is_generated, order.index(code(t))))
    if not cands:
        cands = sorted(tl, key=lambda t: t.is_generated)
    t = cands[0]
    kind = "otomatik" if t.is_generated else "elle yazılmış"
    return [(s.start, s.duration, s.text) for s in t.fetch()], f"{t.language} ({kind}) altyazı", code(t) == "tr"

def fetch_with_ytdlp(vid, src_pref):
    import yt_dlp
    opts = {"skip_download": True, "quiet": True, "no_warnings": True}
    with yt_dlp.YoutubeDL(opts) as y:
        info = y.extract_info(f"https://www.youtube.com/watch?v={vid}", download=False)
    subs, auto = info.get("subtitles") or {}, info.get("automatic_captions") or {}
    def get(d, lang):
        keys = [k for k in d if k == lang] + [k for k in d if k.split("-")[0].lower() == lang and k != lang]
        for k in keys:
            for f in d[k]:
                if f.get("ext") == "json3":
                    return f["url"]
        return None
    url, label, is_tr = None, "", False
    spoken = (info.get("language") or "").split("-")[0].lower()
    if get(subs, "tr") and spoken in ("tr", ""):
        url, label, is_tr = get(subs, "tr"), "YouTube Türkçe altyazı", True
    else:
        for lang in _pick_lang_order(src_pref):
            if get(subs, lang):
                url, label = get(subs, lang), f"{lang} (elle yazılmış) altyazı"; break
        if not url:
            for lang in _pick_lang_order(src_pref):
                u = auto.get(f"{lang}-orig") and get(auto, f"{lang}-orig") or (lang in auto and get({lang: auto[lang]}, lang))
                if u:
                    url, label = u, f"{lang} (otomatik) altyazı"; break
    if not url and ("tr-orig" in auto or ("tr" in auto and spoken == "tr")):
        u = auto.get("tr-orig") and get(auto, "tr-orig") or get({"tr": auto["tr"]}, "tr")
        if u:
            url, label, is_tr = u, "tr (otomatik) altyazı", True
    if not url:
        raise RuntimeError("altyazı yok")
    j = requests.get(url, timeout=15).json()
    out = []
    for ev in j.get("events", []):
        segs = ev.get("segs")
        if not segs:
            continue
        txt = "".join(s.get("utf8", "") for s in segs)
        if txt.strip():
            out.append((ev.get("tStartMs", 0) / 1000, ev.get("dDurationMs", 0) / 1000, txt))
    return out, label, is_tr

def group_sentences(snips):
    """Parça parça altyazıyı okunabilir cümlelere birleştirir."""
    snips = sorted(snips, key=lambda x: x[0])
    items = []
    for i, (st, du, tx) in enumerate(snips):
        m = SPK.search(tx)
        spk = int(m.group(1)) if m else None
        tx = _clean(tx)
        if not tx:
            continue
        end = st + max(du, 0.3)
        if i + 1 < len(snips):
            end = min(end, max(snips[i + 1][0], st + 0.3))
        items.append([st, end, tx, spk])
    groups, cur = [], None
    last_spk = None
    for st, en, tx, spk in items:
        if spk is not None and cur and spk != last_spk:   # yeni konuşmacı -> yeni cümle
            groups.append(cur); cur = None
        if spk is not None:
            last_spk = spk
        if cur:
            gap = st - cur[1]
            long_ = cur[1] - cur[0]
            ends = re.search(r"[.!?…:]$|[.!?]\"$", cur[2]) is not None
            if gap > 0.8 or long_ > 7.5 or (ends and long_ > 1.2):
                groups.append(cur); cur = None
        if cur is None:
            cur = [st, en, tx, last_spk]
        else:
            cur[1] = max(cur[1], en)
            cur[2] = cur[2] + " " + tx
    if cur:
        groups.append(cur)
    return [{"start": g[0], "end": g[1], "src": g[2], "tr": None, "spk": g[3]} for g in groups]

def translate_all(http, groups, sl, tl=None):
    tl = tl or NATIVE
    """Toplu çeviri (paket paket), satır sayısı tutmazsa tek tek."""
    def gtx(text):
        import ceviri
        return ceviri.translate(text, sl, tl)
    i = 0
    while i < len(groups):
        batch, size = [], 0
        while i + len(batch) < len(groups) and size < 1500 and len(batch) < 40:
            t = groups[i + len(batch)]["src"]; batch.append(t); size += len(t) + 1
        try:
            out = gtx("\n".join(batch)).split("\n")
        except Exception:
            out = []
        if len(out) == len(batch):
            for k, t in enumerate(out):
                groups[i + k]["tr"] = t.strip()
        else:
            for k, t in enumerate(batch):
                try:
                    groups[i + k]["tr"] = gtx(t).strip()
                except Exception:
                    groups[i + k]["tr"] = None
        i += len(batch)
    bad = sum(1 for g in groups if not g.get("tr"))
    log(f"ÇEVİRİ: {len(groups)} cümle, {bad} tanesi çevrilemedi ({sl}->{tl})")

def trim_silence(a, thr=0.01):
    idx = np.where(np.abs(a) > thr)[0]
    if len(idx) == 0:
        return a
    return a[max(0, idx[0] - 240): min(len(a), idx[-1] + 2400)]

# ------------------------------------------------------------------ yerel sunucu (eklentiden gelen bilgi)
class _H(BaseHTTPRequestHandler):
    owner = None
    def log_message(self, *a): pass
    def _ok(self, body=b"ok"):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Private-Network", "true")
        self.send_header("Access-Control-Allow-Headers", "content-type")
        self.end_headers(); self.wfile.write(body)
    def do_OPTIONS(self): self._ok(b"")
    def do_GET(self):
        if self.path.startswith("/speaking"):
            import ekran
            m = re.search(r"g=(\d+)", self.path)
            self._ok(json.dumps({"done": ekran.speech_done(int(m.group(1)) if m else None)}).encode())
            return
        if self.path.startswith("/cfg"):
            c = self.owner.app.cfg
            self._ok(json.dumps({"word_mode": c.get("word_mode", "shift"), "alt_snip": c.get("alt_snip", True),
                                 "ver": "3.1"}).encode())
            return
        self._ok(b"turkce-dublaj")
    def do_POST(self):
        reply = b"ok"
        try:
            n = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(n))
            if self.path.startswith("/subs"):
                k = (data.get('vid'), len(data.get('body') or ''))
                seen = self.owner.__dict__.setdefault("_subs_seen", set())
                if k not in seen:                    # aynı altyazı tekrar tekrar gelirse günlüğü doldurmasın
                    seen.add(k)
                    log(f"SUBS gelen: vid={data.get('vid')} spoken={data.get('spoken')} none={data.get('none')} "
                        f"len={len(data.get('body') or '')} url={str(data.get('url'))[:90]}")
                self.owner.on_subs(data)
            elif self.path.startswith("/ocr"):
                import ekran
                try:
                    from PIL import Image
                    im = Image.open(io.BytesIO(base64.b64decode(data.get("png") or ""))) if data.get("png") else None
                except ImportError:
                    im = None
                if im is None and not (data.get("text") or "").strip():
                    res = {"error": "Pillow eksik: OCR_KUR.bat dosyasını çalıştır"}
                else:
                    res = ekran.process(self.owner.app, im, data.get("text") or "", origin=data.get("page") or "tarayıcı")
                reply = json.dumps(res, ensure_ascii=False).encode("utf-8")
            elif self.path.startswith("/text_tr"):
                import ekran
                res = ekran.process(self.owner.app, None, data.get("text") or "", origin=data.get("page") or "tarayıcı")
                reply = json.dumps(res, ensure_ascii=False).encode("utf-8")
            elif self.path.startswith("/pin"):
                import arsiv
                ok = bool(data.get("id")) and arsiv.pin(data["id"])
                if ok:
                    self.owner.app.post(lambda: getattr(self.owner.app, "archive", None) and self.owner.app.archive.refresh())
                reply = json.dumps({"ok": ok}).encode()
            elif self.path.startswith("/subinfo"):
                self.owner.on_subinfo(data)
            elif self.path.startswith("/say"):
                if data.get("text"):
                    self.owner.app.learner.say(data["text"])
            elif self.path.startswith("/word_add"):
                reply = json.dumps(self.owner.on_word_add(data), ensure_ascii=False).encode("utf-8")
            elif self.path.startswith("/word"):
                reply = json.dumps(self.owner.on_word(data), ensure_ascii=False).encode("utf-8")
            else:
                if self.owner.on_state(data):
                    reply = b"need_subs"
        except Exception:
            log("HATA do_POST " + self.path + "\n" + traceback.format_exc())
        self._ok(reply)

TR_WORDS = {"ve", "bir", "bu", "ile", "için", "ne", "nasıl", "neden", "çok", "en", "da", "de", "mi", "mı", "ama",
            "gibi", "olan", "daha", "her", "şey", "ben", "sen", "biz", "yeni", "türkçe", "bölüm"}

def looks_turkish(text):
    """Başlık/metin Türkçe mi? (ğışçöü harfleri ya da sık Türkçe kelimeler)"""
    t = (text or "").lower()
    if re.search(r"[ğış]", t):
        return True
    words = set(re.findall(r"[a-zçğıöşü]+", t))
    return len(words & TR_WORDS) >= 2 or (len(re.findall(r"[çöü]", t)) >= 2)

def _norm(t):
    return re.sub(r"[^\w]+", " ", (t or "").lower()).strip()

def same_text(a, b):
    """Çeviri aslıyla neredeyse aynı mı? (kaynak zaten Türkçe demektir)"""
    from difflib import SequenceMatcher
    a, b = _norm(a), _norm(b)
    return bool(a) and SequenceMatcher(None, a, b).ratio() >= 0.8

def is_turkish_text(text):
    """Metin büyük ihtimalle Türkçe mi? Kısa metinlerde temkinli."""
    t = (text or "").lower()
    w = re.findall(r"[a-zçğıöşü]+", t)
    if len(w) < 3:
        return False
    hits = len(set(w) & TR_WORDS) + len(re.findall(r"[ğış]", t))
    return hits >= 2 or looks_turkish(t) and len(w) >= 5

def parse_caption_body(body):
    """Oynatıcının indirdiği altyazı (json3 ya da xml) -> [(start, dur, text)]"""
    body = body.strip()
    out = []
    if body.startswith("{"):
        j = json.loads(body)
        for ev in j.get("events", []):
            segs = ev.get("segs")
            if not segs:
                continue
            txt = "".join(x.get("utf8", "") for x in segs)
            if txt.strip():
                out.append((ev.get("tStartMs", 0) / 1000, ev.get("dDurationMs", 0) / 1000, txt))
        return out
    for m in re.finditer(r'<text start="([\d.]+)"(?: dur="([\d.]+)")?[^>]*>(.*?)</text>', body, re.S):
        out.append((float(m.group(1)), float(m.group(2) or 2), re.sub(r"<[^>]+>", "", m.group(3))))
    if not out:
        for m in re.finditer(r'<p t="(\d+)"(?: d="(\d+)")?[^>]*>(.*?)</p>', body, re.S):
            out.append((int(m.group(1)) / 1000, int(m.group(2) or 2000) / 1000, re.sub(r"<[^>]+>", "", m.group(3))))
    return out

# ------------------------------------------------------------------ ana sınıf
class YTDubber:
    def __init__(self, app, engine):
        self.app, self.eng = app, engine
        self.http = requests.Session()
        self.lock = threading.Lock()
        self.st = None            # son durum
        self.st_time = 0.0
        self.vid = None
        self.groups = None        # cümleler
        self.audio = {}           # idx -> np.array
        self.idx = 0
        self.play_until = 0.0
        self.playing_idx = None
        self.loading = False
        self.label = ""
        self.last_expected = None
        self.gen = 0              # video değişince artar
        self.raw = {}             # vid -> (snips, label, is_tr)  (eklentiden gelen altyazılar)
        self.nosubs = set()
        self.failed = set()
        self.last_need = 0.0
        self.not_tr, self.spoken_tr = set(), set()
        _H.owner = self
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", PORT), _H)
            threading.Thread(target=srv.serve_forever, daemon=True).start()
        except Exception as e:
            log(f"SUNUCU açılamadı: {e!r}")
            app.log_sys("⚠ Tarayıcı eklentisiyle bağlantı kurulamadı: program başka bir kopyada açık olabilir. "
                        "Görev Yöneticisi'nde pythonw.exe / python.exe işlemlerini kapatıp programı yeniden açın.")
        self.hb = {}            # her işçinin son nefes zamanı
        self.progress = {}
        self.workers = {}
        import ses as _ses
        self.ses = _ses
        self.player = _ses.Player(TTS_SR)          # sürekli açık ses akışı (kesilmesiz)
        self.synth_tok = 0                         # takılan ses işçisini yenisiyle değiştirmek için
        self.edge_fail = 0                         # Edge sesi art arda kaç kez gelmedi
        self.edge_off_until = 0.0                  # Edge dinlendiriliyor (yedek ses kullanılıyor)
        self.missed = []                           # sesi hazır olmadığı için atlanan cümlelerin zamanları
        self.heals = []
        for name, fn in (("çalma", self._tick_loop), ("ses", self._synth_loop), ("plan", self._ui_loop),
                         ("çeviri", self._translate_loop)):
            self._spawn(name, fn)
        threading.Thread(target=self._supervisor, daemon=True).start()

    # --- eklentiden
    def on_state(self, s):
        """Eklentiden saniyede 4 kez gelir. True dönerse eklenti altyazıyı tekrar yollar."""
        now = time.time()
        prev = prev_t = None
        with self.lock:
            # birden çok YouTube sekmesi varsa: oynayan sekme önceliklidir
            cur = self.st
            if s.get("switched"):
                log(f"SEKME/VİDEO seçildi: {s.get('vid')}  başlık={s.get('title','')[:50]}")
            if cur and s.get("vid") != cur.get("vid") and now - self.st_time < 1.5 and not s.get("switched"):
                # birden çok YouTube sekmesi: önde (görünen) sekme önceliklidir; ikisi de aynıysa oynayan kazanır
                if s.get("hidden") and not cur.get("hidden"):
                    return False
                if bool(s.get("hidden")) == bool(cur.get("hidden")) and s.get("paused") and not cur.get("paused"):
                    return False
            self.st, self.st_time = s, now
            prev, prev_t = getattr(self, "_prev", (None, 0))
            self._prev = (s, now)
        vid = s.get("vid")
        if vid and vid != self.vid:
            log(f"VIDEO değişti: {self.vid} -> {vid}  başlık={s.get('title','')[:60]}  running={self.eng.running}")
            self.vid = vid
            self._reset_video()
            self._begin(vid)
            if vid in self.raw:
                self._use_raw(vid)
        elif vid and self.vs(vid).get("fb"):
            # kendi çevirisine düşmüştük: sayfa yenilendi ya da ileri/geri sarıldıysa YouTube altyazısını yeniden dene
            jumped = False
            if prev and prev.get("vid") == vid and not prev.get("paused"):
                exp = float(prev.get("t", 0)) + (now - prev_t) * float(prev.get("rate") or 1)
                jumped = abs(float(s.get("t", 0)) - exp) > 2.5
            if s.get("boot") or jumped:
                self.app.log_sys("Sayfa yenilendi / video sarıldı — YouTube altyazısı yeniden deneniyor.")
                self._begin(vid)
        if (vid and self._wanted() and self.groups is None and not self._busy()
                and vid not in self.raw and vid not in self.nosubs
                and now - self.last_need > (2 if now - self.vs(vid)["t0"] < 15 else 20)):
            # ilk 15 sn sık sık, sonra 20 sn'de bir sor: YouTube'u boğup "çok istek" engeli yemeyelim;
            # dinleyerek çeviriye düştüysek bile altyazı gelince ona geçeriz
            self.last_need = now
            return True
        return False

    # --- AŞAMA 0: denetçi — işçiler çalışıyor mu, iş akıyor mu? Ölen işçiyi yeniden başlatır, durumu gösterir
    def _spawn(self, name, fn):
        th = threading.Thread(target=fn, daemon=True, name=name)
        th.start()
        self.workers[name] = (th, fn)

    def _supervisor(self):
        last_warn = {}
        while True:
            time.sleep(1.0)
            try:
                for name, (th, fn) in list(self.workers.items()):
                    if not th.is_alive():
                        log(f"DENETÇİ: '{name}' işçisi durmuştu, yeniden başlatıldı")
                        self._spawn(name, fn)
                g = self.groups
                if not g or not self.eng.running or not self.eng.yt_active:
                    continue
                t, paused, _ = self.video_time()
                if paused or t is None:
                    continue
                nxt = next((x for x in g[self.idx:] if x["start"] >= t), None)
                # darboğaz tespiti: yaklaşan cümle hazır değilse hangi aşamada takıldığını yaz
                if nxt and nxt["start"] - t < 2:
                    i = g.index(nxt)
                    stage = None
                    if not nxt.get("tr"):
                        stage = "çeviri"
                    elif i not in self.audio:
                        stage = "ses"
                    if stage and time.time() - last_warn.get(stage, 0) > 10:
                        last_warn[stage] = time.time()
                        log(f"DENETÇİ: yaklaşan cümle #{i} '{stage}' aşamasında bekliyor (t={t:.1f})")
                    # ses işçisi takıldı mı? (12 sn'dir hiçbir şey üretmedi ve sıradaki cümlenin sesi yok)
                    if stage == "ses" and time.time() - self.hb.get("ses", time.time()) > 12:
                        self.heal("ses işçisi 12 sn'dir cevap vermiyor")
                # son 30 sn'de 3+ cümle sesi gelmediği için atlandıysa: kendini toparla
                nowt = time.time()
                self.missed = [x for x in self.missed if nowt - x < 30]
                if len(self.missed) >= 3:
                    self.missed = []
                    self.heal("son 30 sn'de 3 cümlenin sesi yetişmedi")
                n = len(g)
                self.stage_text = (f"altyazı ✓ {n}  ·  çeviri {sum(1 for x in g if x.get('tr'))}/{n}  ·  "
                                   f"ses hazır {sum(1 for k in self.audio if k >= self.idx)}  ·  çalma ✓")
            except Exception:
                log("HATA denetçi\n" + traceback.format_exc())

    # --- tarayıcıda tıklanan kelime: İbranice bilgi kutusu + öğreticiye ekleme
    def on_word(self, d):
        text = (d.get("text") or "").strip()[:80]
        if not text:
            return {}
        mode = self.app.cfg.get("word_mode", "shift")
        pre = bool(d.get("pre"))              # önden hazırlık: göstermeden çevir + sesi hazırla (Shift'e basınca anında)
        if not d.get("force"):
            trig = d.get("trig") or ("hover" if d.get("hover") else "click")   # eski eklenti sürümü trig yollamaz
            if mode == "off" or (pre and mode != "shift") or (not pre and trig != mode):
                return {"off": True}
        if not hasattr(self, "_wcache"):
            from learn import BoundedDict
            self._wcache = BoundedDict(2000)
        if text in self._wcache:
            out = self._wcache[text]
            if d.get("say") and out.get("he") and not pre:
                self.app.learner.say(out["he"])
            return out
        L = self.app.learner
        try:
            if re.search(LEARN_SCRIPT, text):
                tr, _, rm = L._gtx(text, LEARN, NATIVE, rm=True)
                out = {"he": text, "rm": rm, "tr": tr, "src": text}
            else:
                # İbranice + Türkçe aynı anda (iki istek paralel -> yarı süre)
                from concurrent.futures import ThreadPoolExecutor
                with ThreadPoolExecutor(2) as ex:
                    f1 = ex.submit(L._gtx, text, "auto", LEARN, True)
                    f2 = ex.submit(L._gtx, text, "auto", NATIVE)
                    he, rm, _ = f1.result()
                    tr = f2.result()[0]
                out = {"he": he, "rm": rm, "tr": tr, "src": text}
            try:
                from sozluk import LEX
                e = LEX.get(out["he"])
                if e:
                    out["rm"] = e["rm"]; out["root"] = e["root"]
            except Exception:
                pass
        except Exception as e:
            log(f"KELİME çeviri hatası '{text}': {e!r}")
            return {"error": str(e)}            # hatayı önbelleğe alma, sonra tekrar denensin
        self._wcache[text] = out
        if out.get("he"):
            if pre:
                L.prefetch_audio([out["he"]])
            elif d.get("say"):
                L.say(out["he"])
        return out

    def on_word_add(self, d):
        info = self.on_word(dict(d, force=True, hover=False))
        if info.get("he"):
            self.app.post(lambda: self.app.study.add_screen_word(info))
            return {"ok": True}
        return {"ok": False}

    # --- altyazı alma planı: 0 sn eklentiden iste -> 4 sn internetten dene -> 9 sn tekrar iste+dene -> 15 sn olmazsa kendi çevirisi
    def vs(self, vid):
        if not hasattr(self, "_vs"):
            self._vs = {}
        return self._vs.setdefault(vid, {"t0": time.time(), "round": 0, "fb": False})

    def _begin(self, vid):
        self.vs(vid).update({"t0": time.time(), "round": 0, "fb": False})
        self.nosubs.discard(vid); self.failed.discard(vid)
        self.last_need = 0
        self.app.status("YouTube altyazısı alınıyor…")

    def heal(self, reason):
        """Hafif toparlanma (altyazıyı baştan istemeden): takılan ses işçisini yenisiyle değiştir, çalmayı
        şimdiki yere hizala. 1 dk içinde 3. kez gerekirse tam toparlanma yapılır."""
        now = time.time()
        self.heals = [x for x in self.heals if now - x < 60] + [now]
        log(f"KENDİNİ TOPARLA: {reason} (1 dk içinde {len(self.heals)}. kez)")
        if len(self.heals) >= 3:
            self.heals = []
            self.recover("otomatik: " + reason)
            return
        self.synth_tok += 1
        self._spawn("ses", self._synth_loop)
        t = self.video_time()[0]
        if t is not None:
            self._stop_audio()
            self._seek_to(t)
        self.app.status("Dublaj takıldı, kendini toparladı ✓")

    def recover(self, reason="elle"):
        """Kendini toparla: mevcut sekmeyi/videoyu baştan anla, altyazıyı yeniden iste."""
        v = self.vid
        log(f"TOPARLAN ({reason}): vid={v} running={self.eng.running} groups={self.groups is not None} "
            f"raw={list(self.raw)[-3:]} st_age={time.time() - self.st_time:.1f}s")
        self._stop_audio()
        if v:
            self.raw.pop(v, None)
            self.nosubs.discard(v); self.failed.discard(v)
        self._reset_video()
        self.loading = False
        self.eng.yt_active = False
        if v:
            self._begin(v)
        self.app.log_sys(f"Toparlanıyor ({reason}) — sekme yeniden algılanıyor, YouTube altyazısı baştan isteniyor…")
        try:
            self.app.post(self.app.refresh_windows)
        except Exception:
            pass

    def _consistency(self):
        """Yanlış dil yolundaysak (ör. İngilizce videoya İbranice okuma) kendiliğinden toparlan."""
        g, v = self.groups, self.vid
        if not g or not v or getattr(self, "_checked", None) == (v, self.gen):
            return
        self._checked = (v, self.gen)
        title = (self.st or {}).get("title", "")
        he_mode = any(x.get("lang") == "he" for x in g[:5])
        done = self.__dict__.setdefault("_cons_done", set())
        if he_mode and title and not looks_turkish(title) and v not in done and v not in self.spoken_tr:
            # sadece BİR kez; ve yeniden işlerken artık Türkçe sayma (eskiden her saniye baştan başlayıp
            # dublajı kesiyordu)
            done.add(v)
            self.not_tr.add(v)
            self.recover("video Türkçe görünmüyor, İbranice yerine Türkçe dublaja dönülüyor")

    def _plan_tick(self):
        try:
            self._consistency()
        except Exception:
            pass
        v = self.vid
        if v and self._wanted() and self.groups is None and v in self.raw and not self._busy():
            self._use_raw(v)            # altyazı elde ama işlenmemiş (ör. önceki video meşguldü) -> hemen işle
            return
        if not v or not self._wanted() or self.groups is not None or v in self.raw or v in self.nosubs:
            return
        st = self.vs(v)
        if st["fb"]:
            return
        el = time.time() - st["t0"]
        if el > 2 and st["round"] == 0:
            st["round"] = 1
            threading.Thread(target=self._fallback, args=(v, self.gen), daemon=True).start()
        elif el > 6 and st["round"] == 1:
            st["round"] = 2
            self.last_need = 0                                   # eklentiden bir kez daha iste
            self.app.status("YouTube altyazısı tekrar isteniyor…")
            threading.Thread(target=self._fallback, args=(v, self.gen), daemon=True).start()
        elif el > 11 and st["round"] == 2:
            log(f"PLAN: {v} için altyazı gelmedi -> anlık çeviri")
            st["fb"] = True
            self.label = "YouTube altyazısı alınamadı → anlık çeviri"
            self.app.log_sys("YouTube altyazısı gelmedi, anlık (dinleyerek) çeviriye geçildi. "
                             "Videoyu sararsan ya da sayfayı yenilersen tekrar denenecek.")

    def _wanted(self):
        return self.eng.running and self.app.cfg.get("mode", "Otomatik") == "Otomatik"

    SUBINFO = {"bak": "YouTube altyazısı aranıyor…", "var": "YouTube altyazısı var ✓ altyazıdan seslendiriliyor",
               "transkript": "Altyazı YouTube transkriptinden alındı ✓",
               "engel": "YouTube altyazıyı kısıtladı → dinleyerek çeviri (altyazı açılınca ona geçer)"}

    def on_subinfo(self, d):
        """Eklenti altyazı durumunu bildiriyor: arayüzde net göster."""
        st, vid = d.get("st"), d.get("vid")
        if vid and vid == self.vid and st in self.SUBINFO:
            if st == "bak" and (vid in self.raw or self.groups is not None):
                return
            self.app.status(self.SUBINFO[st])
            if st != "bak":
                log(f"ALTYAZI durumu: {vid} -> {st}")

    def on_subs(self, d):
        """Eklenti, YouTube'un kendi oynatıcısının indirdiği altyazıyı yolladı (en hızlı yol)."""
        vid = d.get("vid")
        if not vid:
            m = re.search(r"[?&]v=([\w-]{11})", d.get("url", ""))
            vid = m.group(1) if m else None
        if not vid:
            return
        if d.get("blocked"):
            if not getattr(self, "_blocked_said", False):
                self._blocked_said = True
                log("ALTYAZI ENGELİ: YouTube altyazı adresine 'çok istek' sayfası döndürüyor -> transkript deneniyor")
                self.app.log_sys("YouTube altyazı indirmeyi geçici olarak kısıtlamış (çok istek). Transkript panelinden "
                                 "alınmaya çalışılıyor; olmazsa dinleyerek çeviririm, altyazı açılınca kendiliğinden ona geçerim.")
            return
        if d.get("none"):
            log(f"ALTYAZI YOK: {vid} (YouTube'da bu video için altyazı yok) -> hemen dinleyerek çeviri")
            self.nosubs.add(vid)
            if vid == self.vid and self.groups is None:
                self.label = "bu videoda altyazı yok → dinleme modu"
                self.app.log_sys("Bu videoda altyazı yok. Dinleyerek çeviri devam ediyor.")
            return
        body = d.get("body") or ""
        try:
            snips = parse_caption_body(body)
        except Exception:
            snips = []
        if not snips:
            return
        if vid in self.raw:
            return
        url = d.get("url", "")
        lang = (re.search(r"[?&]lang=([\w-]+)", url) or [None, "?"])[1]
        asr = "kind=asr" in url
        spoken = (d.get("spoken") or "").split("-")[0].lower()
        title = (self.st or {}).get("title", "") if (self.st or {}).get("vid") == vid else ""
        is_tr = lang.split("-")[0] == "tr" and "tlang=" not in url and vid not in self.not_tr and (
            spoken == "tr" or (spoken == "" and looks_turkish(title)))
        if spoken == "tr":
            self.spoken_tr.add(vid)
        self.raw[vid] = (snips, f"{lang} ({'otomatik' if asr else 'elle yazılmış'}) altyazı", is_tr)
        while len(self.raw) > 12:                 # bellek: sadece son videoların altyazısı kalsın
            self.raw.pop(next(iter(self.raw)))
        if vid == self.vid and self.groups is None:
            if self.vs(vid).get("fb"):
                log(f"ALTYAZI sonradan geldi: {vid} -> dinleyerek çeviriden altyazıya geçiliyor")
                self.app.log_sys("YouTube altyazısı bulundu ✓ Dinleyerek çeviri bırakıldı, altyazıdan seslendiriliyor.")
            self._use_raw(vid)

    def _busy(self):
        # eski videonun işlenmesi yeni videoyu engellemesin: sadece AYNI video için meşgul say
        return self.loading and getattr(self, "loading_gen", None) == self.gen

    def _use_raw(self, vid):
        if self._wanted() and not self._busy():
            snips, label, is_tr = self.raw[vid]
            threading.Thread(target=self._process, args=(vid, self.gen, snips, label, is_tr), daemon=True).start()

    def _reset_video(self):
        self.gen += 1
        self.groups, self.audio, self.idx = None, {}, 0
        self.label = ""
        self._stop_audio()

    def covers_current(self):
        """YouTube altyazısı şu anki videoyu karşılıyor mu (ya da karşılamak üzere mi)?"""
        v = self.vid
        if not v or v in self.nosubs:
            return False
        if self.groups is not None:
            return time.time() - self.st_time < 90
        if self.vs(v).get("fb"):
            return False
        if self.app.cfg.get("yt_priority", True):
            # öncelik YouTube altyazısında: altyazı planı bitene kadar (en fazla ~15 sn) dinlemeye düşme
            return time.time() - self.st_time < 90
        return self.connected()

    def connected(self):
        return time.time() - self.st_time < 3

    def video_time(self):
        with self.lock:
            s, t0 = self.st, self.st_time
        if not s:
            return None, True, 1.0
        rate = float(s.get("rate") or 1.0)
        paused = bool(s.get("paused")) or bool(s.get("ad"))
        t = float(s.get("t", 0))
        if not paused:
            t += (time.time() - t0) * rate
        return t, paused, rate

    # --- altyazı yükleme
    def start_session(self):
        if not self.vid or self.groups is not None or self._busy():
            return
        if self.vid in self.raw:
            self._use_raw(self.vid)
        else:
            self._begin(self.vid)

    def _fallback(self, vid, gen):
        """Eklenti altyazı yollamazsa internetten kendimiz çekeriz (plan tarafından çağrılır)."""
        if gen != self.gen or vid in self.raw or self.groups is not None:
            return
        self.app.status("YouTube altyazısı internetten çekiliyor…")
        src = self.app.cfg.get("src_lang", "Otomatik")
        err = None
        for fn in (fetch_with_api, fetch_with_ytdlp):
            if gen != self.gen or vid in self.raw:
                return
            try:
                snips, label, is_tr = fn(vid, src)
                if snips and vid not in self.raw:
                    self.raw[vid] = (snips, label, is_tr)
                    if gen == self.gen:
                        self._use_raw(vid)
                    return
            except Exception as e:
                err = e
        if err is not None and gen == self.gen:
            self.app.status(f"İnternetten altyazı alınamadı ({str(err)[:60]}) — eklenti bekleniyor…")

    def _process(self, vid, gen, snips, label, is_tr):
        """AŞAMA 2: altyazıyı cümlelere böl ve hemen yayına al. Çeviri / ses / çalma ayrı işçilerde, hazır oldukça."""
        log(f"İŞLE: vid={vid} gen={gen}/{self.gen} label={label} is_tr={is_tr} parça={len(snips)}")
        self.loading = True
        self.loading_gen = gen
        self._tr_hits = 0
        try:
            src = self.app.cfg.get("src_lang", "Otomatik")
            groups = group_sentences(snips)
            if is_tr and self.app.cfg.get("tr_to_he", True):
                for g in groups:
                    g["lang"] = "he"; g["sl"], g["tl"] = NATIVE, LEARN
                label = f"{label} → İbranice"
            elif is_tr:
                for g in groups:
                    g["tr"] = g["src"]; g["silent"] = True
            else:
                sl = {"İngilizce": "en", "İbranice": "iw"}.get(src, "auto")
                for g in groups:
                    g["sl"], g["tl"] = sl, NATIVE
                label = f"{label} → Türkçe"
            if gen != self.gen:
                return
            self.groups = groups
            self.vs(vid)["fb"] = False
            self.label = label
            self.app.log_sys(f"YouTube altyazı modu: {label}, {len(groups)} cümle. Çeviri ve ses, video ilerledikçe hazırlanıyor.")
            self.app.status(f"YouTube altyazı modu — {label}")
        finally:
            self.loading = False

    # --- AŞAMA 3: çeviri işçisi — oynatma noktasına en yakın cümlelerden başlar, sarınca kendini yeniden sıralar
    def _translate_loop(self):
        while True:
            try:
                self.hb["tr"] = time.time()
                groups, gen = self.groups, self.gen
                if not groups or not self.eng.running:
                    time.sleep(0.2); continue
                t, _, _ = self.video_time()
                t = t or 0
                # öncelik: şu andan itibaren ilerisi; sonra kalanlar (geri sarınca da hazır olsun)
                # sadece oynatma noktasından önümüzdeki ~3 dakikayı çevir (bütün videoyu değil -> Google'ı yormaz)
                todo = [g for g in groups if g["end"] >= t - 1 and g["start"] <= t + 180
                        and not g.get("tr") and not g.get("silent")][:10]
                if not todo:
                    time.sleep(0.3); continue
                by = {}
                for g in todo:
                    by.setdefault((g.get("sl", "auto"), g.get("tl", NATIVE)), []).append(g)
                for (sl, tl), gs in by.items():
                    translate_all(self.http, gs, sl, tl)
                    if tl == NATIVE:                # canlı çeviride İbranicesi de olsun (aynı paket, tek istek)
                        try:
                            todo_he = [g for g in gs if not g.get("he") and g.get("lang") != "he"]
                            if todo_he:
                                import ceviri
                                outs = ceviri.translate("\n".join(g["src"] for g in todo_he), sl, LEARN).split("\n")
                                if len(outs) == len(todo_he):
                                    for g, h in zip(todo_he, outs):
                                        g["he"] = h.strip()
                        except Exception as e:
                            log(f"ÇEVİRİ (İbranice) hata: {e!r}")
                    for g in gs:
                        if tl == NATIVE and g.get("lang") != "he" and (
                                (g.get("tr") and same_text(g["src"], g["tr"])) or is_turkish_text(g["src"])):
                            # kaynak zaten Türkçe: Türkçeyi Türkçe seslendirme
                            g["tr"] = g["src"]; g["silent"] = True
                            self._tr_hits = getattr(self, "_tr_hits", 0) + 1
                            continue
                        if not g.get("tr"):
                            g["fail"] = g.get("fail", 0) + 1
                            if g["fail"] >= 3:
                                g["tr"] = g["src"]     # 3 kez olmadıysa aslını oku, takılıp kalma
                if gen != self.gen:
                    continue
                if getattr(self, "_tr_hits", 0) >= 4 and getattr(self, "_tr_switched", None) != gen:
                    # birkaç cümle üst üste Türkçe çıktı: bütün videoyu Türkçe say
                    self._tr_switched = gen
                    he = self.app.cfg.get("tr_to_he", True)
                    for g in groups:
                        if g.get("lang") == "he":
                            continue
                        if he:
                            g.pop("silent", None); g["tr"] = None
                            g["lang"] = "he"; g["sl"], g["tl"] = NATIVE, LEARN
                        else:
                            g["tr"] = g["src"]; g["silent"] = True
                    log(f"AKIL: video Türkçe anlaşıldı -> {'İbranice' if he else 'sadece altyazı'}")
                    self.app.log_sys("Video Türkçe anlaşıldı: Türkçe seslendirme yapılmıyor" + (" (İbraniceye çevriliyor)." if he else "."))
                self.progress["tr"] = sum(1 for g in groups if g.get("tr"))
            except Exception:
                log("HATA çeviri işçisi\n" + traceback.format_exc())
                time.sleep(1)

    # --- önceden seslendirme
    def _synth_loop(self):
        import edge_tts, miniaudio
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        async def batch(items):
            return await asyncio.gather(*[make(*it) for it in items], return_exceptions=True)
        async def edge(text, rate, voice, pitch):
            com = edge_tts.Communicate(text, voice, rate=f"{'+' if rate >= 0 else ''}{int(rate)}%", pitch=pitch)
            b = bytearray()
            async for ch in com.stream():
                if ch["type"] == "audio":
                    b.extend(ch["data"])
            pcm = miniaudio.decode(bytes(b), output_format=miniaudio.SampleFormat.SIGNED16, nchannels=1, sample_rate=TTS_SR)
            return trim_silence(np.frombuffer(pcm.samples, np.int16).astype(np.float32) / 32768.0)
        async def one(text, rate, voice, pitch, lang="tr"):
            """Önce Edge sesi (zaman sınırlı, 1 kez tekrar). Gelmezse Google sesi, o da olmazsa Windows sesi.
            Edge art arda 3 kez gelmezse 1 dk dinlendirilir: dublaj susmasın."""
            if time.time() >= self.edge_off_until:
                for attempt in range(2):
                    try:
                        a = await asyncio.wait_for(edge(text, rate, voice, pitch), timeout=7 if attempt == 0 else 9)
                        if len(a) > TTS_SR // 10:
                            self.edge_fail = 0
                            return self.ses.polish(a)
                    except Exception as e:
                        log(f"SES Edge hata ({attempt + 1}. deneme): {e!r}")
                self.edge_fail += 1
                if self.edge_fail >= 3:
                    self.edge_off_until = time.time() + 60
                    log("SES: Edge sesi art arda gelmedi -> 60 sn yedek sesle devam")
                    self.app.log_sys("Seslendirme servisi yavaşladı: dublaj kesilmesin diye 1 dk yedek sesle devam ediliyor.")
            loop_ = asyncio.get_running_loop()
            a, name = await loop_.run_in_executor(None, self.ses.fallback_tts, text, lang)
            if a is None:
                raise RuntimeError("hiçbir ses servisi cevap vermedi")
            log(f"SES yedek ({name}) kullanıldı")
            sp = 1 + max(0.0, float(rate)) / 100
            if sp > 1.03:
                a = self.ses.tsm(a, sp)
            return self.ses.polish(trim_silence(a))
        async def make(i, g, gen, vrate):
            vm = self.app.cfg.get("voice_mode", "Karakterlere göre")
            if g.get("silent") or (g.get("lang") == "he" and not self.app.cfg.get("tr_he_voice", True)):
                if gen == self.gen:
                    self.audio[i] = np.zeros(int(TTS_SR * 0.05), np.float32)   # sadece altyazı
                return
            voice = NATIVE_VOICE_FEMALE if vm == "Hep kadın" else NATIVE_VOICE_MALE
            pitch = "+0Hz"
            if vm == "Karakterlere göre" and g.get("spk") is not None:   # altyazıda konuşmacı yazıyorsa her birine farklı ses
                voice, pitch = [(NATIVE_VOICE_MALE, "+0Hz"), (NATIVE_VOICE_MALE, "-10Hz"), (NATIVE_VOICE_FEMALE, "+0Hz"),
                                (NATIVE_VOICE_MALE, "+8Hz"), (NATIVE_VOICE_FEMALE, "+8Hz")][g["spk"] % 5]
            if g.get("lang") == "he":
                voice, pitch = (LEARN_VOICE_FEMALE if vm == "Hep kadın" else LEARN_VOICE_MALE), "+0Hz"
                if vm == "Karakterlere göre" and g.get("spk") is not None:
                    voice = [LEARN_VOICE_MALE, LEARN_VOICE_FEMALE][g["spk"] % 2]
            base = float(self.app.cfg.get("rate", 15)) + (vrate - 1.0) * 100
            slot = (self._next_start(i) - g["start"]) / vrate - 0.08
            # AKILLI HIZ: önceki cümlelerden öğrenilen konuşma hızıyla tahmin et; sığmayacaksa baştan hızlı üret (tek seferde)
            lk = g.get("lang", "tr")
            if not hasattr(self, "_cps"):
                self._cps = {}
            cps = self._cps.get(lk)
            n = len(g["tr"])
            r0 = base
            if cps and slot > 0.4 and n > 8:
                if n / (cps * (1 + base / 100)) > slot * 1.03:
                    r0 = min(n / (cps * slot) * 100 - 100 + 4, 90)
            a = await one(g["tr"], r0, voice, pitch, lk)
            dur = len(a) / TTS_SR
            if dur > 0.4 and n > 8:
                c = n / (dur * (1 + r0 / 100))
                self._cps[lk] = c if not cps else cps * 0.8 + c * 0.2
            t_now = self.video_time()[0] or 0
            if slot > 0.4 and dur > slot * 1.05 and g["start"] - t_now > 3:   # zaman varsa: yine sığmıyorsa hızlandırıp yeniden üret
                need = (1 + r0 / 100) * dur / slot
                newr = min(need * 100 - 100, 90)
                if newr > r0 + 3:
                    a = await one(g["tr"], newr, voice, pitch, lk)
            if gen == self.gen:
                self.audio[i] = a
            if self.app.cfg.get("learn_he") and getattr(self.app, "learner", None):
                self.app.learner.prefetch(g["src"] if g.get("lang") == "he" else g["tr"])
        my_tok = self.synth_tok
        while True:
            if my_tok != self.synth_tok:          # yerine yenisi başlatıldı (takılmıştı): bu işçi biter
                log("SES işçisi değiştirildi, eskisi kapandı")
                return
            try:
                if not (self.eng.running and self.eng.yt_active and self.groups):
                    self.hb["ses"] = time.time()
                    time.sleep(0.15); continue
                gen, groups = self.gen, self.groups
                t, paused, vrate = self.video_time()
                self.hb["ses"] = time.time()
                todo = []
                for i in range(self.idx, len(groups)):
                    g = groups[i]
                    if g["start"] > (t or 0) + 40 or len(todo) >= 5:
                        break
                    if i not in self.audio and g.get("tr") and g["end"] >= (t or 0) - 0.5:
                        todo.append(i)
                if not todo:
                    time.sleep(0.1); continue
                res = loop.run_until_complete(batch([(i, groups[i], gen, vrate) for i in todo]))
                self.progress["ses"] = len(self.audio)
                log(f"SES üretildi: {todo} -> hata {sum(isinstance(r, Exception) for r in res)}")
                for r in res:
                    if isinstance(r, Exception):
                        log(f"HATA ses: {r!r}")
                        self.app.log_sys(f"Seslendirme hatası: {r}")
                        time.sleep(1)
                        break
            except Exception as e:
                log("HATA synth\n" + traceback.format_exc())
                self.app.log_sys(f"Seslendirme hatası: {e}")
                time.sleep(1)

    def _next_start(self, i):
        g = self.groups
        if i + 1 < len(g):
            return max(g[i + 1]["start"], g[i]["start"] + 0.5)
        return g[i]["end"] + 1.5

    # --- zamanlayıcı: her cümleyi videodaki anında çal
    def _stop_audio(self):
        try:
            self.player.stop()
        except Exception:
            pass
        self.play_until = 0.0
        self.playing_idx = None

    def _seek_to(self, t):
        g = self.groups
        if not g:
            self.idx = 0; return
        i = 0
        while i < len(g) and g[i]["end"] < t:
            i += 1
        self.idx = i

    def _tick_loop(self):
        import sounddevice as sd
        was_paused = False
        while True:
            try:
                time.sleep(0.03)
                use = (self.eng.running and self.app.cfg.get("mode", "Otomatik") == "Otomatik"
                       and self.connected() and self.groups is not None)
                if use != self.eng.yt_active:
                    self.eng.yt_active = use
                    if not use:
                        self._stop_audio()
                if not use:
                    self.last_expected = None
                    continue
                t, paused, vrate = self.video_time()
                now = time.time()
                # ileri/geri sarma tespiti
                if self.last_expected is not None and abs(t - self.last_expected) > 1.2:
                    self._stop_audio()
                    self._seek_to(t)
                self.last_expected = t
                if paused:
                    if not was_paused:
                        self._stop_audio()
                        self.eng.ducker.duck(False)
                    was_paused = True
                    continue
                if was_paused:
                    was_paused = False
                    self._seek_to(t)
                g = self.groups
                busy = self.play_until > now
                if not busy:
                    self.playing_idx = None
                    if self.eng.ducker.ducked and now - self.play_until > 0.5:
                        self.eng.ducker.duck(False)
                # geçmiş cümleleri atla: önceki cümle hâlâ okunuyorsa hemen atma, 3.5 sn'ye kadar arkasından
                # (hızlandırarak) oku. Sesi gelmediği için atlananları say -> takılma tespiti
                while self.idx < len(g) and (g[self.idx]["end"] < t - 3.5 or
                                             (g[self.idx]["start"] < t - 4.0 and self.idx not in self.audio)):
                    gi = g[self.idx]
                    if self.idx not in self.audio and gi.get("tr") and not gi.get("silent") and t - gi["start"] < 30:
                        self.missed.append(now)
                    self.idx += 1
                if len(self.audio) > 60:        # bellek: geride kalan sesleri at
                    for k in [k for k in list(self.audio) if k < self.idx - 1]:
                        self.audio.pop(k, None)
                if self.idx >= len(g) or busy:
                    continue
                cur = g[self.idx]
                if cur["start"] <= t + 0.05 and self.idx in self.audio:
                    a = self.audio.pop(self.idx)
                    late = t - cur["start"]
                    # geride kaldıysak ya da sıradaki cümleye kadar sığmıyorsa: kesme yok, perdeyi bozmadan hızlandır
                    nxt = g[self.idx + 1]["start"] if self.idx + 1 < len(g) else cur["end"] + 2.0
                    avail = max(0.6, (nxt - t) / max(0.5, vrate or 1.0))
                    dur = len(a) / TTS_SR
                    speed = 1.0
                    if dur > avail * 1.04:
                        speed = min(1.35 if late < 1.5 else 1.5, dur / avail)
                    if speed > 1.03:
                        a = self.ses.tsm(a, speed)
                    self.eng.ducker.exe = self.eng.ducker.exe or "brave.exe"
                    self.eng.ducker.level = self.app.cfg["duck"] / 100.0
                    # sadece altyazı (Türkçe video + İbranice seslendirme kapalı): videonun sesine dokunma, ses çalma
                    subs_only = cur.get("silent") or (cur.get("lang") == "he" and not self.app.cfg.get("tr_he_voice", True)) or self.app.cfg.get("dub_mute", False)
                    if not subs_only:
                        self.eng.ducker.duck(True)
                    try:
                        if subs_only:
                            self.play_until = now + 0.05
                        else:
                            log(f"ÇAL: #{self.idx} t={t:.1f} '{cur['tr'][:40]}'")
                            self.player.play(a, self.app.cfg["volume"] / 100.0)
                            self.play_until = now + len(a) / TTS_SR
                        self.playing_idx = self.idx
                    except Exception as e:
                        self.app.log_sys(f"Çalma hatası: {e}")
                    self.app.set_latency_text(f"Altyazı modu · fark: {max(late, 0):.1f} sn")
                    if cur.get("lang") == "he":
                        # öğrenme altyazısı açıksa Türkçe kaynağı ver (renkli İbranice eşleşme kendiliğinden gelir)
                        sub = cur["src"] if self.app.cfg.get("learn_he") else cur["tr"]
                        self.app.log_pair(cur["src"], cur["tr"], "TR→İbranice", now, sub=sub)
                    else:
                        self.app.log_pair(cur["src"], cur["tr"], "altyazı", now, he=cur.get("he"))
                    self.idx += 1
            except Exception:
                log("HATA tick\n" + traceback.format_exc())
                time.sleep(0.5)

    def _ui_loop(self):
        n = 0
        while True:
            time.sleep(0.5)
            try:
                self._plan_tick()
            except Exception:
                log("HATA plan\n" + traceback.format_exc())
            n += 1
            if n % 2:
                continue
            if self.connected():
                vid = self.vid or "-"
                txt = f"Tarayıcı eklentisi bağlı ✓   video: {vid}"
                if self.eng.yt_active:
                    txt += "   •  ALTYAZI MODU  ·  " + getattr(self, "stage_text", "")
                elif self.loading:
                    txt += "   •  altyazı hazırlanıyor…"
                elif self.label:
                    txt += f"   •  {self.label}"
                self.app.set_ext_status(txt, True)
            else:
                self.app.set_ext_status("Tarayıcı eklentisi bağlı değil (YouTube altyazı modu için eklentiyi kur)", False)
