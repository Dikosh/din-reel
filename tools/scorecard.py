#!/usr/bin/env python3
"""Ворота качества: сценарий не идёт в озвучку, пока каждый балл карты оценок ≥ порога (по умолчанию 7).
Читает scorecard.json в папке проекта — его пишет агент din-reel-marketing:
{"version": 1, "scores": {"hook": 8, "retention": 7, ...}, "verdict": "READY|FIX|REDO", "notes": {...}}
Ворота — это команда, а не мнение модели: оркестратор запускает её сам. Код 1, если хоть один пункт ниже порога."""
import argparse, json, sys

AXES = ["hook", "retention", "clarity", "bridge", "cta", "forwardability", "honesty", "audience"]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("scorecard", help="путь к scorecard.json")
    ap.add_argument("--min", type=float, default=7.0)
    a = ap.parse_args()
    try:
        d = json.load(open(a.scorecard, encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        print("ERROR: не прочитал %s: %s" % (a.scorecard, e))
        sys.exit(2)
    sc = d.get("scores") or {}
    miss = [k for k in AXES if k not in sc]
    if miss:
        print("ERROR: нет оценок по пунктам: %s" % ", ".join(miss))
        sys.exit(2)
    low = {k: v for k, v in sc.items() if float(v) < a.min}
    for k in AXES:
        print("%-15s %4s %s" % (k, sc[k], "" if k not in low else "<-- ниже %.0f" % a.min))
    if low:
        print("ВОРОТА ЗАКРЫТЫ: ниже %.0f — %s. Правь текст (≤3 круга); упёрлись — меняй хук/тему, планку не снижай." % (a.min, ", ".join(low)))
        sys.exit(1)
    print("ВОРОТА ОТКРЫТЫ: все пункты ≥ %.0f (min=%.1f)" % (a.min, min(float(v) for v in sc.values())))


if __name__ == "__main__":
    main()
