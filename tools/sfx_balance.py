#!/usr/bin/env python3
"""Баланс SFX к голосу: для каждого кью timeline.json сравнивает громкость звука и голоса в окне вокруг кью.
Цель по практике: ударные (hit/pop/tick/stamp) на 2–4 дБ тише голоса, мягкие (whoosh/riser/swell/ambient) на 6–10 дБ.
Печатает, на сколько дБ поправить gain_db / rms_db каждого кью. Ничего не меняет."""
import argparse, array, json, subprocess
from math import log10
from common import load_json, FFMPEG, die

SR = 16000
HARD = {"hit", "pop", "tick", "stamp", "click", "impact"}


def pcm(path):
    p = subprocess.run([FFMPEG, "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    if p.returncode != 0:
        die("ffmpeg не прочитал %s" % path)
    a = array.array("f")
    a.frombytes(p.stdout[: len(p.stdout) // 4 * 4])
    return a


def rms_db(a, t0, t1):
    i0, i1 = max(0, int(t0 * SR)), min(len(a), int(t1 * SR))
    if i1 <= i0:
        return None
    e = sum(x * x for x in a[i0:i1]) / (i1 - i0)
    return 10 * log10(e) if e > 1e-12 else -90.0


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("timeline")
    ap.add_argument("--voice", required=True)
    ap.add_argument("--sfx", required=True)
    a = ap.parse_args()
    tl = load_json(a.timeline)
    v, s = pcm(a.voice), pcm(a.sfx)
    print("%-8s %-8s %6s %8s %8s %7s  %s" % ("кью", "тип", "t, с", "sfx дБ", "голос дБ", "разница", "совет"))
    bad = 0
    for sc in tl["scenes"]:
        for i, c in enumerate(sc.get("sfx", [])):
            t = c["t"]
            ds, dv = rms_db(s, t - 0.05, t + 0.4), rms_db(v, t - 0.3, t + 0.5)
            if ds is None or dv is None:
                continue
            hard = c["type"] in HARD
            lo, hi = (-4.0, -2.0) if hard else (-10.0, -6.0)
            diff = ds - dv
            if dv < -60:  # под кью нет голоса — сравнивать не с чем
                tip = "под кью тишина голоса: ориентир по слуху"
            elif diff > hi:
                tip = "тише на %.1f дБ" % (diff - hi); bad += 1
            elif diff < lo:
                tip = "громче на %.1f дБ" % (lo - diff); bad += 1
            else:
                tip = "ок"
            print("%-8s %-8s %6.2f %8.1f %8.1f %7.1f  %s" % ("%s:%d" % (sc["id"], i), c["type"], t, ds, dv, diff, tip))
    print("Итого: кью вне цели: %d" % bad)


if __name__ == "__main__":
    main()
