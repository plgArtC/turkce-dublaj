# -*- coding: utf-8 -*-
"""📜 Kutsal metinler sekmesi: Sefaria'dan (sefaria.org, ücretsiz açık kütüphane) İbranice metin çeker,
Türkçeye çevirir ve sesli okur.
 - 🎲 Rastgele: seçilen kaynaktan (Tora, Tanah, Tehillim, Mişna, Pirkei Avot, Talmud, Zohar, Sefer Yetzira,
   Kabala / Sefirot) rastgele bir pasuk / bölüm.
 - 🔎 Konuyla: Türkçe ya da İngilizce bir konu yaz (ör. sevgi, Musa, yaratılış, Şabat, sefirot) -> o konuyla
   ilgili kaynaklardan rastgele biri.
 - ⏭ Sonraki: kaldığın yerden devam.
Türkçe çeviri: İngilizce çevirisi varsa ondan (daha doğru), ayrıca doğrudan İbraniceden."""
import re, os, json, random, threading, webbrowser
import tkinter as tk
import customtkinter as ctk
import tema as T

API = "https://www.sefaria.org/api"
TANAKH = ["Genesis", "Exodus", "Leviticus", "Numbers", "Deuteronomy", "Joshua", "Judges", "I Samuel", "II Samuel",
          "I Kings", "II Kings", "Isaiah", "Jeremiah", "Ezekiel", "Hosea", "Joel", "Amos", "Obadiah", "Jonah", "Micah",
          "Nahum", "Habakkuk", "Zephaniah", "Haggai", "Zechariah", "Malachi", "Psalms", "Proverbs", "Job",
          "Song of Songs", "Ruth", "Lamentations", "Ecclesiastes", "Esther", "Daniel", "Ezra", "Nehemiah",
          "I Chronicles", "II Chronicles"]
MISHNAH = ["Mishnah " + t for t in ("Berakhot", "Peah", "Shabbat", "Pesachim", "Yoma", "Sukkah", "Rosh Hashanah",
           "Taanit", "Megillah", "Chagigah", "Ketubot", "Sotah", "Kiddushin", "Bava Kamma", "Bava Metzia",
           "Bava Batra", "Sanhedrin", "Eduyot", "Avodah Zarah", "Tamid", "Middot")]
BAVLI = ["Berakhot", "Shabbat", "Eruvin", "Pesachim", "Yoma", "Sukkah", "Beitzah", "Rosh Hashanah", "Taanit",
         "Megillah", "Moed Katan", "Chagigah", "Yevamot", "Ketubot", "Nedarim", "Nazir", "Sotah", "Gittin",
         "Kiddushin", "Bava Kamma", "Bava Metzia", "Bava Batra", "Sanhedrin", "Makkot", "Shevuot", "Avodah Zarah",
         "Horayot", "Zevachim", "Menachot", "Chullin", "Bekhorot", "Arakhin", "Temurah", "Keritot", "Niddah"]
# her kaynak: kitap listesi; talmud=sayfa (2a, 2b…) adresleme; cumulative=bölümde paragraf numarası kesintisiz (Zohar)
SOURCES = {
    "Tora": {"books": TANAKH[:5]},
    "Tanah (tümü)": {"books": TANAKH},
    "Tehillim": {"books": ["Psalms"]},
    "Mişna": {"books": MISHNAH},
    "Pirkei Avot": {"books": ["Pirkei Avot"]},
    "Talmud": {"books": BAVLI, "talmud": True},
    "Zohar": {"books": ["Zohar"], "cumulative": True},
    "Sefer Yetzira": {"books": ["Sefer Yetzirah"]},
    "Kabala (Sefirot)": {"books": ["Pardes Rimonim", "Tomer Devorah", "Shaarei Orah", "Etz Chaim", "Tikkunei Zohar"]},
}
_shapes = {}

NIKUD = re.compile(r"[\u0591-\u05C7]")
HIST_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sefaria_gecmis.json")
TAG = re.compile(r"<[^>]+>")

def _log(m):
    try:
        import ytmode
        ytmode.log(m)
    except Exception:
        pass

def _http():
    import ceviri
    return ceviri._http

def _flat(x):
    if isinstance(x, list):
        return " ".join(_flat(i) for i in x if i)
    return TAG.sub("", str(x or "")).replace("&nbsp;", " ").strip()

def _refs_in(obj, out):
    """Topic cevabının içindeki tüm 'ref' metinlerini topla (yapı değişse de bulur; kaynak sayfaları hariç)."""
    if isinstance(obj, dict):
        r = obj.get("ref")
        if isinstance(r, str) and not obj.get("is_sheet") and not r.startswith("Sheet"):
            out.append(r)
        for v in obj.values():
            _refs_in(v, out)
    elif isinstance(obj, list):
        for v in obj:
            _refs_in(v, out)
    return out

def _shape(book):
    """Kitabın yapısı (bölüm / pasuk sayıları). Hızlıdır ve önbelleğe alınır."""
    if book in _shapes:
        return _shapes[book]
    j = _http().get(API + "/shape/" + book, timeout=15).json()
    x = j[0] if isinstance(j, list) and j else j
    if not isinstance(x, dict) or x.get("error") or "chapters" not in x:
        raise RuntimeError(f"{book}: yapı alınamadı")
    _shapes[book] = x
    return x

def _total(c):
    if isinstance(c, int):
        return c
    if isinstance(c, dict):
        return _total(c.get("chapters", 0))
    return sum(_total(x) for x in c) if c else 0

def _pick(lst):
    w = [_total(x) for x in lst]
    if not sum(w):
        raise RuntimeError("boş bölüm")
    return random.choices(range(len(lst)), weights=w)[0]

def _path(c, cumulative, talmud, top=True):
    """İç içe sayı listesinden rastgele bir adres: [bölüm, (alt bölüm), pasuk]."""
    i = _pick(c)
    el = c[i]
    first = (f"{i // 2 + 1}{'ab'[i % 2]}" if talmud and top else str(i + 1))
    if isinstance(el, int):
        seg = random.randint(1, el)
        if cumulative:
            seg += sum(_total(x) for x in c[:i])
        return [first, str(seg)]
    return [first] + _path(el, cumulative, False, top=False)

def random_ref(source):
    """Kaynaktan rastgele pasuk: kitabın yapısına bakıp yerel olarak seçilir (Sefaria'nın yavaş 'random' ucu kullanılmaz)."""
    spec = SOURCES.get(source, SOURCES["Tora"])
    books = list(spec["books"])
    random.shuffle(books)
    err = None
    for book in books[:4]:
        try:
            x = _shape(book)
            title = x.get("title") or book
            ch = x["chapters"]
            if x.get("isComplex") and ch and isinstance(ch[0], dict):
                node = ch[_pick(ch)]
                t, c = node.get("title") or title, node.get("chapters")
                if isinstance(c, int):
                    return f"{t} {random.randint(1, c)}"
                return f"{t} " + ":".join(_path(c, spec.get("cumulative"), spec.get("talmud")))
            if isinstance(ch, int):
                return f"{title} {random.randint(1, ch)}"
            return f"{title} " + ":".join(_path(ch, spec.get("cumulative"), spec.get("talmud")))
        except Exception as e:
            err = e
            _log(f"SEFARIA rastgele hata ({book}): {e!r}")
    raise RuntimeError(f"Sefaria'dan rastgele metin alınamadı ({err})")

def topic_ref(query):
    """Konu (Türkçe/İngilizce) -> o konudaki kaynaklardan rastgele bir ref."""
    import ceviri
    q = query.strip()
    cands = [q]
    try:
        en, src = ceviri.detect_translate(q, "en")
        if en and en.lower() != q.lower():
            cands.insert(0, en)
    except Exception:
        pass
    for c in cands:
        slug = None
        try:
            j = _http().get(API + "/name/" + c, params={"limit": 10, "type": "Topic"}, timeout=12).json()
            for o in j.get("completion_objects") or []:
                if o.get("type") == "Topic" and o.get("key"):
                    slug = o["key"]; break
        except Exception as e:
            _log(f"SEFARIA konu arama hata: {e!r}")
        if not slug:
            slug = re.sub(r"[^a-z0-9]+", "-", c.lower()).strip("-")
        try:
            j = _http().get(API + "/v2/topics/" + slug, params={"with_refs": 1}, timeout=15).json()
            refs = [r for r in _refs_in(j.get("refs") or j, []) if r]
            if refs:
                return random.choice(refs[:300]), (j.get("primaryTitle") or {}).get("en") or c
        except Exception as e:
            _log(f"SEFARIA konu hata ({slug}): {e!r}")
    raise RuntimeError(f"'{query}' konusunda kaynak bulunamadı")

def fetch(ref):
    """ref -> {ref, heRef, he, en, next, prev}"""
    out = {"ref": ref, "heRef": "", "he": "", "en": "", "next": None, "prev": None}
    try:
        j = _http().get(API + "/v3/texts/" + ref,
                        params=[("version", "hebrew"), ("version", "english"), ("return_format", "text_only")],
                        timeout=15).json()
        for v in j.get("versions") or []:
            lang = (v.get("actualLanguage") or v.get("language") or "")[:2]
            if lang == "he" and not out["he"]:
                out["he"] = _flat(v.get("text"))
            elif lang == "en" and not out["en"]:
                out["en"] = _flat(v.get("text"))
        out["ref"] = j.get("ref") or ref
        out["heRef"] = j.get("heRef") or ""
        out["next"], out["prev"] = j.get("next"), j.get("prev")
        if j.get("error"):
            _log(f"SEFARIA metin hata ({ref}): {j.get('error')}")
    except Exception as e:
        _log(f"SEFARIA v3 hata ({ref}): {e!r}")
    if not out["he"] or not out["next"]:
        try:                                   # eski uç: 'next' ve metin için yedek
            j = _http().get(API + "/texts/" + ref, params={"context": 0, "commentary": 0, "pad": 0}, timeout=15).json()
            out["he"] = out["he"] or _flat(j.get("he"))
            out["en"] = out["en"] or _flat(j.get("text"))
            out["heRef"] = out["heRef"] or j.get("heRef") or ""
            out["next"] = out["next"] or j.get("next")
            out["prev"] = out["prev"] or j.get("prev")
        except Exception as e:
            _log(f"SEFARIA v1 hata ({ref}): {e!r}")
    if not out["he"]:
        raise RuntimeError(f"{ref}: İbranice metin bulunamadı")
    out["he"] = out["he"][:3000]
    out["en"] = out["en"][:3000]
    return out

def translate(d):
    import ceviri
    plain_he = NIKUD.sub("", d["he"])
    d["tr_he"] = ceviri.translate(plain_he, "iw", "tr")
    d["tr_en"] = ceviri.translate(d["en"], "en", "tr") if d["en"] else ""
    return d


class SefariaTab:
    def __init__(self, parent, app):
        self.app = app
        self.cur = None
        self.busy = False
        top = ctk.CTkFrame(parent, fg_color="transparent")
        top.pack(fill="x", padx=10, pady=(8, 2))
        ctk.CTkLabel(top, text="📜  Kutsal metinler", font=T.f(17, "bold"), text_color=T.TEXT).pack(side="left")
        ctk.CTkLabel(top, text="kaynak: sefaria.org", font=T.f(11), text_color=T.SUB).pack(side="left", padx=10, pady=(4, 0))
        self.contv = ctk.BooleanVar(value=app.cfg.get("sefaria_cont", False))
        ctk.CTkSwitch(top, text="Sırayla devam (okuyunca sonrakine geç)", variable=self.contv, progress_color=T.ACCENT,
                      font=T.f(12), command=lambda: app.setc("sefaria_cont", self.contv.get())).pack(side="right", padx=(10, 0))
        self.autov = ctk.BooleanVar(value=app.cfg.get("sefaria_say", True))
        ctk.CTkSwitch(top, text="Çekince sesli oku", variable=self.autov, progress_color=T.ACCENT, font=T.f(12),
                      command=lambda: app.setc("sefaria_say", self.autov.get())).pack(side="right")
        row = ctk.CTkFrame(parent, fg_color=T.CARD, corner_radius=12)
        row.pack(fill="x", padx=10, pady=6)
        self.src = ctk.CTkOptionMenu(row, values=list(SOURCES), width=170, fg_color=T.LINE, button_color=T.LINE,
                                     button_hover_color="#363948", font=T.f(12),
                                     command=lambda v: app.setc("sefaria_src", v))
        self.src.set(app.cfg.get("sefaria_src", "Tora"))
        self.src.pack(side="left", padx=(10, 6), pady=10)
        ctk.CTkButton(row, text="🎲  Rastgele çek", width=140, height=32, corner_radius=10, font=T.f(13, "bold"),
                      fg_color=T.ACCENT, hover_color=T.ACCENT_H, command=self.pull_random).pack(side="left", padx=4)
        ctk.CTkLabel(row, text="veya konu:", font=T.f(12), text_color=T.SUB).pack(side="left", padx=(14, 4))
        self.q = ctk.CTkEntry(row, width=220, placeholder_text="ör. sevgi, Musa, yaratılış, sefirot", font=T.f(12))
        self.q.pack(side="left", padx=4)
        self.q.bind("<Return>", lambda e: self.pull_topic())
        ctk.CTkButton(row, text="🔎  Konuyla çek", width=120, height=32, corner_radius=10, font=T.f(12, "bold"),
                      fg_color="#22304A", hover_color="#2C3E5E", text_color="#9FD0FF",
                      command=self.pull_topic).pack(side="left", padx=4)
        self.status = ctk.CTkLabel(parent, text="Bir kaynak seç ve 🎲 Rastgele çek'e bas.", font=T.f(11),
                                   text_color=T.SUB, anchor="w")
        self.status.pack(fill="x", padx=16)
        mid = ctk.CTkFrame(parent, fg_color="transparent")
        mid.pack(fill="both", expand=True, padx=10, pady=(4, 6))
        side = ctk.CTkFrame(mid, fg_color=T.CARD, corner_radius=12, width=230)
        side.pack(side="right", fill="y", padx=(6, 0))
        side.pack_propagate(False)
        ctk.CTkLabel(side, text="🕘  Son 10 metin", font=T.f(12, "bold"), text_color=T.SUB, anchor="w").pack(fill="x", padx=12, pady=(10, 4))
        self.hbox = ctk.CTkScrollableFrame(side, fg_color="transparent")
        self.hbox.pack(fill="both", expand=True, padx=4, pady=(0, 6))
        self.hist = self._load_hist()
        self.txt = ctk.CTkTextbox(mid, fg_color="#121319", wrap="word", corner_radius=12, font=T.f(14))
        self.txt.pack(side="left", fill="both", expand=True)
        tb = self.txt._textbox
        tb.configure(padx=16, pady=12)
        tb.tag_config("ref", foreground="#9FD0FF", font=T.f(13, "bold"), spacing3=6)
        tb.tag_config("he", foreground="#FFFFFF", font=(T.UIB, 24), justify="right", spacing1=4, spacing3=10)
        tb.tag_config("lbl", foreground="#8B8FA3", font=T.f(10, "bold"), spacing1=8)
        tb.tag_config("tr", foreground="#FFE7A8", font=T.f(16, "bold"), spacing1=2, spacing3=6)
        tb.tag_config("tr2", foreground="#C9CCD8", font=T.f(13), spacing3=6)
        tb.tag_config("en", foreground="#7D84A3", font=T.f(12), spacing3=4)
        self.txt.configure(state="disabled")
        bar = ctk.CTkFrame(parent, fg_color="transparent")
        bar.pack(fill="x", padx=10, pady=(0, 8))
        mk = lambda t, cmd, fg=T.LINE: ctk.CTkButton(bar, text=t, height=30, corner_radius=9, font=T.f(12), width=10,
                                                       fg_color=fg, hover_color="#363948", command=cmd)
        mk("🔊  İbranice oku", self.say_he).pack(side="left", padx=3)
        mk("🔊  Türkçe oku", self.say_tr).pack(side="left", padx=3)
        mk("⏹", self.stop).pack(side="left", padx=3)
        mk("⏮  Önceki", self.pull_prev).pack(side="left", padx=(12, 3))
        mk("⏭  Sonraki", self.pull_next).pack(side="left", padx=3)
        mk("⧉  Kopyala", self.copy).pack(side="right", padx=3)
        mk("🔗  Sefaria'da aç", self.open_web).pack(side="right", padx=3)
        mk("＋  Öğreticiye", self.to_study).pack(side="right", padx=3)
        self._draw_hist()

    # ---------------------------------------------------- çekme
    def _run(self, label, fn):
        if self.busy:
            return
        self.busy = True
        self.status.configure(text=f"⏳  {label}…", text_color="#FFD27A")
        def work():
            try:
                d = fn()
                d = translate(d)
                self.app.post(lambda: self._show(d))
            except Exception as e:
                msg = str(e)
                self.app.post(lambda: self.status.configure(text=f"⚠  {msg} (internet bağlantısını kontrol et)",
                                                            text_color="#FF8F8F"))
            finally:
                self.busy = False
        threading.Thread(target=work, daemon=True).start()

    def pull_random(self):
        src = self.src.get()
        self._run(f"{src} içinden rastgele metin çekiliyor", lambda: fetch(random_ref(src)))

    def pull_topic(self):
        q = self.q.get().strip()
        if not q:
            self.status.configure(text="Önce bir konu yaz (ör. sevgi, Musa, Şabat, sefirot).", text_color="#FFD27A")
            return
        def fn():
            ref, title = topic_ref(q)
            d = fetch(ref)
            d["topic"] = title
            return d
        self._run(f"'{q}' konusunda kaynak aranıyor", fn)

    def pull_next(self):
        if not self.cur or not self.cur.get("next"):
            self.pull_random(); return
        nxt = self.cur["next"]
        self._run("sonraki bölüm çekiliyor", lambda: fetch(nxt))

    def pull_prev(self):
        if not self.cur or not self.cur.get("prev"):
            self.status.configure(text="Öncesi yok (kitabın başı).", text_color="#FFD27A")
            return
        prv = self.cur["prev"]
        self._run("önceki bölüm çekiliyor", lambda: fetch(prv))

    # ---------------------------------------------------- son 10 metin (internet olmadan da yeniden açılır)
    def _load_hist(self):
        try:
            with open(HIST_PATH, encoding="utf-8") as f:
                return json.load(f)[:10]
        except Exception:
            return []

    def _save_hist(self):
        try:
            with open(HIST_PATH, "w", encoding="utf-8") as f:
                json.dump(self.hist[:10], f, ensure_ascii=False)
        except Exception:
            pass

    def _add_hist(self, d):
        keep = {k: d.get(k) for k in ("ref", "heRef", "he", "en", "tr_he", "tr_en", "next", "prev", "topic")}
        self.hist = [keep] + [h for h in self.hist if h.get("ref") != d["ref"]]
        self.hist = self.hist[:10]
        self._save_hist()
        self._draw_hist()

    def _draw_hist(self):
        for w in self.hbox.winfo_children():
            w.destroy()
        if not self.hist:
            ctk.CTkLabel(self.hbox, text="Henüz yok", font=T.f(11), text_color=T.SUB).pack(pady=10)
            return
        for h in self.hist:
            tr = (h.get("tr_en") or h.get("tr_he") or "")
            b = ctk.CTkButton(self.hbox, text=f"{h['ref']}\n{tr[:46]}{'…' if len(tr) > 46 else ''}", anchor="w",
                              height=46, corner_radius=8, font=T.f(11), fg_color=T.CARD2, hover_color="#2A2D3A",
                              text_color=T.TEXT, command=lambda h=h: self._show(dict(h), from_hist=True))
            b.pack(fill="x", padx=4, pady=3)

    # ---------------------------------------------------- gösterme / okuma
    def _show(self, d, from_hist=False):
        self.cur = d
        if not from_hist:
            self._add_hist(d)
        tb = self.txt._textbox
        self.txt.configure(state="normal")
        tb.delete("1.0", "end")
        head = d["ref"] + (f"   ·   {d['heRef']}" if d.get("heRef") else "") + \
            (f"   ·   konu: {d['topic']}" if d.get("topic") else "")
        tb.insert("end", head + "\n", "ref")
        tb.insert("end", d["he"] + "\n", "he")
        main = d.get("tr_en") or d.get("tr_he") or ""
        tb.insert("end", ("TÜRKÇE (İngilizce çevirisinden)" if d.get("tr_en") else "TÜRKÇE") + "\n", "lbl")
        tb.insert("end", main + "\n", "tr")
        if d.get("tr_en") and d.get("tr_he"):
            tb.insert("end", "DOĞRUDAN İBRANİCEDEN\n", "lbl")
            tb.insert("end", d["tr_he"] + "\n", "tr2")
        if d.get("en"):
            tb.insert("end", "İNGİLİZCE (Sefaria)\n", "lbl")
            tb.insert("end", d["en"] + "\n", "en")
        self.txt.configure(state="disabled")
        self.status.configure(text=f"✓  {d['ref']}" + ("   ·   ⏭ ile devam edebilirsin" if d.get("next") else ""),
                              text_color=T.GREEN)
        if self.app.cfg.get("sefaria_say", True) and not from_hist:
            self.say_both()

    def _speak(self, text, dst):
        import ekran
        res = {"tr": text, "dst": dst}
        ekran._speak(self.app, res, force=True)
        return res.get("speak_gen")

    def say_he(self):
        if self.cur:
            self._speak(self.cur["he"], "iw")

    def say_tr(self):
        if self.cur:
            self._speak(self.cur.get("tr_en") or self.cur.get("tr_he") or "", "tr")

    def say_both(self):
        """Önce İbranicesi, bitince Türkçesi."""
        import ekran, time as _t
        d = self.cur
        g = self._speak(d["he"], "iw")
        def wait():
            for _ in range(600):
                if ekran.speech_done(g):
                    break
                _t.sleep(0.2)
            if self.cur is d and ekran._spk["gen"] == g:          # arada başka okuma başlamadıysa
                _t.sleep(0.4)
                g2 = self._speak(d.get("tr_en") or d.get("tr_he") or "", "tr")
                if self.app.cfg.get("sefaria_cont", False):           # sırayla devam: bitince sonraki pasuk
                    for _ in range(900):
                        if ekran.speech_done(g2):
                            break
                        _t.sleep(0.2)
                    if self.cur is d and ekran._spk["gen"] == g2 and d.get("next"):
                        _t.sleep(0.8)
                        self.app.post(self.pull_next)
        threading.Thread(target=wait, daemon=True).start()

    def stop(self):
        import ekran
        ekran._spk["gen"] += 1          # çalan okumayı keser

    def copy(self):
        if not self.cur:
            return
        d = self.cur
        self.app.clipboard_clear()
        self.app.clipboard_append(f"{d['ref']}\n{d['he']}\n\n{d.get('tr_en') or d.get('tr_he') or ''}")
        self.status.configure(text="✓  Kopyalandı", text_color=T.GREEN)

    def open_web(self):
        if self.cur:
            webbrowser.open("https://www.sefaria.org/" + self.cur["ref"].replace(" ", "_"))

    def to_study(self):
        st = getattr(self.app, "study", None)
        if st and self.cur:
            tr = self.cur.get("tr_en") or self.cur.get("tr_he") or ""
            if tr:
                st.add_sentence(tr[:300], "sub")
                self.status.configure(text="✓  Türkçesi öğreticiye eklendi", text_color=T.GREEN)
