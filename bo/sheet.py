"""Contact sheets: frames of a span side by side, to read a stretch of the film at a glance.

python -m bo.sheet --t0 24.7 --t1 54.2 --n 24 --out bo/_review/v.jpg [--cols 6] [--times a,b,c]
"""

from __future__ import annotations

import argparse
import multiprocessing as mp

import numpy as np
from PIL import Image, ImageDraw


def _one(t: float) -> np.ndarray:
    from . import film

    return film.frame(t, 0.25)


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--t0", type=float, default=0.0)
    ap.add_argument("--t1", type=float, default=337.4)
    ap.add_argument("--n", type=int, default=24)
    ap.add_argument("--times")
    ap.add_argument("--cols", type=int, default=6)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    times = (
        [float(x) for x in a.times.split(",")]
        if a.times
        else [float(t) for t in np.linspace(a.t0, a.t1, a.n)]
    )
    from . import film

    film.prepare(min(times), max(times) + 0.1, a.workers)
    with mp.get_context("spawn").Pool(min(a.workers, len(times))) as pool:
        tiles = pool.map(_one, times)
    h, w = tiles[0].shape[:2]
    h2 = h - 2 * round(131.5 * 0.25) + 16
    rows = -(-len(tiles) // a.cols)
    page = Image.new("RGB", (a.cols * (w + 3), rows * (h2 + 3)), (18, 18, 18))
    d = ImageDraw.Draw(page)
    for i, (t, im) in enumerate(zip(times, tiles)):
        x, y = (i % a.cols) * (w + 3), (i // a.cols) * (h2 + 3)
        page.paste(
            Image.fromarray(im).crop((0, round(131.5 * 0.25) - 16, w, h - round(131.5 * 0.25))),
            (x, y),
        )
        d.text((x + 4, y + 2), f"{t:.2f}", fill=(255, 255, 255))
    page.save(a.out, quality=90)
    print(a.out, page.size)


if __name__ == "__main__":
    main()
