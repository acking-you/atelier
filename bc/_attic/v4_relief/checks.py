"""Motion checks: what a viewer would notice in a walk, measured from the rig.

    .venv/bin/python -m bc.checks                 # the standard walks and runs of the cast
    .venv/bin/python -m bc.checks --film 0 337.5  # every gait() call the film makes, by call site

For each walk it reports:
  * slide: the largest move, in world units (1080p px), of a point a foot is standing on between
    two frames of the same stance (must be under 1);
  * arms: the correlation of each arm's swing with the OPPOSITE leg's (must be near +1; a
    same-side swing, 顺拐, would be near -1);
  * beat: how far heel strikes fall from the beat grid (walks: a beat; runs: half a beat), in
    frames (must be under 1);
  * knee: frames in which a leg is stretched to its limit while the foot stands (a leg dragged
    straight shows as a pop).
"""
from __future__ import annotations

import argparse
import math

import numpy as np

from .kit.cast import BOY, GRANDMA, GRANDMA_OLD, GIRL, PAL, PAL17, him
from .kit.figure import build_of, solve
from .kit.gait import BEAT0, BEAT_S, const_speed, gait, speed_keys

FPS = 30


def measure(look, h: float, dist, t0: float, t1: float, **kw) -> dict:
    B = build_of(look)
    rows = []
    for n in range(int(t0 * FPS), int(t1 * FPS)):
        t = (n + 0.5) / FPS
        g = gait(t, 0.0, dist, look, h, **kw)
        J = solve(look, g.pose)
        face = kw.get("face", 1)
        row = {"t": t, "con": g.contact, "k": g.k}
        for k in "lr":
            row["heel" + k] = (g.x + face * (J["heel" + k][0] - J["pel"][0]) * h, J["heel" + k][1] * h)
            row["toe" + k] = (g.x + face * (J["toe" + k][0] - J["pel"][0]) * h, J["toe" + k][1] * h)
            row["ank" + k] = J["ank" + k][0] - J["pel"][0]
            row["wr" + k] = J["wr" + k][0] - J["sh" + k][0]
            hip, ank = J["hip" + k], J["ank" + k]
            row["leg" + k] = math.hypot(hip[0] - ank[0], hip[1] - ank[1]) / (B.leg - B.ankle)
        rows.append(row)
    slide, lock = 0.0, 0
    strikes = []
    for a, b in zip(rows, rows[1:]):
        for i, k in enumerate("lr"):
            ca, cb = a["con"][i], b["con"][i]
            if ca is None and cb is not None:
                strikes.append(b["t"])
            if ca is None or cb is None:
                continue
            # the standing point: the lower of heel and toe, which must not move
            pa = a["heel" + k] if a["heel" + k][1] <= a["toe" + k][1] else a["toe" + k]
            pb = b["heel" + k] if b["heel" + k][1] <= b["toe" + k][1] else b["toe" + k]
            same = (a["heel" + k][1] <= a["toe" + k][1]) == (b["heel" + k][1] <= b["toe" + k][1])
            if same and abs(ca - cb) < 1e-6:
                slide = max(slide, abs(pb[0] - pa[0]))
            if b["leg" + k] > 0.9985:
                lock += 1
    la = np.array([r["ankl"] for r in rows])
    ra = np.array([r["ankr"] for r in rows])
    lw = np.array([r["wrl"] for r in rows])
    rw = np.array([r["wrr"] for r in rows])

    def corr(x, y):
        x, y = x - x.mean(), y - y.mean()
        d = math.sqrt(float((x * x).sum() * (y * y).sum()))
        return float((x * y).sum() / d) if d > 1e-12 else 0.0
    cad = kw.get("cadence", 1.0)
    grid = BEAT_S / cad
    off = [abs(((s - 0.5 / FPS - BEAT0 - kw.get("phase", 0.0) * BEAT_S) / grid + 0.5) % 1.0 - 0.5) * grid * FPS for s in strikes]
    return {"slide": slide, "arm_l_vs_leg_r": corr(lw, ra), "arm_r_vs_leg_l": corr(rw, la),
            "beat_frames": max(off) if off else 0.0, "strikes": len(strikes), "locked": lock}


CASES = (
    ("boy walk", BOY, 172.0, 0.46, dict()),
    ("boy run", him(8), 172.0, 1.45, dict(run=1.0, cadence=2.0)),
    ("teen hurried", him(17), 232.0, 0.72, dict(cadence=1.5)),
    ("student walk", him(20), 240.0, 0.52, dict()),
    ("man walk left", him(26), 244.0, 0.5, dict(face=-1)),
    ("grandma", GRANDMA, 206.0, 0.3, dict(high=0.5)),
    ("grandma old", GRANDMA_OLD, 206.0, 0.22, dict(high=0.3)),
    ("pal", PAL17, 226.0, 0.5, dict()),
    ("girl", GIRL, 226.0, 0.5, dict(phase=1.0)),
)


def _film_chunk(job: tuple) -> list:
    """Render frames f0..f1 at a small size with gait() spied on: one row per call."""
    import os
    import sys
    f0, f1 = job
    os.environ["BC_STRICT"] = "1"
    import bc.kit.gait as G
    real = G.gait
    cur = {"f": 0, "n": {}}
    log = []

    def spy(t, x0, dist, look, h, **kw):
        g = real(t, x0, dist, look, h, **kw)
        fr = sys._getframe(1)
        site = f"{os.path.basename(fr.f_code.co_filename)}:{fr.f_lineno}"
        i = cur["n"].get(site, 0)
        cur["n"][site] = i + 1
        face = kw.get("face", 1)
        J = solve(look, g.pose)
        pts = {}
        for k in "lr":
            pts[k] = ((g.x + face * (J["heel" + k][0] - J["pel"][0]) * h, J["heel" + k][1] * h),
                      (g.x + face * (J["toe" + k][0] - J["pel"][0]) * h, J["toe" + k][1] * h))
        log.append((cur["f"], site, i, g.contact, pts, g.v))
        return g
    G.gait = spy
    from . import scenes
    scenes._load()
    for name, m in list(sys.modules.items()):
        if name.startswith("bc.") and getattr(m, "gait", None) is real:
            m.gait = spy
    from .frame import Renderer
    r = Renderer(0.12)
    for f in range(f0, f1):
        cur["f"] = f
        cur["n"] = {}
        r.render_frame(f)
    return log


def film(t0: float, t1: float, workers: int = 8) -> int:
    """Every gait() call the film makes between t0 and t1, by call site: the worst slide of a
    standing point between consecutive frames."""
    import multiprocessing as mp
    f0, f1 = int(t0 * FPS), int(t1 * FPS)
    e = [f0 + (f1 - f0) * i // workers for i in range(workers + 1)]
    with mp.get_context("spawn").Pool(workers) as p:
        logs = p.map(_film_chunk, [(e[i], e[i + 1]) for i in range(workers)])
    by: dict = {}
    for row in (x for part in logs for x in part):
        by.setdefault((row[1], row[2]), {})[row[0]] = row
    out = []
    for key, d in by.items():
        worst, at, n = 0.0, 0, 0
        for f in sorted(d):
            if f + 1 not in d:
                continue
            a, b = d[f], d[f + 1]
            for i, k in enumerate("lr"):
                if a[3][i] is None or b[3][i] is None or abs(a[3][i] - b[3][i]) > 1e-6:
                    continue
                n += 1
                ia = 0 if a[4][k][0][1] <= a[4][k][1][1] else 1
                ib = 0 if b[4][k][0][1] <= b[4][k][1][1] else 1
                if ia == ib:
                    s = abs(b[4][k][ia][0] - a[4][k][ia][0])
                    if s > worst:
                        worst, at = s, f + 1
        out.append((worst, key, at / FPS, min(d) / FPS, max(d) / FPS, n))
    out.sort(reverse=True)
    bad = sum(1 for o in out if o[0] >= 1.0)
    print(f"{len(out)} walks between {t0:.2f} and {t1:.2f}; {bad} with a standing point that moves 1 px or more")
    for worst, key, at, a, b, n in out[:12]:
        print(f"  {'FAIL' if worst >= 1.0 else 'ok  '} {key[0]:24s} #{key[1]:<2d} {a:7.2f}-{b:7.2f}  slide {worst:6.3f} at {at:7.2f}  ({n} stance steps)")
    return bad


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--film", nargs=2, type=float, metavar=("T0", "T1"))
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args(argv)
    if a.film:
        return film(a.film[0], a.film[1], a.workers)
    bad = 0
    for name, look, h, v, kw in CASES:
        m = measure(look, h, const_speed(v * h), 1.0, 9.0, **kw)
        m2 = measure(look, h, speed_keys([(1.0, 0.0), (2.5, v * h), (6.0, v * h), (7.5, 0.0)]), 0.5, 9.0, **kw)
        ok = (max(m["slide"], m2["slide"]) < 1.0 and m["arm_l_vs_leg_r"] > 0.9 and m["arm_r_vs_leg_l"] > 0.9
              and m["beat_frames"] < 1.0)
        bad += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {name:15s} slide {m['slide']:.3f} / start-stop {m2['slide']:.3f}  "
              f"arms {m['arm_l_vs_leg_r']:+.2f} {m['arm_r_vs_leg_l']:+.2f}  beat {m['beat_frames']:.2f} f  "
              f"strikes {m['strikes']}  locked {m['locked']}/{m2['locked']}")
    return bad


if __name__ == "__main__":
    raise SystemExit(main())
