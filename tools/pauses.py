#!/usr/bin/env python3
"""Паузы между сценами (tts.py/timeline.py сами voice.pause_after не учитывают).
Для сцен с pause_after >= 0.3 вставляет тишину в voice.mp3 так, чтобы промежуток между последним словом сцены
и первым словом следующей был не меньше pause_after; сдвигает words.json.
Идемпотентно: работает от копий voice_raw.mp3/words_raw.json, которые обновляются, когда tts.py дал новый голос.
Запуск после tts.py, до timeline.py:  python3 pauses.py <папка проекта>"""
import json, os, shutil, subprocess, sys, wave
from common import FFMPEG

D = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
V = os.path.join(D, "assets", "voice")
sc = json.load(open(os.path.join(D, "script.json"), encoding="utf-8"))
pa = {s["id"]: float((s.get("voice") or {}).get("pause_after") or 0) for s in sc["scenes"]}
h = open(os.path.join(V, "voice.hash")).read().strip()
mark = os.path.join(V, "pauses.done")
if not (os.path.exists(mark) and open(mark).read().strip() == h):
    shutil.copy(os.path.join(V, "voice.mp3"), os.path.join(V, "voice_raw.mp3"))
    shutil.copy(os.path.join(V, "words.json"), os.path.join(V, "words_raw.json"))
wj = json.load(open(os.path.join(V, "words_raw.json"), encoding="utf-8"))
W = wj["words"]
ins = []  # (время в исходнике, добавка)
for i in range(len(W) - 1):
    a, b = W[i], W[i + 1]
    if a["scene"] != b["scene"] and pa.get(a["scene"], 0) >= 0.3:
        gap = b["start"] - a["end"]
        add = round(pa[a["scene"]] - gap, 3)
        if add > 0.01:
            ins.append(((a["end"] + b["start"]) / 2, add, a["scene"]))
tmp = os.path.join(V, "_raw.wav")
subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-i", os.path.join(V, "voice_raw.mp3"), "-ac", "1", "-ar", "44100", tmp], check=True)
r = wave.open(tmp, "rb"); sr, sw = r.getframerate(), r.getsampwidth(); pcm = r.readframes(r.getnframes()); r.close()
out, last = bytearray(), 0
for t, add, _ in ins:
    k = int(t * sr) * sw
    out += pcm[last:k] + b"\x00" * (int(add * sr) * sw); last = k
out += pcm[last:]
w2 = os.path.join(V, "_pad.wav"); w = wave.open(w2, "wb"); w.setnchannels(1); w.setsampwidth(sw); w.setframerate(sr); w.writeframes(bytes(out)); w.close()
subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-i", w2, "-ar", "44100", "-b:a", "128k", os.path.join(V, "voice.mp3")], check=True)
os.remove(tmp); os.remove(w2)
for x in W:
    sh = sum(add for t, add, _ in ins if t < x["start"])
    x["start"] = round(x["start"] + sh, 3); x["end"] = round(x["end"] + sh, 3)
wj["duration"] = round(wj["duration"] + sum(a for _, a, _ in ins), 3)
json.dump(wj, open(os.path.join(V, "words.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(mark, "w").write(h)
print("OK: вставлено пауз %d (%s), голос %.2f с" % (len(ins), ", ".join("%s +%.2f" % (s, a) for _, a, s in ins), wj["duration"]))
