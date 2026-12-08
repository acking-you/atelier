"""Pop scan: where does the picture jump from one frame to the next?

    .venv/bin/python -m bc.pops 288.36 337.5 [--workers 6] [--top 12] [--out bc/_review/pops]

Renders every frame of the span at half size and measures each frame step two ways: the mean
change of the whole picture (levels of luma, 0..255) and the change of the worst block of 96 px
(1080p px: a figure, a prop or a line that jumps shows there even when the whole picture hardly
changes). A step is listed when it stands out from the 21 steps round it: the whole picture more
than 3 times the local median and over 2 levels, or the worst block more than 3.5 times its local
median and over 28 levels. A step across an intended cut (bc.film.cuts(): this film has none) is
not listed.

Not every listed step is a fault: a hit of the band, a fast gesture or a wipe is meant. The scan
only says where to look. For the --top worst steps it writes a picture: before | after |
difference x 6, named by the time of the later frame.
"""
from __future__ import annotations

import argparse
import math
import multiprocessing as mp
from pathlib import Path

import numpy as np

from .ink.core import FPS
from .frame import frame_time

LUMA = np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
SCALE = 0.5
BLOCK = 48                          # px at SCALE: 96 px of the 1080p picture


def _boil(t: float) -> int:
    """Every frame is its own drawing (nothing is held on twos)."""
    return int(math.floor(t * 30.0 + 1e-6))


def _luma(r, f: int) -> np.ndarray:
    return r.render_frame(f)[..., :3].astype(np.float32) @ LUMA


def _chunk(job: tuple) -> list:
    f0, f1 = job
    from .frame import Renderer
    r, prev, rows = Renderer(SCALE), None, []
    for f in range(f0 - 1, f1):
        y = _luma(r, f)
        if prev is not None:
            d = np.abs(y - prev)
            h, w = d.shape
            b = d[:h // BLOCK * BLOCK, :w // BLOCK * BLOCK].reshape(h // BLOCK, BLOCK, w // BLOCK,
                    BLOCK).mean((1, 3))
            by, bx = np.unravel_index(int(b.argmax()), b.shape)
            inside = int(_boil(frame_time(f - 1)) == _boil(frame_time(f)))
            rows.append((f, float(d.mean()), float(b.max()), (int(bx) + 0.5) * BLOCK / SCALE,
                         (int(by) + 0.5) * BLOCK / SCALE, inside))
        prev = y
    return rows


def scan(t0: float, t1: float, workers: int = 6) -> np.ndarray:
    """Rows (frame, mean change, worst block, its x, y, inside-a-pair) for every step into a frame
    of the span."""
    f0, f1 = max(1, int(round(t0 * FPS))), int(round(t1 * FPS))
    workers = max(1, min(workers, (f1 - f0) // 30 or 1))
    edges = [f0 + (f1 - f0) * i // workers for i in range(workers + 1)]
    jobs = [(edges[i], edges[i + 1]) for i in range(workers) if edges[i + 1] > edges[i]]
    if len(jobs) == 1:
        parts = [_chunk(jobs[0])]
    else:
        with mp.get_context("spawn").Pool(len(jobs)) as p:
            parts = p.map(_chunk, jobs)
    return np.asarray([row for part in parts for row in part], dtype=np.float64)


def flags(rows: np.ndarray, cuts: list[float]) -> list[tuple]:
    """The steps that stand out, without those across an intended cut."""
    out = []
    n = len(rows)
    for i in range(n):
        f, m, b, bx, by, inside = rows[i]
        ta, tb = frame_time(int(f) - 1), frame_time(int(f))
        if any(ta < c <= tb for c in cuts):
            continue
        lo, hi = max(0, i - 10), min(n, i + 11)
        same = rows[lo:hi][rows[lo:hi, 5] == inside]
        med_m = float(np.median(same[:, 1])) if len(same) else 0.0
        med_b = float(np.median(same[:, 2])) if len(same) else 0.0
        why = []
        if m > max(2.0, 3.0 * med_m):
            why.append(f"picture {m:.2f} (local {med_m:.2f})")
        if b > max(28.0, 3.5 * med_b):
            why.append(f"block {b:.0f} at ({int(bx)}, {int(by)}) (local {med_b:.0f})")
        if inside and m > 1.2 and not why:
            why.append(f"inside a pair {m:.2f}")
        if why:
            out.append((int(f), tb, m, b, "; ".join(why)))
    return out


def main(argv=None) -> list:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("t0", type=float)
    ap.add_argument("t1", type=float)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--top", type=int, default=12)
    ap.add_argument("--out", default="bc/_review/pops")
    a = ap.parse_args(argv)
    from . import film as scenes
    rows = scan(a.t0, a.t1, a.workers)
    fl = flags(rows, scenes.cuts())
    steps, inside = rows[rows[:, 5] == 0], rows[rows[:, 5] == 1]
    print(f"{a.t0:.2f}-{a.t1:.2f}: {len(rows) + 1} frames; boil steps mean "
          f"{steps[:, 1].mean() if len(steps) else 0:.2f} levels, inside pairs mean "
          f"{inside[:, 1].mean() if len(inside) else 0:.2f}; {len(fl)} steps stand out")
    for f, t, m, b, why in fl:
        print(f"  t={t:8.3f} frame {f:5d}: {why}")
    if fl and a.top > 0:
        from PIL import Image

        from .frame import Renderer
        out = Path(a.out)
        out.mkdir(parents=True, exist_ok=True)
        r = Renderer(SCALE)
        worst = sorted(fl, key=lambda x: -(x[2] / 2.0 + x[3] / 28.0))[:a.top]
        for f, t, m, b, why in worst:
            p, c = r.render_frame(f - 1)[..., :3].copy(), r.render_frame(f)[..., :3].copy()
            d = np.abs(p.astype(np.float32) @ LUMA - c.astype(np.float32) @ LUMA)
            d = np.clip(d * 6.0, 0, 255).astype(np.uint8)
            pic = np.hstack([p, c, np.repeat(d[..., None], 3, axis=2)])
            Image.fromarray(pic).save(out / f"pop_{t:08.3f}.jpg", quality=88)
        print(f"  pictures of the {len(worst)} worst: {out}/pop_<time>.jpg")
    return fl


if __name__ == "__main__":
    main()
