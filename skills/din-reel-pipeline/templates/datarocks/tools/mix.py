#!/usr/bin/env python3
"""Сведение по рецепту mathAI (marketing/voice/mix.mjs): голос + звуки + музыка → assets/mix.wav.
Пик звука — на кадр события (+1 кадр). Музыка −20 LUFS, приседает под голос (sidechain); звуки тоже чуть уступают голосу.
Итог −14 LUFS, лимитер."""
import json, os, re, subprocess, array

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = json.load(open(os.path.join(ROOT, "assets/mix-spec.json")))
dur = spec["length"]
P = lambda p: os.path.join(ROOT, p)

def pcm(f):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return array.array("h", b)

_peak = {}
def peak(f):
    if f not in _peak:
        a = pcm(f); m = max(1, max(abs(x) for x in a)); i = next(k for k, x in enumerate(a) if abs(x) > m * 0.6)
        _peak[f] = (20 * __import__("math").log10(m / 32768), i / 16000)
    return _peak[f]

def lufs(f):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-[\d.]+) LUFS", e)[-1])

inputs = [P(spec["voice"]), P(spec["music"])] + [P(f"assets/sfx2/{n}.mp3") for n, _, _ in spec["sfx"]]
fc = f"[0:a]aformat=channel_layouts=stereo,apad=whole_dur={dur},asplit=3[v][key][key2];"
fc += (f"[1:a]aformat=channel_layouts=stereo,atrim=0:{dur},volume={-20 - lufs(inputs[1]):.1f}dB,afade=t=in:d=0.08,"
       f"afade=t=out:st={dur - 1.8:.2f}:d=1.8,apad=whole_dur={dur}[m0];[m0][key]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=350[m];")
for i, (n, at, db) in enumerate(spec["sfx"]):
    pdb, pat = peak(inputs[i + 2])
    t = at + 0.033 - pat; cut = max(0, -t)
    fc += (f"[{i + 2}:a]aformat=channel_layouts=stereo,atrim={cut:.3f},asetpts=PTS-STARTPTS,volume={db - pdb:.1f}dB,"
           f"adelay={round(max(0, t) * 1000)}:all=1,apad=whole_dur={dur}[s{i}];")
n = len(spec["sfx"])
fc += "".join(f"[s{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0[sb];[sb][key2]sidechaincompress=threshold=0.05:ratio=3.5:attack=8:release=180[sx];"
fc += "[v][m][sx]amix=inputs=3:normalize=0:duration=first[o]"
pre = P("assets/mix-pre.wav")
args = ["ffmpeg", "-v", "error", "-y"]
for f in inputs: args += ["-i", f]
subprocess.run(args + ["-filter_complex", fc, "-map", "[o]", "-c:a", "pcm_f32le", pre], check=True)
gain = -14 - lufs(pre)
out = P("assets/mix.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pre, "-af", f"volume={gain:.1f}dB,alimiter=limit=0.68:level=false,aresample=48000",
                "-c:a", "pcm_s16le", "-t", str(dur), out], check=True)
os.remove(pre)
print("mix.wav", lufs(out), "LUFS,", n, "звуков")
