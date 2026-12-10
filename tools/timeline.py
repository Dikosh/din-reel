#!/usr/bin/env python3
"""Таймлайн из script.json + words.json: сцены, on_screen, beats, sfx, кадры."""
import argparse, json, sys
from common import load_json, die, find_anchor

TAIL = 2.2


def main():
    ap = argparse.ArgumentParser(description="Строит timeline.json по таймингам слов.")
    ap.add_argument("script")
    ap.add_argument("words")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    sc_json, wj = load_json(a.script), load_json(a.words)
    fps = sc_json.get("fps", 30)
    allw = wj["words"]
    fr = lambda t: round(t * fps)
    scenes = []
    for sc in sc_json["scenes"]:
        ws = [w for w in allw if w["scene"] == sc["id"]]
        if not ws:
            die("сцена %s: нет слов в words.json" % sc["id"])
        scenes.append((sc, ws))
    res, ne = [], 0
    for i, (sc, ws) in enumerate(scenes):
        start = 0.0 if i == 0 else ws[0]["start"]
        end = scenes[i + 1][1][0]["start"] if i + 1 < len(scenes) else ws[-1]["end"] + TAIL

        def at(item):
            idx = find_anchor([w["w"] for w in ws], item.get("anchor_word", ""))
            if idx is None:
                die("сцена %s: anchor_word '%s' не найден среди слов сцены" % (sc["id"], item.get("anchor_word")))
            return ws[idx]["start"]
        os_, bt, sf = [], [], []
        for it in sc.get("on_screen") or []:
            t_in = at(it)
            t_out = max(t_in + it.get("hold_min", 1.0), end)
            os_.append({"text": it["text"], "anchor_word": it["anchor_word"], "t_in": round(t_in, 3),
                        "t_out": round(t_out, 3), "f_in": fr(t_in), "f_out": fr(t_out)})
        for it in sc.get("beats") or []:
            t = max(0.0, at(it) - 0.05)
            bt.append({"anchor_word": it["anchor_word"], "what": it.get("what", ""), "t": round(t, 3), "frame": fr(t)})
        for it in sc.get("sfx") or []:
            t = max(0.0, at(it) + it.get("offset", 0.0))
            sf.append({"type": it["type"], "anchor_word": it["anchor_word"], "t": round(t, 3), "frame": fr(t),
                       "gain_db": it.get("gain_db", -6)})
        res.append({"id": sc["id"], "start": round(start, 3), "end": round(end, 3),
                    "frame_start": fr(start), "frame_end": fr(end), "words": ws,
                    "on_screen": os_, "beats": bt, "sfx": sf, "transition_out": sc.get("transition_out")})
    duration = res[-1]["end"]
    json.dump({"fps": fps, "duration": duration, "scenes": res}, open(a.out, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("%-6s %7s %7s %6s" % ("сцена", "start", "end", "длит"))
    for s in res:
        d = s["end"] - s["start"]
        flag = "  WARN: >4.5 с" if d > 4.5 else ("  WARN: <1.2 с" if d < 1.2 else "")
        print("%-6s %7.2f %7.2f %6.2f%s" % (s["id"], s["start"], s["end"], d, flag))
    print("Итого: %d сцен, %.2f с -> %s" % (len(res), duration, a.out))


if __name__ == "__main__":
    main()
