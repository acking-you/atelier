"""The bridge's end and the third chorus, 247.53 to 278.08 (LRC 52 to 56), in two takes (the owner,
2026-12-05: fewer cuts, the acting carried by drawings, no light around the boy but the lamp's).

- 247.53 to 259.05, the office at midnight: he types, stops; his eyes go to the window, and the
  camera with them, to the footbridge far below where, under its lamp, the boy he was turns his
  face up to this window (251.94, LRC 53: the question). He pushes his chair back, stands, turns
  away and is gone; the camera goes on down toward the boy, and the next take is painted in from
  the same lamp, now at the boy's height.
- 259.05 to 278.08, the footbridge's landing at night after rain, the camera planted at the boy's
  eye height: the man comes running, too fast, and the boy draws back; he stops, catches his
  breath, almost speaks, comes one quiet step closer and kneels, his eyes level with the boy's. The
  boy comes the last half step himself, takes off his straw hat and holds it out; the man's palm
  comes under the brim on 270.56 (LRC 56) and for a moment both hold it; the boy lets go. The man's
  thumb smooths the brim's turned-up edge, as the boy did on the platform; the boy smiles. The man
  rises with the hat; the boy steps back; a gust; the boy turns toward the stairs, and at 278.08
  the last chorus begins.

Each place is painted once from codex's picture of it without its people (bx/art/spec/
p13_city2.json); the people are cut from codex's drawings by their mattes (bx/matte.py), painted
apart and laid on it, one drawing at a time (acting.py). (Version 2 painted every drawing over
the one before, on the place itself, where the drawings differed: what was not painted over
stayed, a residue of colour round the figures, the owner's third point of 2026-12-05.) On the
footbridge the figures stand in the wet deck: their reflections and the dark where they touch it
are drawn from the drawing itself.
"""

from __future__ import annotations

import json
import math
from functools import cache

import numpy as np
import skia
from PIL import Image
from scipy import ndimage

from . import air, dabs, runners
from .acting import SPRITES, K, drawing_at, indexed, played, ready
from .layers import across
from .stage import MOTIFS, TALL, WIDE, Cam, ease, motif, seg
from .tableau import Tab, bright, glints

# ---- 247.53 to 259.05: the office at midnight ----------------------------------------------------
# The office without him and without the boy below (office_motif) and over it, cut by their mattes,
# he (mid_act: mid_master and its edits) and the boy looking up (mid_boy, mid_b1): he types;
# stops; looks to the window; rises; leans to the glass; turns away; is gone. On 251.90 the boy
# looks up.
T_OFFICE, LOOK_UP = 247.527, 251.90
WORK = (
    (T_OFFICE, "mid_master"), (247.70, "mid_m1"), (247.85, "mid_master"), (248.00, "mid_m1"),
    (248.15, "mid_master"), (248.40, "mid_m1"), (248.55, "mid_master"), (248.70, "mid_m1"),
    (248.85, "mid_master"), (249.10, "mid_m1"), (249.35, "mid_m2"), (249.90, "mid_m3"),
    (254.19, "mid_i34"), (254.55, "mid_m4"), (255.25, "mid_i45"), (255.60, "mid_m5"),
    (256.42, "mid_m6"), (256.95, "mid_m7"),
)  # fmt: skip
LOOKS = ((T_OFFICE, "mid_master"), (LOOK_UP, "mid_b1"))
GLASS = (1330.0, 620.0)  # the office's window, from its left edge and top to here (picture px)


def office_motif() -> np.ndarray:
    """The office without him, and without the boy far below. The picture codex emptied of the
    man (mid_empty) still has the boy on it, as he stands before he looks up; with the drawing
    in which he looks up laid over it, the brim of that first boy's hat stood out beside the
    second one's face (the owner, 2026-12-10: the small figure's hat is doubled and out of
    place). He is taken out of it, the rails and the wet deck behind him carried across row by
    row; his drawings (mid_boy) are laid there."""
    m = motif("mid_empty")
    meta = json.loads((SPRITES / "mid_boy.json").read_text())["frames"]
    sheet = np.asarray(Image.open(SPRITES / "mid_boy.png").convert("RGBA"))
    his = np.zeros(m.shape[:2], bool)
    for f in meta:
        x0, y0 = round(-f["ax"]), round(-f["ay"])
        cell = sheet[f["y"] : f["y"] + f["h"], f["x"] : f["x"] + f["w"]]
        his[y0 : y0 + f["h"], x0 : x0 + f["w"]] |= cell[..., 3] > 40
    gone = ndimage.binary_dilation(his, iterations=6)
    return np.clip(across(m, gone), 0, 255).astype(np.uint8)


office_motif.rev = 1


def _office(c, t, shot):
    glints(c, t, shot, bright(0.7, 1.0), n=260, bright_=0.5, gain=0.7)  # the city's lights
    c.save()  # the night's rain beyond the glass
    c.clipRect(skia.Rect.MakeLTRB(0, 0, GLASS[0] * K, GLASS[1] * K))
    air.rain(c, t, (-300, -100, GLASS[0] * K + 300, GLASS[1] * K + 60), 80, seed=9, slant=0.12,
             length=40.0, alpha=0.2)  # fmt: skip
    c.restore()
    played(c, "mid_boy", indexed("mid_boy", LOOKS), t)
    played(c, "mid_act", indexed("mid_act", WORK), t)


def _office_cam(t, shot, w, h):
    """From the whole office to the window with him at its edge (high enough for his head); before
    he rises, back to the whole office, high enough for his head as he stands and leans to the
    glass (its top at 7 px: the band at the picture's top); when he has gone, down to the boy."""
    whole = Cam(0.5 * w, 460.0 * K, w)
    window = Cam(800.0 * K, 405.0 * K, 0.8 * w)
    risen = Cam(0.5 * w, 356.25 * K, w)
    boy = Cam(540.0 * K, 440.0 * K, 0.42 * w)
    m = whole.mix(window, ease(seg(t, 249.4, 252.0)))
    m = m.mix(risen, ease(seg(t, 253.0, 254.3)))
    return m.mix(boy, ease(seg(t, 256.75, 259.15)) ** 1.3)


# ---- 259.05 to 278.08: the footbridge ------------------------------------------------------------
# The landing without them and over it the two (fb_act: fb_g01 to fb_g24 and their in-betweens,
# cut by their mattes); light rain, a gust toward the end, the lamp's light shaking on the wet
# deck, and in it the two of them.
T_BRIDGE = 259.05
MEET = (
    (T_BRIDGE, "fb_g01"), (259.22, "fb_e1"), (259.40, "fb_g02"), (259.62, "fb_g03"),
    (259.95, "fb_g03b"), (260.30, "fb_g04"), (261.63, "fb_g05"), (262.10, "fb_g06"),
    (262.70, "fb_g07"), (263.49, "fb_g08"), (263.85, "fb_g08b"), (264.20, "fb_g09"),
    (265.90, "fb_g10"), (266.80, "fb_g11"), (267.93, "fb_g12"), (268.55, "fb_g13"),
    (269.20, "fb_g14"), (270.16, "fb_g15"), (270.56, "fb_g16"), (271.36, "fb_g17"),
    (272.38, "fb_g18"), (273.00, "fb_g19"), (273.90, "fb_g20"), (274.60, "fb_g21"),
    (275.60, "fb_g22"), (276.82, "fb_g23"), (277.45, "fb_g24"),
    # the last chorus (segment 6): on its hit the boy runs for the stairs and down them, and the
    # man goes after him; on the next bar the run begins (home.py)
    (278.083, "fb_r1"), (278.30, "fb_r2"), (278.50, "fb_r3"),
)  # fmt: skip
RAIL = (930.0, 1270.0, 392.0, 428.0)  # where the rail's bright edge runs behind the hand-over
MORE = 260.0  # picture px the landing is carried on to the right: standing, he and the boy's feet
# need 780 rows, more than the band holds at the picture's own width
LANDING_W = round((1672.0 + MORE) * K)  # the landing's canvas, wider than the others
KNEE = (264.20, 1005.0, 787.0)  # his knee meets the wet deck: when, and where (picture px)
# from his first lunge (fb_r3) he runs on after the boy, side on, one drawing a frame
# (bo/runners.py: the run home's run, from the drawing nearest the lunge, his head where the
# lunge's was), leaning into it at first, until the post takes the picture (2026-12-06: held
# still in the lunge, he stopped the cut dead)
T_GO = 278.567
GO_X, GO_FEET, GO_TALL, GO_FROM = 943.0, 777.0, 760.0, 10  # picture px; his first drawing
GO_LEAN = -8.0  # degrees about his feet: the lunge, straightened in his first strides
DROPS = ((266.35, 760.0), (272.95, 1460.0), (275.10, 640.0))  # drops off the rail: when, where


def _landing() -> np.ndarray:
    """The landing without them (fb_empty), the rail's bright edge broken behind the place where
    the hat changes hands, so that the straw reads against the dark rail and not a line of light."""
    im = np.asarray(Image.open(MOTIFS / "fb_empty.jpg").convert("RGB"), np.float32)
    x0, x1, y0, y1 = RAIL
    h, w = im.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    across = np.clip(np.minimum(xs - x0, x1 - xs) / 60.0, 0.0, 1.0)
    down = np.clip(np.minimum(ys - y0, y1 - ys) / 8.0, 0.0, 1.0)
    lum = im @ np.array([0.3, 0.59, 0.11], np.float32)
    shine = np.clip((lum - 110.0) / 80.0, 0.0, 1.0)
    dim = 1.0 - 0.55 * (across * down * shine)[..., None]
    im = im * dim
    more = round(MORE)  # carried on to the right: its own last stretch, turned over
    return np.clip(np.concatenate([im, im[:, -more:][:, ::-1]], axis=1), 0, 255).astype(np.uint8)


_landing.rev = (3, (MOTIFS / "fb_empty.jpg").stat().st_mtime_ns)


@cache
def _stands() -> tuple:
    """For each drawing of fb_act, each figure in it (two, or one where they hold the hat
    together): the columns it spans, the row its feet stand on, and the runs of columns where it
    touches the deck (picture px)."""
    meta = json.loads((SPRITES / "fb_act.json").read_text())
    sheet = np.asarray(Image.open(SPRITES / "fb_act.png"))[..., 3]
    out = []
    for f in meta["frames"]:
        a = sheet[f["y"] : f["y"] + f["h"], f["x"] : f["x"] + f["w"]] > 128
        lab, n = ndimage.label(a)
        figs = []
        sizes = ndimage.sum(a, lab, np.arange(1, n + 1)) if n else []
        for i in (np.flatnonzero(np.asarray(sizes) > 0.05 * max(sizes)) + 1) if n else ():
            ys, xs = np.nonzero(lab == i)
            feet = int(ys.max())
            low = np.unique(xs[ys >= feet - 16])
            runs = np.split(low, np.flatnonzero(np.diff(low) > 24) + 1)
            dx, dy = -f["ax"], -f["ay"]
            figs.append(
                (
                    xs.min() + dx, xs.max() + dx, feet + dy, ys.min() + dy,
                    tuple((r.min() + dx, r.max() + dx) for r in runs if len(r) > 3),
                )
            )  # fmt: skip
        out.append(tuple(figs))
    return tuple(out)


TINT = skia.ColorFilters.Matrix(
    [0.50, 0, 0, 0, 0.02, 0, 0.55, 0, 0, 0.03, 0, 0, 0.75, 0, 0.07, 0, 0, 0, 0.62, 0]
)


def _reflected(c, d: int, t: float) -> None:
    """The figures in the wet deck: the drawing turned over about the row its feet stand on,
    darker and bluer, each band of it moved a little by the water, gone within a third of the
    figure's height."""
    st = dabs.soft_strip("fb_act", 1, True)
    for x0, x1, feet, top, _runs in _stands()[d]:
        y, deep = feet * K, 0.34 * (feet - top) * K
        box = skia.Rect.MakeLTRB((x0 - 40) * K, y, (x1 + 40) * K, y + deep)
        c.save()
        c.clipRect(box, True)
        c.saveLayer(box, skia.Paint(ColorFilter=TINT, ImageFilter=skia.ImageFilters.Blur(1.2, 2.6)))
        band = 7.0 * K
        for i in range(int(deep / band) + 1):
            q = i * band / deep
            c.save()
            c.clipRect(
                skia.Rect.MakeLTRB(box.left(), y + i * band, box.right(), y + (i + 1) * band)
            )
            c.translate((1.5 + 9.0 * q) * K * math.sin(2.3 * t + 0.9 * i), 0.0)
            c.translate(0.0, 2.0 * y)
            c.scale(1.0, -1.0)
            dabs.shown(st, c, 0, 0, K, d)
            c.restore()
        fade = skia.Paint(BlendMode=skia.BlendMode.kDstIn)
        fade.setShader(
            skia.GradientShader.MakeLinear(
                [skia.Point(0, y), skia.Point(0, y + deep)],
                [skia.Color4f(0, 0, 0, 1).toColor(), skia.Color4f(0, 0, 0, 0).toColor()],
            )
        )
        c.drawRect(box, fade)
        c.restore()
        c.restore()


def _touching(c, d: int) -> None:
    """The dark where a sandal, a shoe or a knee meets the wet deck."""
    p = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0.02, 0.03, 0.09, 0.42))
    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 5.0 * K))
    for _x0, _x1, feet, _top, runs in _stands()[d]:
        for a, b in runs:
            c.drawOval(
                skia.Rect.MakeLTRB((a - 6) * K, (feet - 5) * K, (b + 6) * K, (feet + 6) * K), p
            )


def _ring(c, t: float, t0: float, x: float, y: float, size: float) -> None:
    """A ring spreading on the wet deck from (x, y) (picture px), from t0."""
    u = (t - t0) / 1.3
    if not 0.0 <= u < 1.0:
        return
    r = size * K * (0.15 + 0.85 * math.sqrt(u))
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.6 * K)
    p.setColor4f(skia.Color4f(1.0, 0.86, 0.62, 0.55 * (1.0 - u) ** 1.5))
    c.drawOval(skia.Rect.MakeLTRB(x * K - r, y * K - 0.28 * r, x * K + r, y * K + 0.28 * r), p)


def _dropping(c, t: float) -> None:
    """A drop lets go of the rail and falls into the lamp's light on the deck; its ring spreads."""
    for t0, x in DROPS:
        u = (t - t0) / 0.42
        if 0.0 <= u < 1.0:
            y = (412.0 + (800.0 - 412.0) * u * u) * K
            p = skia.Paint(AntiAlias=True, StrokeWidth=1.8 * K, StrokeCap=skia.Paint.kRound_Cap)
            p.setColor4f(skia.Color4f(1.0, 0.93, 0.78, 0.8))
            c.drawLine(x * K, y - 10 * K * u, x * K, y, p)
        _ring(c, t, t0 + 0.42, x, 800.0, 40.0)


def _gust(t: float) -> float:
    return ease(seg(t, 276.6, 277.3)) * (1.0 - 0.4 * ease(seg(t, 277.6, 278.4)))


def _bridge(c, t, shot):
    glints(c, t, shot, bright(0.62, 1.0), n=420, bright_=0.55, gain=0.8)
    g = _gust(t)
    air.ripples(c, t, (0, 0.80 * TALL, LANDING_W, TALL), 22, seed=7, col=(1.0, 0.92, 0.75))
    table = indexed("fb_act", MEET)
    d = drawing_at(t, table)
    if t < T_GO:
        _reflected(c, d, t)
        _touching(c, d)
    _ring(c, t, *KNEE, 70.0)
    _dropping(c, t)
    if t < T_GO:
        played(c, "fb_act", table, t)
    else:
        _run_out(c, t)
    air.rain(c, t, (-500, -100, WIDE + 500, TALL + 100), 110 + int(140 * g), seed=5,
             slant=0.12 + 1.4 * g, length=46.0 + 60 * g, alpha=0.28 + 0.18 * g)  # fmt: skip


def _run_out(c, t: float) -> None:
    h = GO_TALL * K
    x = GO_X * K - 0.0560 * h * runners.FPS * (t - T_GO)  # his stride's own speed (runners.V_MAN)
    feet = GO_FEET * K
    c.save()
    c.rotate(GO_LEAN * (1.0 - ease(seg(t, T_GO, T_GO + 0.40))), x, feet)
    runners.draw(c, runners.MAN, t, x, feet, h, (0.70, 0.74, 0.95), start=(T_GO, GO_FROM))
    c.restore()


def _landing_ready() -> None:
    ready("fb_act")()
    runners.prepare()


def _bridge_cam(t, shot, w, h):
    """At the boy's eye height: kneeling, the picture's own width; when he stands (his head at 30
    px, their feet at 797) it draws back over the landing carried on to the right, so that his
    head and both their feet are in the band; it is back before he is up, and comes in again as he
    kneels."""
    up = ease(seg(t, 259.55, 260.25)) - ease(seg(t, 263.55, 264.35)) + ease(seg(t, 274.4, 275.5))
    kneel = Cam(0.5 * WIDE, 456.0 * K, WIDE)
    stand = Cam(0.5 * LANDING_W, 413.0 * K, LANDING_W)
    return kneel.mix(stand, up)


OFFICE = Tab(T_OFFICE, "office", (office_motif,), cam=_office_cam, over=_office,
             also=ready("mid_act", "mid_boy"), flat=True)  # fmt: skip
OFFICE.drawn = tuple(sorted({t for tb in (WORK, LOOKS) for t, _ in tb[1:]}))
LANDING = Tab(T_BRIDGE, "landing", (_landing,), cam=_bridge_cam, over=_bridge,
              also=_landing_ready, flat=True, wide=LANDING_W, tall=TALL)  # fmt: skip
LANDING.drawn = tuple(t for t, _ in MEET[1:])

SHOTS = [OFFICE, LANDING]
