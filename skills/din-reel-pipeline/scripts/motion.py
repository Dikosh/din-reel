import subprocess, sys
import numpy as np
f = sys.argv[1]; W, H = 54, 96
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", f"scale={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2)); fps = 30
print("frames", len(fr), "sec", len(fr) / fps)
print("spikes (>12):", [(round((i + 1) / fps, 2), round(float(v), 1)) for i, v in enumerate(d) if v > 12])
run = 0; still = []
for i, v in enumerate(d):
    run = run + 1 if v < 0.15 else 0
    if run == 30: still.append(round((i - 29) / fps, 2))
print("still >=1s starts:", still)
for s in range(0, int(len(d) / fps) + 1, 2):
    seg = d[s * fps:(s + 2) * fps]
    if len(seg): print(f"{s:>3}-{s+2:<3} mean {seg.mean():5.2f} max {seg.max():5.1f}")
