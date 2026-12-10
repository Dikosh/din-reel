#!/usr/bin/env python3
"""Детерминированный синтез SFX (stdlib) по кью из timeline.json -> sfx.wav (48 кГц стерео)."""
import argparse, json, math, random, struct, wave
from common import load_json, die

SR = 48000
PITCH = [0.95, 1.0, 1.05]


def env_sin(n):
    return [math.sin(math.pi * i / n) for i in range(n)]


def whoosh(p, rng):
    n = int(0.35 * SR); y = []; lp = 0.0; e = env_sin(n)
    for i in range(n):
        x = i / n
        a = min(0.95, (0.03 + 0.5 * math.sin(math.pi * x)) * p)  # полоса «ездит»
        lp += a * (rng.uniform(-1, 1) - lp)
        y.append(lp * e[i] * 2.2)
    return y


def hit(p, rng):
    n = int(0.4 * SR); y = []; ph = 0.0
    for i in range(n):
        t = i / SR
        f = (60 - 20 * (t / 0.4)) * p
        ph += 2 * math.pi * f / SR
        s = math.sin(ph) * math.exp(-t * 9)
        if i < int(0.004 * SR):
            s += rng.uniform(-1, 1) * 0.8 * (1 - i / (0.004 * SR))
        y.append(s)
    return y


def pop(p, rng):
    n = int(0.08 * SR)
    return [math.sin(2 * math.pi * 900 * p * i / SR) * math.exp(-i / SR * 60) for i in range(n)]


def tick(p, rng):
    n = int(0.03 * SR)
    return [(math.sin(2 * math.pi * 2500 * p * i / SR) * 0.6 + rng.uniform(-1, 1) * 0.4) * math.exp(-i / SR * 150)
            for i in range(n)]


def riser(p, rng):
    n = int(1.2 * SR); y = []; lp = 0.0; ph = 0.0
    for i in range(n):
        x = i / n
        lp += (0.05 + 0.6 * x) * (rng.uniform(-1, 1) - lp)
        ph += 2 * math.pi * (200 + 1400 * x * x) * p / SR
        y.append((lp * 1.6 * 0.6 + math.sin(ph) * 0.4) * x * x)
    return y


def swell(p, rng):
    n = int(1.0 * SR); y = []; e = env_sin(n)
    for i in range(n):
        t = i / SR
        s = sum(math.sin(2 * math.pi * f * p * t + k) for k, f in enumerate((220, 277.2, 329.6)))
        y.append(s / 3 * e[i] * e[i])
    return y


GEN = {"whoosh": whoosh, "hit": hit, "pop": pop, "tick": tick, "riser": riser, "swell": swell}


def main():
    ap = argparse.ArgumentParser(description="Синтез sfx.wav по кью из timeline.json.")
    ap.add_argument("timeline")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    tl = load_json(a.timeline)
    n = int((tl["duration"] + 1.5) * SR)
    buf = [0.0] * n
    cnt = {k: 0 for k in GEN}
    cues = sorted((c for s in tl["scenes"] for c in s["sfx"]), key=lambda c: c["t"])
    for idx, c in enumerate(cues):
        ty = c["type"]
        if ty not in GEN:
            die("неизвестный тип sfx '%s' (есть: %s)" % (ty, ", ".join(GEN)))
        p = PITCH[cnt[ty] % 3]; cnt[ty] += 1
        y = GEN[ty](p, random.Random(1000 + idx))
        g = 10 ** (c.get("gain_db", -6) / 20)
        st = int(c["t"] * SR) - (len(y) if ty == "riser" else 0)  # riser заканчивается в t
        for i, v in enumerate(y):
            j = st + i
            if 0 <= j < n:
                buf[j] += v * g
    with wave.open(a.out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        fr = bytearray()
        for v in buf:
            s = int(max(-1, min(1, v)) * 32767)
            fr += struct.pack("<hh", s, s)
        w.writeframes(bytes(fr))
    print("OK: %d кью (%s), %.2f с -> %s" % (len(cues), ", ".join("%s×%d" % kv for kv in cnt.items() if kv[1]),
                                              n / SR, a.out))


if __name__ == "__main__":
    main()
