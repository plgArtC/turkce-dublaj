# -*- coding: utf-8 -*-
"""
İbranice Türkçe Öğren Dublaj — canlı dublaj + İbranice/Türkçe öğrenme programı
Seçilen pencerenin (ör. Brave) sesini dinler -> Whisper (GPU) ile yazıya döker ->
Türkçeye çevirir -> konuşanın ses tonuna göre (kadın/erkek, ince/kalın) Türkçe seslendirir.
"""
import os, sys, json, time, queue, threading, asyncio, subprocess, ctypes, glob, re
from ctypes import wintypes

APP_DIR = os.path.dirname(os.path.abspath(__file__))
CFG_PATH = os.path.join(APP_DIR, "ayarlar.json")
PROCCAP = os.path.join(APP_DIR, "proccap.exe")

# --- NVIDIA DLL'leri (pip ile gelen cuBLAS / cuDNN) ---
def _add_cuda_dlls():
    for sp in sys.path:
        for d in glob.glob(os.path.join(sp, "nvidia", "*", "bin")):
            try:
                os.add_dll_directory(d)
                os.environ["PATH"] = d + os.pathsep + os.environ.get("PATH", "")
            except Exception:
                pass
_add_cuda_dlls()

import numpy as np
import requests
import psutil
import customtkinter as ctk
sys.path.insert(0, APP_DIR)
import ytmode
import tema as T

SR = 16000
FRAME = 480  # 30 ms

DEFAULTS = {
    "window_exe": "brave.exe",
    "src_lang": "Otomatik",
    "model": "Hızlı (turbo)",
    "voice_mode": "Karakterlere göre",
    "rate": 10,
    "duck": 25,
    "volume": 100,
    "mode": "Otomatik",
    "learn_he": False,
    "sub_scale": 1.0,
    "auto_window": True,
    "yt_priority": True,
    "tr_to_he": True,
    "tr_he_voice": True,
    "dub_mute": False,
    "word_mode": "shift",
    "alt_snip": True,
    "snip_voice": True,
    "sub_visible": True,
    "sub_alpha": 0.95,
    "sub_bg": True,
    "sub_color": True,
    "sub_bright": 1.0,
}

def load_cfg():
    c = dict(DEFAULTS)
    try:
        with open(CFG_PATH, "r", encoding="utf-8") as f:
            c.update(json.load(f))
    except Exception:
        pass
    return c

def save_cfg(c):
    try:
        with open(CFG_PATH, "w", encoding="utf-8") as f:
            json.dump(c, f, ensure_ascii=False, indent=1)
    except Exception:
        pass

# ---------------------------------------------------------------- pencereler
user32 = ctypes.windll.user32
def list_windows():
    out = []
    my = os.getpid()
    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def cb(hwnd, lp):
        if not user32.IsWindowVisible(hwnd):
            return True
        n = user32.GetWindowTextLengthW(hwnd)
        if n == 0:
            return True
        buf = ctypes.create_unicode_buffer(n + 1)
        user32.GetWindowTextW(hwnd, buf, n + 1)
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if pid.value == my:
            return True
        try:
            name = psutil.Process(pid.value).name()
        except Exception:
            return True
        if name.lower() in ("explorer.exe", "textinputhost.exe", "applicationframehost.exe", "systemsettings.exe"):
            return True
        out.append((name, buf.value, pid.value))
        return True
    user32.EnumWindows(cb, 0)
    return out

def root_pid(pid):
    try:
        p = psutil.Process(pid)
        while True:
            par = p.parent()
            if par is None or par.name().lower() != p.name().lower():
                return p.pid
            p = par
    except Exception:
        return pid

# ---------------------------------------------------------------- ses kısma
class Ducker:
    """Video sesini kısar/açar. Tek iş parçacığı sırayla uygular (yarış olmaz); kısıkken yeni açılan
    ses oturumlarını da (video değişince tarayıcı yenisini açar) yakalamak için 1.5 sn'de bir tazeler."""
    def __init__(self):
        self.exe = None
        self.level = 0.25
        self.ducked = False
        self.q = queue.Queue()
        threading.Thread(target=self._loop, daemon=True).start()

    def _loop(self):
        try:
            import comtypes
            comtypes.CoInitialize()
        except Exception:
            pass
        last = 0
        while True:
            try:
                self.q.get(timeout=1.5)
                while not self.q.empty():
                    self.q.get_nowait()        # sadece en son isteği uygula
            except queue.Empty:
                if not self.ducked:
                    continue                    # açıkken tazelemeye gerek yok
            self._set(self.level if self.ducked else 1.0)

    def _set(self, v):
        try:
            from pycaw.pycaw import AudioUtilities
            for s in AudioUtilities.GetAllSessions():
                if s.Process and self.exe and s.Process.name().lower() == self.exe.lower():
                    s.SimpleAudioVolume.SetMasterVolume(float(v), None)
        except Exception:
            pass

    def duck(self, on):
        if not self.exe:
            return
        if on != self.ducked:
            self.ducked = on
            self.q.put(on)

# ---------------------------------------------------------------- ses yüksekliği (F0) -> karakter
def estimate_f0(x):
    """Sesli kısımların medyan perde frekansı (Hz). Bulunamazsa None."""
    f0s = []
    n = 1024
    for i in range(0, len(x) - n, n // 2):
        fr = x[i:i + n]
        if np.sqrt(np.mean(fr ** 2)) < 0.02:
            continue
        fr = fr - fr.mean()
        ac = np.correlate(fr, fr, "full")[n - 1:]
        lo, hi = SR // 400, SR // 70  # 70–400 Hz
        seg = ac[lo:hi]
        if len(seg) == 0 or ac[0] <= 0:
            continue
        k = int(np.argmax(seg)) + lo
        if ac[k] / ac[0] > 0.35:
            f0s.append(SR / k)
    if len(f0s) < 3:
        return None
    return float(np.median(f0s))

from dil import NATIVE, LEARN, BROWSERS as BROWSER_URLS, NATIVE_VOICE_MALE as MALE, NATIVE_VOICE_FEMALE as FEMALE, LEARN_VOICE_MALE, LEARN_VOICE_FEMALE
def pick_voice(f0, mode, last):
    """Ses tonuna göre 4 karakter sesi: kalın erkek, erkek, kadın, ince kadın."""
    if mode == "Hep erkek":
        return (MALE, "+0Hz", "erkek")
    if mode == "Hep kadın":
        return (FEMALE, "+0Hz", "kadın")
    if f0 is None:
        return last or (MALE, "+0Hz", "erkek")
    if f0 < 115:
        return (MALE, "-8Hz", "kalın erkek")
    if f0 < 165:
        return (MALE, "+4Hz", "erkek")
    if f0 < 240:
        return (FEMALE, "+0Hz", "kadın")
    return (FEMALE, "+10Hz", "ince ses")

# ---------------------------------------------------------------- motor
HALLU = re.compile(r"^(thank(s| you)[ .!]*(for watching)?[.!]*|you|bye\.?|\.+|subtitles by.*|altyazı.*|תודה רבה\.?|♪+)$", re.I)

class Engine:
    def __init__(self, ui):
        self.ui = ui
        self.model = None
        self.model_name = None
        self.running = False
        self.proc = None
        self.seg_q = queue.Queue()
        self.tts_q = queue.Queue()
        self.play_q = queue.Queue()
        self.ducker = Ducker()
        self.http = requests.Session()
        self.last_voice = None
        self.cfg = ui.cfg
        self.yt_active = False   # YouTube altyazı modu çalışırken dinleme modu susar
        self.model_loading = False
        self.listen_failed = False
        self.pid = self.exe = None
        threading.Thread(target=self._asr_loop, daemon=True).start()
        threading.Thread(target=self._tts_loop, daemon=True).start()
        threading.Thread(target=self._play_loop, daemon=True).start()

    # ---- model
    def ensure_model(self):
        if self.model is None and not self.model_loading:
            threading.Thread(target=self.load_model, args=(self.cfg["model"],), daemon=True).start()

    def load_model(self, which):
        name = "large-v3" if which.startswith("En doğru") else "large-v3-turbo"
        if self.model is not None and self.model_name == name:
            return
        if self.model_loading:
            return
        self.model_loading = True
        try:
            self._load_model(name)
        finally:
            self.model_loading = False

    def _load_model(self, name):
        self.ui.status(f"Ses tanıma modeli yükleniyor ({name})… ilk seferde indirilir, biraz sürebilir.")
        from faster_whisper import WhisperModel
        try:
            self.model = WhisperModel(name, device="cuda", compute_type="float16")
            dev = "Ekran kartı (GPU)"
        except Exception as e:
            self.ui.log_sys(f"GPU açılamadı, işlemciye geçiliyor: {e}")
            self.model = WhisperModel("small", device="cpu", compute_type="int8")
            name, dev = "small", "İşlemci (yavaş)"
        self.model_name = name
        # ısınma
        try:
            list(self.model.transcribe(np.zeros(SR, np.float32), beam_size=1)[0])
        except Exception:
            pass
        self.ui.set_engine_text(f"Dinleme motoru hazır — {dev}, {name}")

    # ---- başlat / durdur
    def start(self, pid, exe):
        """Sadece oturumu açar. Ses yakalama ve ekran kartı, dinleme gerçekten gerekince açılır."""
        if self.running:
            return True
        self.ducker.exe = exe or "brave.exe"
        self.pid, self.exe = pid, exe
        self.running = True
        self.ui.status(f"Çalışıyor: {exe}")
        return True

    @property
    def listening(self):
        return self.proc is not None

    def start_listen(self):
        if not self.running or self.proc is not None or self.listen_failed:
            return
        self.ensure_model()
        err = None
        if self.pid:
            try:
                self.proc = subprocess.Popen([PROCCAP, str(root_pid(self.pid))], stdout=subprocess.PIPE,
                                             stderr=subprocess.PIPE, creationflags=0x08000000, bufsize=0)
                line = self.proc.stderr.readline().decode(errors="ignore").strip()
                if not line.startswith("OK"):
                    err = line or "bilinmeyen hata"
            except Exception as e:
                err = str(e)
        else:
            err = "pencere seçilmedi"
        if err:
            try:
                self.proc and self.proc.kill()
            except Exception:
                pass
            self.proc = None
            self.listen_failed = True
            self.ui.log_sys(f"Dinleme modu açılamadı ({err}).")
            return
        threading.Thread(target=self._capture_loop, args=(self.proc,), daemon=True).start()

    def stop_listen(self):
        p, self.proc = self.proc, None
        try:
            p and p.kill()
        except Exception:
            pass
        for q in (self.seg_q, self.tts_q, self.play_q):
            try:
                while True:
                    q.get_nowait()
            except queue.Empty:
                pass

    def stop(self):
        self.running = False
        self.listen_failed = False
        self.stop_listen()
        self.ducker.duck(False)
        self.ui.status("Durduruldu.")

    # ---- yakalama + konuşma bölütleme
    def _capture_loop(self, proc):
        st = proc.stdout
        floor = 0.003
        buf = []          # aktif konuşma kareleri
        pre = []          # konuşma öncesi tampon
        silent = 0
        speaking = False
        seg_start = 0
        pending = b""
        while self.running and self.proc is proc:
            data = st.read(FRAME * 2 * 5)
            if not data:
                break
            pending += data
            while len(pending) >= FRAME * 2:
                fr = np.frombuffer(pending[:FRAME * 2], np.int16).astype(np.float32) / 32768.0
                pending = pending[FRAME * 2:]
                rms = float(np.sqrt(np.mean(fr * fr)) + 1e-9)
                if not speaking:
                    floor = 0.995 * floor + 0.005 * rms if rms < floor * 4 else floor
                thr = max(0.004, floor * 3.0)
                is_sp = rms > thr
                if not speaking:
                    pre.append(fr)
                    if len(pre) > 8:
                        pre.pop(0)
                    if is_sp:
                        speaking = True
                        buf = list(pre)
                        pre = []
                        silent = 0
                        seg_start = time.time()
                else:
                    buf.append(fr)
                    silent = 0 if is_sp else silent + 1
                    dur = len(buf) * FRAME / SR
                    # cümle sonu: 0.45 sn sessizlik ya da 7 sn dolunca böl
                    # cümle sonu: 0.36 sn sessizlik ya da 6.5 sn dolunca böl (uzun cümlede daha erken)
                    if silent >= 12 or dur >= 6.5 or (dur > 3.0 and silent >= 7):
                        audio = np.concatenate(buf)
                        speaking = False
                        buf = []
                        if dur - silent * FRAME / SR > 0.35:
                            self.seg_q.put((audio, time.time()))
        if self.running and self.proc is proc:
            self.proc = None
            self.ui.post(self.ui.on_capture_lost)

    # ---- tanıma + çeviri
    def _translate(self, text, src, tl=NATIVE):
        sl = {"İngilizce": "en", "İbranice": "iw", "Türkçe": "tr"}.get(src, "auto")
        try:
            import ceviri
            return ceviri.translate(text, sl, tl)
        except Exception as e:
            self.ui.log_sys(f"Çeviri hatası: {e}")
            return None

    def _asr_loop(self):
        while True:
            audio, t_end = self.seg_q.get()
            if not self.running or self.model is None or self.yt_active:
                continue
            # geride kaldıysak eski parçaları birleştir (gecikme birikmesin)
            while self.seg_q.qsize() > 1:
                a2, t_end = self.seg_q.get()
                audio = np.concatenate([audio, a2])
            peak = float(np.max(np.abs(audio)) + 1e-6)
            audio = (audio * min(0.9 / peak, 20.0)).astype(np.float32)
            src = self.cfg["src_lang"]
            lang = {"İngilizce": "en", "İbranice": "he"}.get(src)
            try:
                kw = dict(language=lang, beam_size=1, best_of=1, temperature=0.0, condition_on_previous_text=False,
                          without_timestamps=True, no_speech_threshold=0.6)
                if getattr(self, "vad_ok", True):
                    try:   # Silero VAD: sessiz/gürültü kısımlarını atar -> daha hızlı, uydurma cümle yok
                        segs, info = self.model.transcribe(audio, vad_filter=True, vad_parameters={
                            "min_silence_duration_ms": 300, "speech_pad_ms": 200}, **kw)
                        segs = list(segs)
                    except Exception as e:
                        self.vad_ok = False
                        self.ui.log_sys(f"VAD kapatıldı ({e}); normal tanımaya geçildi.")
                        segs, info = self.model.transcribe(audio, **kw)
                else:
                    segs, info = self.model.transcribe(audio, **kw)
                self.last_asr = time.time()
                segs = [s for s in segs if not (s.no_speech_prob > 0.6 and s.avg_logprob < -1.0)]
                text = " ".join(s.text.strip() for s in segs).strip()
            except Exception as e:
                self.ui.log_sys(f"Tanıma hatası: {e}")
                continue
            if not text or HALLU.match(text) or len(text) < 2:
                continue
            det = getattr(info, "language", None)
            prob = getattr(info, "language_probability", 1.0) or 0
            tr_like = ytmode.is_turkish_text(text)
            if lang is not None and lang != NATIVE and tr_like and prob < 0.9:
                continue    # kaynak dil elle seçilmiş ama konuşma Türkçe: Türkçeyi Türkçe okuma
            if lang is None and (det == NATIVE or (tr_like and prob < 0.85)):
                # Türkçe konuşma -> İbraniceye çevir (ayar kapalıysa atla)
                if not self.cfg.get("tr_to_he", True):
                    continue
                he = self._translate(text, "Türkçe", LEARN)
                if not he:
                    continue
                sub = text if self.cfg.get("learn_he") else he
                self.ui.log_pair(text, he, "TR→İbranice", t_end, sub=sub)
                if self.cfg.get("tr_he_voice", True):
                    v = LEARN_VOICE_FEMALE if self.cfg["voice_mode"] == "Hep kadın" else LEARN_VOICE_MALE
                    self.tts_q.put((he, (v, "+0Hz", "İbranice"), t_end))
                continue
            f0 = estimate_f0(audio)
            tr = self._translate(text, src)
            if not tr or ytmode.same_text(text, tr):
                continue    # çeviri aslıyla aynı: zaten Türkçe, seslendirme
            voice = pick_voice(f0, self.cfg["voice_mode"], self.last_voice)
            self.last_voice = voice
            self.ui.log_pair(text, tr, voice[2], t_end)
            self.tts_q.put((tr, voice, t_end))

    # ---- seslendirme (sentez paralel, çalma sıralı)
    def _tts_loop(self):
        import edge_tts, miniaudio
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        async def synth(text, voice, rate, pitch):
            com = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
            b = bytearray()
            async for ch in com.stream():
                if ch["type"] == "audio":
                    b.extend(ch["data"])
            return bytes(b)
        while True:
            text, voice, t_end = self.tts_q.get()
            if not self.running or self.yt_active:
                continue
            if self.cfg.get("dub_mute", False):
                self.ducker.duck(False)
                continue
            backlog = self.tts_q.qsize() + self.play_q.qsize()
            rate = int(self.cfg["rate"]) + min(backlog * 15, 45)   # geride kalınca hızlan
            arr = None
            if time.time() > getattr(self, "_edge_off", 0):
                try:   # Edge sesi en fazla 7 sn beklenir; gelmezse yedek ses -> dublaj susmaz
                    mp3 = loop.run_until_complete(asyncio.wait_for(synth(text, voice[0], f"+{rate}%", voice[1]), 7))
                    pcm = miniaudio.decode(mp3, output_format=miniaudio.SampleFormat.SIGNED16, nchannels=1, sample_rate=24000)
                    arr = np.frombuffer(pcm.samples, np.int16).astype(np.float32) / 32768.0
                    self._edge_fail = 0
                except Exception as e:
                    self._edge_fail = getattr(self, "_edge_fail", 0) + 1
                    ytmode.log(f"ANLIK ses (Edge) olmadı: {e!r}")
                    if self._edge_fail >= 2:
                        self._edge_off = time.time() + 60
            if arr is None:
                try:
                    import ses
                    arr, _ = ses.fallback_tts(text, voice[0][:2])
                except Exception:
                    arr = None
            if arr is not None and len(arr):
                self.play_q.put((arr, t_end))

    def _play_loop(self):
        import sounddevice as sd
        while True:
            try:
                arr, t_end = self.play_q.get(timeout=0.6)
            except queue.Empty:
                if not self.yt_active:          # YouTube modunda ses kısmayı o yönetir, karışma
                    self.ducker.duck(False)
                continue
            if not self.running or self.yt_active:
                continue
            self.ducker.level = self.cfg["duck"] / 100.0
            self.ducker.duck(True)
            self.ui.set_latency(time.time() - t_end)
            try:   # hep açık tek ses kanalı: her cümlede ses aygıtı yeniden açılmaz, cümleler arası boşluk/kesik olmaz
                if not hasattr(self, "_player"):
                    import ses
                    self._player = ses.Player(24000)
                while self._player.remaining() > 0.03 and self.running and not self.yt_active:
                    time.sleep(0.02)
                self._player.play(arr * (self.cfg["volume"] / 100.0))
                time.sleep(max(0.0, len(arr) / 24000 - 0.05))
            except Exception as e:
                self.ui.log_sys(f"Çalma hatası: {e}")

from learn import Subtitle

# ---------------------------------------------------------------- arayüz
APP_NAME = "İbranice Türkçe Öğren Dublaj"
ACCENT = "#E5484D"
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        T.init(self)
        ctk.set_appearance_mode("dark")
        self.cfg = load_cfg()
        if not self.cfg.get("rate_v3"):          # yeni varsayılan: 1.10x
            self.cfg["rate"] = 10; self.cfg["rate_v3"] = True; save_cfg(self.cfg)
        self.title(APP_NAME)
        self.geometry("1200x760")
        self.minsize(980, 620)
        self.configure(fg_color="#0F1015")
        self.windows = []
        self.sub = None
        self._uiq = queue.Queue()
        self._listeners = {}
        self._beat = time.time()
        self.after(30, self._pump)
        threading.Thread(target=self._freeze_watch, daemon=True).start()

        head = ctk.CTkFrame(self, fg_color="transparent")
        head.pack(fill="x", padx=20, pady=(16, 4))
        ctk.CTkLabel(head, text="🎙  " + APP_NAME, font=T.f(24, "bold")).pack(side="left")
        ctk.CTkLabel(head, text="v3.6", font=T.f(12, "bold"), text_color=ACCENT).pack(side="left", padx=(8, 0), pady=(8, 0))
        ctk.CTkButton(head, text="✂  Ekrandan çevir  (F8)", height=34, corner_radius=10, font=T.f(13, "bold"),
                      fg_color="#22304A", hover_color="#2C3E5E", text_color="#9FD0FF",
                      command=self.snip).pack(side="right")
        self.lat = ctk.CTkLabel(head, text="", font=T.f(12), text_color="#9A9DB0")
        self.lat.pack(side="right", padx=14)

        tabs = ctk.CTkTabview(self, fg_color="#15161D", segmented_button_selected_color=ACCENT,
                              segmented_button_selected_hover_color="#CC3B40")
        tabs.pack(fill="both", expand=True, padx=16, pady=(0, 8))
        self.tabs = tabs
        t1 = tabs.add("🎧  Canlı Dublaj")
        t2 = tabs.add("✡  İbranice Çalışma")
        t5 = tabs.add("📜  Kutsal metinler")
        t4 = tabs.add("🗂  Arşiv")
        t3 = tabs.add("📊  Sistem")
        self.t2, self.t3, self.t4, self.t5 = t2, t3, t4, t5

        left = ctk.CTkScrollableFrame(t1, width=310, fg_color="#1B1C24", corner_radius=14)
        left.pack(side="left", fill="y", padx=(6, 10), pady=6)
        right = ctk.CTkFrame(t1, fg_color="#1B1C24", corner_radius=14)
        right.pack(side="left", fill="both", expand=True, pady=6, padx=(0, 6))

        def lab(t):
            ctk.CTkLabel(left, text=t, font=(T.UI, 13, "bold"), text_color="#BDBDBD",
                         anchor="w").pack(fill="x", padx=16, pady=(12, 3))

        lab("Dinlenecek pencere")
        row = ctk.CTkFrame(left, fg_color="transparent"); row.pack(fill="x", padx=14)
        self.win_box = ctk.CTkComboBox(row, values=[], width=250, state="readonly")
        self.win_box.pack(side="left")
        ctk.CTkButton(row, text="↻", width=36, command=self.refresh_windows,
                      fg_color="#2A2C38", hover_color="#363948").pack(side="left", padx=6)
        self.autov = ctk.BooleanVar(value=self.cfg.get("auto_window", True))
        ctk.CTkCheckBox(left, text="Otomatik algıla (tarayıcıyı ve açık YouTube sekmesini kendisi bulur)",
                        variable=self.autov, font=(T.UI, 11), checkbox_width=18, checkbox_height=18,
                        fg_color=ACCENT, command=self.on_auto).pack(anchor="w", padx=16, pady=(6, 0))

        self.btn = ctk.CTkButton(left, text="▶  Dinle ve Sesli Çevir   (F9)", height=48, corner_radius=12,
                                 font=(T.UI, 16, "bold"), fg_color=ACCENT, hover_color="#CC3B40",
                                 command=self.toggle)
        self.btn.pack(fill="x", padx=16, pady=(12, 0))

        lab("Çalışma modu")
        self.mode = ctk.CTkSegmentedButton(left, values=["Otomatik", "Sadece dinleme"], selected_color=ACCENT,
                                           command=self.on_mode)
        self.mode.set(self.cfg.get("mode", "Otomatik")); self.mode.pack(fill="x", padx=16)
        self.ytpv = ctk.BooleanVar(value=self.cfg.get("yt_priority", True))
        ctk.CTkCheckBox(left, text="Öncelik YouTube altyazısı (sekme değişince bekler, dinlemeye düşmez)",
                        variable=self.ytpv, font=(T.UI, 11), checkbox_width=18, checkbox_height=18,
                        fg_color=ACCENT, command=lambda: self.setc("yt_priority", self.ytpv.get())
                        ).pack(anchor="w", padx=16, pady=(6, 0))
        ctk.CTkLabel(left, text="Otomatik: YouTube'da altyazıyı eklentiden alır, ekran kartı\nhiç çalışmaz. Altyazı yoksa ya da başka sitedeysen\nkendiliğinden dinleyerek çeviriye geçer.",
                     font=(T.UI, 11), text_color="#8B8FA3", justify="left", anchor="w").pack(fill="x", padx=16, pady=(3, 0))

        sec = ctk.CTkLabel(left, text="ORTAK AYARLAR", font=(T.UI, 11, "bold"), text_color=ACCENT, anchor="w")
        sec.pack(fill="x", padx=16, pady=(18, 0))
        lab("Kaynak dil")
        self.src = ctk.CTkSegmentedButton(left, values=["Otomatik", "İngilizce", "İbranice"],
                                          selected_color=ACCENT, command=lambda v: self.setc("src_lang", v))
        self.src.set(self.cfg["src_lang"]); self.src.pack(fill="x", padx=16)

        self._listen_sec_anchor = True
        lab("Seslendirme")
        self.vm = ctk.CTkSegmentedButton(left, values=["Erkek", "Kadın", "Karakterlere göre"],
                                         selected_color=ACCENT, command=self.on_voice)
        vm0 = {"Hep erkek": "Erkek", "Hep kadın": "Kadın"}.get(self.cfg["voice_mode"], self.cfg["voice_mode"])
        self.vm.set(vm0); self.vm.pack(fill="x", padx=16)
        ctk.CTkLabel(left, text="Karakterlere göre: sadece dinleme modunda, ses tonundan\nkadın/erkek ayırır. YouTube modunda erkek sesi okur.",
                     font=(T.UI, 11), text_color="#8B8FA3", justify="left", anchor="w").pack(fill="x", padx=16, pady=(3, 0))
        self._rate_slider(left)
        self.duck_l = self._slider(left, "Çeviri okunurken video sesi", "duck", 0, 100, lambda v: f"%{int(v)}")
        self.vol_l = self._slider(left, "Dublaj ses seviyesi", "volume", 20, 150, lambda v: f"%{int(v)}")
        sec2 = ctk.CTkLabel(left, text="ALTYAZI", font=(T.UI, 11, "bold"), text_color=ACCENT, anchor="w")
        sec2.pack(fill="x", padx=16, pady=(18, 0))
        self.subv = ctk.BooleanVar(value=self.cfg.get("sub_visible", True))
        ctk.CTkSwitch(left, text="Altyazıyı göster (kapalıyken küçük çubuk kalır)", variable=self.subv, progress_color=ACCENT,
                      command=lambda: self.setc("sub_visible", self.subv.get())).pack(anchor="w", padx=16, pady=(8, 0))
        self.listen("sub_visible", lambda v: self.subv.set(bool(v)))
        fr = ctk.CTkFrame(left, fg_color="transparent"); fr.pack(fill="x", padx=16, pady=(10, 0))
        ctk.CTkLabel(fr, text="Altyazı boyutu", font=(T.UI, 13, "bold"), text_color="#BDBDBD").pack(side="left")
        sc_val = ctk.CTkLabel(fr, text=f"%{int(self.cfg.get('sub_scale', 1.0) * 100)}", text_color="#FF8A80")
        sc_val.pack(side="right")
        sc = ctk.CTkSlider(left, from_=0.6, to=1.8, number_of_steps=12, button_color=ACCENT, progress_color=ACCENT,
                           command=lambda v: self.setc("sub_scale", round(v, 2)))
        sc.set(self.cfg.get("sub_scale", 1.0)); sc.pack(fill="x", padx=16, pady=(4, 0))
        self.listen("sub_scale", lambda v: (sc_val.configure(text=f"%{int(v * 100)}"), sc.set(v)))
        self._cfg_slider(left, "Arka plan saydamlığı", "sub_alpha", 0.4, 1.0, lambda v: f"%{int(round(v * 100))} görünür")
        self.bgv = ctk.BooleanVar(value=self.cfg.get("sub_bg", True))
        ctk.CTkSwitch(left, text="Arka plan kutusu (kapalı: sadece dış hatlı yazı)", variable=self.bgv, progress_color=ACCENT,
                      command=lambda: self.setc("sub_bg", self.bgv.get())).pack(anchor="w", padx=16, pady=(8, 0))
        self.listen("sub_bg", lambda v: self.bgv.set(bool(v)))
        self._cfg_slider(left, "Yazı parlaklığı", "sub_bright", 0.4, 1.0, lambda v: f"%{int(round(v * 100))}")
        self.colv = ctk.BooleanVar(value=self.cfg.get("sub_color", True))
        ctk.CTkSwitch(left, text="Renkli kelime eşleşmesi (kapalı: hepsi beyaz)", variable=self.colv, progress_color=ACCENT,
                      command=lambda: self.setc("sub_color", self.colv.get())).pack(anchor="w", padx=16, pady=(8, 0))
        self.listen("sub_color", lambda v: self.colv.set(bool(v)))
        self.learnv = ctk.BooleanVar(value=self.cfg.get("learn_he", False))
        ctk.CTkSwitch(left, text="İbranice öğrenme altyazısı", variable=self.learnv, progress_color=ACCENT,
                      command=self.on_learn).pack(anchor="w", padx=16, pady=(6, 0))
        ctk.CTkLabel(left, text="Her İbranice kelimenin altında Türkçe anlamı ve okunuşu,\naltta cümlenin Türkçesi. Kelimenin üstüne gel: sesli okur.\nFare altyazının üstündeyken altyazı donar.",
                     font=(T.UI, 11), text_color="#8B8FA3", justify="left", anchor="w").pack(fill="x", padx=16, pady=(3, 4))
        ctk.CTkLabel(left, text="TÜRKÇE VİDEOLAR", font=(T.UI, 11, "bold"), text_color=ACCENT,
                     anchor="w").pack(fill="x", padx=16, pady=(18, 0))
        self.trhev = ctk.BooleanVar(value=self.cfg.get("tr_to_he", True))
        self.trhevv = ctk.BooleanVar(value=self.cfg.get("tr_he_voice", True))
        ctk.CTkSwitch(left, text="Türkçe videoyu İbraniceye çevir", variable=self.trhev, progress_color=ACCENT,
                      command=lambda: self.setc("tr_to_he", self.trhev.get())).pack(anchor="w", padx=16, pady=(10, 0))
        ctk.CTkSwitch(left, text="   └ İbranice seslendir (kapalı: sadece altyazı)", variable=self.trhevv,
                      progress_color=ACCENT, command=lambda: self.setc("tr_he_voice", self.trhevv.get())
                      ).pack(anchor="w", padx=16, pady=(4, 0))
        ctk.CTkLabel(left, text="Türkçe konuşmayı / altyazıyı İbraniceye çevirir.\nÖğrenme altyazısı açıksa renkli eşleşmeyle gösterir.",
                     font=(T.UI, 11), text_color="#8B8FA3", justify="left", anchor="w").pack(fill="x", padx=16, pady=(3, 4))

        ctk.CTkLabel(left, text="TARAYICI VE ✂ EKRAN ALINTISI", font=(T.UI, 11, "bold"), text_color=ACCENT,
                     anchor="w").pack(fill="x", padx=16, pady=(18, 0))
        lab("Tarayıcıda kelime bilgisi")
        wm = {"shift": "Shift tuşu", "click": "Tıklama", "hover": "Üzerine gelince", "off": "Kapalı"}
        self.wmode = ctk.CTkSegmentedButton(left, values=list(wm.values()), selected_color=ACCENT,
                                            command=lambda v: self.setc("word_mode", {b: a for a, b in wm.items()}[v]))
        self.wmode.set(wm.get(self.cfg.get("word_mode", "shift"), "Shift tuşu")); self.wmode.pack(fill="x", padx=16)
        self.altv = ctk.BooleanVar(value=self.cfg.get("alt_snip", True))
        ctk.CTkSwitch(left, text="Alt + sürükle: seçilen alanı çevir", variable=self.altv, progress_color=ACCENT,
                      command=lambda: self.setc("alt_snip", self.altv.get())).pack(anchor="w", padx=16, pady=(8, 0))
        self.snvv = ctk.BooleanVar(value=self.cfg.get("snip_voice", True))
        ctk.CTkSwitch(left, text="Ekran alıntısı çevirisini sesli oku", variable=self.snvv, progress_color=ACCENT,
                      command=lambda: self.setc("snip_voice", self.snvv.get())).pack(anchor="w", padx=16, pady=(4, 0))
        ctk.CTkLabel(left, text="Shift: farenin altındaki kelimenin İbranicesi + sesi.\nAlt basılı + fareyle alan çiz: o alan çevrilir\n(İng./İbr. → Türkçe, Türkçe → İbranice), sesli okunur,\nkesilen görüntü panoya kopyalanır. Her yerde: ✂ / F8.",
                     font=(T.UI, 11), text_color="#8B8FA3", justify="left", anchor="w").pack(fill="x", padx=16, pady=(3, 4))

        ctk.CTkLabel(left, text="DİNLEME MODU AYARI (ekran kartı)", font=(T.UI, 11, "bold"), text_color=ACCENT,
                     anchor="w").pack(fill="x", padx=16, pady=(18, 0))
        lab("Tanıma modeli")
        self.mdl = ctk.CTkSegmentedButton(left, values=["Hızlı (turbo)", "En doğru"],
                                          selected_color=ACCENT, command=self.on_model)
        self.mdl.set(self.cfg["model"]); self.mdl.pack(fill="x", padx=16)

        ctk.CTkLabel(left, text="Sadece YouTube dışında / altyazısız videoda kullanılır.\nİbranice için 'En doğru' daha iyi tanır.",
                     font=(T.UI, 11), text_color="#8B8FA3", justify="left", anchor="w").pack(fill="x", padx=16, pady=(3, 12))


        lh = ctk.CTkFrame(right, fg_color="transparent"); lh.pack(fill="x", padx=16, pady=(12, 4))
        ctk.CTkLabel(lh, text="Canlı çeviri", font=T.f(15, "bold"), anchor="w").pack(side="left")
        ctk.CTkButton(lh, text="Temizle", width=70, height=24, corner_radius=8, fg_color="#2A2C38", hover_color="#363948",
                      font=T.f(11), command=self.clear_log).pack(side="right")
        self.txt = ctk.CTkTextbox(right, font=T.f(15), fg_color="#121319", wrap="word", corner_radius=12)
        self.txt.pack(fill="both", expand=True, padx=12, pady=(0, 10))
        tb = self.txt._textbox
        tb.configure(padx=12, pady=8, spacing1=2, spacing3=2)
        tb.tag_config("orig", foreground="#8B8FA3", font=T.f(13), spacing1=6)
        tb.tag_config("tr", foreground="#F3F4F7", font=T.f(16, "bold"), spacing3=2)
        tb.tag_config("he", foreground="#9FD0FF", font=(T.UIB, 17), justify="right", spacing3=8, rmargin=6)
        tb.tag_config("who", foreground="#FF9E9E", font=T.f(10, "bold"), spacing1=8)
        tb.tag_config("sys", foreground="#FFD27A", font=T.f(12), spacing1=4, spacing3=4)
        # ekran alıntısı kartı: ayrı renkli kutu
        tb.tag_config("ocr_hd", foreground="#9FD0FF", background="#18202E", font=T.f(11, "bold"),
                      lmargin1=14, lmargin2=14, spacing1=10, rmargin=14)
        tb.tag_config("ocr_tr", foreground="#FFFFFF", background="#18202E", font=T.f(18, "bold"),
                      lmargin1=14, lmargin2=14, spacing1=4, spacing3=2, rmargin=14)
        tb.tag_config("ocr_rtl", justify="right")
        tb.tag_config("ocr_rm", foreground="#9AA0BC", background="#18202E", font=T.f(12, "italic"),
                      lmargin1=14, lmargin2=14, rmargin=14)
        tb.tag_config("ocr_src", foreground="#7D84A3", background="#18202E", font=T.f(12),
                      lmargin1=14, lmargin2=14, spacing1=6, spacing3=10, rmargin=14)
        self.txt.configure(state="disabled")

        self.engl = ctk.CTkLabel(self, text="Kaynak: —", anchor="w", font=(T.UI, 12, "bold"), text_color="#90CAF9")
        self.engl.pack(fill="x", padx=20, pady=(0, 2))
        extrow = ctk.CTkFrame(self, fg_color="transparent"); extrow.pack(fill="x", padx=20, pady=(0, 2))
        self.ext = ctk.CTkLabel(extrow, text="Tarayıcı eklentisi bekleniyor…", anchor="w", font=(T.UI, 12, "bold"),
                                text_color="#FFB74D")
        self.ext.pack(side="left")
        ctk.CTkButton(extrow, text="Tarayıcı eklentisini kur", width=150, height=26, fg_color="#2A2C38",
                      hover_color="#363948", command=self.install_ext).pack(side="right")
        self.stat = ctk.CTkLabel(self, text="Hazır — F9 ile başlat", anchor="w", font=(T.UI, 12), text_color="#9A9DB0")
        self.stat.pack(fill="x", padx=22, pady=(0, 10))

        self.engine = Engine(self)
        from learn import Learner
        self.learner = Learner()
        from study import StudyTab
        self.study = StudyTab(self.t2, self)
        from sistem import SystemTab
        self.system = SystemTab(self.t3, self)
        from arsiv import ArchiveTab
        self.archive = ArchiveTab(self.t4, self)
        from sefaria import SefariaTab
        self.sefaria = SefariaTab(self.t5, self)
        self.yt = ytmode.YTDubber(self, self.engine)
        self.refresh_windows()
        if self.cfg.get("auto_window", True):
            self.win_box.configure(state="disabled")
        self.engine_text = "Dinleme motoru kapalı (gerekince açılır)"
        self.after(500, self._manage)
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        threading.Thread(target=self._hotkey_loop, daemon=True).start()

    def _hotkey_loop(self):
        """F9: hangi pencere önde olursa olsun dublajı aç/kapat."""
        ok9 = user32.RegisterHotKey(None, 1, 0x4000, 0x78)    # MOD_NOREPEAT, VK_F9: dublaj aç/kapat
        ok8 = user32.RegisterHotKey(None, 2, 0x4000, 0x77)    # VK_F8: ekran alıntısından çevir
        if not (ok9 or ok8):
            return
        msg = wintypes.MSG()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) != 0:
            if msg.message == 0x0312:
                self.post(self.toggle if msg.wParam == 1 else self.snip)

    def _rate_slider(self, parent):
        """Çeviri sesi hızı: kaydırınca hemen değişmez, 'Uygula'ya basınca güvenle uygulanır."""
        fmt = lambda v: f"{1 + int(round(v)) / 100:.2f}x"
        fr = ctk.CTkFrame(parent, fg_color="transparent"); fr.pack(fill="x", padx=16, pady=(12, 0))
        ctk.CTkLabel(fr, text="Çeviri sesi hızı", font=(T.UI, 13, "bold"), text_color="#BDBDBD").pack(side="left")
        val = ctk.CTkLabel(fr, text=fmt(self.cfg["rate"]), text_color="#FF8A80"); val.pack(side="right")
        row = ctk.CTkFrame(parent, fg_color="transparent"); row.pack(fill="x", padx=16, pady=(4, 0))
        apply = ctk.CTkButton(row, text="Uygula", width=70, height=24, fg_color="#2E7D32", hover_color="#388E3C")
        def changed(v):
            val.configure(text=fmt(v) + ("  (uygulanmadı)" if int(round(v)) != self.cfg["rate"] else ""))
            if int(round(v)) != self.cfg["rate"]:
                apply.pack(side="right", padx=(6, 0))
            else:
                apply.pack_forget()
        s = ctk.CTkSlider(row, from_=0, to=80, number_of_steps=80, button_color=ACCENT, progress_color=ACCENT,
                          command=changed)
        s.set(self.cfg["rate"]); s.pack(side="left", fill="x", expand=True)
        def do_apply():
            self.setc("rate", int(round(s.get())))
            val.configure(text=fmt(self.cfg["rate"]))
            apply.pack_forget()
            # çalan cümleye dokunma; henüz çalınmamış hazır sesleri at -> yeni hızla yeniden üretilir
            try:
                yt = self.yt
                for k in [k for k in list(yt.audio) if k != yt.playing_idx]:
                    yt.audio.pop(k, None)
            except Exception:
                pass
            self.log_sys(f"Çeviri sesi hızı {fmt(self.cfg['rate'])} olarak uygulandı.")
        apply.configure(command=do_apply)

    def _cfg_slider(self, parent, title, key, a, b, fmt):
        """Ondalık ayar kaydırıcısı; altyazı aracından değişirse bu da güncellenir (tek ayar, iki yer)."""
        fr = ctk.CTkFrame(parent, fg_color="transparent"); fr.pack(fill="x", padx=16, pady=(12, 0))
        ctk.CTkLabel(fr, text=title, font=(T.UI, 13, "bold"), text_color="#BDBDBD").pack(side="left")
        val = ctk.CTkLabel(fr, text=fmt(self.cfg.get(key, b)), text_color="#FF8A80"); val.pack(side="right")
        s = ctk.CTkSlider(parent, from_=a, to=b, number_of_steps=12, button_color=ACCENT, progress_color=ACCENT,
                          command=lambda v: (val.configure(text=fmt(v)), self.setc(key, round(v, 2))))
        s.set(self.cfg.get(key, b)); s.pack(fill="x", padx=16, pady=(4, 0))
        self.listen(key, lambda v: (val.configure(text=fmt(v)), s.set(v)))
        return s

    def _slider(self, parent, title, key, a, b, fmt):
        fr = ctk.CTkFrame(parent, fg_color="transparent"); fr.pack(fill="x", padx=16, pady=(12, 0))
        ctk.CTkLabel(fr, text=title, font=(T.UI, 13, "bold"), text_color="#BDBDBD").pack(side="left")
        val = ctk.CTkLabel(fr, text=fmt(self.cfg[key]), text_color="#FF8A80"); val.pack(side="right")
        s = ctk.CTkSlider(parent, from_=a, to=b, button_color=ACCENT, progress_color=ACCENT,
                          command=lambda v: (val.configure(text=fmt(v)), self.setc(key, int(v))))
        s.set(self.cfg[key]); s.pack(fill="x", padx=16, pady=(4, 0))
        return val

    # ---- ayarlar: tek kaynak (self.cfg) + dinleyiciler. Bir ayar değişince onu dinleyen her parça haberdar olur.
    def listen(self, key, fn):
        self._listeners.setdefault(key, []).append(fn)

    def setc(self, k, v):
        self.cfg[k] = v
        for fn in list(self._listeners.get(k, [])):
            try:
                fn(v)
            except Exception:
                pass
        save_cfg(self.cfg)

    def on_model(self, v):
        self.setc("model", v)
        if self.engine.model is not None:   # zaten yüklüyse yenisine geç
            threading.Thread(target=self.engine.load_model, args=(v,), daemon=True).start()

    def on_learn(self):
        self.setc("learn_he", self.learnv.get())
        if self.sub and self.sub.cur:
            self.sub.show(self.sub.cur)

    def on_voice(self, v):
        self.setc("voice_mode", {"Erkek": "Hep erkek", "Kadın": "Hep kadın"}.get(v, v))

    def _manage(self):
        """Hangi kaynak kullanılacak: YouTube eklentisi mi, dinleme (ekran kartı) mı?"""
        try:
            e, y = self.engine, self.yt
            if e.running:
                yt_ok = self.cfg.get("mode", "Otomatik") == "Otomatik" and y.covers_current()
                need_listen = not yt_ok
                if need_listen and not e.listening:
                    e.start_listen()
                elif not need_listen and e.listening:
                    e.stop_listen()
                if yt_ok and y.groups is None:
                    t = "Kaynak: YouTube altyazısı hazırlanıyor…  (birkaç saniye)"
                elif yt_ok:
                    t = "Kaynak: YouTube altyazısı (eklenti)  —  ekran kartı boşta"
                elif e.listening:
                    t = "Kaynak: Dinleyerek çeviri (ekran kartı)"
                    if e.model is None:
                        t += "  —  model yükleniyor…"
                else:
                    t = "Kaynak: dinleme açılamadı"
                self.engl.configure(text=t)
            else:
                self.engl.configure(text="Kaynak: —   (" + self.engine_text + ")")
        finally:
            self.after(500, self._manage)

    BROWSERS = tuple(BROWSER_URLS)

    def on_auto(self):
        self.setc("auto_window", self.autov.get())
        self.win_box.configure(state="disabled" if self.autov.get() else "readonly")
        self.refresh_windows()

    def _auto_pick(self):
        """Önce ayarlardaki tarayıcı, yoksa ilk bulunan tarayıcı; içinde YouTube sekmesi olan pencere önce."""
        pref = self.cfg.get("window_exe", "brave.exe").lower()
        ws = self.windows
        def score(w):
            n, t, p = w
            return ((n.lower() == pref) * 4 + (n.lower() in self.BROWSERS) * 2 + ("youtube" in t.lower()) * 1)
        best = max(ws, key=score, default=None)
        return best if best and score(best) >= 2 else None

    def refresh_windows(self):
        self.windows = list_windows()
        vals = [f"{n.replace('.exe', '')} — {t[:48]}" for n, t, p in self.windows]
        self.win_box.configure(values=vals)
        pick = next((i for i, w in enumerate(self.windows) if w[0].lower() == self.cfg["window_exe"].lower()), 0 if vals else None)
        if self.cfg.get("auto_window", True):
            b = self._auto_pick()
            if b:
                pick = self.windows.index(b)
        if pick is not None:
            self.win_box.set(vals[pick])
        else:
            self.win_box.set("Pencere bulunamadı")

    def toggle(self):
        if self.engine.running:
            self.engine.stop()
            self.btn.configure(text="▶  Dinle ve Sesli Çevir   (F9)", fg_color=ACCENT)
            if self.sub:
                self.sub.destroy(); self.sub = None
            return
        if self.cfg.get("auto_window", True):
            self.refresh_windows()
        cur = self.win_box.get()
        vals = [f"{n.replace('.exe', '')} — {t[:48]}" for n, t, p in self.windows]
        if cur in vals:
            name, title, pid = self.windows[vals.index(cur)]
            self.setc("window_exe", name)
        else:
            name, pid = self.cfg.get("window_exe", "brave.exe"), None
        if self.engine.start(pid, name):
            self.btn.configure(text="■  Durdur   (F9)", fg_color="#424250")
            self.sub = Subtitle(self)
            if self.cfg.get("mode", "Otomatik") == "Otomatik":
                self.yt.start_session()

    def on_mode(self, v):
        self.setc("mode", v)
        if v == "Otomatik" and self.engine.running:
            self.yt.start_session()

    def install_ext(self):
        d = os.path.join(APP_DIR, "brave_eklenti")
        try:
            ext_url = BROWSER_URLS.get(self.cfg.get("window_exe", "brave.exe").lower(), "chrome://extensions")
            self.clipboard_clear(); self.clipboard_append(ext_url)
            os.startfile(d)
        except Exception:
            pass
        win = ctk.CTkToplevel(self); win.title("Tarayıcı eklentisi kurulumu"); win.geometry("560x330")
        win.attributes("-topmost", True)
        ctk.CTkLabel(win, justify="left", anchor="w", font=(T.UI, 14), text=(
            "Bir kerelik kurulum (1 dakika):\n\n"
            "1) Tarayıcının (Brave / Chrome / Opera / Edge) adres çubuğuna tıkla,\n"
            "    Ctrl+V yapıp Enter'a bas (eklenti sayfası adresi panoya kopyalandı).\n"
            "2) Sağ üstteki 'Geliştirici modu' anahtarını aç.\n"
            "3) 'Paketlenmemiş öğe yükle' düğmesine bas.\n"
            "4) Açılan klasör seçme penceresinde şu klasörü seç:\n"
            f"    {d}\n"
            "5) Açık YouTube sekmesini bir kez yenile (F5).\n\n"
            "Programın altında 'Tarayıcı eklentisi bağlı ✓' yazınca tamamdır.\n"
            "Opera'da: önce 'Geliştirici modu', sonra 'Paketlenmemiş uzantı yükle'.")).pack(fill="both", expand=True, padx=20, pady=16)

    def on_capture_lost(self):
        if self.engine.running:
            self.engine.listen_failed = True
            self.status("Dinlenen pencere kapandı. YouTube modu çalışmaya devam eder; dinleme için pencereyi yenileyip tekrar başlat.")

    # --- iş parçacıklarından güvenli çağrılar
    def status(self, t): self.post(lambda: self.stat.configure(text=t))
    # iş parçacıkları arayüze doğrudan dokunmaz: kuyruğa koyar, ana döngü işler (donmayı önler)
    def post(self, fn):
        self._uiq.put(fn)

    def _pump(self):
        try:
            for _ in range(200):
                fn = self._uiq.get_nowait()
                try:
                    fn()
                except Exception:
                    pass
        except queue.Empty:
            pass
        self._beat = time.time()
        self.after(30, self._pump)

    def _freeze_watch(self):
        """Donma bekçisi: pencere 2 sn'den uzun yanıt vermezse NEREDE takıldığını hata_log.txt'ye yazar."""
        import traceback
        main_id = threading.main_thread().ident
        logged, last = 0.0, time.time()
        while True:
            time.sleep(0.5)
            now = time.time()
            lag = now - last - 0.5          # bekçinin kendisi de geç uyandıysa: tüm program durmuş (bellek/GIL)
            last = now
            if lag > 1.5:
                ytmode.log(f"DONMA: tüm program {lag:.1f} sn durdu (bellek diske atılmış ya da ağır bir iş)")
            stall = now - self._beat
            if stall > 2.0 and now - logged > 10:
                logged = now
                try:
                    fr = sys._current_frames().get(main_id)
                    st = "".join(traceback.format_stack(fr, limit=8)) if fr else "?"
                except Exception as e:
                    st = repr(e)
                ytmode.log(f"DONMA: pencere {stall:.1f} sn yanıt vermiyor. Takıldığı yer:\n{st}")

    def set_engine_text(self, t):
        self.engine_text = t
    def set_latency_text(self, t): self.post(lambda: self.lat.configure(text=t))
    def set_ext_status(self, t, ok):
        self.post(lambda: self.ext.configure(text=t, text_color="#81C784" if ok else "#FFB74D"))
    def set_latency(self, s): self.post(lambda: self.lat.configure(text=f"Gecikme: {s:.1f} sn"))
    def log_sys(self, t): self.post(lambda: self._append([(t + "\n\n", "sys")]))
    def snip(self):
        import ekran
        ekran.start_snip(self)

    def clear_log(self):
        self.txt.configure(state="normal")
        self.txt._textbox.delete("1.0", "end")
        self.txt.configure(state="disabled")

    def log_ocr(self, r):
        """Ekran alıntısı çevirisi: log'da ayrı, okunaklı bir kart olarak."""
        L = {"en": "İngilizce", "iw": "İbranice", "he": "İbranice", "tr": "Türkçe"}
        hd = f"✂  {'TARAYICI' if r.get('origin') not in ('ekran',) else 'EKRAN'} ALINTISI   ·   " \
             f"{L.get(r['src'], r['src'])} → {L.get(r['dst'], r['dst'])}   ·   {r.get('ms', 0)} ms" + \
             ("   ·   görüntü panoda (Ctrl+V)" if r.get("clip") else "")
        parts = [("\n", "sys"), (hd + "\n", "ocr_hd"), (r["tr"] + "\n", ("ocr_tr", "ocr_rtl") if r["dst"] == "iw" else "ocr_tr")]
        if r.get("rm"):
            parts.append((r["rm"] + "\n", "ocr_rm"))
        parts.append((r["text"] + "\n", "ocr_src"))
        self._append(parts)

    def log_pair(self, o, tr, who, t, sub=None, he=None):
        """Canlı çeviri: kaynak + Türkçe + İbranice (İbranicesi hazır değilse arkadan gelip yerine oturur)."""
        def f():
            if who == "TR→İbranice":                  # Türkçe video: aslı Türkçe, çevirisi İbranice
                self._append([(f"{who.upper()}\n", "who"), (o + "\n", "tr"), (tr + "\n", "he")])
            else:
                self._append([(f"{who.upper()}\n", "who"), (o + "\n", "orig"), (tr + "\n", "tr")])
                if he:
                    self._append([(he + "\n", "he")])
                elif tr:
                    tb = self.txt._textbox
                    self._hm = getattr(self, "_hm", 0) + 1
                    mk = f"he{self._hm}"
                    tb.mark_set(mk, "end-1c")
                    tb.mark_gravity(mk, "left")
                    threading.Thread(target=self._fill_he, args=(tr, mk), daemon=True).start()
            if self.sub:
                self.sub.show(sub or tr)
        self.post(f)

    def _fill_he(self, tr, mk):
        try:
            import ceviri
            he = ceviri.translate(tr, "tr", "iw")
        except Exception:
            return
        def g():
            tb = self.txt._textbox
            try:
                self.txt.configure(state="normal")
                tb.insert(mk, he + "\n", "he")
                tb.mark_unset(mk)
                self.txt.configure(state="disabled")
            except Exception:
                pass
        self.post(g)
    def _append(self, parts):
        self.txt.configure(state="normal")
        for s, tag in parts:
            self.txt._textbox.insert("end", s, tag)
        lines = int(self.txt._textbox.index("end-1c").split(".")[0])
        if lines > 400:
            self.txt._textbox.delete("1.0", f"{lines - 400}.0")
        self.txt.configure(state="disabled")
        self.txt.see("end")

    def on_close(self):
        try:
            self.engine.stop()
        except Exception:
            pass
        self.destroy()
        os._exit(0)

def single_instance():
    """Program zaten açıksa ikinciyi açma: açık olanı öne getir."""
    h = ctypes.windll.kernel32.CreateMutexW(None, False, "TurkceDublaj_TekKopya")
    if ctypes.windll.kernel32.GetLastError() == 183:      # ERROR_ALREADY_EXISTS
        hwnd = user32.FindWindowW(None, APP_NAME)
        if hwnd:
            user32.ShowWindow(hwnd, 9); user32.SetForegroundWindow(hwnd)
        sys.exit(0)
    return h

if __name__ == "__main__":
    _mutex = single_instance()
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    App().mainloop()
