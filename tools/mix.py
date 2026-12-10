#!/usr/bin/env python3
"""Микс: голос + sfx (+ музыка с дакингом под голос), loudnorm two-pass (по умолчанию -14 LUFS)."""
import argparse, json, re, os, tempfile
from common import die, run, FFMPEG


def lufs(path):
    p = run([FFMPEG, "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"])
    m = re.search(r"Integrated loudness:\s*I:\s*(-?[\d.]+) LUFS", p.stderr)
    return float(m.group(1)) if m else None


def main():
    ap = argparse.ArgumentParser(description="Сводит голос, sfx и музыку в mix.wav (48 кГц стерео).")
    ap.add_argument("--voice", required=True)
    ap.add_argument("--sfx", required=True)
    ap.add_argument("--bgm")
    ap.add_argument("--bgm-db", type=float, default=-20)
    ap.add_argument("--duration", type=float, required=True)
    ap.add_argument("--lufs", type=float, default=-14.0, help="целевая громкость, LUFS (Instagram/TikTok ≈ -14)")
    ap.add_argument("--tp", type=float, default=-3.0, help="потолок true peak, dBTP")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    for f in (a.voice, a.sfx) + ((a.bgm,) if a.bgm else ()):
        if not os.path.exists(f):
            die("нет файла: %s" % f)
    D = a.duration
    st = "aresample=48000,aformat=channel_layouts=stereo"
    f = ["[0:a]%s,apad=whole_dur=%s,atrim=0:%s,asplit=2[v][vs]" % (st, D, D),
         "[1:a]%s,apad=whole_dur=%s,atrim=0:%s[x]" % (st, D, D)]
    ins = ["-i", a.voice, "-i", a.sfx]
    mix = "[v][x]"
    n = 2
    if a.bgm:
        ins = ["-i", a.voice, "-i", a.sfx, "-stream_loop", "-1", "-i", a.bgm]
        f.append("[2:a]%s,atrim=0:%s,asetpts=PTS-STARTPTS,volume=%sdB,afade=t=in:d=0.5,afade=t=out:st=%s:d=1.5[b]"
                 % (st, D, a.bgm_db, max(0, D - 1.5)))
        f.append("[b][vs]sidechaincompress=threshold=0.04:ratio=8:attack=20:release=400[bd]")
        mix += "[bd]"; n = 3
    else:
        f[0] = f[0].replace("asplit=2[v][vs]", "anull[v]")
    f.append("%samix=inputs=%d:normalize=0:duration=longest,atrim=0:%s[m]" % (mix, n, D))
    tmp = a.out + ".pre.wav"
    run([FFMPEG, "-y", "-loglevel", "error"] + ins + ["-filter_complex", ";".join(f), "-map", "[m]",
                                                      "-c:a", "pcm_f32le", tmp])
    tgt = "I=%s:TP=%s:LRA=11" % (a.lufs, a.tp)
    p = run([FFMPEG, "-nostats", "-i", tmp, "-af", "loudnorm=%s:print_format=json" % tgt, "-f", "null", "-"])
    try:
        j = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p.stderr, re.S).group(0))
    except Exception:
        die("не разобрал вывод loudnorm pass 1")
    ln = ("loudnorm=%s:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true"
          % (tgt, j["input_i"], j["input_tp"], j["input_lra"], j["input_thresh"], j["target_offset"]))
    run([FFMPEG, "-y", "-loglevel", "error", "-i", tmp, "-af", ln + ",aresample=48000", "-ar", "48000",
         "-c:a", "pcm_s16le", a.out])
    os.remove(tmp)
    print("OK: %s, pass1 I=%s LUFS, итог I=%s LUFS" % (a.out, j["input_i"], lufs(a.out)))


if __name__ == "__main__":
    main()
