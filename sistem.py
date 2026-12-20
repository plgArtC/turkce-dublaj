# -*- coding: utf-8 -*-
"""📊 Sistem sekmesi (v3): CPU, GPU, RAM, internet canlı grafik + programın kendi durumu + 🧹 Hızlı tazele.
Bakım: program kendi belleğini 5 dk'da bir toparlar; 15 dk kullanılmayan ses tanıma modelini ekran kartından boşaltır."""
import os, gc, time, socket, threading, subprocess, ctypes
import tkinter as tk
import customtkinter as ctk
import psutil
import tema as T

def _gpu_reader():
    """GPU okuyucu: önce NVML (hızlı), yoksa nvidia-smi."""
    try:
        import pynvml
        pynvml.nvmlInit()
        h = pynvml.nvmlDeviceGetHandleByIndex(0)
        name = pynvml.nvmlDeviceGetName(h)
        name = name.decode() if isinstance(name, bytes) else name
        def read():
            u = pynvml.nvmlDeviceGetUtilizationRates(h).gpu
            m = pynvml.nvmlDeviceGetMemoryInfo(h)
            t = pynvml.nvmlDeviceGetTemperature(h, 0)
            return {"util": u, "used": m.used / 2**20, "total": m.total / 2**20, "temp": t, "name": name}
        read()
        return read
    except Exception:
        pass
    def read():
        out = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu,memory.used,memory.total,temperature.gpu,name",
                              "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=4,
                             creationflags=0x08000000)
        u, mu, mt, t, name = [x.strip() for x in out.stdout.strip().splitlines()[0].split(",")]
        return {"util": float(u), "used": float(mu), "total": float(mt), "temp": float(t), "name": name}
    try:
        read()
        return read
    except Exception:
        return None


class Spark(tk.Canvas):
    def __init__(self, master, color, maxv=100.0, **kw):
        super().__init__(master, height=46, bg=T.CARD, highlightthickness=0, bd=0, **kw)
        self.color, self.maxv, self.data = color, maxv, []
    def push(self, v, maxv=None):
        if not self.data:
            self.data = [v] * 60            # grafik baştan tam genişlikte görünsün
        self.data.append(v); del self.data[:-60]
        if maxv:
            self.maxv = maxv
        self.draw()
    def draw(self):
        self.delete("all")
        w, h = max(10, self.winfo_width()), int(self["height"])
        if len(self.data) < 2:
            return
        top = max(self.maxv, max(self.data) * 1.1, 1e-6)
        n = 60
        pts = []
        for i, v in enumerate(self.data):
            x = w - (len(self.data) - 1 - i) * (w / (n - 1))
            y = h - 3 - (h - 8) * min(1.0, v / top)
            pts += [x, y]
        self.create_polygon(*pts, pts[-2], h, pts[0], h, fill=_dim(self.color), outline="")
        self.create_line(*pts, fill=self.color, width=2, smooth=True)

def _dim(c, t=0.22):
    c = c.lstrip("#"); b = T.CARD.lstrip("#")
    a = [int(c[i:i + 2], 16) for i in (0, 2, 4)]; bb = [int(b[i:i + 2], 16) for i in (0, 2, 4)]
    return "#%02x%02x%02x" % tuple(int(y + (x - y) * t) for x, y in zip(a, bb))


class SystemTab:
    def __init__(self, parent, app):
        self.app = app
        self.parent = parent
        self.proc = psutil.Process()
        self.proc.cpu_percent(None)
        psutil.cpu_percent(None)
        self.net0 = psutil.net_io_counters()
        self.net_t = time.time()
        self.sess0 = self.net0
        self.gpu = None
        self.ping = None
        self.last = {}
        top = ctk.CTkFrame(parent, fg_color="transparent")
        top.pack(fill="x", padx=10, pady=(8, 4))
        ctk.CTkLabel(top, text="Sistem durumu", font=T.f(17, "bold"), text_color=T.TEXT).pack(side="left")
        self.clean_btn = ctk.CTkButton(top, text="🧹  Hızlı tazele", height=34, corner_radius=10, font=T.f(13, "bold"),
                                       fg_color=T.ACCENT, hover_color=T.ACCENT_H, command=self.ask_clean)
        self.clean_btn.pack(side="right")
        grid = ctk.CTkFrame(parent, fg_color="transparent")
        grid.pack(fill="x", padx=6)
        for c in range(2):
            grid.grid_columnconfigure(c, weight=1, uniform="c")
        self.cards = {}
        spec = [("cpu", "İşlemci (CPU)", "#8FC8FF"), ("gpu", "Ekran kartı (GPU)", "#9FECC0"),
                ("ram", "Bellek (RAM)", "#FFD27A"), ("net", "İnternet", "#E3A6FF")]
        for k, (key, title, col) in enumerate(spec):
            f = ctk.CTkFrame(grid, fg_color=T.CARD, corner_radius=14)
            f.grid(row=k // 2, column=k % 2, sticky="nsew", padx=5, pady=5)
            hd = ctk.CTkFrame(f, fg_color="transparent"); hd.pack(fill="x", padx=14, pady=(10, 0))
            ctk.CTkLabel(hd, text=title, font=T.f(12, "bold"), text_color=T.SUB).pack(side="left")
            big = ctk.CTkLabel(hd, text="—", font=T.f(20, "bold"), text_color=col)
            big.pack(side="right")
            sub = ctk.CTkLabel(f, text="", font=T.f(11), text_color=T.SUB, anchor="w", justify="left")
            sub.pack(fill="x", padx=14)
            sp = Spark(f, col)
            sp.pack(fill="x", padx=12, pady=(2, 10))
            self.cards[key] = (big, sub, sp)
        info = ctk.CTkFrame(parent, fg_color=T.CARD, corner_radius=14)
        info.pack(fill="both", expand=True, padx=11, pady=(5, 8))
        ctk.CTkLabel(info, text="İbranice Türkçe Öğren Dublaj (bu program)", font=T.f(12, "bold"), text_color=T.SUB,
                     anchor="w").pack(fill="x", padx=14, pady=(10, 2))
        self.me = ctk.CTkLabel(info, text="", font=T.f(12), text_color=T.TEXT, anchor="w", justify="left")
        self.me.pack(fill="x", padx=14)
        self.clean_lbl = ctk.CTkLabel(info, text="", font=T.f(12), text_color=T.GREEN, anchor="w", justify="left")
        self.clean_lbl.pack(fill="x", padx=14, pady=(6, 10))
        threading.Thread(target=self._sampler, daemon=True).start()
        threading.Thread(target=self._maintenance, daemon=True).start()
        self._tick()

    # ---------------------------------------------------------- ölçüm (arka planda, saniyede bir)
    def _sampler(self):
        reader = _gpu_reader()
        n = 0
        while True:
            try:
                d = {"cpu": psutil.cpu_percent(None), "vm": psutil.virtual_memory()}
                now = time.time()
                net = psutil.net_io_counters()
                dt = max(0.2, now - self.net_t)
                d["down"] = (net.bytes_recv - self.net0.bytes_recv) * 8 / dt / 1e6
                d["up"] = (net.bytes_sent - self.net0.bytes_sent) * 8 / dt / 1e6
                d["sdown"] = (net.bytes_recv - self.sess0.bytes_recv) / 2**20
                d["sup"] = (net.bytes_sent - self.sess0.bytes_sent) / 2**20
                self.net0, self.net_t = net, now
                if reader and n % 2 == 0:
                    try:
                        self.gpu = reader()
                    except Exception:
                        pass
                d["gpu"] = self.gpu
                if n % 5 == 0:
                    self.ping = self._ping()
                d["ping"] = self.ping
                d["pcpu"] = self.proc.cpu_percent(None) / max(1, psutil.cpu_count())
                d["pram"] = self.proc.memory_info().rss / 2**20
                self.last = d
            except Exception:
                pass
            n += 1
            time.sleep(1)

    def _ping(self):
        try:
            t0 = time.time()
            s = socket.create_connection(("1.1.1.1", 443), timeout=2)
            s.close()
            return (time.time() - t0) * 1000
        except Exception:
            return None

    def _visible(self):
        try:
            return self.app.tabs.get().endswith("Sistem")
        except Exception:
            return True

    def _tick(self):
        try:
            d = self.last
            if d and self._visible():
                big, sub, sp = self.cards["cpu"]
                big.configure(text=f"%{d['cpu']:.0f}")
                sub.configure(text=f"{psutil.cpu_count(logical=False)} çekirdek / {psutil.cpu_count()} iş parçacığı")
                sp.push(d["cpu"], 100)
                big, sub, sp = self.cards["ram"]
                vm = d["vm"]
                big.configure(text=f"%{vm.percent:.0f}")
                sub.configure(text=f"{vm.used / 2**30:.1f} / {vm.total / 2**30:.1f} GB kullanımda  ·  boş {vm.available / 2**30:.1f} GB")
                sp.push(vm.percent, 100)
                big, sub, sp = self.cards["gpu"]
                g = d.get("gpu")
                if g:
                    big.configure(text=f"%{g['util']:.0f}")
                    sub.configure(text=f"{g['name']}  ·  VRAM {g['used'] / 1024:.1f}/{g['total'] / 1024:.0f} GB  ·  {g['temp']:.0f}°C")
                    sp.push(g["util"], 100)
                else:
                    big.configure(text="—"); sub.configure(text="NVIDIA ekran kartı okunamadı")
                big, sub, sp = self.cards["net"]
                big.configure(text=f"↓ {d['down']:.1f} Mbit/sn")
                p = d.get("ping")
                pt = f"gecikme {p:.0f} ms" if p else "gecikme ölçülemedi"
                sub.configure(text=f"↑ {d['up']:.2f} Mbit/sn  ·  {pt}\nbu oturumda ↓ {d['sdown']:.0f} MB  ↑ {d['sup']:.0f} MB")
                sp.push(d["down"], 10)
                self.me.configure(text=self._me_text(d))
        except Exception:
            pass
        self.parent.after(1000, self._tick)

    def _me_text(self, d):
        import ceviri, onbellek
        eng = getattr(self.app, "engine", None)
        model = getattr(eng, "model_name", None) if eng and eng.model is not None else None
        lines = [f"İşlemci %{d['pcpu']:.1f}  ·  Bellek {d['pram']:.0f} MB  ·  "
                 f"Ses tanıma modeli: {'yüklü (' + model + ')' if model else 'kapalı (gerekince açılır)'}",
                 f"Çeviri gecikmesi (son 40): {ceviri.avg_latency():.0f} ms  ·  önbellek {onbellek.size()} kayıt, "
                 f"isabet %{onbellek.hit_rate():.0f}" + ("  ·  Google dinleniyor (429)" if ceviri.google_busy() else "")]
        try:
            import ekran
            st = getattr(self, "_ocr", None) or ekran.ocr_status()
            self._ocr = st
            if st.get("ok"):
                lines.append("Ekran alıntısı (OCR): Windows OCR hazır" + (" · İbranice ✓" if st.get("he") else
                             " · İbranice paketi yok (OCR_KUR.bat)"))
            else:
                lines.append("Ekran alıntısı (OCR): Windows OCR yok → OCR_KUR.bat çalıştır (şimdilik internet yedeği)")
        except Exception:
            pass
        return "\n".join(lines)

    # ---------------------------------------------------------- otomatik bakım (program kendi çöpünü toplar)
    def _maintenance(self):
        while True:
            time.sleep(300)
            try:
                self.trim_self(unload_after=900, deep=False)
            except Exception:
                pass

    def trim_self(self, unload_after=None, deep=True):
        """Programın kendi belleğini toparla. unload_after: model bu kadar sn kullanılmadıysa GPU'dan boşalt."""
        freed_model = False
        eng = getattr(self.app, "engine", None)
        if eng and eng.model is not None and unload_after is not None:
            idle = time.time() - getattr(eng, "last_asr", time.time())
            if eng.proc is None and idle > unload_after and not eng.model_loading:
                eng.model = None
                freed_model = True
        yt = getattr(self.app, "yt", None)
        if yt is not None and hasattr(yt, "_wcache") and len(yt._wcache) > 1500:
            for _ in range(500):
                yt._wcache.popitem(last=False)
        # NOT: Programın kendi belleğini Windows'a geri vermek (EmptyWorkingSet) ve arka planda tam çöp toplama
        # (gc.collect) bir sonraki tıklamada her şeyi diskten geri yükletiyordu -> pencere birkaç saniye donuyordu.
        # Otomatik bakım artık bunu yapmaz; sadece elle "Hızlı tazele" denince hafif bir toplama yapılır.
        if deep:
            gc.collect(1)
        if freed_model:
            self.app.log_sys("Bakım: 15 dk kullanılmayan ses tanıma modeli ekran kartından boşaltıldı (gerekince yeniden açılır).")
            try:
                self.app.set_engine_text("Dinleme motoru kapalı (gerekince açılır)")
            except Exception:
                pass
        return freed_model

    # ---------------------------------------------------------- 🧹 Hızlı tazele
    def ask_clean(self):
        w = ctk.CTkToplevel(self.app)
        w.title("Hızlı tazele")
        w.geometry("460x380")
        w.configure(fg_color=T.CARD)
        w.transient(self.app)
        w.after(80, w.grab_set)
        ctk.CTkLabel(w, text="🧹  Bilgisayarı tazele", font=T.f(17, "bold"), text_color=T.TEXT).pack(anchor="w", padx=18, pady=(16, 4))
        ctk.CTkLabel(w, text="Güvenli işlemler. Hiçbir programın ayarı, şifresi ya da belgen silinmez.",
                     font=T.f(11), text_color=T.SUB).pack(anchor="w", padx=18)
        opts = [("self", "Programın kendi belleğini toparla", True),
                ("ram", "RAM'i tazele (açık programların boşta tuttuğu belleği Windows'a geri ver)", True),
                ("temp", "Geçici dosyaları sil (Temp klasöründe 1 günden eski olanlar)", True),
                ("dns", "DNS önbelleğini yenile (siteler takılıyorsa iyi gelir)", True),
                ("model", "Ses tanıma modelini ekran kartından boşalt (dinleme kapalıysa)", True)]
        vars_ = {}
        for k, t, v in opts:
            vars_[k] = ctk.BooleanVar(value=v)
            ctk.CTkCheckBox(w, text=t, variable=vars_[k], font=T.f(12), checkbox_width=18, checkbox_height=18,
                            fg_color=T.ACCENT, hover_color=T.ACCENT_H).pack(anchor="w", padx=18, pady=(9, 0))
        row = ctk.CTkFrame(w, fg_color="transparent"); row.pack(fill="x", padx=18, pady=18, side="bottom")
        def go():
            sel = {k: v.get() for k, v in vars_.items()}
            w.destroy()
            self.clean_btn.configure(state="disabled", text="🧹  tazeleniyor…")
            threading.Thread(target=self._clean, args=(sel,), daemon=True).start()
        ctk.CTkButton(row, text="Başlat", width=120, fg_color=T.ACCENT, hover_color=T.ACCENT_H, font=T.f(13, "bold"),
                      command=go).pack(side="right")
        ctk.CTkButton(row, text="Vazgeç", width=100, fg_color=T.LINE, hover_color="#363948",
                      command=w.destroy).pack(side="right", padx=8)

    def _clean(self, sel):
        out = []
        before = psutil.virtual_memory().available
        try:
            if sel.get("self") or sel.get("model"):
                if self.trim_self(unload_after=0 if sel.get("model") else None):
                    out.append("ses modeli boşaltıldı")
            if sel.get("ram"):
                n = self._trim_all()
                out.append(f"{n} programın boşta belleği geri alındı")
            if sel.get("temp"):
                files, mb = self._clean_temp()
                out.append(f"{files} geçici dosya silindi ({mb:.0f} MB)")
            if sel.get("dns"):
                try:
                    subprocess.run(["ipconfig", "/flushdns"], capture_output=True, timeout=10, creationflags=0x08000000)
                    out.append("DNS yenilendi")
                except Exception:
                    pass
        except Exception as e:
            out.append(f"hata: {e}")
        time.sleep(0.5)
        gained = (psutil.virtual_memory().available - before) / 2**20
        msg = f"🧹 Tazelendi: boş RAM {'+' if gained >= 0 else ''}{gained:.0f} MB  ·  " + "  ·  ".join(out)
        def ui():
            self.clean_btn.configure(state="normal", text="🧹  Hızlı tazele")
            self.clean_lbl.configure(text=msg)
            self.app.log_sys(msg)
        self.app.post(ui)

    def _trim_all(self):
        n = 0
        try:
            k32, psapi = ctypes.windll.kernel32, ctypes.windll.psapi
            k32.OpenProcess.restype = ctypes.c_void_p
            psapi.EmptyWorkingSet.argtypes = [ctypes.c_void_p]
            k32.CloseHandle.argtypes = [ctypes.c_void_p]
            me = os.getpid()
            for pid in psutil.pids():
                if pid == me:
                    continue                       # kendimizi boşaltmayız: sonra donma yapar
                h = k32.OpenProcess(0x1000 | 0x0100, False, pid)   # QUERY_LIMITED | SET_QUOTA
                if h:
                    if psapi.EmptyWorkingSet(h):
                        n += 1
                    k32.CloseHandle(h)
        except Exception:
            pass
        return n

    def _clean_temp(self):
        root = os.environ.get("TEMP") or os.environ.get("TMP")
        if not root or not os.path.isdir(root) or len(root) < 8:
            return 0, 0.0
        cutoff = time.time() - 86400
        files, size = 0, 0
        for dp, dns, fns in os.walk(root, topdown=False):
            for fn in fns:
                p = os.path.join(dp, fn)
                try:
                    st = os.stat(p)
                    if st.st_mtime < cutoff:
                        os.remove(p)
                        files += 1; size += st.st_size
                except Exception:
                    pass
            if dp != root:
                try:
                    if os.stat(dp).st_mtime < cutoff:
                        os.rmdir(dp)          # sadece boşsa silinir
                except Exception:
                    pass
        return files, size / 2**20
