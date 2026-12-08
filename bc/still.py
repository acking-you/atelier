"""Stills, contact sheets and frame strips of the film (or of a kit proof).

    python -m bc.still --t 61.2 --out bc/_review/x.jpg [--scale 0.5] [--debug]
    python -m bc.still --t 61.2 --lyrics placeholder ...               # with the lyric line's place
    python -m bc.still --sheet v1a,v1b --n 12 --out bc/_review/v1.jpg  # n frames over sections
    python -m bc.still --sheet 54.2:71.4 --n 12 --out bc/_review/x.jpg # or over a time range
    python -m bc.still --strip 14.0 --n 8 --step 2 --out bc/_review/s.jpg   # every 2nd, from 14
    python -m bc.still --at 289.5,306,310.4 --out bc/_review/a.jpg     # a sheet of these moments
    python -m bc.still --proof look --t 1 --out bc/_review/p.jpg       # bc/proofs/look.py draw(F)
    python -m bc.still --crop 600,300,1300,900 ...                     # a piece (1080p px)

A sheet tile is --tile px wide (480) with its time and section id burnt in (numbers only).
"""
from __future__ import annotations

import argparse
import importlib
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from . import lyrics
from .ink.core import FPS
from .frame import get_renderer
from .timeline import get_timeline


def save(rgb: np.ndarray, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.ascontiguousarray(rgb[..., :3])).save(out, quality=90)


def _times(tl, spec: str, n: int) -> list[float]:
    if ":" in spec:
        a, b = (float(x) for x in spec.split(":"))
    else:
        ids = spec.split(",")
        a, b = tl.section(ids[0]).t0, tl.section(ids[-1]).t1
    b = min(b, tl.duration - 0.05)
    return [a + (b - a) * (i + 0.5) / n for i in range(n)]


def proof_fn(name: str | None):
    if not name:
        return None
    return importlib.import_module(f"bc.proofs.{name}").draw


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--t", type=float)
    ap.add_argument("--sheet", help="section ids 'a,b' (first to last) or a time range 't0:t1'")
    ap.add_argument("--strip", type=float, help="consecutive frames from this time")
    ap.add_argument("--at", help="a sheet of these times, comma separated")
    ap.add_argument("--step", type=int, default=1, help="frames between strip tiles")
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--tile", type=int, default=480)
    ap.add_argument("--out", required=True)
    ap.add_argument("--scale", type=float, default=0.5)
    ap.add_argument("--crop", help="l,t,r,b in 1080p screen px")
    ap.add_argument("--debug", action="store_true")
    ap.add_argument("--lyrics", metavar="LRC")
    ap.add_argument("--proof")
    a = ap.parse_args(argv)
    if a.lyrics:
        os.environ[lyrics.ENV] = a.lyrics
    tl = get_timeline()
    proof = proof_fn(a.proof)
    crop = [float(v) for v in a.crop.split(",")] if a.crop else None

    def cut(img, scale):
        if not crop:
            return img
        l, t, r, b = (int(round(v * scale)) for v in crop)
        return img[t:b, l:r]

    if a.sheet is None and a.strip is None and a.at is None:
        r = get_renderer(a.scale, a.debug, proof)
        save(cut(r.render(a.t), a.scale), Path(a.out))
        return
    if a.at is not None:
        times = [float(x) for x in a.at.split(",")]
    elif a.strip is not None:
        f0 = int(round(a.strip * FPS - 0.5))
        times = [(f0 + i * a.step + 0.5) / FPS for i in range(a.n)]
    else:
        if proof:
            times = [float(x) for x in np.linspace(*(float(v) for v in a.sheet.split(":")), a.n)]
        else:
            times = _times(tl, a.sheet, a.n)
    tw = a.tile
    scale = tw / 1920.0 if not crop else a.scale
    r = get_renderer(scale, a.debug, proof)
    imgs = [cut(r.render(t), scale)[..., :3] for t in times]
    th, tw = imgs[0].shape[:2]
    rows = (len(imgs) + a.cols - 1) // a.cols
    sheet = Image.new("RGB", (a.cols * tw, rows * th), (255, 255, 255))
    for i, (t, img) in enumerate(zip(times, imgs)):
        im = Image.fromarray(np.ascontiguousarray(img))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 96, 13), fill=(0, 0, 0))
        d.text((3, 1), f"{t:7.2f} {'' if proof else tl.section_at(t).id}", fill=(255, 255, 255))
        sheet.paste(im, ((i % a.cols) * tw, (i // a.cols) * th))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(a.out, quality=88)


if __name__ == "__main__":
    main()
