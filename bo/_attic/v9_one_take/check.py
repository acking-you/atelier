"""Where a finished render jumps, stutters or stands still.

    python -m bo.check output/buchongfeng-mv-v9.mp4 [--top 40]

The film is one take: there is no cut in it, so every sudden step from one frame to the next is
something to look at. The file is decoded small and grey; the step from each frame to the next
is measured over the picture band (its mean, and its worst block of an 8 by 6 grid); a step that
stands out from its neighbours is listed with its time. Also listed: frames that repeat the frame
before while the picture is moving, and stretches of two seconds where nothing moves.
"""

from __future__ import annotations

import argparse
import subprocess

import numpy as np

from mv.encode import FFMPEG

FPS = 30
SIZE = (320, 180)
# what the film means to change in one frame: (time, what)
MEANT = [(t, "fireworks") for t in (42.53, 43.08, 43.64, 43.92, 44.19, 44.75, 45.03, 45.31, 45.86)]


def steps(path: str) -> tuple[np.ndarray, np.ndarray]:
    w, h = SIZE
    cmd = [
        FFMPEG,
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        path,
        "-vf",
        f"scale={w}:{h},format=gray",
        "-f",
        "rawvideo",
        "-",
    ]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    mean, worst, last = [0.0], [0.0], None
    top = round(h * 131.5 / 1080) + 1
    while True:
        raw = proc.stdout.read(w * h)
        if len(raw) < w * h:
            break
        f = np.frombuffer(raw, np.uint8).reshape(h, w)[top : h - top].astype(np.float32)
        if last is not None:
            d = np.abs(f - last)
            mean.append(float(d.mean()))
            bh, bw = d.shape[0] // 6, d.shape[1] // 8
            worst.append(float(d[: bh * 6, : bw * 8].reshape(6, bh, 8, bw).mean((1, 3)).max()))
        last = f
    proc.wait()
    return np.array(mean), np.array(worst)


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("path")
    ap.add_argument("--t0", type=float, default=0.0)
    ap.add_argument("--top", type=int, default=40)
    a = ap.parse_args()
    mean, worst = steps(a.path)
    n = len(mean)
    rows = []
    for i in range(1, n):
        lo, hi = max(1, i - 6), min(n, i + 7)
        around = np.median(np.r_[mean[lo:i], mean[i + 1 : hi]]) if hi - lo > 2 else 0.0
        around_w = np.median(np.r_[worst[lo:i], worst[i + 1 : hi]]) if hi - lo > 2 else 0.0
        if (mean[i] > 2.5 and mean[i] > 3.0 * around + 0.5) or (
            worst[i] > 28 and worst[i] > 3.5 * around_w + 4
        ):
            t = a.t0 + i / FPS
            rows.append(
                (t, mean[i], worst[i], next((w for tt, w in MEANT if abs(tt - t) < 0.12), None))
            )
    odd = [r for r in rows if r[3] is None]
    print(f"{a.path}: {n} frames; {len(rows)} sudden steps, {len(odd)} of them not meant")
    for t, m, w, _why in odd[: a.top]:
        print(f"  ?    t {t:8.3f}  mean {m:5.2f}  worst block {w:5.1f}")
    moving = np.array([np.median(mean[max(0, i - 5) : i + 6]) for i in range(n)])
    stutter = [a.t0 + i / FPS for i in range(2, n - 1) if mean[i] < 0.02 and moving[i] > 0.35]
    print(
        f"  {len(stutter)} frames repeat in moving picture"
        + (": " + ", ".join(f"{t:.2f}" for t in stutter[: a.top]) if stutter else "")
    )
    still, run = [], 0
    for i in range(n):
        run = run + 1 if mean[i] < 0.03 else 0
        if run == 2 * FPS:
            still.append(a.t0 + (i - run + 1) / FPS)
    print(
        f"  {len(still)} stretches of 2 s where nothing moves"
        + (": " + ", ".join(f"{t:.1f}" for t in still) if still else "")
    )
    print(
        f"  median step {np.median(mean):.2f} levels, 99th percentile {np.percentile(mean, 99):.2f}"
    )


if __name__ == "__main__":
    main()
