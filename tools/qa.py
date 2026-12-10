#!/usr/bin/env python3
"""QA рендера: длительность, разрешение, чёрные кадры, стоп-кадры, скачки, движение в первые секунды, громкость,
contact.jpg (12 кадров) и bursts.jpg (кадры на битах). Только ffmpeg + стандартная библиотека. Код 1 при ERROR."""
import argparse, json, math, os, re, shutil, subprocess, tempfile
from common import load_json, die, run, probe_duration, FFMPEG, FFPROBE

W, H, FPS = 54, 96, 30


def sheet(video, times, cols, out, tmp):
    for i, t in enumerate(times):
        run([FFMPEG, "-y", "-loglevel", "error", "-ss", "%.3f" % t, "-i", video, "-frames:v", "1",
             "-vf", "scale=270:480", os.path.join(tmp, "f%02d.jpg" % (i + 1))])
    rows = math.ceil(len(times) / cols)
    run([FFMPEG, "-y", "-loglevel", "error", "-framerate", "1", "-i", os.path.join(tmp, "f%02d.jpg"),
         "-vf", "tile=%dx%d" % (cols, rows), "-frames:v", "1", out])


def main():
    ap = argparse.ArgumentParser(description="QA рендера -> qa.json, contact.jpg, bursts.jpg. Код 1 при ERROR.")
    ap.add_argument("video")
    ap.add_argument("--timeline", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--lufs", type=float, default=-14.0)
    a = ap.parse_args()
    if not os.path.exists(a.video):
        die("нет видео: %s" % a.video)
    tl = load_json(a.timeline)
    os.makedirs(a.out, exist_ok=True)
    rep = {"errors": [], "warns": []}
    E, Wn = rep["errors"].append, rep["warns"].append
    dur = probe_duration(a.video)
    rep["duration"] = dur
    if abs(dur - tl["duration"]) > 0.5:
        E("длительность видео %.2f с vs timeline %.2f с" % (dur, tl["duration"]))
    if dur > 90:
        E("ролик %.0f с: Reels до 90 с, лучше 30–60" % dur)
    elif dur > 60:
        Wn("ролик %.0f с — длиннее 60 с досматривают хуже" % dur)
    pr = run([FFPROBE, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
              "-of", "csv=p=0", a.video]).stdout.strip()
    rep["resolution"] = pr
    if pr != "1080,1920":
        E("разрешение %s, нужно 1080x1920" % pr)
    p = run([FFMPEG, "-nostats", "-i", a.video, "-vf", "blackdetect=d=0.3:pic_th=0.98", "-an", "-f", "null", "-"]).stderr
    blacks = [(float(s), float(e)) for s, e in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", p)]
    rep["black"] = blacks
    for s, e in blacks:
        if s > 0.2:
            E("чёрный кадр %.2f–%.2f с (вне первых 0.2 с)" % (s, e))
    # скачки и стоп-кадры (pure python; 54x96 серый)
    buf = subprocess.run([FFMPEG, "-v", "error", "-i", a.video, "-vf", "fps=%d,scale=%d:%d,format=gray" % (FPS, W, H),
                          "-f", "rawvideo", "-"], capture_output=True).stdout
    fsz = W * H
    nfr = len(buf) // fsz
    d = []
    for i in range(1, nfr):
        a0, a1 = buf[(i - 1) * fsz:i * fsz], buf[i * fsz:(i + 1) * fsz]
        d.append(sum(abs(x - y) for x, y in zip(a0, a1)) / fsz)
    spikes = [(round((i + 1) / FPS, 2), round(v, 1)) for i, v in enumerate(d) if v > 12]
    stills, run_ = [], 0
    for i, v in enumerate(d):
        run_ = run_ + 1 if v < 0.15 else 0
        if run_ == FPS:
            stills.append(round((i - FPS + 1) / FPS, 2))
    rep["spikes"], rep["stills"] = spikes, stills
    for t in stills:
        Wn("статика ≥1 с с %.2f с — «статичный кадр дольше 1 с» запрещён правилами движения" % t)
    if len(spikes) > max(3, len(tl["scenes"])):
        Wn("много скачков (%d) — резкие склейки; допустимы на переходах, не внутри плана" % len(spikes))
    if nfr > 15 and sum(d[:15]) / 15 < 0.3:
        Wn("первые 0,5 с почти без движения: кадр 0 должен быть уже в движении (хук)")
    p = run([FFMPEG, "-nostats", "-i", a.video, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], check=False).stderr
    mi = re.search(r"I:\s+(-?[\d.]+) LUFS", p[p.rfind("Summary"):]) if "Summary" in p else None
    mp = re.search(r"Peak:\s+(-?[\d.]+) dBFS", p[p.rfind("True peak"):]) if "True peak" in p else None
    if mi:
        rep["lufs"] = float(mi.group(1))
        if not a.lufs - 1 <= rep["lufs"] <= a.lufs + 1:
            Wn("громкость %.1f LUFS вне %.0f±1" % (rep["lufs"], a.lufs))
    else:
        Wn("нет аудиодорожки/не измерил громкость")
    if mp:
        rep["true_peak"] = float(mp.group(1))
        if rep["true_peak"] > -1:
            Wn("true peak %.1f dBFS > -1" % rep["true_peak"])
    tmp = tempfile.mkdtemp()
    try:
        sheet(a.video, [dur * (i + 0.5) / 12 for i in range(12)], 4, os.path.join(a.out, "contact.jpg"), tmp)
        beats = [b["t"] + 0.15 for s in tl["scenes"] for b in s["beats"]]
        if beats:
            for f in os.listdir(tmp):
                os.remove(os.path.join(tmp, f))
            sheet(a.video, [min(t, dur - 0.05) for t in beats][:24], 4, os.path.join(a.out, "bursts.jpg"), tmp)
        else:
            Wn("нет beats — bursts.jpg не создан")
    finally:
        shutil.rmtree(tmp)
    json.dump(rep, open(os.path.join(a.out, "qa.json"), "w"), ensure_ascii=False, indent=1)
    for m in rep["errors"]:
        print("ERROR: " + m)
    for m in rep["warns"]:
        print("WARN: " + m)
    print("Итого: dur=%.2f (timeline %.2f) res=%s LUFS=%s TP=%s spikes=%d stills=%d ERROR=%d WARN=%d "
          "(safe-area и смысл кадров проверяй глазами по contact.jpg/bursts.jpg)" % (
              dur, tl["duration"], pr, rep.get("lufs"), rep.get("true_peak"), len(spikes), len(stills),
              len(rep["errors"]), len(rep["warns"])))
    raise SystemExit(1 if rep["errors"] else 0)


if __name__ == "__main__":
    main()
