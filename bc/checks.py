"""Motion checks: what a viewer would notice in a walk, measured from the rig, and a finer scan
for small jumps than bc.pops makes (the figures of this film are small and the paper is pale).

    .venv/bin/python -m bc.checks                  # the walks and runs of the film's figures
    .venv/bin/python -m bc.checks --fine 0 337.4   # frame steps whose worst block stands out
    .venv/bin/python -m bc.checks --tracks         # keyed moves that stop and go on (stop-and-go)

For each walk: slide (the largest move, in px, of a point a foot is standing on between two
frames of one stance: must be under 1); arms (the correlation of each arm's swing with the
OPPOSITE leg's: near +1; a same-side swing, 顺拐, would be near -1); beat (how far heel strikes
fall from the beat grid, in frames: under 1).
"""
from __future__ import annotations

import argparse
import math

import numpy as np

from .ink.figure import BOY, CHILD, ELDER, MAN, YOUTH, solve
from .ink.gait import BEAT0, BEAT_S, const_speed, gait, speed_keys

FPS = 30


def measure(look, h: float, dist, t0: float, t1: float, **kw) -> dict:
    rows = []
    face = kw.get("face", 1)
    for n in range(int(t0 * FPS), int(t1 * FPS)):
        t = (n + 0.5) / FPS
        g = gait(t, 0.0, dist, look, h, **kw)
        J = solve(look, g.pose)
        row = {"t": t, "con": g.contact}
        for k in "lr":
            row["heel" + k] = (g.x + face * (J["heel" + k][0] - J["pel"][0]) * h,
                               J["heel" + k][1] * h)
            row["toe" + k] = (g.x + face * (J["toe" + k][0] - J["pel"][0]) * h, J["toe" + k][1] * h)
            row["ank" + k] = J["ank" + k][0] - J["pel"][0]
            row["wr" + k] = J["wr" + k][0] - J["sh"][0]
        rows.append(row)
    slide, strikes = 0.0, []
    for a, b in zip(rows, rows[1:]):
        for i, k in enumerate("lr"):
            ca, cb = a["con"][i], b["con"][i]
            if ca is None and cb is not None:
                strikes.append(b["t"])
            if ca is None or cb is None or abs(ca - cb) > 1e-6:
                continue
            ia = 0 if a["heel" + k][1] <= a["toe" + k][1] else 1
            ib = 0 if b["heel" + k][1] <= b["toe" + k][1] else 1
            if ia == ib:
                pa, pb = (a["heel" + k], a["toe" + k])[ia], (b["heel" + k], b["toe" + k])[ib]
                slide = max(slide, abs(pb[0] - pa[0]))

    def corr(x, y):
        x, y = np.asarray(x) - np.mean(x), np.asarray(y) - np.mean(y)
        d = math.sqrt(float((x * x).sum() * (y * y).sum()))
        return float((x * y).sum() / d) if d > 1e-12 else 0.0
    grid = BEAT_S / kw.get("cadence", 1.0)
    first = 0.5 / FPS + BEAT0 + kw.get("phase", 0.0) * BEAT_S
    off = [abs(((s - first) / grid + 0.5) % 1.0 - 0.5) * grid * FPS for s in strikes]
    return {"slide": slide, "l": corr([r["wrl"] for r in rows], [r["ankr"] for r in rows]),
            "r": corr([r["wrr"] for r in rows], [r["ankl"] for r in rows]),
            "beat": max(off) if off else 0.0, "strikes": len(strikes)}


CASES = (("the boy's jog", BOY, 72.0, 0.67, dict(cadence=2.0, run=0.7)),
         ("the boy's run", BOY, 72.0, 1.44, dict(cadence=2.0, run=1.0)),
         ("a child stepping", CHILD, 72.0, 0.8, dict(cadence=1.5)),
         ("the old woman", ELDER, 92.0, 0.46, dict(high=0.45)),
         ("a grown walk", MAN, 108.0, 0.5, dict()), ("a youth, leftward", YOUTH, 100.0, 0.55,
                                                     dict(face=-1)))


def fine(t0: float, t1: float, workers: int = 10, top: int = 14) -> list:
    """Frame steps whose worst 96 px block changes much more than in the frames round it."""
    from .frame import frame_time
    from .pops import scan
    rows = scan(t0, t1, workers)
    out = []
    for i in range(len(rows)):
        f, m, b = rows[i][0], rows[i][1], rows[i][2]
        lo, hi = max(0, i - 10), min(len(rows), i + 11)
        mb = float(np.median(rows[lo:hi, 2]))
        mm = float(np.median(rows[lo:hi, 1]))
        if (b > 9.0 and b > 3.0 * mb + 3.0) or (m > 1.0 and m > 3.0 * mm + 0.4):
            out.append((b / (mb + 1.0), frame_time(int(f)), m, mm, b, mb, rows[i][3], rows[i][4]))
    out.sort(reverse=True)
    print(f"{len(rows)} frame steps between {t0:.2f} and {t1:.2f}: {len(out)} stand out")
    for r, t, m, mm, b, mb, bx, by in out[:top]:
        print(f"  t={t:8.3f}  block {b:5.1f} (round it {mb:4.1f}) at ({int(bx)}, {int(by)})"
              f"  picture {m:.2f} (round it {mm:.2f})")
    # a hitch: the picture all but stops for a frame or two while it is moving before and after
    held = []
    for i in range(len(rows)):
        lo, hi = max(0, i - 12), min(len(rows), i + 13)
        mm = float(np.median(rows[lo:hi, 1]))
        tf = frame_time(int(rows[i][0]))
        if mm > 0.3 and rows[i][1] < 0.3 * mm and (not held or tf - held[-1][0] > 0.5):
            held.append((tf, float(rows[i][1]), mm))
    print(f"{len(held)} hitches (a step under a third of the motion round it)")
    for t, m, mm in held[:top]:
        print(f"  t={t:8.3f}  picture {m:.2f} (round it {mm:.2f})")
    return out + held


def stalls(name: str, t0: float, t1: float, fn, floor: float = 10.0) -> list:
    """Where a keyed move stops and goes on the same way: (time, speed there, speed before, after)
    in px a second. A stop between two moves in opposite directions is a turn, and is not listed."""
    n0, n1 = int(t0 * FPS), int(t1 * FPS)
    P = np.array([fn((n + 0.5) / FPS) for n in range(n0, n1 + 1)], dtype=np.float64)
    if len(P) < 2 * FPS:
        return []
    V = np.diff(P, axis=0) * FPS
    sp = np.convolve(np.hypot(V[:, 0], V[:, 1]), np.ones(5) / 5.0, mode="same")
    out, w = [], 3 * FPS
    for i in range(3, len(sp) - 3):
        if sp[i] > sp[i - 3:i + 4].min() + 1e-9:
            continue
        a, b = sp[max(0, i - w):i], sp[i + 1:i + 1 + w]
        if not len(a) or not len(b) or min(a.max(), b.max()) < floor or sp[i] > 0.3 * min(a.max(),
                b.max()):
            continue
        va, vb = V[max(0, i - w):i].mean(0), V[i + 1:i + 1 + w].mean(0)
        if float(va @ vb) <= 0.3 * float(np.hypot(*va) * np.hypot(*vb)):
            continue
        t = (n0 + i + 1) / FPS
        if not out or t - out[-1][0] > 1.0:
            out.append((t, float(sp[i]), float(a.max()), float(b.max())))
    return out


def tracks() -> int:
    """Stop-and-go in the film's keyed moves (the camera, the boats, the sun and moon, the kite)."""
    from . import film
    bad = 0
    for name, t0, t1, fn in film.tracks():
        st = stalls(name, t0, t1, fn)
        bad += len(st)
        print(f"{'ok  ' if not st else 'STOP'} {name:26s} {t0:6.1f}-{t1:6.1f}" + "".join(
            f"\n       at {t:7.2f}: {v:5.1f} px/s between {va:5.1f} and {vb:5.1f}" for t, v, va,
            vb in st))
    return bad


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fine", nargs=2, type=float, metavar=("T0", "T1"))
    ap.add_argument("--tracks", action="store_true")
    ap.add_argument("--workers", type=int, default=10)
    a = ap.parse_args(argv)
    if a.fine:
        return 1 if fine(a.fine[0], a.fine[1], a.workers) else 0
    if a.tracks:
        return tracks()
    bad = 0
    for name, look, h, v, kw in CASES:
        m = measure(look, h, const_speed(v * h), 1.0, 9.0, **kw)
        m2 = measure(look, h, speed_keys([(1.0, 0.0), (2.5, v * h), (6.0, v * h), (7.5, 0.0)]), 0.5,
                     9.0, **kw)
        slide = max(m["slide"], m2["slide"])
        ok = slide < 1.0 and m["l"] > 0.9 and m["r"] > 0.9 and m["beat"] < 1.0
        bad += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {name:18s} slide {m['slide']:.3f} / start-stop "
              f"{m2['slide']:.3f}  arms {m['l']:+.2f} {m['r']:+.2f}  beat {m['beat']:.2f} f  "
              f"strikes {m['strikes']}")
    return bad


if __name__ == "__main__":
    raise SystemExit(main())
