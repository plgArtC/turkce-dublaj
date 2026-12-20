# -*- coding: utf-8 -*-
"""Kalıcı çeviri önbelleği: bir kez çevrilen cümle/kelime bir daha internete gitmez (anında gelir).
Dosya: ceviri_onbellek.json (program klasöründe). 30 sn'de bir, değişiklik varsa diske yazılır."""
import os, json, time, threading
from collections import OrderedDict

_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ceviri_onbellek.json")
_MAX = 25000
_lock = threading.Lock()
_d = OrderedDict()
_dirty = False
stats = {"hit": 0, "miss": 0}

def _load():
    global _d
    try:
        with open(_PATH, encoding="utf-8") as f:
            _d = OrderedDict(json.load(f))
    except Exception:
        _d = OrderedDict()

def _saver():
    global _dirty
    while True:
        time.sleep(30)
        save()

def save():
    global _dirty
    if not _dirty:
        return
    with _lock:
        data = list(_d.items())
        _dirty = False
    try:
        tmp = _PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        os.replace(tmp, _PATH)
    except Exception:
        pass

def key(*parts):
    return "\x1f".join(str(p) for p in parts)

def get(k):
    with _lock:
        v = _d.get(k)
        if v is not None:
            _d.move_to_end(k)
            stats["hit"] += 1
        else:
            stats["miss"] += 1
        return v

def put(k, v):
    global _dirty
    if v is None or v == "" or v == [] or len(k) > 2200:    # çok uzun metinler diske yazılmaz (dosya şişmesin)
        return
    with _lock:
        _d[k] = v
        _d.move_to_end(k)
        while len(_d) > _MAX:
            _d.popitem(last=False)
        _dirty = True

def hit_rate():
    n = stats["hit"] + stats["miss"]
    return (100.0 * stats["hit"] / n) if n else 0.0

def size():
    return len(_d)

_load()
threading.Thread(target=_saver, daemon=True).start()
