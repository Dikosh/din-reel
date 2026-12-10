#!/usr/bin/env python3
"""Встраивает timeline.json (window.TL), chips (window.CHIPS) и бренд/визуалы из script.json (window.META) в index.html
и проставляет TL.duration во все элементы с data-tl-duration.
Использование: sync_tl.py <папка проекта>. index.html должен содержать /*TL-BEGIN*/…/*TL-END*/ и data-tl-duration у корня."""
import json, re, os

import sys
D = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.getcwd()
tl = json.load(open(os.path.join(D, "timeline.json"), encoding="utf-8"))
sc = json.load(open(os.path.join(D, "script.json"), encoding="utf-8"))
chips = {s["id"]: s.get("chips") or [] for s in sc["scenes"]}
p = os.path.join(D, "index.html")
h = open(p, encoding="utf-8").read()
meta = {"title": sc.get("title"), "lang": sc.get("lang"), "hook_type": sc.get("hook_type"), "brand": sc.get("brand") or {},
        "visuals": {s_["id"]: s_.get("visual") or {} for s_ in sc["scenes"]}}
blob = "window.TL=%s;\nwindow.CHIPS=%s;\nwindow.META=%s;" % (json.dumps(tl, ensure_ascii=False), json.dumps(chips, ensure_ascii=False), json.dumps(meta, ensure_ascii=False))
h, n = re.subn(r"/\*TL-BEGIN\*/.*?/\*TL-END\*/", lambda m: "/*TL-BEGIN*/" + blob + "/*TL-END*/", h, flags=re.S)
assert n == 1, "нет маркеров TL-BEGIN/TL-END"
dur = "%.3f" % tl["duration"]
h, k = re.subn(r'data-duration="[\d.]+"(\s+data-tl-duration)', lambda m: 'data-duration="%s"%s' % (dur, m.group(1)), h)
open(p, "w", encoding="utf-8").write(h)
print("OK: TL встроен, duration=%s, обновлено data-duration: %d" % (dur, k))
