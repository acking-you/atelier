"""The second chorus in the city, 216.42 to 236.42 (LRC 47 and 48), in three takes, each one place
and one action played out in it (the owner, 2026-12-05: where an animation can carry a change, the
scene does not change).

- 216.42 to 223.08, the platform, the camera planted: the train comes in fast and stops with its
  last door in front of us; the commuters get in; he backs into the packed doorway, is stopped by
  a tote bag, gets his second foot in and turns to us; the leaves close on him; through the pane
  he sees the boy, apart from everyone on the platform, and puts his hand to the glass. On the bar
  at 223.08 the train starts; a dark column of the platform passes close to the lens and leaves us
  inside the carriage.
- 223.08 to 234.19, the carriage (the owner, 2026-12-05: the view from inside, out of the
  windows, at a world that keeps moving and changing, must be there; and LRC 48, watching the one
  he was go, never to meet again, is not a call home nor a toast): through the door's windows the
  platform slides away with the boy on it, who follows him with his eyes and holds his brim in the
  train's wind; at 226.11 the door's post takes him. A pier, the tunnel's dark, its lamps rushing
  past; in the black glass his own face; his hand leaves the glass and comes to rest on his bag. At
  229.75 the train comes out on a viaduct and the city at night streams by; at 231.97, below the
  line, a footbridge under its lamp and on it, small, the boy, for a moment.
- 234.19 to 236.42, overtime, seen through his lit window from outside: he types; the camera draws
  back from him to the window, and on into the towers (city.py).

The places are codex's pictures without their people (bx/art/spec/p13_city2.json); the people
are drawings cut from the same pictures and their edits by their mattes, played in time
(acting.py). Measures are in px of the pictures as codex made them.
"""

from __future__ import annotations

import math
from functools import cache

import numpy as np
import skia
from PIL import Image

from mv.engine.prims import hash01

from . import dabs
from .acting import TAU, K, breath, canvas, drawing_at, indexed, laid, played, ready, sequence
from .paint import painted
from .stage import CUBIC, MOTIFS, TALL, WIDE, Cam, canvas_image, ease, glow, seg
from .tableau import Tab

MATTES = MOTIFS.parent / "mattes"  # bx/matte.py

SCREEN = skia.BlendMode.kScreen


# ---- 216.42 to 227.53: the platform --------------------------------------------------------------
# Layers, back to front: the empty platform (pl_empty, the canvas); the car (pl_train: pl_open cut
# by pl_empty, with a run of its windows again and again ahead of it while it comes in), he and the
# others inside it once the leaves close (pl_in), its leaves (pl_leaves: pl_shut cut by pl_open,
# their panes glass, sliding out of the doorway's posts); the people on the platform (pl_board:
# pl_master and its edits, cut by pl_open); the boy (pl_boy).
T_IN, T_REST = 216.25, 217.45  # the train comes in fast and stands
T_OPEN, T_SHUT, T_MET = 217.55, 220.86, 221.90  # its leaves open; close; meet
T_GO = 223.083  # on the bar line it goes
EDGE, RUN = 1672.0, 1240.0  # the picture's right edge; where a run of the car's windows begins
DOORWAY = (882.0, 208.0, 1213.0, 771.0)
PANES = ((900.0, 247.0, 1032.0, 483.0), (1064.0, 247.0, 1196.0, 483.0))  # the leaves' glass
LEAF = 166.0  # how far a leaf goes into its post
COME = 2600.0  # px the train covers coming in
PULL = 200.0  # px/s/s it gathers speed going
BOY_FEET = (415.0, 850.0)
BOARD = (  # pl_board: they wait; the commuters get in; he gets in
    (0.0, 0), (217.95, 1), (218.25, 2), (218.50, 3),
    (218.64, 4), (218.95, 5), (219.30, 6), (219.85, 7), (220.20, 8),
)  # fmt: skip
INSIDE = ((0.0, 0), (221.30, 1), (222.20, 2), (222.55, 3))  # pl_in: he sees the boy; the hand
BOY = ((0.0, 0), (223.55, 1))  # pl_boy: his eyes follow


BED = (630.0, 734.0)  # the far platform's edge on pl_empty, facing us across the track


def _platform_place() -> np.ndarray:
    """The empty platform (pl_empty), the far platform's concrete edge across the track lit as
    the station's lights light it, a warm grey and not black, so that the boy's dark shorts stand
    out against it (the owner, 2026-12-05: "裤子被完全融入也像是缺了一块"; the shorts had also been
    left out of his cutout, which is now cut by his matte). The rails below it stay dark."""
    im = np.asarray(Image.open(MOTIFS / "pl_empty.jpg").convert("RGB"), np.float32) / 255.0
    y = np.arange(im.shape[0], dtype=np.float32)[:, None]
    band = np.clip(np.minimum(y - BED[0], BED[1] - y) / 10.0, 0.0, 1.0)
    lum = im @ np.array([0.3, 0.59, 0.11], np.float32)
    dark = np.clip((0.5 - lum) / 0.3, 0.0, 1.0)
    k = (0.6 * band * dark)[..., None]
    lit = 1.0 - (1.0 - im) * (1.0 - np.array([0.42, 0.40, 0.37], np.float32))
    return (np.clip(im * (1.0 - k) + lit * k, 0.0, 1.0) * 255.0).astype(np.uint8)


_platform_place.rev = (3, (MOTIFS / "pl_empty.jpg").stat().st_mtime_ns)


def _train_x(t: float) -> tuple[float, float]:
    """How far right of where it stands the train is (px), and how fast it goes (px/s)."""
    if t < T_REST:
        u = seg(t, T_IN, T_REST)
        return -COME * (1.0 - u) ** 2, 2.0 * COME * (1.0 - u) / (T_REST - T_IN)
    s = max(0.0, t - T_GO)
    return PULL * s * s, 2.0 * PULL * s


def _shut(t: float) -> float:
    """1 while the leaves are shut, 0 while they are open."""
    return 1.0 - ease(seg(t, T_OPEN, T_OPEN + 0.45)) + ease(seg(t, T_SHUT, T_MET))


def _car(c, t: float, x: float) -> None:
    """The car x px along: its body, more of the train ahead of it, those inside, its leaves."""
    st = dabs.soft_strip("pl_train", 1, True)
    c.save()
    c.translate(x * K, 0)
    dabs.shown(st, c, 0, 0, K, 0)
    for k in range(1, 9):  # ahead of it, the train goes on: a run of windows, again and again
        s = (EDGE - RUN) * k
        if x + RUN + s > EDGE + 20:
            break
        c.save()
        c.clipRect(skia.Rect.MakeLTRB((RUN + s) * K, 0, (EDGE + s) * K, TALL))
        dabs.shown(st, c, s * K, 0, K, 0)
        c.restore()
    if t >= T_SHUT:
        played(c, "pl_in", INSIDE, t)
    shut = _shut(t)
    if shut > 0.0:
        lv = dabs.soft_strip("pl_leaves", 1, True)
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(*(v * K for v in DOORWAY)), True)
        for i, way in ((0, -1.0), (1, 1.0)):
            c.save()
            c.translate(way * (1.0 - shut) * LEAF * K, 0)
            pane = skia.Rect.MakeLTRB(*(v * K for v in PANES[i]))
            c.clipRRect(skia.RRect.MakeRectXY(pane, 20 * K, 20 * K), skia.ClipOp.kDifference, True)
            dabs.shown(lv, c, 0, 0, K, i)
            c.restore()
        c.restore()
    c.restore()


def _platform(c, t, shot):
    x, v = _train_x(t)
    n = 1 + int(min(6.0, v / 350.0))  # smeared along its way by its speed
    if n == 1:
        _car(c, t, x)
    else:
        add = skia.Paint(Alphaf=1.0 / n, BlendMode=skia.BlendMode.kPlus)
        c.saveLayer()
        for q in range(n):
            c.saveLayer(None, add)
            _car(c, t, x - q * v / 30.0 / n)
            c.restore()
        c.restore()
    if t < T_SHUT:
        played(c, "pl_board", BOARD, t)
    laid(c, "pl_boy", drawing_at(t, BOY), breath(t, 0.3, 0.004), BOY_FEET)


def _platform_cam(t, shot, w, h):
    """Planted on the whole (the band from 160 to 872 px: every head and every foot); as the
    leaves close it comes nearer, the door and the boy both in it, his face behind the glass; as
    the train starts it goes a little way with it, and a column of the platform passes the lens
    (the join into the carriage)."""
    whole = Cam(w / 2, 516.0 * K, w)
    both = Cam(760.0 * K, 570.0 * K, 0.8 * w)
    going = Cam(840.0 * K, 570.0 * K, 0.8 * w)
    m = whole.mix(both, ease(seg(t, 220.6, 222.7)))
    return m.mix(going, ease(seg(t, T_GO, T_GO + 0.9)) ** 1.6)


# ---- 223.08 to 234.19: the carriage -------------------------------------------------------------
# The packed carriage without him (tw_empty, the canvas); in the door's two windows the world
# outside, laid in code at the speed the train has; over them his face in the black glass
# (tw_refl); over all, he (tw_act: tw_master and its edits, cut by their mattes) and his hand on
# the glass. Outside, as the train goes: the platform (tw_plat) and on it the boy (tw_boy), a
# near pier, the tunnel and its lamps, then, on the viaduct, the city (tw_mid, tw_bridge) behind a
# parapet and its masts.
WINDOWS = (  # the side window behind the woman, the door's two windows (picture px, rounded)
    (150.0, 198.0, 342.0, 572.0, 25.0), (505.0, 160.0, 822.0, 600.0, 45.0),
    (958.0, 152.0, 1258.0, 612.0, 45.0),
)  # fmt: skip
LEFT, RIGHT = WINDOWS[0][0], WINDOWS[-1][2]  # the outside is seen from here to there
HIS = (  # the start jolts him; his eyes follow the boy; the boy is gone; the glass; the bag; out
    (T_GO, "tw_m0"), (223.62, "tw_h1"), (224.30, "tw_m0"), (224.60, "tw_h2"),
    (225.40, "tw_h3"), (226.85, "tw_h4"), (227.75, "tw_h5"), (228.15, "tw_h6"), (228.50, "tw_h7"),
    (228.95, "tw_h8"), (230.05, "tw_h9"), (232.05, "tw_h10"), (233.40, "tw_h9"),
)  # fmt: skip
WATCHES = ((T_GO, "tw_platm"), (223.95, "tw_pb1"), (225.31, "tw_pb2"), (225.70, "tw_pb3"))
FEET, SEEN, S_PLAT = (1175.0, 794.0), (1100.0, 680.0), 0.8  # the boy's feet: drawn, seen; scale
SLIDE = 25.6  # px/s/s the platform gathers in the window as the train starts
T_PIER, PIER = 225.55, 300.0  # the near pier comes into the side window; its width
T_PORTAL = 229.75  # out of the tunnel
TUNNEL = 2200.0  # px/s the tunnel's wall goes by at speed
MID = 450.0  # px/s the city goes by on the viaduct
STRIP = (  # the city as it lies, left to right (it comes in from the left): picture, mirror, scale
    ("tw_mid", True, 0.62), ("tw_bridge", False, 0.8), ("tw_mid", False, 0.62),
    ("tw_mid", True, 0.62),
)  # fmt: skip
SEAM = 70.0  # px over which one picture of the city melts into the next
BOY_ON_BRIDGE, BRIDGE_AT = 782.0, 525.0  # the boy on tw_bridge's canvas; seen there at 231.97
FACE = (752.0, 250.0, 88.0, 120.0)  # his face in the black glass of tw_refl: middle, half sizes


def _rrect(x0: float, y0: float, x1: float, y1: float, r: float) -> skia.RRect:
    return skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0 * K, y0 * K, x1 * K, y1 * K), r * K, r * K)


def _went(t: float) -> float:
    """How far the tunnel's wall has gone by the window (px), from the pier on."""
    s = max(0.0, t - T_PIER)
    return 600.0 * s + 1200.0 * s * s if s < 0.67 else 940.0 + TUNNEL * (s - 0.67)


def _platform_seen(c, t: float) -> None:
    """The platform beyond the glass, sliding away, and the boy on it, watching him go."""
    s = max(0.0, t - T_GO)
    x = SEEN[0] + SLIDE * s * s  # where the boy's feet are seen
    img = canvas_image(canvas("tw_plat_c", "tw_plat", 11))
    for side in (0.0, -1.0):  # the platform, and its mirror image beyond its left end
        c.save()
        c.translate((x - FEET[0] * S_PLAT) * K, (SEEN[1] - FEET[1] * S_PLAT) * K)
        c.scale(S_PLAT, S_PLAT)
        if side:
            c.scale(-1.0, 1.0)
        c.drawImage(img, 0, 0, CUBIC)
        c.restore()
    c.save()
    c.translate((x - FEET[0] * S_PLAT) * K, (SEEN[1] - FEET[1] * S_PLAT) * K)
    c.scale(S_PLAT, S_PLAT)
    d = drawing_at(t, indexed("tw_boy", WATCHES))
    dabs.shown(dabs.soft_strip("tw_boy", 1, True), c, 0, 0, K, d)
    c.restore()


@cache
def _glass_mask() -> skia.Image:
    """The windows as a mask (canvas px), less the people in front of them (their matte on
    tw_empty: the woman before the side window)."""
    surf = skia.Surface(WIDE, TALL)
    c = surf.getCanvas()
    c.clear(skia.Color(0, 0, 0, 0))
    for w in WINDOWS:
        c.drawRRect(_rrect(*w), skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, 255)))
    a = surf.makeImageSnapshot().toarray()[..., 3].astype(np.float32) / 255.0
    them = Image.open(MATTES / "tw_empty.png").convert("L").resize((WIDE, TALL), Image.BILINEAR)
    a *= 1.0 - np.asarray(them, np.float32) / 255.0
    rgba = np.zeros((TALL, WIDE, 4), np.uint8)
    rgba[..., 3] = (a * 255).astype(np.uint8)
    return skia.Image.fromarray(rgba)


def _face() -> np.ndarray:
    """His face as the black glass gives it back (tw_refl, the left window): only the face, the
    glass's own black taken away and the rest made a little clearer, on black, to be painted."""
    im = np.asarray(Image.open(MOTIFS / "tw_refl.jpg").convert("RGB"), np.float32)
    x0, y0, x1, y1, _r = WINDOWS[1]
    floor = np.percentile(im[int(y0) + 20 : int(y1) - 20, int(x0) + 120 : int(x1) - 20], 20, (0, 1))
    h, w = im.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy, rx, ry = FACE
    d = np.hypot((xs - cx) / rx, (ys - cy) / ry)
    keep = np.clip((1.0 - d) / 0.35, 0.0, 1.0)[..., None]
    return np.clip((im - floor) * 2.6 * keep, 0, 255).astype(np.uint8)


_face.rev = (1, (MOTIFS / "tw_refl.jpg").stat().st_mtime_ns)


def _lamps(c, t: float) -> float:
    """The tunnel's lamps rushing past, three rows of them along the wall at their own spacing:
    each a white head with a warm tail behind it (going right); how much light they throw into
    the carriage now, 0..1."""
    went = _went(t) - 300.0
    p = skia.Paint(AntiAlias=True)
    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 4.0 * K))
    lit = 0.0
    speed = min(TUNNEL, 600.0 + 1200.0 * max(0.0, t - T_PIER))
    for row, (y, gap) in enumerate(((255.0, 520.0), (430.0, 390.0), (590.0, 700.0))):
        k0 = int((went - RIGHT - 400.0) // gap)
        for k in range(k0, k0 + int(1400.0 // gap) + 3):
            x = went - k * gap - 0.6 * gap * hash01(k * 7 + row, 3)
            if not (LEFT - 60.0 < x < RIGHT + 400.0):
                continue
            ln = 90.0 + 0.07 * speed + 60.0 * hash01(k * 7 + row, 4)
            yy = y + 30.0 * (hash01(k * 7 + row, 5) - 0.5)
            for wide, rgb, a in ((2.4, (1.0, 0.70, 0.36), 0.55), (1.0, (1.0, 0.97, 0.88), 1.0)):
                ends = [skia.Color4f(*rgb, a).toColor(), skia.Color4f(*rgb, 0.0).toColor()]
                p.setShader(skia.GradientShader.MakeLinear(
                    [skia.Point(x * K, 0), skia.Point((x - ln) * K, 0)], ends))  # fmt: skip
                r = (3.0 + 2.0 * hash01(k, 6)) * wide * K
                c.drawRoundRect(
                    skia.Rect.MakeLTRB((x - ln) * K, yy * K - r, x * K, yy * K + r), r, r, p
                )
            glow(c, x * K, yy * K, 160, (1.0, 0.78, 0.48), 0.16)
            lit = max(lit, 1.0 - min(1.0, abs(x - 960.0) / 700.0))
    return lit


def _tunnel(c, t: float) -> float:
    """The tunnel's wall going by: dark, its cables along it, its brackets and panels flicking
    past; and its lamps."""
    c.drawRect(skia.Rect.MakeLTRB(0, 0, WIDE, TALL),
               skia.Paint(Color4f=skia.Color4f(0.035, 0.045, 0.075, 1.0)))  # fmt: skip
    went = _went(t)
    band = skia.Paint(Color4f=skia.Color4f(0.06, 0.075, 0.11, 1.0))
    band.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22.0 * K))
    for k in range(int(went // 640.0) - 1, int(went // 640.0) + 3):  # its panels
        x = went - 640.0 * k - 300.0 * hash01(k, 8)
        c.drawRect(skia.Rect.MakeLTRB((x - 260.0) * K, 0, x * K, TALL), band)
    cable = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0.12, 0.13, 0.17, 1.0),
                       StrokeWidth=3.0 * K)  # fmt: skip
    for y in (232.0, 246.0, 612.0):
        c.drawLine(0, y * K, WIDE, y * K, cable)
    return _lamps(c, t)


def _pier(c, t: float) -> None:
    """The near pier at the station's end: a dark tiled column going by fast."""
    x0 = LEFT - PIER + _went(t)
    if x0 > RIGHT + 40.0:
        return
    c.drawRect(skia.Rect.MakeLTRB(x0 * K, 0, (x0 + PIER) * K, TALL),
               skia.Paint(Color4f=skia.Color4f(0.10, 0.17, 0.16, 1.0)))  # fmt: skip
    tile = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0.20, 0.30, 0.27, 1.0))
    tile.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 3.0 * K))
    for y in range(150, 700, 46):  # its tiles' courses, drawn out by its speed
        c.drawRect(skia.Rect.MakeLTRB(x0 * K, y * K, (x0 + PIER) * K, (y + 3) * K), tile)


def _city(c, t: float) -> None:
    """On the viaduct: the city's roofs and windows streaming by, and the footbridge with the boy
    on it, the pictures laid end to end, each melting into the next."""
    x = BRIDGE_AT - MID * (231.97 - t)  # where the boy on the footbridge is seen
    pieces = []
    for name, mirror, s in STRIP:
        img = canvas_image(canvas(f"{name}_c", name, 13))
        pieces.append((img, mirror, s, img.width() / K * s))
    left = x - BOY_ON_BRIDGE * dict((n, s) for n, _m, s in STRIP)["tw_bridge"]
    for img, mirror, s, w in pieces[: [n for n, _m, _s in STRIP].index("tw_bridge")]:
        left -= w - SEAM
    for img, mirror, s, w in pieces:
        if left < RIGHT + 60.0 and left + w > LEFT - 60.0:
            c.saveLayer(skia.Rect.MakeLTRB(left * K, 0, (left + w) * K, TALL), None)
            c.save()
            c.translate(left * K, 40.0 * K)
            c.scale(s, s)
            if mirror:
                c.translate(img.width(), 0)
                c.scale(-1.0, 1.0)
            c.drawImage(img, 0, 0, CUBIC)
            c.restore()
            fade = skia.Paint(BlendMode=skia.BlendMode.kDstIn)
            fade.setShader(skia.GradientShader.MakeLinear(
                [skia.Point(left * K, 0), skia.Point((left + w) * K, 0)],
                [skia.Color4f(0, 0, 0, 0).toColor(), skia.Color4f(0, 0, 0, 1).toColor(),
                 skia.Color4f(0, 0, 0, 1).toColor(), skia.Color4f(0, 0, 0, 0).toColor()],
                [0.0, SEAM / w, 1.0 - SEAM / w, 1.0]))  # fmt: skip
            c.drawRect(skia.Rect.MakeLTRB(left * K, 0, (left + w) * K, TALL), fade)
            c.restore()
        left += w - SEAM


def _parapet(c, t: float) -> None:
    """The viaduct's parapet close by below the window, and its masts going past."""
    s = max(0.0, t - T_PORTAL)
    top = 545.0
    c.drawRect(skia.Rect.MakeLTRB(0, top * K, WIDE, TALL),
               skia.Paint(Color4f=skia.Color4f(0.16, 0.18, 0.27, 1.0)))  # fmt: skip
    edge = skia.Paint(Color4f=skia.Color4f(0.42, 0.42, 0.50, 1.0))
    c.drawRect(skia.Rect.MakeLTRB(0, top * K, WIDE, (top + 6) * K), edge)
    went = 1300.0 * s
    mast = skia.Paint(Color4f=skia.Color4f(0.06, 0.07, 0.11, 1.0))
    mast.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6.0 * K))
    for k in range(int(went // 1100.0) - 1, int(went // 1100.0) + 2):  # one every 1100 px
        x = went - 1100.0 * k - 520.0
        c.drawRect(skia.Rect.MakeLTRB(x * K, 0, (x + 46.0) * K, TALL), mast)


def _outside(c, t: float) -> tuple:
    """What the windows show at t; how dark it is out there (0 lit .. 1 black); how much light a
    lamp throws in."""
    pier = LEFT - PIER + _went(t)
    lit, dark = 0.0, 0.0
    if t < T_PORTAL:
        if pier + PIER < RIGHT + 20.0:  # the platform, to the right of the pier
            c.save()
            c.clipRect(skia.Rect.MakeLTRB((pier + PIER - 2.0) * K, 0, WIDE, TALL))
            _platform_seen(c, t)
            c.restore()
        if t >= T_PIER:  # the tunnel, to the left of the pier
            c.save()
            c.clipRect(skia.Rect.MakeLTRB(0, 0, (pier + 2.0) * K, TALL))
            lit = _tunnel(c, t)
            c.restore()
            _pier(c, t)
            dark = ease(seg(pier, LEFT, RIGHT))
    else:
        edge = LEFT + TUNNEL * (t - T_PORTAL) - 60.0  # the tunnel's mouth goes by
        _city(c, t)
        _parapet(c, t)
        if edge < RIGHT + 60.0:
            c.save()
            c.clipRect(skia.Rect.MakeLTRB(edge * K, 0, WIDE, TALL))
            lit = _tunnel(c, t)
            c.restore()
        dark = 1.0 - ease(seg(edge, LEFT, RIGHT + 200.0))
    return dark, lit


def _carriage(c, t, shot):
    x0, x1 = LEFT - 10, RIGHT + 10
    y0, y1 = min(w[1] for w in WINDOWS) - 10, max(w[3] for w in WINDOWS) + 10
    box = skia.Rect.MakeLTRB(x0 * K, y0 * K, x1 * K, y1 * K)
    c.saveLayer(box, None)
    c.clipRect(box)
    c.drawRect(box, skia.Paint(Color4f=skia.Color4f(0.035, 0.045, 0.075, 1.0)))
    dark, lit = _outside(c, t)
    face = canvas_image(painted("tw_face", _face, wide=WIDE, seed=12))
    c.drawImage(face, 0, 0, CUBIC, skia.Paint(BlendMode=SCREEN, Alphaf=0.2 + 0.75 * dark))
    sheen = skia.GradientShader.MakeLinear(
        [skia.Point(x0 * K, y0 * K), skia.Point(x1 * K, y1 * K)],
        [skia.Color(255, 250, 235, 40), skia.Color(255, 250, 235, 0),
         skia.Color(255, 250, 235, 22)],
        [0.0, 0.5, 1.0],
    )  # fmt: skip
    c.drawRect(box, skia.Paint(Shader=sheen, BlendMode=SCREEN))
    c.drawImage(_glass_mask(), 0, 0, CUBIC, skia.Paint(BlendMode=skia.BlendMode.kDstIn))
    c.restore()
    played(c, "tw_act", indexed("tw_act", HIS), t)
    if lit > 0.0:  # a lamp going by throws a little warm light into the carriage
        glow(c, 900.0 * K, 420.0 * K, 900, (1.0, 0.80, 0.50), 0.07 * lit)


def _carriage_cam(t, shot, w, h):
    """Standing among the passengers, the whole carriage in view (every head of it inside the
    band, from the top of his hair at 100 px): it rocks a little with the carriage from the
    start."""
    k = ease(seg(t, T_GO + 0.4, T_GO + 1.4))
    dy = k * (1.6 * math.sin(TAU * 2.1 * t + 1.0) + 0.5 * math.sin(TAU * 7.7 * t)) * K
    return Cam(0.5 * w, 440.0 * K + dy, w)


ON_CARRIAGE = ("tw_act", "tw_boy")


def _carriage_ready() -> None:
    ready(*ON_CARRIAGE)()
    for n, seed in (("tw_plat", 11), ("tw_mid", 13), ("tw_bridge", 13)):
        canvas(f"{n}_c", n, seed)
    painted("tw_face", _face, wide=WIDE, seed=12)
    _glass_mask()


# ---- 234.19 to 236.42: overtime ------------------------------------------------------------------
# His lit window from outside, one canvas in states (ot2_master's edits, laid on it in the window):
# he types in bursts and reads; the camera draws back from him to the window and the dark facade,
# and goes on drawing back into the towers.
TYPE_AT = (
    (234.194, "ot_d1"), (234.33, "ot_d2"), (234.47, "ot_d3"), (234.60, "ot_d1"), (234.73, "ot_d2"),
    (234.87, "ot_d3"), (235.00, "ot_d1"), (235.15, "ot_d4"), (235.85, "ot_d1"), (235.98, "ot_d2"),
    (236.12, "ot_d3"), (236.25, "ot_d4"),
)  # fmt: skip
DESK = ((470, 160), (1010, 160), (1060, 860), (470, 860))


def _overtime_cam(t, shot, w, h):
    """Near enough for his hands on the keys and his whole head (from the top of his hair at 195
    px to the keys at 740), then back to the window whole and on into the towers."""
    near = Cam(0.49 * w, 0.488 * h, 0.76 * w)
    whole = Cam(0.5 * w, 0.5 * h, w)
    return near.mix(whole, ease(seg(t, 234.45, 236.55)))


ON_PLATFORM = ("pl_train", "pl_leaves", "pl_board", "pl_in", "pl_boy")
PLATFORM = Tab(216.416, "platform", (_platform_place,), cam=_platform_cam, over=_platform,
               also=ready(*ON_PLATFORM), flat=True)  # fmt: skip
PLATFORM.drawn = tuple(sorted({t for tb in (BOARD, INSIDE, BOY) for t, _ in tb[1:]} | {T_SHUT}))

CARRIAGE = Tab(T_GO, "carriage", ("tw_empty",), cam=_carriage_cam, over=_carriage,
               also=_carriage_ready, flat=True)  # fmt: skip
CARRIAGE.drawn = tuple(sorted({t for tb in (HIS, WATCHES) for t, _ in tb[1:]}))

SHOTS = [
    PLATFORM,
    CARRIAGE,
    Tab(234.194, "overtime", sequence("ot2_master", TYPE_AT, DESK), cam=_overtime_cam, flat=True),
]  # fmt: skip
