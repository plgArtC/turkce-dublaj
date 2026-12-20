# -*- coding: utf-8 -*-
"""Ekran alıntısından çeviri (v3).
 - ✂ düğmesi / F8: ekranın istediğin bölümünü fareyle seç (Windows Ekran Alıntısı gibi).
 - Tarayıcıda Alt + sürükle: eklenti seçilen alanı yollar.
 - Yazıyı Windows'un kendi OCR'ı okur (bilgisayarda, internet beklemez). Hebrew/İngilizce/Türkçe.
   OCR yoksa yedek olarak internetteki OCR.space kullanılır (İbranice hariç).
 - İngilizce / İbranice -> Türkçe, Türkçe -> İbranice. Sonuç sesli okunur, log'a yazılır,
   kesilen görüntü panoya kopyalanır (Ctrl+V ile istediğin yere yapıştır)."""
import io, re, time, base64, threading, asyncio, ctypes
import tkinter as tk

HEB = re.compile(r"[\u0590-\u05FF]")
LAT = re.compile(r"[A-Za-zÇĞİÖŞÜçğıöşü]")
_ENG = {}
_lock = threading.Lock()

def _log(m):
    try:
        import ytmode
        ytmode.log(m)
    except Exception:
        pass

# ------------------------------------------------------------------ Windows OCR
def _mods():
    try:
        import winsdk.windows.media.ocr as ocr
        import winsdk.windows.globalization as glob
        import winsdk.windows.graphics.imaging as imaging
        import winsdk.windows.storage.streams as streams
    except ImportError:
        import winrt.windows.media.ocr as ocr
        import winrt.windows.globalization as glob
        import winrt.windows.graphics.imaging as imaging
        import winrt.windows.storage.streams as streams
    return ocr, glob, imaging, streams

def engines():
    with _lock:
        if _ENG:
            return _ENG
        ocr, glob, _, _ = _mods()
        tags = [l.language_tag for l in ocr.OcrEngine.available_recognizer_languages]
        def mk(prefix):
            for t in tags:
                if t.lower().startswith(prefix):
                    e = ocr.OcrEngine.try_create_from_language(glob.Language(t))
                    if e:
                        return e
            return None
        _ENG["he"] = mk("he")
        _ENG["lat"] = mk("tr") or mk("en") or ocr.OcrEngine.try_create_from_user_profile_languages()
        _ENG["tags"] = tags
        _log(f"OCR dilleri: {tags}")
        return _ENG

def ocr_status():
    """Sistem sekmesi / log için: hangi OCR dilleri hazır?"""
    try:
        e = engines()
        return {"ok": bool(e.get("lat")), "he": bool(e.get("he")), "tags": e.get("tags", [])}
    except Exception as ex:
        return {"ok": False, "he": False, "tags": [], "err": repr(ex)}

def _bitmap(im):
    _, _, imaging, streams = _mods()
    w, h = im.size
    for fmt, mode, alpha in ((imaging.BitmapPixelFormat.BGRA8, "BGRA", imaging.BitmapAlphaMode.PREMULTIPLIED),
                             (imaging.BitmapPixelFormat.RGBA8, "RGBA", imaging.BitmapAlphaMode.STRAIGHT)):
        try:
            raw = im.convert("RGBA").tobytes("raw", mode)
            dw = streams.DataWriter()
            try:
                dw.write_bytes(raw)
            except TypeError:
                dw.write_bytes(list(raw))
            bmp = imaging.SoftwareBitmap(fmt, w, h, alpha)
            bmp.copy_from_buffer(dw.detach_buffer())
            return bmp
        except Exception as ex:
            err = ex
    raise err

def _recognize(engine, im):
    bmp = _bitmap(im)
    async def run():
        return await engine.recognize_async(bmp)
    res = asyncio.run(run())
    return "\n".join(l.text for l in res.lines).strip()

def _prep(im):
    """Küçük yazılar için büyüt (OCR çok daha iyi okur)."""
    from PIL import Image
    w, h = im.size
    k = 1
    if h < 120 or w < 300:
        k = 3
    elif h < 400 or w < 900:
        k = 2
    if k > 1:
        im = im.resize((w * k, h * k), Image.LANCZOS)
    return im

def ocr_image(im):
    """Görüntüdeki yazı -> (metin, 'win'|'bulut'). İbranice ve Latin motorlarının ikisini de dener, iyi olanı seçer."""
    im = _prep(im)
    try:
        e = engines()
        best, score = "", -1
        if e.get("lat"):
            t = _recognize(e["lat"], im)
            best, score = t, len(LAT.findall(t))
        if e.get("he"):
            t = _recognize(e["he"], im)
            sc = len(HEB.findall(t)) * 1.3
            if sc > score:
                best, score = t, sc
        if best:
            return best, "win"
    except Exception as ex:
        _log(f"OCR (Windows) hata: {ex!r}")
    return _ocr_cloud(im), "bulut"

def _ocr_cloud(im):
    import requests
    b = io.BytesIO()
    im.convert("RGB").save(b, "JPEG", quality=90)
    data = "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
    try:
        r = requests.post("https://api.ocr.space/parse/image",
                          data={"apikey": "helloworld", "base64Image": data, "language": "eng", "OCREngine": "2",
                                "scale": "true"}, timeout=25)
        j = r.json()
        return "\n".join(p.get("ParsedText", "") for p in j.get("ParsedResults") or []).strip()
    except Exception as ex:
        _log(f"OCR (bulut) hata: {ex!r}")
        return ""

# ------------------------------------------------------------------ akıllı çeviri yönü
def _tidy(text):
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    if not lines:
        return ""
    if len(lines) > 3 and sum(len(l) for l in lines) / len(lines) < 22:
        return "\n".join(lines)                 # menü/liste gibi kısa satırlar: satır satır kalsın
    out = " ".join(lines)
    return re.sub(r"(\w)- (\w)", r"\1\2", out)  # satır sonunda bölünmüş kelimeleri birleştir

def smart_translate(text):
    """İbranice / İngilizce (ve diğerleri) -> Türkçe; Türkçe -> İbranice."""
    import ceviri, ytmode
    text = _tidy(text)
    if not text:
        return None
    if len(HEB.findall(text)) >= max(2, 0.3 * len(re.sub(r"\W", "", text))):
        return {"text": text, "tr": ceviri.translate(text, "iw", "tr"), "src": "iw", "dst": "tr", "rm": ""}
    out, src = ceviri.detect_translate(text, "tr")
    if src == "tr" or (src == "auto" and ytmode.is_turkish_text(text)) or ytmode.same_text(text, out):
        he, rm = "", ""
        try:
            from learn import Learner
            import onbellek
            k = onbellek.key("L", "tr", "iw", 1, text)
            v = onbellek.get(k)
            if v:
                he, rm = v[0], v[1]
            else:
                j = ceviri._gtx_raw(text, "tr", "iw", ["t", "rm"])
                he = "".join(p[0] for p in j[0] if p and p[0])
                for p in j[0]:
                    if p and p[0] is None and len(p) >= 3:
                        rm = p[2] or ""
                onbellek.put(k, [he, rm, ""])
        except Exception:
            he = ceviri.translate(text, "tr", "iw")
        return {"text": text, "tr": he, "src": "tr", "dst": "iw", "rm": rm if len(rm) < 400 else ""}
    return {"text": text, "tr": out, "src": src, "dst": "tr", "rm": ""}

# ------------------------------------------------------------------ pano (Ctrl+V)
def copy_image(im):
    """Görüntüyü Windows panosuna koy (Ctrl+V ile her yere yapıştırılır)."""
    try:
        b = io.BytesIO()
        im.convert("RGB").save(b, "BMP")
        data = b.getvalue()[14:]                  # BITMAPFILEHEADER at -> CF_DIB
        k32, u32 = ctypes.windll.kernel32, ctypes.windll.user32
        k32.GlobalAlloc.restype = ctypes.c_void_p
        k32.GlobalAlloc.argtypes = [ctypes.c_uint, ctypes.c_size_t]
        k32.GlobalLock.restype = ctypes.c_void_p
        k32.GlobalLock.argtypes = [ctypes.c_void_p]
        k32.GlobalUnlock.argtypes = [ctypes.c_void_p]
        u32.SetClipboardData.argtypes = [ctypes.c_uint, ctypes.c_void_p]
        u32.SetClipboardData.restype = ctypes.c_void_p
        for _ in range(10):
            if u32.OpenClipboard(None):
                break
            time.sleep(0.05)
        else:
            return False
        try:
            u32.EmptyClipboard()
            h = k32.GlobalAlloc(0x0042, len(data))       # GMEM_MOVEABLE | GMEM_ZEROINIT
            p = k32.GlobalLock(h)
            ctypes.memmove(p, data, len(data))
            k32.GlobalUnlock(h)
            ok = bool(u32.SetClipboardData(8, h))        # CF_DIB
            # pano geçmişine (Win+V) ve buluta eklenmesin: geçmişte resimler birikip şişmesin
            u32.RegisterClipboardFormatW.restype = ctypes.c_uint
            for name in ("CanIncludeInClipboardHistory", "CanUploadToCloudClipboard"):
                fmt = u32.RegisterClipboardFormatW(name)
                h2 = k32.GlobalAlloc(0x0042, 4)
                ctypes.memmove(k32.GlobalLock(h2), (ctypes.c_uint32 * 1)(0), 4)
                k32.GlobalUnlock(h2)
                u32.SetClipboardData(fmt, h2)
            return ok
        finally:
            u32.CloseClipboard()
    except Exception as ex:
        _log(f"PANO hata: {ex!r}")
        return False

# ------------------------------------------------------------------ ortak iş: görüntü -> yazı -> çeviri -> ses + log
def process(app, im, dom_text="", origin="ekran"):
    t0 = time.time()
    clip = copy_image(im) if im is not None else False
    if dom_text and dom_text.strip():
        text, how = dom_text, "sayfa"
    elif im is not None:
        text, how = ocr_image(im)
    else:
        return {"error": "görüntü yok"}
    if not text.strip():
        st = ocr_status()
        msg = "yazı bulunamadı"
        if not st.get("ok"):
            msg = "Windows OCR kurulu değil: OCR_KUR.bat çalıştır"
        app.log_sys(f"✂ Ekran alıntısı: {msg}.")
        return {"error": msg, "clip": clip}
    try:
        res = smart_translate(text)
    except Exception as ex:
        _log(f"EKRAN çeviri hata: {ex!r}")
        return {"error": "çeviri yapılamadı (internet?)", "clip": clip, "text": text}
    if not res or not res.get("tr"):
        return {"error": "çeviri yapılamadı", "clip": clip}
    res.update({"ocr": how != "sayfa", "how": how, "clip": clip, "ms": int((time.time() - t0) * 1000), "origin": origin})
    if im is not None:
        try:                                   # son alıntılara kaydet (sınırlı: en çok 40 tane / 3 gün; 📌 ile arşive)
            import arsiv
            res["id"] = arsiv.save(im, res)
            app.post(lambda: getattr(app, "archive", None) and app.archive.refresh())
        except Exception as ex:
            _log(f"ARŞİV kayıt hata: {ex!r}")
    try:
        _speak(app, res)
    except Exception:
        pass
    app.post(lambda: app.log_ocr(res))
    im = None
    return res

import queue as _queue
_spk_q = _queue.Queue()
_spk = {"thread": None, "gen": 0, "done": 0}     # done: okuması biten (ya da kesilen) son alıntı

def speech_done(g):
    """g numaralı alıntının okuması bitti mi? (yeni alıntı geldiyse eskisi bitmiş sayılır)"""
    return g is None or _spk["done"] >= g or _spk["gen"] > g

def _speak(app, res, force=False):
    """Çeviriyi sesli oku (kendi ses hattı: dublaj ya da kelime sesleri bunu kesmez)."""
    from dil import NATIVE_VOICE_MALE, NATIVE_VOICE_FEMALE, LEARN_VOICE_MALE, LEARN_VOICE_FEMALE
    if not force and not app.cfg.get("snip_voice", True):
        return
    fem = app.cfg.get("voice_mode") == "Hep kadın"
    if res["dst"] == "tr":
        v = NATIVE_VOICE_FEMALE if fem else NATIVE_VOICE_MALE
        rate = f"+{int(app.cfg.get('rate', 10))}%"
    else:
        v = LEARN_VOICE_FEMALE if fem else LEARN_VOICE_MALE
        rate = "-5%"
    vol = max(0.2, min(1.5, app.cfg.get("volume", 100) / 100.0))
    _spk["gen"] += 1
    res["speak_gen"] = _spk["gen"]
    _spk_q.put((_spk["gen"], res["tr"][:1500], v, rate, vol))
    if _spk["thread"] is None or not _spk["thread"].is_alive():
        _spk["thread"] = threading.Thread(target=_speaker, daemon=True, name="alinti-ses")
        _spk["thread"].start()

def _speaker():
    import numpy as np
    try:
        import edge_tts, miniaudio, sounddevice as sd
    except Exception as ex:
        _log(f"HATA alıntı sesi (modül): {ex!r}")
        return
    async def synth(text, v, rate):
        com = edge_tts.Communicate(text, v, rate=rate)
        b = bytearray()
        async for ch in com.stream():
            if ch["type"] == "audio":
                b.extend(ch["data"])
        pcm = miniaudio.decode(bytes(b), output_format=miniaudio.SampleFormat.SIGNED16, nchannels=1, sample_rate=24000)
        return np.frombuffer(pcm.samples, np.int16).astype(np.float32) / 32768.0
    stream = None
    while True:
        gen, text, v, rate, vol = _spk_q.get()
        # cümle cümle: ilk cümle hemen okunmaya başlar, sonrakiler o sırada hazırlanır
        parts = [p for p in re.split(r"(?<=[.!?;:…])\s+|\n+", text) if p.strip()]
        merged = []
        for p in parts:                       # çok kısa parçaları birleştir
            if merged and len(merged[-1]) < 40:
                merged[-1] += " " + p
            else:
                merged.append(p)
        try:
            if stream is None:
                stream = sd.OutputStream(samplerate=24000, channels=1, dtype="float32")
                stream.start()
            q = _queue.Queue()
            def prod(merged=merged, gen=gen, v=v, rate=rate, q=q):   # üretici: parçaları sırayla seslendirir (okuma sürerken sıradaki hazırlanır)
                lp = asyncio.new_event_loop()
                try:
                    for p in merged:
                        if gen != _spk["gen"]:
                            break
                        q.put(lp.run_until_complete(synth(p, v, rate)))
                except Exception as ex:
                    q.put(ex)
                finally:
                    q.put(None)
                    lp.close()
            threading.Thread(target=prod, daemon=True).start()
            while True:
                a = q.get()
                if a is None:
                    break
                if isinstance(a, Exception):
                    raise a
                a = a * vol
                for i in range(0, len(a), 2400):
                    if gen != _spk["gen"]:            # yeni alıntı geldi: bunu kes
                        break
                    stream.write(a[i:i + 2400].reshape(-1, 1))
            _log(f"SES (alıntı): {len(merged)} parça okundu")
            _spk["done"] = max(_spk["done"], gen)
        except Exception as ex:
            _spk["done"] = max(_spk["done"], gen)
            _log(f"HATA alıntı sesi: {ex!r}")
            try:
                stream and stream.close()
            except Exception:
                pass
            stream = None

def _restore_sub(app):
    """Alıntı penceresi / kartı kapanınca altyazı aracını geri öne getir."""
    try:
        sub = getattr(app, "sub", None)
        if sub is not None:
            app.after(40, sub.reassert)
            app.after(400, sub.reassert)
    except Exception:
        pass

# ------------------------------------------------------------------ masaüstü alıntı penceresi
class Snipper(tk.Toplevel):
    """Tüm ekranın görüntüsünü alır, karartıp gösterir; fareyle seçilen alanı keser."""
    active = None

    def __init__(self, app):
        from PIL import ImageGrab, ImageTk, ImageEnhance
        self.full = ImageGrab.grab()
        super().__init__(app)
        Snipper.active = self
        self.app = app
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        W, H = self.full.size
        self.geometry(f"{W}x{H}+0+0")
        self.cv = tk.Canvas(self, width=W, height=H, highlightthickness=0, bd=0, cursor="crosshair", bg="black")
        self.cv.pack(fill="both", expand=True)
        self._ImageTk = ImageTk
        self.dim = ImageTk.PhotoImage(ImageEnhance.Brightness(self.full).enhance(0.55))
        self.cv.create_image(0, 0, image=self.dim, anchor="nw")
        self.cv.create_text(W // 2, 28, text="✂  Çevrilecek alanı fareyle seç   ·   Esc: vazgeç", fill="#EEF0F6",
                            font=("Segoe UI Semibold", 13))
        self.sel = None
        self.bright = None
        self._last = 0
        self.cv.bind("<ButtonPress-1>", self._p)
        self.cv.bind("<B1-Motion>", self._m)
        self.cv.bind("<ButtonRelease-1>", self._r)
        self.bind("<Escape>", lambda e: self.close())
        self.bind("<Button-3>", lambda e: self.close())
        self.focus_force()
        self.after(50, self.focus_force)

    def _p(self, e):
        self.x0, self.y0 = e.x, e.y

    def _m(self, e):
        x0, y0, x1, y1 = min(self.x0, e.x), min(self.y0, e.y), max(self.x0, e.x), max(self.y0, e.y)
        cv = self.cv
        if self.sel is None:
            self.sel = cv.create_rectangle(x0, y0, x1, y1, outline="#8FC8FF", width=2)
        cv.coords(self.sel, x0, y0, x1, y1)
        now = time.time()
        if now - self._last > 0.03 and x1 - x0 > 2 and y1 - y0 > 2:      # seçilen yer aydınlık görünsün
            self._last = now
            self._bimg = self._ImageTk.PhotoImage(self.full.crop((x0, y0, x1, y1)))
            if self.bright is None:
                self.bright = cv.create_image(x0, y0, image=self._bimg, anchor="nw")
            else:
                cv.coords(self.bright, x0, y0)
                cv.itemconfigure(self.bright, image=self._bimg)
            cv.tag_raise(self.sel)

    def _r(self, e):
        x0, y0, x1, y1 = min(self.x0, e.x), min(self.y0, e.y), max(self.x0, e.x), max(self.y0, e.y)
        crop = self.full.crop((x0, y0, x1, y1)) if (x1 - x0 >= 6 and y1 - y0 >= 6) else None
        self.close()
        if crop is None:
            return
        app = self.app
        card = ResultCard(app, (x0, y0, x1, y1))
        def work():
            res = process(app, crop, origin="ekran")
            app.post(lambda: card.winfo_exists() and card.fill(res))
        threading.Thread(target=work, daemon=True).start()

    def close(self):
        Snipper.active = None
        self.full = self.dim = self._bimg = None        # büyük ekran görüntüsü bellekte kalmasın
        try:
            self.destroy()
        except Exception:
            pass
        _restore_sub(self.app)

def start_snip(app):
    if Snipper.active is not None:
        return
    try:
        Snipper(app)
    except ImportError:
        app.log_sys("✂ Ekran alıntısı için Pillow gerekli: OCR_KUR.bat dosyasını çalıştır.")
    except Exception as ex:
        app.log_sys(f"✂ Ekran alıntısı açılamadı: {ex}")

# ------------------------------------------------------------------ sonuç kartı (seçilen yerin yanında)
LANG = {"en": "İngilizce", "iw": "İbranice", "he": "İbranice", "tr": "Türkçe", "auto": "?"}

class ResultCard(tk.Toplevel):
    """Sonuç kartı: okuma bittikten 1 sn sonra yavaşça kaybolur (üst üste yığılmasın).
    Fare üstündeyken beklenir; elle taşınırsa açık kalır (✕ ile kapanır). Aynı anda tek kart."""
    KEY = "#010203"
    BG = "#15161D"
    current = None

    def __init__(self, app, box):
        old = ResultCard.current
        if old is not None:
            try:
                old.destroy()
            except Exception:
                pass
        super().__init__(app)
        ResultCard.current = self
        self.res = None
        self.hov = False
        self.closing = False
        self.t_fill = 0
        self.app = app
        self.box = box
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        self.configure(bg=self.KEY)
        try:
            self.attributes("-transparentcolor", self.KEY)
        except tk.TclError:
            pass
        self.attributes("-alpha", 0.97)
        self.d = max(1.0, self.winfo_fpixels("1i") / 96.0)
        self.cv = __import__("tema").Canvas(self, bg=self.KEY, highlightthickness=0, bd=0)
        self.cv.pack(fill="both", expand=True)
        self.bind("<Escape>", lambda e: self.destroy())
        # herhangi bir yerinden tutup taşınır (✕ ve kopyala düğmeleri hariç)
        self._drag = None
        self.moved = False
        self.cv.bind("<ButtonPress-1>", self._dp)
        self.cv.bind("<B1-Motion>", self._dm)
        self.cv.bind("<ButtonRelease-1>", lambda e: setattr(self, "_drag", None))
        self.cv.configure(cursor="fleur")
        self.cv.bind("<Enter>", lambda e: setattr(self, "hov", True))
        self.cv.bind("<Leave>", lambda e: setattr(self, "hov", False))
        self._draw("✂  çevriliyor…", "", "", "", rtl=False)
        self._timer = self.after(45000, self.fade_out)

    def fill(self, res):
        try:
            self.after_cancel(self._timer)
        except Exception:
            pass
        if not res or res.get("error"):
            self._draw("✂  " + ((res or {}).get("error") or "olmadı"), "", "", "", rtl=False)
            self._timer = self.after(4000, self.fade_out)
            return
        self.t_fill = time.time()
        self.after(600, self._watch)
        head = f"✂  {LANG.get(res['src'], res['src'])} → {LANG.get(res['dst'], res['dst'])}"
        if res.get("clip"):
            head += "   ·   görüntü panoda"
        self.res = res
        self._draw(head, res["tr"], res.get("rm", ""), res["text"], rtl=res["dst"] == "iw")

    def _draw(self, head, out, rm, src, rtl):
        from learn import _rr_pts
        cv, d = self.cv, self.d
        cv.delete("all")
        sw = self.winfo_screenwidth()
        maxw = int(min(560 * d, sw * 0.4))
        pad = int(14 * d)
        y = pad
        items = []
        items.append(cv.create_text(pad, y, text=head, fill="#9FD0FF", font=("Segoe UI Semibold", -int(12 * d)), anchor="nw"))
        y = cv.bbox(items[-1])[3] + int(6 * d)
        if out:
            items.append(cv.create_text(pad if not rtl else pad + maxw, y, text=out, fill="#FFFFFF",
                                        font=("Segoe UI Semibold", -int((19 if rtl else 16) * d)), anchor="ne" if rtl else "nw",
                                        width=maxw, justify="right" if rtl else "left"))
            y = cv.bbox(items[-1])[3] + int(4 * d)
        if rm:
            items.append(cv.create_text(pad, y, text=rm, fill="#9AA0BC", font=("Segoe UI", -int(11 * d), "italic"),
                                        anchor="nw", width=maxw))
            y = cv.bbox(items[-1])[3] + int(4 * d)
        if src:
            items.append(cv.create_text(pad, y + int(4 * d), text=src[:600], fill="#7D84A3", font=("Segoe UI", -int(11.5 * d)),
                                        anchor="nw", width=maxw))
            y = cv.bbox(items[-1])[3]
            btn = cv.create_text(pad, y + int(10 * d), text="⧉ çeviriyi kopyala", fill="#9FD0FF",
                                 font=("Segoe UI Semibold", -int(11 * d)), anchor="nw", tags=("cp",))
            cv.tag_bind("cp", "<ButtonRelease-1>", lambda e: self._copy())
            if self.res and self.res.get("id"):
                pin = cv.create_text(cv.bbox(btn)[2] + int(18 * d), y + int(10 * d),
                                     text=("✓ arşivde" if self.res.get("pinned") else "📌 arşive at"), fill="#FFD27A",
                                     font=("Segoe UI Semibold", -int(11 * d)), anchor="nw", tags=("pin",))
                cv.tag_bind("pin", "<ButtonRelease-1>", lambda e: self._pin())
            y = cv.bbox(btn)[3]
        w = max(cv.bbox(i)[2] for i in items) + pad
        x_close = w - int(10 * d)
        cv.create_text(x_close, pad, text="✕", fill="#8E94B0", font=("Segoe UI", -int(12 * d)), anchor="ne", tags=("x",))
        cv.tag_bind("x", "<ButtonRelease-1>", lambda e: self.destroy())
        w = max(w, int(220 * d)) + int(18 * d)
        h = y + pad
        if rtl and out:                                      # sağa dayalı İbranice: kart genişliğine göre kaydır
            cv.move(items[1], (w - pad) - (pad + maxw), 0)
        bg = cv.create_polygon(_rr_pts(1, 1, w - 1, h - 1, int(14 * d)), smooth=True, fill=self.BG, outline="#2B2D3B")
        cv.tag_lower(bg)
        x0, y0, x1, y1 = self.box
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        x = max(4, min(sw - w - 4, (x0 + x1) // 2 - w // 2))
        yy = y1 + 10 if y1 + 10 + h < sh - 4 else max(4, y0 - h - 10)
        if self.moved:
            self.geometry(f"{w}x{h}+{self.winfo_x()}+{self.winfo_y()}")
        else:
            self.geometry(f"{w}x{h}+{x}+{yy}")

    def _watch(self):
        """Okuma bitti mi? Bittiyse 1 sn sonra kibarca kapan."""
        if not self.winfo_exists() or self.closing or self.moved or not self.res:
            return
        g = self.res.get("speak_gen")
        if g is None:      # sesli okuma kapalı: okuma süresi kadar bekle
            done = time.time() - self.t_fill > min(14, max(3.5, len(self.res.get("tr", "")) / 13))
        else:
            done = speech_done(g)
        if done and not self.hov:
            self._timer = self.after(1000, lambda: (not self.hov and not self.moved) and self.fade_out() or self._watch_again())
            return
        self.after(300, self._watch)

    def _watch_again(self):
        if self.winfo_exists() and not self.closing and not self.moved:
            self.after(300, self._watch)

    def fade_out(self):
        if self.closing or not self.winfo_exists():
            return
        self.closing = True
        def step(a=0.97):
            if not self.winfo_exists():
                return
            if a <= 0.05:
                self.destroy()
                return
            self.attributes("-alpha", a)
            self.after(22, lambda: step(a - 0.08))
        step()

    def destroy(self):
        if ResultCard.current is self:
            ResultCard.current = None
        app = self.app
        try:
            super().destroy()
        except Exception:
            pass
        _restore_sub(app)

    def _dp(self, e):
        cur = self.cv.find_withtag("current")
        if cur and set(self.cv.gettags(cur[0])) & {"x", "cp", "pin"}:
            self._drag = None
            return
        self._drag = (e.x_root - self.winfo_x(), e.y_root - self.winfo_y())

    def _dm(self, e):
        if not self._drag:
            return
        self.moved = True
        self.geometry(f"+{e.x_root - self._drag[0]}+{e.y_root - self._drag[1]}")
        try:
            self.after_cancel(self._timer)          # taşındıysa kendiliğinden kapanmasın (✕ ile kapat)
        except Exception:
            pass

    def _pin(self):
        try:
            import arsiv
            if arsiv.pin(self.res["id"]):
                self.res["pinned"] = True
                self.cv.itemconfigure("pin", text="✓ arşivde")
                self.moved = True                       # arşive atınca kendiliğinden kapanmasın
                self.app.post(lambda: getattr(self.app, "archive", None) and self.app.archive.refresh())
        except Exception as ex:
            _log(f"ARŞİV hata: {ex!r}")

    def _copy(self):
        try:
            self.clipboard_clear()
            self.clipboard_append(self.res["tr"])
            self.cv.itemconfigure("cp", text="✓ kopyalandı")
        except Exception:
            pass
