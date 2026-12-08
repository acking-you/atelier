"""The minibus on the valley road, as codex drew it INTO the valley.

A bus drawn by itself and laid on the road by code did not sit on it (the owner: it flies). So
the study of the valley is given to codex ten times with a small cross on the road, and it paints
the bus there: on the ground, the right size for its distance, turned as the road turns, with its
own shadow and dust. What each of those pictures added to the study is cut out (bo.paint.changed
finds it) and kept as a strip of ten drawings, each with the place it was painted at; the film
moves the bus along those places (bo/village.py).

    python -m bo.busroad marks    # the study with a cross at each place (bx/art/raw)
    python -m bx.art gen vil_m_bus00 ... vil_m_bus09
    python -m bo.busroad cut      # the ten buses -> bx/art/sprites/vil_bus_road.png and .json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from mv.engine.palette import to_oklab

from .paint import changed

ART = Path(__file__).resolve().parent.parent / "bx" / "art"
STUDY = "vil_m_wide"
ROAD = [  # the middle of the road out of the village, on the study drawn 1920 wide
    (472, 923),
    (562, 842),
    (707, 760),
    (834, 697),
    (978, 652),
    (1150, 620),
    (1331, 593),
    (1440, 566),
]
PLACES = 10
GROW = 3  # the drawings are kept this much larger than they were painted: the film paints them


def places() -> list:
    """Ten places along the road, evenly apart on the picture: (x, y) on the study 1920 wide."""
    pts = np.array(ROAD, float)
    far = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))])
    out = []
    for s in np.linspace(60.0, far[-1] - 12.0, PLACES):
        k = int(min(np.searchsorted(far, s, side="right") - 1, len(pts) - 2))
        out.append(tuple(pts[k] + (pts[k + 1] - pts[k]) * (s - far[k]) / (far[k + 1] - far[k])))
    return out


def marks() -> None:
    study = Image.open(ART / "plates" / f"{STUDY}.jpg").convert("RGB")
    k = study.width / 1920.0
    for i, (x, y) in enumerate(places()):
        im = study.copy()
        d = ImageDraw.Draw(im)
        d.line([(x * k - 8, y * k), (x * k + 8, y * k)], fill=(235, 20, 20), width=3)
        d.line([(x * k, y * k - 8), (x * k, y * k + 8)], fill=(235, 20, 20), width=3)
        out = ART / "raw" / f"vil_m_mark{i:02d}.png"
        im.save(out)
        print(out)


def cut() -> None:
    study = np.asarray(Image.open(ART / "plates" / f"{STUDY}.jpg").convert("RGB"), np.float32) / 255
    h, w = study.shape[:2]
    k = w / 1920.0
    cells, at = [], []
    for i, (mx, my) in enumerate(places()):
        im = Image.open(ART / "plates" / f"vil_m_bus{i:02d}.jpg").convert("RGB").resize((w, h))
        pic = np.asarray(im, np.float32) / 255
        lab, n = ndimage.label(changed(study, pic, w / 2400.0))
        if not n:
            raise SystemExit(f"vil_m_bus{i:02d}: nothing was added to the study")
        cy, cx = np.array(ndimage.center_of_mass(lab > 0, lab, range(1, n + 1))).T
        mine = lab == 1 + int(np.argmin(np.hypot(cx - mx * k, cy - my * k)))
        # The bus itself. Codex also paints the road and the verge near it a little differently:
        # that is not the bus, and carried along with it would be a carpet under it. So the cut
        # is by colour (GrabCut), begun from where the picture is another than the study: surely
        # the bus where it is very much another, surely not the bus away from all difference.
        d = ndimage.gaussian_filter(np.sqrt(((to_oklab(study) - to_oklab(pic)) ** 2).sum(-1)), 1.2)
        ys, xs = np.nonzero(mine)
        bx0, bx1 = max(0, xs.min() - 12), min(w, xs.max() + 13)
        by0, by1 = max(0, ys.min() - 12), min(h, ys.max() + 13)
        box = (slice(by0, by1), slice(bx0, bx1))
        seed = np.full(mine[box].shape, cv2.GC_PR_BGD, np.uint8)
        seed[d[box] > 0.10] = cv2.GC_PR_FGD
        seed[ndimage.binary_erosion(d[box] > 0.20, iterations=2)] = cv2.GC_FGD
        seed[~ndimage.binary_dilation(d[box] > 0.06, iterations=4)] = cv2.GC_BGD
        cv2.setRNGSeed(7)
        crop = np.ascontiguousarray((pic[box] * 255).astype(np.uint8)[..., ::-1])
        models = np.zeros((1, 65)), np.zeros((1, 65))
        cv2.grabCut(crop, seed, None, *models, 8, cv2.GC_INIT_WITH_MASK)
        got, m = ndimage.label(ndimage.binary_opening((seed == 1) | (seed == 3), iterations=1))
        if not m:
            raise SystemExit(f"vil_m_bus{i:02d}: no bus found at its place")
        got = got == 1 + int(np.argmax(ndimage.sum(got > 0, got, range(1, m + 1))))
        body = np.zeros(mine.shape, bool)
        body[box] = ndimage.binary_fill_holes(got)
        # nothing of it is lower than its tyres (the lowest dark of it): no road goes with it
        dark = body & (pic @ np.array([0.3, 0.59, 0.11], np.float32) < 0.36)
        tyres = np.nonzero(dark.any(axis=1))[0]
        if len(tyres):
            body[tyres.max() + 3 :] = False
        ys, xs = np.nonzero(body)
        x0, x1, y0, y1 = xs.min() - 3, xs.max() + 4, ys.min() - 3, ys.max() + 4
        a = np.clip(ndimage.gaussian_filter(body.astype(np.float32), 1.0) * 1.6 - 0.3, 0, 1)
        cell = np.dstack([pic[y0:y1, x0:x1], a[y0:y1, x0:x1]])
        big = Image.fromarray((cell * 255).astype(np.uint8), "RGBA").resize(
            (cell.shape[1] * GROW, cell.shape[0] * GROW), Image.LANCZOS
        )
        mid, foot = float(xs.min() + xs.max()) / 2, float(ys.max() + 1)
        cells.append((big, (mid - x0) * GROW, (foot - y0) * GROW))
        # where its wheels stand and how tall the bus is, study px 1920 wide
        at.append([mid / k, foot / k, (foot - float(ys.min())) / k])
        print(f"vil_m_bus{i:02d}: at {at[-1][0]:.0f},{at[-1][1]:.0f}  {at[-1][2]:.0f} tall")
    wide, high = sum(c.width for c, _x, _y in cells), max(c.height for c, _x, _y in cells)
    sheet = Image.new("RGBA", (wide, high))
    frames, x = [], 0
    for c, ax, ay in cells:
        sheet.paste(c, (x, 0))
        frames.append({"x": x, "y": 0, "w": c.width, "h": c.height, "ax": ax, "ay": ay})
        x += c.width
    sheet.save(ART / "sprites" / "vil_bus_road.png")
    # px: how many px of the strip one px of the study (drawn 1920 wide) is
    meta = {"stand": float(high), "tall": 1.0, "frames": frames, "at": at, "px": k * GROW}
    (ART / "sprites" / "vil_bus_road.json").write_text(json.dumps(meta, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("cmd", choices=["marks", "cut"])
    {"marks": marks, "cut": cut}[ap.parse_args().cmd]()


if __name__ == "__main__":
    main()
