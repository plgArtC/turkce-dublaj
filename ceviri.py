# -*- coding: utf-8 -*-
"""Ortak çevirmen (v3): önce kalıcı önbellek (anında), sonra Google (gtx) -> Google yedek uç -> MyMemory.
 - Bağlantılar açık tutulur (ilk çeviri de el sıkışma beklemez).
 - Google 'çok istek' (429) derse bir süre dinlendirilir.
 - Her çevirinin süresi ölçülür (Sistem sekmesinde gösterilir)."""
import time, threading, requests
from requests.adapters import HTTPAdapter
import onbellek

_http = requests.Session()
_http.mount("https://", HTTPAdapter(pool_connections=8, pool_maxsize=24))
_http.headers["User-Agent"] = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
_cool = {"gtx": 0.0, "t": 0.0}
lat = []            # son çeviri süreleri (ms)

def _log(m):
    try:
        import ytmode
        ytmode.log(m)
    except Exception:
        pass

def _note(t0):
    lat.append((time.time() - t0) * 1000)
    del lat[:-40]

def avg_latency():
    return sum(lat) / len(lat) if lat else 0.0

def _gtx_raw(text, sl, tl, dt="t"):
    r = _http.get("https://translate.googleapis.com/translate_a/single",
                  params={"client": "gtx", "sl": sl, "tl": tl, "dt": dt, "q": text}, timeout=10)
    if r.status_code == 429:
        raise PermissionError("429")
    r.raise_for_status()
    return r.json()

def _gtx(text, sl, tl):
    j = _gtx_raw(text, sl, tl)
    return "".join(p[0] for p in j[0] if p and p[0])

def _t(text, sl, tl):
    r = _http.get("https://clients5.google.com/translate_a/t",
                  params={"client": "dict-chrome-ex", "sl": sl, "tl": tl, "q": text}, timeout=10)
    if r.status_code == 429:
        raise PermissionError("429")
    r.raise_for_status()
    j = r.json()
    x = j[0] if isinstance(j, list) else j
    if isinstance(x, list): x = x[0]
    if isinstance(x, dict): x = x.get("trans") or ""
    return str(x)

def _mymemory(text, sl, tl):
    s = "autodetect" if sl == "auto" else ("he" if sl == "iw" else sl)
    t = "he" if tl == "iw" else tl
    out = []
    for line in text.split("\n"):             # 500 karakter sınırı: satır satır
        if not line.strip():
            out.append(""); continue
        r = _http.get("https://api.mymemory.translated.net/get", params={"q": line[:480], "langpair": f"{s}|{t}"}, timeout=10)
        out.append(r.json()["responseData"]["translatedText"])
    return "\n".join(out)

def translate(text, sl="auto", tl="tr"):
    """Önce önbellek, sonra Google, olmazsa yedekler. Hepsi olmazsa hata fırlatır."""
    k = onbellek.key("t", sl, tl, text)
    v = onbellek.get(k)
    if v is not None:
        return v
    t0 = time.time()
    now = t0
    for name, fn in (("gtx", _gtx), ("t", _t)):
        if _cool[name] > now:
            continue
        try:
            out = fn(text, sl, tl)
            _note(t0)
            onbellek.put(k, out)
            return out
        except PermissionError:
            _cool[name] = time.time() + 90           # Google'ı 90 sn dinlendir
            _log(f"ÇEVİRİ: Google '{name}' çok istek (429) dedi, 90 sn yedek kullanılacak")
        except Exception as e:
            _log(f"ÇEVİRİ hata ({name}): {e!r}")
    out = _mymemory(text, sl, tl)
    _note(t0)
    onbellek.put(k, out)
    return out

def detect_translate(text, tl="tr"):
    """Dili kendisi bulup çevirir. Dönüş: (çeviri, kaynak_dil). Önbellekli."""
    k = onbellek.key("d", tl, text)
    v = onbellek.get(k)
    if v is not None:
        return v[0], v[1]
    t0 = time.time()
    if _cool["gtx"] <= t0:
        try:
            j = _gtx_raw(text, "auto", tl)
            out = "".join(p[0] for p in j[0] if p and p[0])
            src = j[2] if len(j) > 2 and isinstance(j[2], str) else "auto"
            _note(t0)
            onbellek.put(k, [out, src])
            return out, src
        except PermissionError:
            _cool["gtx"] = time.time() + 90
        except Exception as e:
            _log(f"ÇEVİRİ (algıla) hata: {e!r}")
    return translate(text, "auto", tl), "auto"

def google_busy():
    return _cool["gtx"] > time.time()

def _warm():
    """Bağlantıyı önceden aç ve açık tut: ilk çeviri de beklemeden gelsin."""
    while True:
        try:
            _http.head("https://translate.googleapis.com/", timeout=6)
        except Exception:
            pass
        time.sleep(50)

threading.Thread(target=_warm, daemon=True).start()
