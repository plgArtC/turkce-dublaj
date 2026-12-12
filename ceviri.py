# -*- coding: utf-8 -*-
"""Ortak çevirmen: Google (gtx) -> Google yedek uç -> MyMemory. Google 'çok istek' (429) derse bir süre dinlendirilir."""
import time, threading, requests

_http = requests.Session()
_lock = threading.Lock()
_cool = {"gtx": 0.0, "t": 0.0}

def _log(m):
    try:
        import ytmode
        ytmode.log(m)
    except Exception:
        pass

def _gtx(text, sl, tl):
    r = _http.get("https://translate.googleapis.com/translate_a/single",
                  params={"client": "gtx", "sl": sl, "tl": tl, "dt": "t", "q": text}, timeout=12)
    if r.status_code == 429:
        raise PermissionError("429")
    r.raise_for_status()
    return "".join(p[0] for p in r.json()[0] if p and p[0])

def _t(text, sl, tl):
    r = _http.get("https://clients5.google.com/translate_a/t",
                  params={"client": "dict-chrome-ex", "sl": sl, "tl": tl, "q": text}, timeout=12)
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
        r = _http.get("https://api.mymemory.translated.net/get", params={"q": line[:480], "langpair": f"{s}|{t}"}, timeout=12)
        out.append(r.json()["responseData"]["translatedText"])
    return "\n".join(out)

def translate(text, sl="auto", tl="tr"):
    """Önce Google, olmazsa yedekler. Hepsi olmazsa hata fırlatır."""
    now = time.time()
    for name, fn in (("gtx", _gtx), ("t", _t)):
        if _cool[name] > now:
            continue
        try:
            return fn(text, sl, tl)
        except PermissionError:
            _cool[name] = time.time() + 90           # Google'ı 90 sn dinlendir
            _log(f"ÇEVİRİ: Google '{name}' çok istek (429) dedi, 90 sn yedek kullanılacak")
        except Exception as e:
            _log(f"ÇEVİRİ hata ({name}): {e!r}")
    return _mymemory(text, sl, tl)

def google_busy():
    return _cool["gtx"] > time.time()
