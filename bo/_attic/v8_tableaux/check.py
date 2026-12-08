"""Where a finished render jumps, stutters or stands still, read against what the film means to do.

    python -m bo.check output/buchongfeng-mv-v8.mp4 [--t0 S] [--top 40]

The file is decoded small and grey; the step from each frame to the next is measured over the
picture band (its mean, and its worst block of an 8 by 6 grid). A step that stands out from
its neighbours is a jump. The film says which jumps it means: cuts (a shot without an `enter`),
changes of pose on a beat, a canvas being laid over another, a flash. Anything else is listed
as unexplained, and is what to look at. Also listed: frames that repeat the frame before while
the picture is moving (a stutter), and stretches of two seconds where nothing moves.
"""

from __future__ import annotations

import argparse
import subprocess

import numpy as np

from mv.encode import FFMPEG

FPS = 30
SIZE = (320, 180)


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


def meant() -> tuple[list, list]:
    """What the film means to do: [(t, what)] for jumps in one frame, [(t0, t1, what)] for spans."""
    from . import film
    from .tableau import beat

    at, spans = [], []
    for k, s in enumerate(film.SHOTS):
        if k:
            if s.enter:
                spans.append((s.t0, s.t0 + s.enter + 0.05, f"{s.name} laid in"))
            else:
                at.append((s.t0, f"cut to {s.name}"))
        for t, lay in getattr(s, "changes", ()):
            if lay:
                spans.append((t, t + lay + 0.05, f"{s.name}: a state laid in"))
            else:
                at.append((t, f"{s.name}: pose"))
        for p in getattr(s, "panels", ()):
            spans.append((p[3], p[3] + p[4] + 0.05, f"{s.name}: a panel"))
    at += [(t, "seasons: pose") for t in (57.0, 57.55, 58.1, 59.5, 60.2)]
    at += [(beat(200.86), "the photograph's flash")]
    spans += [
        (42.0, 46.45, "fireworks"),
        (146.2, 148.6, "out of the tunnel"),
        (137.29, 147.5, "tunnel lamps"),
        (276.6, 279.0, "the hit"),
        (169.74, 170.58, "the telephone rings"),
    ]
    return at, spans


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
    at, spans = meant()
    rows = []
    for i in range(1, n):
        lo, hi = max(1, i - 6), min(n, i + 7)
        around = np.median(np.r_[mean[lo:i], mean[i + 1 : hi]]) if hi - lo > 2 else 0.0
        around_w = np.median(np.r_[worst[lo:i], worst[i + 1 : hi]]) if hi - lo > 2 else 0.0
        if (mean[i] > 2.5 and mean[i] > 3.5 * around + 0.5) or (
            worst[i] > 30 and worst[i] > 4 * around_w + 4
        ):
            t = a.t0 + i / FPS
            why = next((w for tt, w in at if abs(tt - t) < 0.05), None)
            why = why or next((w for t0, t1, w in spans if t0 - 0.04 <= t <= t1), None)
            rows.append((t, mean[i], worst[i], why))
    odd = [r for r in rows if r[3] is None]
    print(
        f"{a.path}: {n} frames; {len(rows)} jumps, {len(rows) - len(odd)} meant, "
        f"{len(odd)} unexplained"
    )
    for t, m, w, _why in odd[: a.top]:
        print(f"  ?    t {t:8.3f}  mean {m:5.2f}  worst block {w:5.1f}")
    kinds: dict[str, int] = {}
    for r in rows:
        if r[3]:
            key = r[3].split(":")[-1].strip() if ":" in r[3] else r[3].split(" ")[0]
            kinds[key] = kinds.get(key, 0) + 1
    print("  meant:", ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())))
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
