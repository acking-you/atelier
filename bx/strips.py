"""Strips put together by us, not drawn by codex: the drawings of other strips joined into one
(the halves of a walk, a sheet and its in-betweens), figures cut out of a key frame by its clean
plate, and the sheets codex is given to draw on (rows of key drawings, posed mannequins).
"""

from __future__ import annotations

import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage

from mv.engine.palette import from_oklab, match_colour, to_oklab

from . import tiles as ops
from .where import KEYS, RAW, ROOT, SPRITES, out_path, rows_of

MATTES = RAW.parent / "mattes"  # bx/matte.py: the people of a picture, by a model
WHO = RAW.parent / "who"  # bx/who.py: the people a cutout holds, one from another


def atlas(key: str, e: dict, items: list, stand: float) -> str:
    """Write a strip: its drawings side by side in one picture, and where each one stands."""
    out = out_path(key, e)
    frames = [
        {
            **f,
            "w": t.shape[1],
            "h": t.shape[0],
            "ax": round(float(f["ax"]), 1),
            "ay": round(float(f["ay"]), 1),
        }
        for f, t in items
    ]
    W = sum(t.shape[1] for _, t in items)
    Hh = max(t.shape[0] for _, t in items)
    atlas = np.zeros((Hh, W, 4), dtype=np.float32)
    x = 0
    for f, (_, t) in zip(frames, items):
        atlas[: t.shape[0], x : x + t.shape[1]] = t
        f["x"], f["y"] = x, 0
        x += t.shape[1]
    Image.fromarray((np.clip(atlas, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(
        out, optimize=True
    )
    meta = {
        "id": key,
        "w": W,
        "h": Hh,
        "stand": round(float(stand), 1),
        "tall": float(e.get("tall", 1.0)),
        "frames": frames,
    }
    out.with_suffix(".json").write_text(json.dumps(meta, separators=(",", ":")))
    hs = [f["ay"] for f in frames]
    return (
        f"-> {out.relative_to(ROOT)} {len(frames)} frames, stand {stand:.0f} px, "
        f"heights {min(hs):.0f}..{max(hs):.0f}"
    )


def _tone(lab: np.ndarray, lit: bool) -> np.ndarray:
    """The colour of one kind of thing (px of it, OKLab): the middle one; or, lit, the colour
    it has where the light is on it: the middle of its lighter half, its highest lights left
    out. Skin is read so: a face in the shade of his own head and hands under the lamp are one
    skin, and by the middle of all of it his hands went dark when his face came into view."""
    if not lit:
        return np.median(lab, 0)
    lo, hi = np.percentile(lab[:, 0], [50, 90])
    return np.median(lab[(lab[:, 0] >= lo) & (lab[:, 0] <= hi)], 0)


def _kinds(rgb: np.ndarray, dark: float, desk: np.ndarray) -> dict:
    """What a figure in one of codex's drawings is made of, told by colour (masks): its hair
    (warm and darker than `dark`), its skin (lighter, strongly coloured, redder than wood),
    its cloth (lighter and all but grey) and its dark blue. `dark` is the room's: by lamplight
    a face is as dark as hair is in the sun. `desk` is where a desk's top lies with what is on
    it: its paper is as pale as cloth and is none, and of what is strongly coloured there only
    the reddest is skin (his hands; the wood is yellower, but not by much)."""
    lab = to_oklab(rgb)
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    strong = np.hypot(a, b) >= 0.062
    red = b < np.where(desk, 2.14, 2.75) * a  # (a hue under 65 degrees on the desk, 70 off it)
    return {
        "hair": (L > 0.2) & (L < dark) & (b > 0.012),
        "skin": (L >= dark) & strong & (b > 0) & red,
        "cloth": (L >= dark) & ~strong & (b > -0.02) & ~desk,
        "dark blue": (L < 0.6) & (b < -0.02),
    }


def changed(key: str, e: dict) -> str:
    """One cutout and what codex changed in copies of it, as the drawings of an action that lie
    where the cutout lay: e["unit"] is a cutout of one drawing (a boy at his desk, cut out of a
    frame); e["of"] are strips of changed copies of it (kind "strip" with "keys" and "change":
    his head lifted, his back against the chair), their drawings taken in order. Codex keeps a
    copy's
    place, size and tone only nearly, and draws anew even what it was told to keep. So each
    drawing is laid on the cutout by what does not change in it (its lower part, from
    e["below"] of its height down: a desk's front and its legs), brought to the cutout's tone
    there, and only what lies inside the outline e["within"] (px of the picture: round all
    that moves) is taken from it: outside the outline every drawing is the cutout itself, to
    the px, so that what does not move does not change from drawing to drawing. Its colours
    are brought to the frame's and held from drawing to drawing (below; e["desk"]: boxes, px
    of the picture, round his desk's top inside the outline, whose paper and wood are not his
    cloth nor his skin; e["dark"]: the lightness under which what is warm is hair: _kinds).
    The drawings are kept e["scale"] times as large as the picture (the copies were drawn
    larger than the cutout: a face keeps what codex drew of it); each drawing's mark is the
    picture's top left corner, as a cutout's is."""
    for need in (e["unit"], *e["of"]):
        if not (SPRITES / f"{need}.png").exists():
            return f"{need} is not made yet"

    def cells(name):
        meta = json.loads((SPRITES / f"{name}.json").read_text())
        im = np.asarray(Image.open(SPRITES / f"{name}.png").convert("RGBA"), np.float32) / 255
        return [(f, im[f["y"] : f["y"] + f["h"], f["x"] : f["x"] + f["w"]]) for f in meta["frames"]]

    ((uf, unit),) = cells(e["unit"])
    x0, y0 = -round(uf["ax"]), -round(uf["ay"])  # the cutout's corner on the picture
    h, w = unit.shape[:2]
    big = float(e.get("scale", 1.0))
    below = round(float(e.get("below", 0.58)) * h)
    cols = np.flatnonzero((unit[below:, :, 3] > 0.5).any(0))
    c0, c1 = int(cols.min()), int(cols.max()) + 1

    def grey(a):
        return np.ascontiguousarray(a[..., :3] * a[..., 3:] + 0.5 * (1 - a[..., 3:]))

    piece = grey(unit[below:, c0:c1])
    tall = float(np.ptp(np.flatnonzero((unit[..., 3] > 0.5).any(1)))) + 1.0
    H, W = round(h * big), round(w * big)
    unit_big = np.clip(cv2.resize(unit, (W, H), interpolation=cv2.INTER_CUBIC), 0, 1)
    inside = np.zeros((H, W), np.uint8)
    cv2.fillPoly(inside, [np.round((np.array(e["within"]) - [x0, y0]) * big).astype(np.int32)], 1)
    soft = cv2.GaussianBlur(inside.astype(np.float32), (0, 0), 2.0 * big)[..., None]
    still = (unit_big[..., 3] > 0.8) & (inside == 0)  # where a copy must be the cutout again
    copies = []
    for name in e["of"]:
        for _f, cell in cells(name):
            rows = np.flatnonzero((cell[..., 3] > 0.5).any(1))
            near = (float(np.ptp(rows)) + 1.0) / tall  # about how much larger the copy is
            best = None
            # (a copy in which he reaches up is taller than the cutout's figure, and seems
            # larger than it is: the search goes further down than up)
            for s_ in np.arange(0.80 * near, 1.07 * near, 0.003 * near):
                cw, ch = round(cell.shape[1] / s_), round(cell.shape[0] / s_)
                small = cv2.resize(cell, (cw, ch), interpolation=cv2.INTER_AREA)
                pad = 24
                wide = np.full((ch + 2 * pad, cw + 2 * pad, 3), 0.5, np.float32)
                wide[pad : pad + ch, pad : pad + cw] = grey(small)
                if wide.shape[0] <= piece.shape[0] or wide.shape[1] <= piece.shape[1]:
                    continue
                found = cv2.matchTemplate(wide, piece, cv2.TM_CCOEFF_NORMED)
                v, u = np.unravel_index(int(np.argmax(found)), found.shape)
                if best is None or found[v, u] > best[0]:
                    best = (float(found[v, u]), s_, c0 - (u - pad), below - (v - pad))
            _score, s_, dx, dy = best  # the copy's size, and its corner in the cutout's px
            k = big / s_
            size = (round(cell.shape[1] * k), round(cell.shape[0] * k))
            how = cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC
            copy = np.clip(cv2.resize(cell, size, interpolation=how), 0, 1)
            dx, dy = round(dx * big), round(dy * big)
            laid = np.zeros((H, W, 4), np.float32)
            ax0, ay0 = max(0, dx), max(0, dy)
            ax1, ay1 = min(W, dx + copy.shape[1]), min(H, dy + copy.shape[0])
            laid[ay0:ay1, ax0:ax1] = copy[ay0 - dy : ay1 - dy, ax0 - dx : ax1 - dx]
            both = still & (laid[..., 3] > 0.8)
            for ch_ in range(3):  # its tone brought to the cutout's, by what the two share
                a, b = laid[..., ch_][both], unit_big[..., ch_][both]
                gain = float(np.clip(b.std() / max(a.std(), 1e-4), 0.8, 1.25))
                laid[..., ch_] = np.clip((laid[..., ch_] - a.mean()) * gain + b.mean(), 0, 1)
            copies.append((name, laid))
    first = copies[0][1]
    desk = np.zeros((H, W), np.uint8)  # the desk's top inside the outline, and what lies on it
    for bx0, by0, bx1, by1 in e.get("desk", ()):
        box = np.array([[bx0, by0], [bx1, by0], [bx1, by1], [bx0, by1]], np.float64)
        cv2.fillPoly(desk, [np.round((box - [x0, y0]) * big).astype(np.int32)], 1)
    desk = desk > 0

    def kinds(laid):
        his = (inside > 0) & (laid[..., 3] > 0.8)
        dark = float(e.get("dark", 0.58))
        return {k: his & m_ for k, m_ in _kinds(laid[..., :3], dark, desk).items()}

    # Codex paints a copy in a model sheet's plain colours and plain light: a white shirt where
    # the frame's shirt is lilac in shade and gold in the sun, and no bars of light across him.
    # The first copy is the cutout's own pose (told to stay as it is): from the two, px for px,
    # come the colours of the frame for codex's colours (one linear rule for all the copies),
    # and the light that lies in that place (what is left between the two, broadly): the light
    # stays where it is when he moves in it.
    m = (inside > 0) & (first[..., 3] > 0.8) & (unit_big[..., 3] > 0.8)
    src = np.c_[first[..., :3][m], np.ones(int(m.sum()), np.float32)]
    rule, *_ = np.linalg.lstsq(src, unit_big[..., :3][m], rcond=None)
    seen = unit_big[..., :3]

    def framed(rgb):
        flat = np.c_[rgb.reshape(-1, 3), np.ones(rgb.shape[0] * rgb.shape[1], np.float32)]
        return np.clip(flat @ rule, 0, 1).reshape(rgb.shape).astype(np.float32)

    # The light is read off what is light enough to show it (cloth, skin, wood, paper: dark
    # hair shows next to none), and broadly, as much as there is of it: the sun that lies
    # across him stays where it is when he moves in it, but the shadow his own bent head threw
    # on his forehead must not stay there when he lifts his face (read closely, or from that
    # shadow alone where nothing else told, it did: a face that came up was a dark face).
    told = framed(first[..., :3])
    tells = m & (told.max(-1) > 0.45)
    lies = np.where(tells[..., None], (seen + 0.02) / (told + 0.02), 1.0).astype(np.float32)
    light = np.clip(cv2.GaussianBlur(np.clip(lies, 0.5, 2.0), (0, 0), 40.0 * big), 0.72, 1.40)
    # Codex does not keep its palette from sheet to sheet: on the sheet where he lifts his head
    # his hair was a lighter brown, his shirt whiter and his face paler than on the sheet where
    # he writes, and at the change of sheet he turned pale all at once (the owner, 2026-12-10:
    # in both looks up his colour suddenly goes white). So every drawing, in the frame's
    # colours and light, is held to the frame kind by kind: the colour of its hair, of its
    # skin, of its cloth and of its dark blue (_tone) is the cutout's own (read where the
    # first drawing, which is the cutout's pose, has that kind).
    lab = to_oklab(seen).astype(np.float32)
    tones = {
        k: _tone(lab[m_ & m], k == "skin") for k, m_ in kinds(first).items()
        if (m_ & m).sum() > 300 * big * big
    }  # fmt: skip
    items = []
    for name, laid in copies:
        laid = laid.copy()
        of = kinds(laid)
        laid[..., :3] = np.clip(framed(laid[..., :3]) * light, 0, 1)
        lab = to_oklab(laid[..., :3]).astype(np.float32)
        for k, tone in tones.items():
            if of[k].sum() <= 300 * big * big:
                continue
            its = _tone(lab[of[k]], k == "skin")
            on = cv2.GaussianBlur(of[k].astype(np.float32), (0, 0), 1.0 * big)
            lab[..., 0] *= 1.0 + (float(np.clip(tone[0] / its[0], 0.75, 1.33)) - 1.0) * on
            lab[..., 1:] += (tone[1:] - its[1:]) * on[..., None]
        laid[..., :3] = np.clip(from_oklab(lab), 0, 1)
        out = unit_big * (1.0 - soft) + laid * soft
        items.append(({"ax": -x0 * big, "ay": -y0 * big, "src": name}, out))
    return atlas(key, e, items, e.get("stand") or float(H))


def cutout(key: str, e: dict) -> str:
    """Figures cut out of a key frame by the same picture without them (its clean plate): where the
    two differ, made exact by GrabCut, one drawing for each of e["boxes"] (px of the pictures as
    codex made them). Each drawing's mark is the picture's top left corner: drawn there at the
    picture's size, a figure lies exactly where it was painted, on the plate. "minus": polygons
    left out of a box's figures (another cutout's, which moves on its own); "keep": the one
    outline a box's figure lies within (a glow the plate lacks stays out); "whole": an outline
    all of which is the figure (dark trousers on a dark chair differ too little from the plate).
    "from" may be a list: the pictures of one action, each an edit of the one before, give the
    drawings in turn (every box of the first, then of the second, ...); with "match", each
    picture's colours are first brought to the plate's, or to those of the picture "match" names
    (edits of edits drift toward blue, or grey). With "matte", the figures are not found by their
    difference to the plate but by the picture's matte (_matted): the difference also takes in
    what codex redrew round them (city lights, a wet deck's reflections), which the painter then
    paints as a patch round each figure that changes with every drawing. "stand" sets the height
    the painter sizes its dabs for (smaller: finer dabs), when not the boxes' own."""
    froms = e["from"] if isinstance(e["from"], list) else [e["from"]]
    for need in (*froms, e["plate"]):
        if not (RAW / f"{need}.png").exists():
            return f"{need} is not made yet"
    items = []
    for src in froms:
        items += _cut_boxes(e, src, key)
    stand = e.get("stand") or max(y1 - y0 for _, y0, _, y1 in e["boxes"])
    return atlas(key, e, items, stand)


def _cut_boxes(e: dict, src: str, key: str = "") -> list:
    """The drawings of one picture: one for each box, cut by its difference to the plate."""
    a = np.asarray(Image.open(RAW / f"{src}.png").convert("RGB"))
    b = np.asarray(Image.open(RAW / f"{e['plate']}.png").convert("RGB").resize(a.shape[1::-1]))
    if e.get("match"):
        to = b
        if isinstance(e["match"], str):
            to = np.asarray(
                Image.open(RAW / f"{e['match']}.png").convert("RGB").resize(a.shape[1::-1])
            )
        a = match_colour(a, to)
    diff = np.abs(a.astype(np.int16) - b.astype(np.int16)).max(axis=-1).astype(np.float32)
    items = []
    for b, (x0, y0, x1, y1) in enumerate(e["boxes"]):
        sub = a[y0:y1, x0:x1]
        if e.get("matte"):
            alpha = _matted(e, src, a.shape, diff, (x0, y0, x1, y1), b, key)
            frame = {"ax": -x0, "ay": -y0, "src": src}
            items.append((frame, np.dstack([sub.astype(np.float32) / 255, alpha])))
            continue
        d = cv2.GaussianBlur(diff[y0:y1, x0:x1], (0, 0), 1.5)
        for poly in (e.get("minus") or {}).get(str(b), []):  # another cutout's figure
            cv2.fillPoly(d, [np.round(np.array(poly) - [x0, y0]).astype(np.int32)], 0.0)
        keep = (e.get("keep") or {}).get(str(b))  # only what lies inside this outline
        inside = np.ones(d.shape, bool)
        if keep:
            inside = np.zeros(d.shape, np.uint8)
            cv2.fillPoly(inside, [np.round(np.array(keep) - [x0, y0]).astype(np.int32)], 1)
            inside = inside.astype(bool)
            d[~inside] = 0.0
        sure = np.zeros(d.shape, np.uint8)
        for poly in (e.get("whole") or {}).get(str(b), []):  # surely the figure
            cv2.fillPoly(sure, [np.round(np.array(poly) - [x0, y0]).astype(np.int32)], 1)
        sure = sure.astype(bool)
        mask = np.full(d.shape, cv2.GC_BGD, np.uint8)
        mask[d > 6] = cv2.GC_PR_BGD
        mask[d > 14] = cv2.GC_PR_FGD
        mask[cv2.erode((d > 40).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0] = cv2.GC_FGD
        mask[sure] = cv2.GC_FGD
        models = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
        cv2.grabCut(
            np.ascontiguousarray(sub[..., ::-1]), mask, None, *models, 5, cv2.GC_INIT_WITH_MASK
        )
        solid = (np.isin(mask, (cv2.GC_FGD, cv2.GC_PR_FGD)) | sure) & inside
        lab, n = ndimage.label(solid)
        if n > 1:  # the figures, not specks where the edit changed a shadow or a glint
            sizes = ndimage.sum(solid, lab, index=np.arange(1, n + 1))
            solid = np.isin(lab, np.flatnonzero(sizes >= 0.02 * sizes.max()) + 1)
        alpha = cv2.GaussianBlur(solid.astype(np.float32), (0, 0), 0.8)
        frame = {"ax": -x0, "ay": -y0, "src": src}
        items.append((frame, np.dstack([sub.astype(np.float32) / 255, alpha])))
    return items


def _matted(
    e: dict, src: str, shape: tuple, diff: np.ndarray, box: tuple, b: int, key: str = ""
) -> np.ndarray:
    """A box's alpha from the picture's matte: the people the model is sure of and what is joined
    to them; their soft edge kept only where the picture differs from the plate (a post or a rail
    behind a figure is the place's, the same in both); nothing below "floor" (picture px: the
    wet deck's reflection of a figure, which the model takes for part of it). With "matte":
    "differs", only the people who differ from the plate (one man in a crowd that stays). With
    "who" (bx/who.py), the people the cutout holds, told apart from those around them: the matte
    held to their masks and filled inside them (_held); "whole", outlines all of which is the
    figure (a doorway and everyone in it), by picture or "*" for the rest."""
    x0, y0, x1, y1 = box
    name = (e.get("mattes") or {}).get(src, src)  # a small figure's own box matte (bx/matte.py)
    m = Image.open(MATTES / f"{name}.png").convert("L").resize((shape[1], shape[0]))
    m = np.asarray(m, np.float32)[y0:y1, x0:x1] / 255.0
    if e.get("full") and 0.3 < m.max() < 0.97:  # the model was unsure of a small figure: it is one
        m = np.clip((m - 0.15 * m.max()) / (0.3 * m.max()), 0.0, 1.0)
    if src in (e.get("who") or {}) or e.get("whole"):
        return _held(e, src, shape, m, box, b, key, diff)
    if "floor" in e:  # a row, or rows by picture with "*" for the rest (a boy on the stairs)
        f = e["floor"] if not isinstance(e["floor"], dict) else e["floor"].get(src, e["floor"]["*"])
        m[max(0, int(f) - y0) :] = 0.0
    keep = e.get("keep") or {}
    poly = keep.get(src, keep.get(str(b)))  # only what lies inside this outline (a picture's own)
    if poly:
        inside = np.zeros(m.shape, np.uint8)
        cv2.fillPoly(inside, [np.round(np.array(poly) - [x0, y0]).astype(np.int32)], 1)
        m[inside == 0] = 0.0
    core = m >= 0.5
    lab, n = ndimage.label(core)
    if n:  # the figures, not specks (with "one", the one figure)
        sizes = ndimage.sum(core, lab, np.arange(1, n + 1))
        least = sizes.max() if e.get("one") else max(400.0, 0.02 * sizes.max())
        core = np.isin(lab, np.flatnonzero(sizes >= least) + 1)
    near = ndimage.binary_dilation(core, iterations=3)
    d = cv2.GaussianBlur(diff[y0:y1, x0:x1], (0, 0), 1.5)
    if e.get("matte") == "differs" or src in e.get("differs", ()):  # only who is not on the plate
        moved = ndimage.binary_opening(d > 14.0, iterations=2)
        moved = ndimage.binary_fill_holes(ndimage.binary_dilation(moved, iterations=6))
        near &= ndimage.binary_dilation(moved, iterations=10)  # a shirt the plate's grey matched
        near = ndimage.binary_fill_holes(near)
    lo, span = e.get("gate", (6.0, 10.0))  # how much a soft part must differ from the plate
    gate = np.clip((d - lo) / span, 0.0, 1.0)
    sure = 2.0 if src in e.get("differs", ()) else 0.95  # there even the sure parts must differ
    m = np.where(near, np.where(m < sure, m * gate, m), 0.0)
    m[m < 0.06] = 0.0
    return m


def _held(e: dict, src: str, shape: tuple, m: np.ndarray, box: tuple, b: int, key: str, diff=None):
    """The matte of the people "who" names for this picture, and of nothing else: kept within
    their masks and a hair beyond (the matte's soft edge on the place), filled inside them (the
    model is unsure of a head in front of other heads, and a head it is unsure of would let the
    heads behind it through); and all that lies inside a "whole" outline. The difference to the
    plate is not asked: dark trousers in front of a dark crowd differ from it too little; but with
    "see" [lo, span], what of the masks is like the plate (an empty copy) goes: the ground seen
    between a wheel's spokes."""
    x0, y0, x1, y1 = box
    out = np.zeros(m.shape, np.float32)
    if src in (e.get("who") or {}):
        p = WHO / key / f"{src}.png"
        if not p.exists():
            raise SystemExit(f"{p} is not made yet: python bx/who.py {key}")
        w = Image.open(p).convert("L").resize((shape[1], shape[0]))
        mine = np.asarray(w, np.float32)[y0:y1, x0:x1] >= 128
        gaps, n = ndimage.label(ndimage.binary_fill_holes(mine) & ~mine)
        if n:  # a speck the model left out of a shirt (a lanyard), not a gap between two people
            small = np.flatnonzero(ndimage.sum(gaps > 0, gaps, np.arange(1, n + 1)) < 400) + 1
            mine |= np.isin(gaps, small)
        core = ndimage.binary_erosion(mine, iterations=2).astype(np.float32)
        reach = ndimage.binary_dilation(mine, iterations=2).astype(np.float32)
        out = np.maximum(
            m * cv2.GaussianBlur(reach, (0, 0), 1.0), cv2.GaussianBlur(core, (0, 0), 0.8)
        )
        if e.get("see"):  # through a wheel's spokes: the empty copy's ground is not the figure
            lo, span = e["see"]
            d = cv2.GaussianBlur(diff[y0:y1, x0:x1], (0, 0), 1.2)
            out *= np.clip((d - lo) / span, 0.0, 1.0)
    whole = e.get("whole") or {}
    polys = whole.get(src, whole.get(str(b), whole.get("*", [])))
    if polys:
        fill = np.zeros(m.shape, np.uint8)
        for poly in polys:
            cv2.fillPoly(fill, [np.round(np.array(poly) - [x0, y0]).astype(np.int32)], 1)
        out = np.maximum(out, cv2.GaussianBlur(fill.astype(np.float32), (0, 0), 1.2))
    if "floor" in e:
        f = e["floor"] if not isinstance(e["floor"], dict) else e["floor"].get(src, e["floor"]["*"])
        out[max(0, int(f) - y0) :] = 0.0
    keep = e.get("keep") or {}
    poly = keep.get(src, keep.get(str(b), keep.get("*")))
    if poly:
        inside = np.zeros(m.shape, np.uint8)
        cv2.fillPoly(inside, [np.round(np.array(poly) - [x0, y0]).astype(np.int32)], 1)
        out[inside == 0] = 0.0
    out[out < 0.06] = 0.0
    return out


def join(key: str, e: dict) -> str:
    """A strip made of other strips' drawings: one part after another ("order": "concat": the two
    halves of a walk cycle), taken in turn ("interleave": a sheet and its in-betweens) or chosen
    one by one ("seq": [[part, drawing], ...], with "phases" kept on the drawings). Each
    part is brought to the first one's size (the median standing height of its drawings; not
    with "scale": false, for drawings made over guides of one size); with
    "match", to its tone (_toned); with "even_rows" (from, to: parts of the figure's height), only
    that band of each drawing to the same band of the first drawing (a walk's trousers); with
    "steady", every drawing is moved so that that band of it lies as in the first drawing."""
    parts = []
    for part in e["of"]:
        pid, how = (part, {}) if isinstance(part, str) else (part["id"], part)
        p = SPRITES / f"{pid}.png"
        if not p.exists():
            return f"the part {pid} is not made yet"
        meta = json.loads(p.with_suffix(".json").read_text())
        im = np.asarray(Image.open(p).convert("RGBA"), dtype=np.float32) / 255.0
        drawn = [
            (f, im[f["y"] : f["y"] + f["h"], f["x"] : f["x"] + f["w"]]) for f in meta["frames"]
        ]
        if "pick" in how:
            drawn = [drawn[i] for i in how["pick"]]
        if how.get("unred"):
            u = how["unred"] if isinstance(how["unred"], dict) else {}
            to = u.get("to", how["unred"] if isinstance(how["unred"], list) else (0.96, 0.94, 0.9))
            below, pure = float(u.get("from", 0.6)), float(u.get("pure", 0.4))
            drawn = [(f, ops.unred(t, to, below, pure, u.get("box"))) for f, t in drawn]
        if how.get("mirror") == "whole":
            drawn = [({**f, "ax": t.shape[1] - f["ax"]}, t[:, ::-1].copy()) for f, t in drawn]
        parts.append(drawn)
    if e.get("match"):
        parts = [parts[0]] + [ops.toned(part, parts[0]) for part in parts[1:]]
    if e.get("even_rows"):
        first = [parts[0][0]]
        parts = [ops.toned_rows(part, first, e["even_rows"]) for part in parts]
    base = float(np.median([ops.height(f, t) for f, t in parts[0]]))
    seq = []
    for k, part in enumerate(parts):
        s = base / max(float(np.median([ops.height(f, t) for f, t in part])), 1e-6)
        if e.get("scale") is False:  # drawn over guides of one size: keep each as drawn
            s = 1.0
        if abs(s - 1.0) > 0.004:
            part = [
                ({**f, "ax": f["ax"] * s, "ay": f["ay"] * s}, ops.scaled(t, s)) for f, t in part
            ]
        how = e["of"][k]
        if k and isinstance(how, dict) and how.get("fit"):  # marked as the first one is
            part = [ops.fitted(f, t, *parts[0][0]) for f, t in part]
        seq.append(part)
    if "seq" in e:  # chosen one by one: [part, drawing], with the phase each one shows
        phases = e.get("phases") or [None] * len(e["seq"])
        items = [
            ({**seq[k][i][0], **({"phase": ph} if ph is not None else {})}, seq[k][i][1])
            for (k, i), ph in zip(e["seq"], phases)
        ]
    elif e.get("order", "concat") == "interleave":
        n = min(len(p) for p in seq)
        items = [p[i] for i in range(n) for p in seq]
    else:
        items = [x for p in seq for x in p]
    if "steady" in e:
        items = ops.steady(items, e["steady"])
    if e.get("trim"):
        items = ops.trimmed(items, float(e["trim"]))
    if e.get("keep"):
        items = ops.kept(items, float(e["keep"]))
    stand = max(ops.height(f, t) for f, t in items)
    scales = ", ".join(f"{float(np.median([ops.height(f, t) for f, t in p])):.0f}" for p in parts)
    return atlas(key, e, items, stand) + f" (parts' heights {scales})"


def keys_sheet(key: str, e: dict) -> Path:
    """The row of key drawings, with empty places between them, that codex fills in: each key is
    a drawing of a made strip (["id", i]; null for an empty place), all at one size, their marks
    on one ground line, on the key colour."""
    out = RAW / "_keys" / f"{key}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    cells = e["keys"]
    W, H = 1672, 941
    rows = rows_of(e) if "rows" in e else 1
    per = -(-len(cells) // rows)
    sheet = Image.new("RGB", (W, H), KEYS[e.get("key", "magenta")][0])
    drawn = []
    for c in cells:
        if c is None:
            drawn.append(None)
            continue
        meta = json.loads((SPRITES / f"{c[0]}.json").read_text())
        f = meta["frames"][c[1]]
        tile = (
            Image.open(SPRITES / f"{c[0]}.png")
            .convert("RGBA")
            .crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))
        )
        drawn.append((tile, f["ax"], f["ay"]))
    tall = max(t.height for d in drawn if d for t in [d[0]])
    wide = max(t.width for d in drawn if d for t in [d[0]])
    s = min(0.86 * (H / rows) / tall, 0.92 * (W / per) / wide)
    for k, d in enumerate(drawn):
        if d is None:
            continue
        tile, _ax, _ay = d
        tile = tile.resize((round(tile.width * s), round(tile.height * s)), Image.LANCZOS)
        r, c = divmod(k, per)
        cx, bottom = (c + 0.5) * W / per, (r + 0.965) * H / rows  # each drawing's foot centred
        sheet.paste(tile, (round(cx - tile.width / 2), round(bottom - tile.height)), tile)
    sheet.save(out)
    return out


def guide_sheet(key: str, e: dict) -> Path:
    """The sheet of posed mannequins codex repaints (bx/pose.py): e["guide"] gives the phases of
    the walk, what is carried, how many rows."""
    from . import pose

    g = e["guide"]
    out = RAW / "_guides" / f"{key}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    if g.get("kind") == "bench":
        pose.bench_sheet(g["phases"], rows_of(e)).save(out)
    elif g.get("kind") == "clap":
        pose.clap_sheet(g["phases"], rows_of(e)).save(out)
    elif g.get("kind") == "ride":
        pose.ride_sheet(g["phases"], rows_of(e)).save(out)
    elif g.get("kind") == "side_walk":
        pose.side_walk_sheet(g["phases"], rows_of(e), int(g.get("face", -1))).save(out)
    elif g.get("kind") == "side_run":
        how = {k: g[k] for k in ("child", "reach", "hold") if k in g}
        pose.side_run_sheet(g["phases"], rows_of(e), int(g.get("face", -1)), **how).save(out)
    elif g.get("kind") == "back_run":
        pose.back_run_sheet(g["phases"], rows_of(e), child=bool(g.get("child", True))).save(out)
    else:
        pose.walk_sheet(g["phases"], g.get("carry", ""), rows_of(e)).save(out)
    return out
