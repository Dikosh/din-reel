#!/usr/bin/env python3
"""Рендер ролика: HyperFrames → вклейка своего микса с лимитером → (для чистовой) версия для Instagram и phone-версия → QA.

  render.py <проект> --quality draft --name draft1      черновик: renders/draft1.mp4 (+ phone-версия 540×960)
  render.py <проект> --quality high  --name final       чистовая: renders/final.mp4, final-ig.mp4, final-phone.mp4

Зачем вклейка: HyperFrames при рендере глушит звук на ~0,8 дБ и не даёт лимитер, поэтому видео рендерится
как есть, а звук берётся из assets/mix.wav (после mix.py) и вклеивается ffmpeg-ом.
Перед рендером ждёт, пока на машине не больше одного рендера (heavy.sh wait), и проверяет свободное место."""
import argparse, os, shutil, subprocess, sys
from common import load_json, die, FFMPEG, probe_duration

HERE = os.path.dirname(os.path.abspath(__file__))


def sh(cmd, cwd=None, check=True):
    print("$ " + " ".join(cmd))
    p = subprocess.run(cmd, cwd=cwd)
    if check and p.returncode != 0:
        die("команда упала (код %d): %s" % (p.returncode, " ".join(cmd[:3])))
    return p


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("project")
    ap.add_argument("--quality", choices=["draft", "standard", "high"], default="draft")
    ap.add_argument("--name", default=None, help="имя файла без расширения (по умолчанию draft/final)")
    ap.add_argument("--no-qa", action="store_true")
    a = ap.parse_args()
    proj = os.path.abspath(a.project)
    tl = load_json(os.path.join(proj, "timeline.json"))
    mix = os.path.join(proj, "assets", "mix.wav")
    if not os.path.isfile(mix):
        die("нет assets/mix.wav — сначала mix.py")
    name = a.name or ("final" if a.quality == "high" else "draft1")
    rd = os.path.join(proj, "renders")
    os.makedirs(rd, exist_ok=True)
    free = shutil.disk_usage(rd).free / 1e9
    if free < 4:
        die("свободно %.1f ГБ, нужно ≥ 4 ГБ для рендера — освободи место" % free)
    sh(["sh", os.path.join(HERE, "heavy.sh"), "wait"])
    raw = os.path.join(rd, name + "_hfaudio.mp4")
    sh(["sh", os.path.join(HERE, "hf.sh"), "render", "--quality", a.quality, "--output", raw], cwd=proj)
    out = os.path.join(rd, name + ".mp4")
    sh([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", raw, "-i", mix, "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-af", "aresample=192000,alimiter=limit=0.6:attack=0.5:release=60:level=disabled,aresample=48000",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", "%.3f" % tl["duration"], "-movflags", "+faststart", out])
    os.remove(raw)
    phone = os.path.join(rd, name + "-phone.mp4")
    sh([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", out, "-vf", "scale=540:960", "-c:v", "libx264",
        "-crf", "26", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", phone])
    outs = [out, phone]
    if a.quality == "high":
        ig = os.path.join(rd, name + "-ig.mp4")
        sh([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", out, "-c:v", "libx264", "-profile:v", "high",
            "-preset", "slow", "-crf", "18", "-r", "30", "-pix_fmt", "yuv420p", "-maxrate", "12M", "-bufsize", "24M",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", ig])
        outs.append(ig)
    for o in outs:
        print("%-28s %6.2f с  %5.1f МБ" % (os.path.relpath(o, proj), probe_duration(o), os.path.getsize(o) / 1e6))
    if not a.no_qa:
        sh([sys.executable, os.path.join(HERE, "qa.py"), out, "--timeline", os.path.join(proj, "timeline.json"),
            "--out", os.path.join(rd, "qa-" + name)], check=False)


if __name__ == "__main__":
    main()
