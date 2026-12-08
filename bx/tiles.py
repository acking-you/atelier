"""Operations on the drawings of a strip (RGBA 0..1 tiles, each with its mark): sizing, laying
one on another, toning one to another, restoring a shoe painted red, leaving out what hardly
changed. Used by bx/art.py when strips are joined; no picture is asked of codex here.
"""

from __future__ import annotations

import cv2
import numpy as np
from scipy import ndimage


def height(f: dict, t: np.ndarray) -> float:
    """How tall the drawing is, from its top to its lowest solid row (its feet; a cut-out crowd's
    mark is not at its feet)."""
    rows = np.flatnonzero((t[..., 3] > 0.3).any(axis=1))
    return float(rows[-1] - rows[0]) if len(rows) else 0.0


def scaled(t: np.ndarray, s: float) -> np.ndarray:
    """A drawing (RGBA 0..1, straight alpha) enlarged or reduced s times."""
    h, w = t.shape[:2]
    pre = t.copy()
    pre[..., :3] *= pre[..., 3:4]
    pre = cv2.resize(
        pre,
        (max(1, round(w * s)), max(1, round(h * s))),
        interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC,
    )
    pre = np.clip(pre, 0.0, 1.0)
    a = pre[..., 3:4]
    pre[..., :3] = np.where(a > 1e-4, pre[..., :3] / np.maximum(a, 1e-4), 0.0)
    return np.clip(pre, 0.0, 1.0)


def steady(items: list, band: list) -> list:
    """Move each drawing so that a band of it (between band[0] and band[1] of the standing height
    above the ground line: a bicycle, a bench) lies where it lies in the first drawing."""
    lo, hi = band
    stand = height(*items[0])
    W = int(2 * max(max(f["ax"], t.shape[1] - f["ax"]) for f, t in items)) + 8
    H = int(2 * max(max(f["ay"], t.shape[0] - f["ay"]) for f, t in items)) + 8

    f0, t0 = items[0]
    rows0 = np.flatnonzero((t0[..., 3] > 0.3).any(axis=1))
    ground = round(H / 2 - f0["ay"]) + int(rows0[-1])  # the first drawing's lowest row, placed

    def placed(f, t):
        c = np.zeros((H, W), np.float32)
        x0, y0 = round(W / 2 - f["ax"]), round(H / 2 - f["ay"])
        c[y0 : y0 + t.shape[0], x0 : x0 + t.shape[1]] = t[..., 3]
        return c[max(0, int(ground - hi * stand)) : int(ground - lo * stand) + 1]

    ref = placed(*items[0])
    win = cv2.createHanningWindow((ref.shape[1], ref.shape[0]), cv2.CV_32F)
    if not ref.any():
        raise ValueError("steady: the band holds nothing of the first drawing")
    out = []
    for f, t in items:
        (dx, dy), _ = cv2.phaseCorrelate(ref, placed(f, t), win)
        out.append(({**f, "ax": f["ax"] + dx, "ay": f["ay"] + dy}, t))
    return out


def box(t: np.ndarray) -> tuple:
    a = t[..., 3] > 0.3
    ys, xs = np.flatnonzero(a.any(axis=1)), np.flatnonzero(a.any(axis=0))
    return float(xs[0]), float(ys[0])


def fitted(f: dict, t: np.ndarray, rf: dict, rt: np.ndarray) -> tuple:
    """A drawing marked as the reference drawing is: its mark as far from its top left corner
    (copies of a cut-out crowd, redrawn by codex, come back marked at their feet)."""
    x0, y0 = box(t)
    rx0, ry0 = box(rt)
    return {**f, "ax": x0 + (rf["ax"] - rx0), "ay": y0 + (rf["ay"] - ry0)}, t


def toned(part: list, ref: list) -> list:
    """A part's drawings brought to the tone of the reference part: each colour channel of the
    figure's pixels mapped so that its distribution is the reference's. Codex gives back an
    edited sheet a little brighter than the one it was given; played in turn with the first
    one's drawings, the figure flickered (the owner saw flashes on the riders and the bench)."""

    def px(drawn):
        return np.concatenate([t[..., :3][t[..., 3] > 0.6] for _, t in drawn])

    src, dst = px(part), px(ref)
    qs = np.linspace(0.0, 1.0, 257)
    lut = [(np.quantile(src[:, c], qs) + qs * 1e-6, np.quantile(dst[:, c], qs)) for c in range(3)]
    out = []
    for f, t in part:
        t = t.copy()
        for c, (s, d) in enumerate(lut):
            t[..., c] = np.interp(t[..., c], s, d)
        out.append((f, t))
    return out


def toned_rows(part: list, ref: list, rows) -> list:
    """A part's drawings with one band of the figure (rows: from, to, parts of its height from
    the top of what is drawn) brought to the tone of the same band of the reference part, the
    rest as drawn: codex painted the trousers of a few drawings of a walk grey-green, the rest
    brown, and toning the whole figure mottled the shirt. The band's edges are feathered."""

    def band(t: np.ndarray) -> np.ndarray:
        ys = np.flatnonzero((t[..., 3] > 0.3).any(axis=1))
        top, bot = (ys[0], ys[-1]) if len(ys) else (0, t.shape[0] - 1)
        y = np.arange(t.shape[0], dtype=np.float32)
        a, b = top + rows[0] * (bot - top), top + rows[1] * (bot - top)
        w = np.clip((y - a) / 8.0 + 0.5, 0, 1) * np.clip((b - y) / 8.0 + 0.5, 0, 1)
        return np.broadcast_to(w[:, None], t.shape[:2])

    def px(drawn):
        return np.concatenate([t[..., :3][(t[..., 3] > 0.6) & (band(t) > 0.99)] for _, t in drawn])

    dst = px(ref)
    qs = np.linspace(0.0, 1.0, 257)
    out = []
    for f, t in part:
        src = px([(f, t)])
        t = t.copy()
        w = band(t)
        for c in range(3):
            moved = np.interp(t[..., c], np.quantile(src[:, c], qs) + qs * 1e-6,
                              np.quantile(dst[:, c], qs))  # fmt: skip
            t[..., c] = t[..., c] * (1 - w) + moved * w
        out.append((f, t))
    return out


def unred(t: np.ndarray, to, below: float, pure: float, box=None) -> np.ndarray:
    """A drawing with what was painted red (a shoe made red only so that codex could tell one
    foot from the other: told which foot to lift, it lifts the same one in every sheet) turned
    back to the shoe's own colour (to: its lit colour), its shading kept; only below the given
    part of the height (a lifted foot comes up to about six tenths of it), only as red as pure
    (a pink suitcase beside the feet is not the shoe), and only in box (x0, y0, x1, y1, parts
    of the drawing) when one is given (a red bicycle under the shoe)."""
    rgb = t[..., :3]
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    how = (r - np.maximum(g, b)) / np.maximum(r, 0.05)  # a red as pure as paint, not a pink
    red = np.clip((how - pure) / 0.2, 0.0, 1.0) * (r > 0.2)
    rows = np.flatnonzero((t[..., 3] > 0.3).any(axis=1))
    if len(rows):  # only at the feet: a red basin, a red jacket are their own
        red[: int(rows[0] + below * (rows[-1] - rows[0]))] = 0.0
    if box is not None:
        h, w = red.shape
        x0, y0, x1, y1 = box
        keep = np.zeros_like(red)
        keep[int(y0 * h) : int(y1 * h), int(x0 * w) : int(x1 * w)] = 1.0
        red = red * keep
    red = ndimage.gaussian_filter(ndimage.grey_dilation(red, size=3), 0.7)
    lit = np.clip(0.35 + 0.7 * r / 0.92, 0.0, 1.12)[..., None]
    out = t.copy()
    shoe = np.clip(lit * np.asarray(to, np.float32), 0.0, 1.0)
    out[..., :3] = rgb * (1 - red[..., None]) + shoe * red[..., None]
    return out


def trimmed(items: list, part: float) -> list:
    """Without the drawings that hardly differ from the one kept before them (less than part of
    the median change from drawing to drawing): codex lingers with both feet on the ground for
    a third of each step, and the walk went step, stop, step."""
    W = int(2 * max(max(f["ax"], t.shape[1] - f["ax"]) for f, t in items)) + 8
    H = int(2 * max(max(f["ay"], t.shape[0] - f["ay"]) for f, t in items)) + 8

    def placed(f, t):
        c = np.zeros((H, W), np.float32)
        x0, y0 = round(W / 2 - f["ax"]), round(H / 2 - f["ay"])
        c[y0 : y0 + t.shape[0], x0 : x0 + t.shape[1]] = t[..., 3]
        return c

    a = [placed(f, t) for f, t in items]
    step = float(np.median([np.abs(a[i + 1] - a[i]).mean() for i in range(len(a) - 1)]))
    keep, last = [0], a[0]
    for i in range(1, len(a)):
        if np.abs(a[i] - last).mean() >= part * step:
            keep.append(i)
            last = a[i]
    return [items[i] for i in keep]


def kept(items: list, thresh: float) -> list:
    """Each drawing laid over the first one only where it changed it (clapping hands), the first
    one's pixels elsewhere: codex redraws a crowd's every face when asked to move its hands, and
    forty faces would boil from drawing to drawing."""
    f0, t0 = items[0]
    W = int(2 * max(max(f["ax"], t.shape[1] - f["ax"]) for f, t in items)) + 8
    H = int(2 * max(max(f["ay"], t.shape[0] - f["ay"]) for f, t in items)) + 8

    def placed(f, t):
        c = np.zeros((H, W, 4), np.float32)
        x0, y0 = round(W / 2 - f["ax"]), round(H / 2 - f["ay"])
        c[y0 : y0 + t.shape[0], x0 : x0 + t.shape[1]] = t
        return c, (x0, y0)

    ref, (rx, ry) = placed(f0, t0)
    out = [items[0]]
    for f, t in items[1:]:
        cur, _ = placed(f, t)
        d = np.abs(cur[..., :3] * cur[..., 3:] - ref[..., :3] * ref[..., 3:]).max(axis=-1)
        d = np.maximum(d, np.abs(cur[..., 3] - ref[..., 3]))
        m = cv2.GaussianBlur(d, (0, 0), 3.0)
        m = np.clip((m - thresh) / thresh, 0.0, 1.0)
        m = cv2.GaussianBlur(cv2.dilate(m, np.ones((9, 9), np.uint8)), (0, 0), 2.0)[..., None]
        mix = ref * (1 - m) + cur * m
        tile = mix[ry : ry + t0.shape[0], rx : rx + t0.shape[1]]
        out.append((dict(f0), tile))
    return out
