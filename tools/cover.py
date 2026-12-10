#!/usr/bin/env python3
"""Обложка из кадра ролика: cover.py <видео> --t 0.4 --out cover.jpg [--paint x,y,w,h,#цвет ...]
--paint закрашивает прямоугольник (например, полупрозрачный субтитр, попавший в кадр). Можно несколько раз.
Выводит время кадра в миллисекундах — его же передают в ig_publish.py как --thumb-offset-ms
(Instagram берёт обложку из кадра видео, если нет публичной ссылки на картинку)."""
import argparse, os
from common import FFMPEG, run, die


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("video")
    ap.add_argument("--t", type=float, default=0.4, help="секунда кадра (лучше, где обложка и главный объект уже видны)")
    ap.add_argument("--out", default="cover.jpg")
    ap.add_argument("--paint", action="append", default=[], help="x,y,w,h,цвет — закрасить прямоугольник")
    a = ap.parse_args()
    if not os.path.isfile(a.video):
        die("нет видео: %s" % a.video)
    vf = []
    for p in a.paint:
        x, y, w, h, c = p.split(",")
        vf.append("drawbox=x=%s:y=%s:w=%s:h=%s:color=%s:t=fill" % (x, y, w, h, c.replace("#", "0x")))
    cmd = [FFMPEG, "-y", "-loglevel", "error", "-ss", "%.3f" % a.t, "-i", a.video, "-frames:v", "1", "-q:v", "2"]
    if vf:
        cmd += ["-vf", ",".join(vf)]
    run(cmd + [a.out])
    print("OK: %s (кадр %.2f с); для публикации: --thumb-offset-ms %d" % (a.out, a.t, int(a.t * 1000)))


if __name__ == "__main__":
    main()
