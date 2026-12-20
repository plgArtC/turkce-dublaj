# -*- coding: utf-8 -*-
"""Dublaj sesi (v3.4): kesintisiz çalma için yardımcılar.
 - Player: tek, sürekli açık ses akışı (her cümlede cihaz açılıp kapanmaz -> tıkırtı / kesilme yok).
 - tsm(): sesi perdeyi bozmadan hızlandırır (WSOLA). Geride kalınca cümle kesilmez, hafifçe hızlanır.
 - polish(): ses seviyesini eşitler, baş/sona yumuşak geçiş koyar.
 - Yedek seslendirme: Microsoft Edge sesi gelmezse önce Google sesi, o da olmazsa Windows'un kendi
   (internetsiz) sesi. Dublaj hiç susmasın."""
import io, time, threading
import numpy as np

SR = 24000

def _log(m):
    try:
        import ytmode
        ytmode.log(m)
    except Exception:
        pass

# ------------------------------------------------------------------ ses işleme
def polish(a, target_rms=0.085):
    """Seviye eşitleme + 8 ms yumuşak giriş/çıkış (tık sesi olmasın)."""
    if a is None or len(a) == 0:
        return a
    a = a.astype(np.float32, copy=False)
    rms = float(np.sqrt(np.mean(a * a)) + 1e-9)
    if rms > 0.004:
        a = a * min(4.0, target_rms / rms)
    peak = float(np.max(np.abs(a)) + 1e-9)
    if peak > 0.97:
        a = a * (0.97 / peak)
    f = min(len(a) // 4, int(0.008 * SR))
    if f > 1:
        r = np.linspace(0.0, 1.0, f, dtype=np.float32)
        a = a.copy()
        a[:f] *= r
        a[-f:] *= r[::-1]
    return a

def tsm(x, speed, sr=SR):
    """WSOLA: konuşmayı perdesini değiştirmeden 'speed' kat hızlandırır (1.0-1.6)."""
    if speed <= 1.02 or len(x) < sr // 5:
        return x
    speed = min(speed, 1.6)
    win = int(0.030 * sr)
    hs = win // 2
    ha = int(round(hs * speed))
    tol = int(0.008 * sr)
    w = np.hanning(win).astype(np.float32)
    xp = np.concatenate([np.zeros(tol, np.float32), x.astype(np.float32), np.zeros(win + 2 * tol, np.float32)])
    n_out = int(len(x) / speed) + win
    y = np.zeros(n_out + win, np.float32)
    ws = np.zeros(n_out + win, np.float32)
    pa, ps, nat = tol, 0, None
    while pa + win + tol < len(xp) and ps + win < len(y):
        if nat is None:
            st = pa
        else:
            seg = xp[pa - tol: pa + win + tol]
            c = np.correlate(seg, nat, mode="valid")
            st = pa - tol + int(np.argmax(c))
        fr = xp[st:st + win]
        y[ps:ps + win] += fr * w
        ws[ps:ps + win] += w
        nat = xp[st + hs: st + hs + win]
        if len(nat) < win:
            break
        pa += ha
        ps += hs
    ws[ws < 1e-4] = 1.0
    out = (y / ws)[: int(len(x) / speed)]
    return out.astype(np.float32)

# ------------------------------------------------------------------ sürekli açık çalar
class Player:
    def __init__(self, sr=SR):
        self.sr = sr
        self.buf = np.zeros(0, np.float32)
        self.lock = threading.Lock()
        self.stream = None

    def _cb(self, outdata, frames, t, status):
        with self.lock:
            n = min(frames, len(self.buf))
            outdata[:n, 0] = self.buf[:n]
            if n < frames:
                outdata[n:, 0] = 0
            self.buf = self.buf[n:]

    def _ensure(self):
        if self.stream is not None and self.stream.active:
            return
        import sounddevice as sd
        try:
            if self.stream is not None:
                self.stream.close()
        except Exception:
            pass
        self.stream = sd.OutputStream(samplerate=self.sr, channels=1, dtype="float32", callback=self._cb,
                                      blocksize=0, latency="low")
        self.stream.start()

    def play(self, a, vol=1.0):
        a = (a * vol).astype(np.float32)
        try:
            self._ensure()
        except Exception as e:
            _log(f"SES çalar açılamadı: {e!r}")
            self.stream = None
            raise
        with self.lock:
            self.buf = a

    def stop(self):
        with self.lock:
            if len(self.buf) > 240:          # aniden kesme: 10 ms'de sustur
                f = np.linspace(1.0, 0.0, 240, dtype=np.float32)
                self.buf = self.buf[:240] * f
            else:
                self.buf = np.zeros(0, np.float32)

    def remaining(self):
        with self.lock:
            return len(self.buf) / self.sr

# ------------------------------------------------------------------ yedek seslendirme
def _decode_mp3(b):
    import miniaudio
    pcm = miniaudio.decode(b, output_format=miniaudio.SampleFormat.SIGNED16, nchannels=1, sample_rate=SR)
    return np.frombuffer(pcm.samples, np.int16).astype(np.float32) / 32768.0

def google_tts(text, lang="tr"):
    """Google Çeviri sesi (ücretsiz). Uzun metni 180 karakterlik parçalara böler."""
    import re, ceviri
    parts, cur = [], ""
    for w in re.split(r"(\s+)", text):
        if len(cur) + len(w) > 180 and cur.strip():
            parts.append(cur.strip()); cur = ""
        cur += w
    if cur.strip():
        parts.append(cur.strip())
    out = []
    for p in parts[:8]:
        r = ceviri._http.get("https://translate.google.com/translate_tts",
                             params={"ie": "UTF-8", "client": "tw-ob", "tl": "iw" if lang in ("he", "iw") else lang,
                                     "q": p}, timeout=8)
        r.raise_for_status()
        out.append(_decode_mp3(r.content))
    return np.concatenate(out) if out else np.zeros(0, np.float32)

_sapi_lock = threading.Lock()

def sapi_tts(text, lang="tr", rate=1):
    """Windows'un kendi sesi (internetsiz). Türkçe Windows'ta 'Microsoft Tolga' gibi bir Türkçe ses bulunur."""
    import comtypes.client, tempfile, os, wave
    with _sapi_lock:
        comtypes.CoInitialize()
        v = comtypes.client.CreateObject("SAPI.SpVoice")
        want = {"tr": "41F", "he": "40D", "iw": "40D"}.get(lang, "41F")
        try:
            toks = v.GetVoices("Language=" + want)
            if toks.Count:
                v.Voice = toks.Item(0)
        except Exception:
            pass
        v.Rate = rate
        fs = comtypes.client.CreateObject("SAPI.SpFileStream")
        fmt = comtypes.client.CreateObject("SAPI.SpAudioFormat")
        fmt.Type = 26                       # SAFT24kHz16BitMono
        fs.Format = fmt
        path = os.path.join(tempfile.gettempdir(), f"td_sapi_{threading.get_ident()}.wav")
        fs.Open(path, 3)
        v.AudioOutputStream = fs
        v.Speak(text)
        fs.Close()
    with wave.open(path, "rb") as w:
        data = w.readframes(w.getnframes())
        sr = w.getframerate()
    try:
        os.remove(path)
    except Exception:
        pass
    a = np.frombuffer(data, np.int16).astype(np.float32) / 32768.0
    if sr != SR and len(a):
        a = np.interp(np.linspace(0, len(a) - 1, int(len(a) * SR / sr)), np.arange(len(a)), a).astype(np.float32)
    return a

def fallback_tts(text, lang="tr"):
    """Edge sesi gelmediğinde: önce Google, sonra Windows sesi. Dönüş: (ses, hangisi)"""
    for name, fn in (("Google", google_tts), ("Windows", sapi_tts)):
        try:
            a = fn(text, lang)
            if a is not None and len(a) > SR // 10:
                return a, name
        except Exception as e:
            _log(f"SES yedek ({name}) hata: {e!r}")
    return None, None
