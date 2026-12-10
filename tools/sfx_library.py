#!/usr/bin/env python3
"""sfx_lib.wav из настоящих звуков (твоя библиотека SFX) по кью timeline.json.

Звуки берёшь сам: Epidemic Sound через Higgsfield MCP (см. references/sfx-and-music.md), бесплатные паки
(Pixabay, Freesound с подходящей лицензией) или свои записи. Файлы в плагин НЕ входят и между роликами
не переносятся — лицензия у каждого сервиса своя.

cues.json (готовит оркестратор после поиска/скачивания):
{"s01:0": {"file": "assets/sfx/es/stamp.mp3", "align": "peak|start|end", "trim": [0.0, 2.5],
           "anchor_cue": "s06:1" (необяз.: ставить по времени другого кью), "shift": 0.0,
           "gain_db": -8, "rms_db": -20 (необяз.: подогнать громкость кью к этому RMS-окну 0,4 с),
           "fade_out": 0.3, "title": "…", "id": "источник:идентификатор"}}
Ключ = <id сцены>:<номер кью в сцене>. align: peak — самый громкий момент звука ставится в t (удар, щелчок),
start — начало в t, end — конец в t (райзер под удар). Кью без записи синтезируются как в sfx.py (запасной вариант).

Баланс: дорожка НЕ нормируется по общему пику — иначе один громкий щелчок тихо приглушает остальные.
Громкость кью выставляй через rms_db или gain_db; sfx_balance.py подсказывает цифры относительно голоса.
"""
import argparse, json, os, random, struct, subprocess, sys, wave
from math import log10, sqrt

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sfx as synth  # noqa: E402
from common import FFMPEG  # noqa: E402


def decode(path, trim=None):
    cmd = [FFMPEG, "-v", "error"]
    if trim:
        cmd += ["-ss", str(trim[0]), "-t", str(trim[1])]
    cmd += ["-i", path, "-ac", "2", "-ar", str(SR), "-f", "s16le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    n = len(raw) // 4
    a = struct.unpack("<%dh" % (n * 2), raw[: n * 4])
    return [list(a[0::2]), list(a[1::2])]


def loud_rms_db(ch, win=0.4):
    """RMS (dBFS) самого громкого окна win секунд."""
    n = int(win * SR)
    mono = [(l + r) / 65536.0 for l, r in zip(ch[0], ch[1])]
    if not mono:
        return -90.0
    best = 0.0
    step = max(1, n // 4)
    for i in range(0, max(1, len(mono) - n + 1), step):
        seg = mono[i:i + n]
        e = sum(x * x for x in seg) / len(seg)
        best = max(best, e)
    return 10 * log10(best) if best > 0 else -90.0


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("timeline")
    ap.add_argument("--cues", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--root", default=".", help="от чего считать пути file в cues.json")
    a = ap.parse_args()
    tl = json.load(open(a.timeline, encoding="utf-8"))
    cues = json.load(open(a.cues, encoding="utf-8"))
    n = int((tl["duration"] + 1.5) * SR)
    L = [0.0] * n
    R = [0.0] * n
    used, synthd, missing = [], [], []
    rng = random.Random(7)
    counts = {}
    tmap = {"%s:%d" % (sc["id"], i): c["t"] for sc in tl["scenes"] for i, c in enumerate(sc.get("sfx", []))}
    for sc in tl["scenes"]:
        for i, c in enumerate(sc.get("sfx", [])):
            key = "%s:%d" % (sc["id"], i)
            g = 10 ** (c.get("gain_db", -6) / 20)
            e = cues.get(key)
            if e:
                path = os.path.join(a.root, e["file"])
                if not os.path.exists(path):
                    missing.append(key)
                    e = None
            if e:
                ch = decode(path, e.get("trim"))
                ln = len(ch[0])
                fo = int(e.get("fade_out", 0.15) * SR)
                for k in range(max(0, ln - fo), ln):
                    f = (ln - k) / max(1, fo)
                    ch[0][k] *= f
                    ch[1][k] *= f
                al = e.get("align", "peak")
                t0 = tmap.get(e.get("anchor_cue"), c["t"]) + e.get("shift", 0.0)
                if al == "peak":
                    pk = max(range(ln), key=lambda k: abs(ch[0][k]) + abs(ch[1][k])) if ln else 0
                    st = int(t0 * SR) - pk
                elif al == "end":
                    st = int(t0 * SR) - ln
                else:
                    st = int(t0 * SR)
                if e.get("rms_db") is not None:
                    g = 10 ** ((float(e["rms_db"]) - loud_rms_db(ch)) / 20)      # подгон по RMS, а не по пику
                else:
                    g *= 10 ** (e.get("gain_db", 0) / 20)
                for k in range(ln):
                    j = st + k
                    if 0 <= j < n:
                        L[j] += ch[0][k] / 32768 * g
                        R[j] += ch[1][k] / 32768 * g
                used.append("%s %s @%.2f (%s)" % (key, e.get("title", e["file"]), c["t"], al))
            else:
                ty = c["type"]
                v = counts.get(ty, 0)
                counts[ty] = v + 1
                y = getattr(synth, ty)(1 + 0.05 * ((v % 3) - 1), rng)
                st = int(c["t"] * SR) - (len(y) if ty == "riser" else 0)
                for k, s in enumerate(y):
                    j = st + k
                    if 0 <= j < n:
                        L[j] += s * g
                        R[j] += s * g
                synthd.append("%s %s @%.2f" % (key, ty, c["t"]))
    pk = max(max(abs(x) for x in L), max(abs(x) for x in R), 1e-9)
    if pk > 0.94:  # страховка от клиппинга: мягко опускаем всё одним коэффициентом и говорим об этом
        print("WARN: пик sfx %.2f > 0.94 — дорожка опущена на %.1f дБ целиком; снизь gain_db/rms_db самых громких кью" % (pk, 20 * log10(pk / 0.94)))
        k_ = 0.94 / pk
    else:
        k_ = 1.0
    with wave.open(a.out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<hh", int(max(-1, min(1, l * k_)) * 32767),
                                           int(max(-1, min(1, r * k_)) * 32767)) for l, r in zip(L, R)))
    for u in used:
        print("LIB  ", u)
    for s in synthd:
        print("SYNTH", s)
    for m in missing:
        print("WARN: нет файла для", m)
    print("OK: %d из библиотеки, %d синтез, пик %.1f dBFS, %.2f с -> %s" % (
        len(used), len(synthd), 20 * log10(min(pk, 0.94) if pk else 1e-9), n / SR, a.out))


if __name__ == "__main__":
    main()
