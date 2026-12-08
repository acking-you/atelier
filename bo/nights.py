"""The first university years' evenings, 167.53 to 180.86 (LRC 38 to 40), shot by shot:

- 167.53 (LRC 38) a night in the room: the three of them play League of Legends and win, on
  the hit at 168.36.
- 169.75 by his laptop his telephone rings: his grandmother. His hand comes, waits over it, and
  turns the call away.
- 171.97 (LRC 39) by the lake at night the girl's head comes slowly to rest on his shoulder, on
  the bar line at 174.19.
- 175.85, on the music's hit, the camera goes down from them to their reflection: in the water,
  beside them, the boy he was in his straw hat (only in the water: there is nobody on the bank).
  It holds to the end of the verse (LRC 40): his light swells on the hits, and from the line's
  first word the first drops of the rain fall on the water, on the accents. At 180.86, the bar
  line where the pre-chorus begins, the rain.

Every shot begins on a bar line or on the strongest hit near it, and every join begins on it
(bo/film.py ON_BEAT). Split from bo/campus.py (the days before them, 147.53 to 167.53) when that
file grew past a thousand lines. Measures are in px of a study drawn 1920 wide.
"""

from __future__ import annotations

import math
from functools import cache

import numpy as np
import skia
from PIL import Image

from mv.engine.prims import hash01, resolve_typeface

from . import air, dabs
from .stage import (
    CUBIC,
    ROOT,
    TALL,
    WIDE,
    canvas_image,
    ease,
    glow,
    lettered,
    seg,
)
from .tableau import (
    BEAT,
    BEAT0,
    Tab,
    at,
    bright,
    glints,
)

F = WIDE / 1920.0
RAW = 1920.0 / 1672.0  # a px of a picture as codex made it, in px of a study 1920 wide
BLOCK = ("PingFang SC", "Heiti SC", "STHeiti")  # cut characters: a sign
T_GAME, T_CALL, T_LAKE = 167.527, 169.749, 171.972  # bar lines


def _f(x: float, y: float) -> tuple:
    return x * F, y * F


# ---- 167.53: a night in the room (LRC 38) ------------------------------------------------------
# The three of them at their laptops, playing one game together (League of Legends, as the owner
# asked: a PC game seen from its high tilted camera, its lanes, river and towers, the panel of
# abilities along the bottom and the minimap in the corner; its look, not its marks),
# seen from behind (the room without them is codex's own picture of it, dorm_game_key, without
# the three and their chairs); when they win (the nexus falls), the screens show the game's
# victory emblem, silver-grey and blue, and its word VICTORY in English (the owner, 2026-12-05).
# Each is sixteen drawings (codex's eight and their in-betweens): playing, then on the bar line
# they win: the tall one throws up his fists, the small one pumps his, and he laughs and claps;
# then they only laugh.
GAMERS = (  # drawings, where its mark is on the study, a drawing px in study px, how late it is
    ("game_tall", 428.6, 934.6, 1.44, 0.0),
    ("game_him", 849.0, 932.2, 1.38, 0.13),
    ("game_small", 1401.0, 1015.4, 1.56, 0.07),
)
SCREENS = ((580.0, 470.0), (1010.0, 480.0), (1580.0, 495.0))  # their laptops' screens
T_WIN = 168.36  # the strongest hit in the game's bar


SERIF = ("Baskerville", "Times New Roman", "Georgia")


def _victory(rgb: tuple) -> tuple:
    """The word on the victory emblems' bands, as the game writes it (in English), where codex
    left each band empty: its middle, baseline and size on the study."""
    at = ((587.0, 503.0, 14.0), (1019.0, 508.0, 17.0), (1580.0, 514.0, 18.0))
    return tuple(("VICTORY", x, y, size, SERIF, rgb, 0.06) for x, y, size in at)


WIN_GLOW, WIN_WORD = _victory((90, 170, 255)), _victory((236, 240, 250))


def _gamer_i(t: float, late: float) -> int:
    u = t - T_WIN - late
    if u < 0:  # playing: the first four drawings, back and forth, quick
        k = int(math.floor((t - T_GAME) * 8)) % 6
        return k if k <= 3 else 6 - k
    k = 4 + int(u * 15)
    if k <= 15:
        return k
    k = int((u - 12 / 15) * 6) % 4  # then they laugh: the last three, back and forth
    return 13 + (k if k <= 2 else 4 - k)


def _game(c, t, shot):
    win = ease(seg(t, T_WIN, T_WIN + 0.25)) * (1 - 0.6 * ease(seg(t, T_WIN + 0.6, T_WIN + 1.4)))
    for x, y in SCREENS:
        flick = 0.06 * math.sin(t * 7.3 + x)
        glow(c, *_f(x, y), 260, (0.55, 0.65, 1.0), 0.10 + flick)
        glow(c, *_f(x, y), 300, (1.0, 0.86, 0.45), 0.22 * win)
    word = ease(seg(t, T_WIN + 0.1, T_WIN + 0.35))  # written on the screens (the brush ate it)
    if word > 0:
        lettered(c, WIN_GLOW, F, round(200 * word), blur=2.5 * F)
        lettered(c, WIN_WORD, F, round(240 * word))
    for name, x, y, k, late in GAMERS:
        dabs.shown(dabs.soft_strip(name, 2, True), c, x * F, y * F, k * F, _gamer_i(t, late))


def _game_ready() -> None:
    for name, *_ in GAMERS:
        dabs.soft_strip(name, 2, True)


# ---- 169.75: the call ---------------------------------------------------------------------------
# Seen from above: his desk, the laptop's corner, the mouse under his hand. His telephone lights
# up with his grandmother's call and buzzes on each beat; his hand leaves the mouse, comes over
# the telephone, waits, and presses the red button; the screen goes dark; the hand goes back.
# The screen is ours, drawn in its own px and laid on the telephone's glass.
SCREEN_QUAD = ((826.0, 296.0), (1038.0, 238.0), (1194.0, 730.0), (968.0, 790.0))  # TL TR BR BL
PHONE = ((790.0, 278.0), (1052.0, 205.0), (1230.0, 748.0), (962.0, 838.0))  # the whole of it
CALL_W, CALL_H = 460.0, 990.0  # the screen as drawn, its own px
DECLINE, ACCEPT = (115.0, 830.0), (345.0, 830.0)
T_LEAVE, T_OVER = 170.858, 171.25  # the hand leaves the mouse (on a hit); it is over the telephone
T_PRESS, T_BACK = 171.41, 171.69  # it presses (on a hit); it goes back
HAND_K = 2.25  # study px to a px of the hand as drawn (a hand is a phone and a quarter long)


def _quad_matrix() -> skia.Matrix:
    m = skia.Matrix()
    src = [skia.Point(0, 0), skia.Point(CALL_W, 0), skia.Point(CALL_W, CALL_H),
           skia.Point(0, CALL_H)]  # fmt: skip
    m.setPolyToPoly(src, [skia.Point(x * F, y * F) for x, y in SCREEN_QUAD])
    return m


def _poly(pts) -> skia.Path:
    p = skia.Path()
    p.addPoly([skia.Point(x * F, y * F) for x, y in pts], True)
    return p


@cache
def _caller() -> skia.Image:
    """The grandmother's face from her model sheet, in a round frame: the caller's picture."""
    sheet = np.asarray(Image.open(ROOT / "bx/art/ref/grandma_sheet.png").convert("RGBA"))
    cx, cy, r = 208, 712, 150
    face = np.ascontiguousarray(sheet[cy - r : cy + r, cx - r : cx + r].copy())
    yy, xx = np.mgrid[0 : 2 * r, 0 : 2 * r]
    inside = np.clip(r - 1.5 - np.hypot(xx - r + 0.5, yy - r + 0.5), 0, 1)
    face[..., 3] = (inside * 255).astype(np.uint8)
    return skia.Image.fromarray(face)


def _text(c, s: str, x: float, y: float, size: float, rgb, families=BLOCK, weight=500) -> None:
    font = skia.Font(resolve_typeface(families, s, weight=weight), size)
    font.setSubpixel(True)
    w = sum(font.getWidths(font.textToGlyphs(s)))
    c.drawString(s, x - w / 2, y, font, skia.Paint(AntiAlias=True, Color=skia.Color(*rgb)))


def _call_screen(c, t: float) -> None:
    """The incoming call, in the screen's own px."""
    bg = skia.GradientShader.MakeLinear(
        [skia.Point(0, 0), skia.Point(0, CALL_H)],
        [skia.Color(34, 40, 70), skia.Color(12, 14, 30)],
    )
    c.drawRect(skia.Rect.MakeWH(CALL_W, CALL_H), skia.Paint(Shader=bg))
    beat_age = (t - BEAT0) % BEAT
    for k in range(2):  # rings that go out from the picture on each beat
        u = (beat_age / BEAT + 0.5 * k) % 1.0
        ring = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3.0,
                          Color=skia.Color4f(1, 1, 1, 0.35 * (1 - u)).toColor())  # fmt: skip
        c.drawCircle(CALL_W / 2, 300, 96 + 70 * u, ring)
    img = _caller()
    c.drawImageRect(img, skia.Rect.MakeXYWH(CALL_W / 2 - 92, 208, 184, 184), CUBIC)
    _text(c, "奶奶", CALL_W / 2, 500, 74, (250, 250, 252), weight=600)
    _text(c, "来电", CALL_W / 2, 556, 30, (190, 196, 214))
    for (x, y), rgb, label in ((DECLINE, (232, 64, 60), "拒绝"), (ACCEPT, (60, 196, 96), "接听")):
        c.drawCircle(x, y, 50, skia.Paint(AntiAlias=True, Color=skia.Color(*rgb)))
        handset = skia.Paint(
            AntiAlias=True,
            Style=skia.Paint.kStroke_Style,
            StrokeWidth=9,
            StrokeCap=skia.Paint.kRound_Cap,
            Color=skia.ColorWHITE,
        )
        c.save()
        c.translate(x, y)
        c.rotate(135 if label == "拒绝" else 0)
        c.drawArc(skia.Rect.MakeLTRB(-20, -20, 20, 20), 200, 140, False, handset)
        c.restore()
        _text(c, label, x, y + 92, 24, (190, 196, 214))


def _hand_at(t: float) -> tuple:
    """Where the fingertip is (study px), which drawing, how high above the desk (0..1)."""
    rest, over, press = (1530.0, 700.0), (1032.0, 676.0), (1004.0, 697.0)
    if t < T_LEAVE:
        return rest, 0, 0.0
    if t < T_OVER:
        u = ease(seg(t, T_LEAVE, T_OVER))
        x = rest[0] + (over[0] - rest[0]) * u
        y = rest[1] + (over[1] - rest[1]) * u - 40 * math.sin(math.pi * u)
        return (x, y), 0 if u < 0.45 else 1, math.sin(math.pi * u) * 0.6 + 0.4 * u
    if t < T_PRESS:  # it waits over the button
        w = math.sin((t - T_OVER) * 9.0) * 3.0
        return (over[0] + w, over[1]), 1, 1.0
    if t < T_BACK:
        u = ease(seg(t, T_PRESS - 0.08, T_PRESS))
        return (over[0] + (press[0] - over[0]) * u, over[1] + (press[1] - over[1]) * u), 2, 1 - u
    u = ease(seg(t, T_BACK, T_BACK + 0.55))
    x = press[0] + (rest[0] + 260.0 - press[0]) * u  # back past the mouse, out of the picture
    return (x, press[1] + (rest[1] - press[1]) * u), 1, 0.3 + 0.4 * math.sin(math.pi * u)


@cache
def _hand() -> dabs.Strip:
    """His hand, painted without its heavy drawn outline (a line a fiftieth of its height)."""
    return dabs.Strip("hand_tap", soft=0.02, up=2)


@cache
def _tips() -> tuple:
    """Where the fingertip is in each painted drawing of the hand (its leftmost point), in px of
    the painted pose."""
    out = []
    for img in _hand().poses[3]:
        a = np.asarray(img.toarray())[..., 3] > 128
        x = int(np.flatnonzero(a.any(axis=0))[0]) + 3
        out.append((float(x), float(np.flatnonzero(a[:, x]).mean())))
    return tuple(out)


def _call(c, t, shot):
    ringing = t < T_PRESS + 0.06
    on = ringing and ((t - BEAT0) % BEAT) < 0.30
    dx = ((2.5 if int(t * 30) % 2 else -2.5) * F) if on else 0.0
    if on:  # the telephone's own patch, laid again a little to one side
        img = canvas_image(shot.state(t)[1])
        c.save()
        c.translate(dx, 0)
        c.clipPath(_poly(PHONE), skia.ClipOp.kIntersect, True)
        c.drawImage(img, -dx, 0, CUBIC)
        c.restore()
    light = 1.0 if ringing else max(0.0, 1.0 - (t - T_PRESS - 0.06) / 0.18)
    if light > 0:
        c.save()
        c.translate(dx, 0)
        c.clipPath(_poly(SCREEN_QUAD), skia.ClipOp.kIntersect, True)
        c.concat(_quad_matrix())
        c.saveLayerAlpha(None, int(255 * light))
        _call_screen(c, t)
        c.restore()
        c.restore()
        glow(c, *_f(1010, 515), 520, (0.75, 0.82, 1.0), 0.16 * light)
    (fx, fy), i, lift = _hand_at(t)
    st = _hand()
    s = HAND_K * F / st.up * (1 + 0.04 * lift)  # canvas px to a px of the painted pose
    tip = _tips()[i]
    sh = skia.Paint(AntiAlias=True, Alphaf=0.30,
                    ColorFilter=skia.ColorFilters.Blend(skia.ColorBLACK, skia.BlendMode.kSrcIn),
                    ImageFilter=skia.ImageFilters.Blur(14.0, 14.0))  # fmt: skip
    for shadow in (True, False):
        ox, oy = ((-26 - 30 * lift) * F, (24 + 34 * lift) * F) if shadow else (0.0, 0.0)
        c.save()
        c.translate(fx * F - tip[0] * s + ox, fy * F - tip[1] * s + oy)
        c.scale(s, s)
        c.drawImage(st.poses[3][i], 0, 0, CUBIC, sh if shadow else skia.Paint(AntiAlias=True))
        c.restore()


def _call_ready() -> None:
    _tips()
    _caller()


# ---- 171.97: the lake (LRC 39) ----------------------------------------------------------------
# The girl leans her head onto his shoulder: ONE drawing of the two of them (bg_a, codex's, over
# our mannequins), of which her upper body turns and sinks a little about her hips, her head turns
# about her neck, and at the end his head bends toward hers (dabs.Rig): slowly, evenly, every
# frame. (Drawn by codex in steps the lean jumped; its in-betweens did not lie between.) Then they
# only breathe. The camera keeps their heads in the frame (the first cut's framing cut them).
BENCH = (1090.8, 573.5, 1.30)  # where the two of them sit on the lake's study, and their size
WATER_TOP = 702.0  # where the water begins under them (their reflection hangs from it)
REFLECT = 0.62  # how long their reflection is, as a part of their height (the study's own)
T_LEAN = 172.194  # her head comes to rest on his shoulder on the bar line at 174.19
LEAN = (  # her upper body, about her hips; her head, about her neck; his head (bg_a's own px)
    ([(108, 113), (198, 108), (200, 242), (108, 242)], (152.0, 252.0), None),
    ([(108, 28), (188, 28), (192, 116), (150, 120), (108, 116)], (150.0, 116.0), 0),
    ([(22, 0), (114, 0), (114, 100), (95, 108), (55, 108), (22, 100)], (72.0, 106.0), None),
)


@cache
def _couple() -> dabs.Rig:
    return dabs.Rig("bg_a", 0, LEAN, up=2, fine=True)


def _lean(t: float) -> list:
    body = ease(seg(t, T_LEAN, T_LEAN + 1.9))
    head = ease(seg(t, T_LEAN + 0.25, T_LEAN + 2.0))
    his = ease(seg(t, T_LEAN + 1.2, T_LEAN + 2.2))
    rest = ease(seg(t, T_LEAN + 2.0, T_LEAN + 2.6))  # then they breathe
    b = 0.6 * rest * math.sin(2 * math.pi * (t - T_LEAN) / 3.1)
    return [(-7.0 * body + 0.4 * b, 0.0, 14.0 * body), -20.0 * head + b, 5.0 * his - 0.5 * b]


def _lake(c, t, shot):
    x, y, k = BENCH
    rig, turns = _couple(), _lean(t)
    c.save()  # their reflection, upside down from the water's edge, shorter, darker, swaying
    c.clipRect(skia.Rect.MakeLTRB(0, WATER_TOP * F, WIDE, TALL))
    c.translate((x + 3.0 * math.sin(t * 2.1)) * F, WATER_TOP * F)
    c.scale(1.0, -REFLECT)
    rig.draw(c, 0, 0, k * F, turns, alpha=0.42, tint=(0.50, 0.55, 0.80))
    c.restore()
    glints(c, t, shot, bright(0.62, 1.0), n=520, bright_=0.50, gain=0.9)
    rig.draw(c, x * F, y * F, k * F, turns)
    glow(c, *_f(655, 70), 330, (1.0, 0.80, 0.50), 0.14 + 0.02 * math.sin(t * 1.3))
    air.motes(c, t, (0.0, 0.05 * TALL, WIDE, 0.5 * TALL), 14, col=(1.0, 0.9, 0.5), seed=3,
              size=5.0, alpha=0.7)  # fmt: skip


# ---- 175.85: the water -------------------------------------------------------------------------
# From the two of them on the bench the camera goes slowly down to their reflection in the lake,
# and in the water, beside them, is the boy he was in his straw hat, glowing a little (there and
# nowhere on the bank). The owner's favourite, kept as the second cut had it (a third cut that
# painted the boy in and closed in on him was a strange camera to the owner), and held longer,
# on the music (2026-12-05): it comes in on the hit at 175.85 and stays to the end of the verse,
# in place of the chalk drawing; his light swells on each hit; from the first word of LRC 40 the
# first drops of the rain fall on the water, one on each accent and more between, and the next
# shot is the rain.
T_WATER = 175.85
HITS = (175.85, 177.24, 178.07, 179.98, 180.30)  # the strongest hits (timeline.json onsets)
DROPS = (  # (when it lands, where on the study, how big): the first on the line, then on accents
    (178.07, 1470.0, 730.0, 1.4), (179.47, 820.0, 880.0, 1.2), (179.98, 1500.0, 960.0, 1.3),
    (180.30, 600.0, 990.0, 1.1),
)  # fmt: skip


def _drop(c, when: float, x: float, y: float, size: float, t: float) -> None:
    """A drop that lands on the lake at when: two flat rings that open and fade, one after the
    other, catching the lamplight."""
    near = 0.6 + 0.6 * (y - 480.0) / 600.0
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap)
    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 1.3 * F))
    for late, part in ((0.0, 1.0), (0.16, 0.62)):
        life = (t - when - late) / 1.4
        if not 0.0 <= life < 1.0:
            continue
        r = 120.0 * size * part * near * (0.1 + 0.9 * life) * F
        # the crests catch the lamplight in short strokes, not a drawn line
        p.setPathEffect(
            skia.DashPathEffect.Make([0.42 * r, 0.2 * r], 37.0 * hash01(int(when * 100), 7))
        )
        p.setStrokeWidth(5.0 * near * (1.0 - life) * F)
        p.setColor(skia.Color4f(0.98, 0.86, 0.62, 0.7 * (1.0 - life) ** 1.3))
        c.drawOval(skia.Rect.MakeLTRB(x * F - r, y * F - 0.3 * r, x * F + r, y * F + 0.3 * r), p)


def _water(c, t, shot):
    glints(c, t, shot, bright(0.30, 1.0), n=620, bright_=0.50, gain=0.9)
    swell = sum(math.exp(-(t - h) / 0.45) for h in HITS if t >= h)
    glow(c, *at(0.665, 0.60), 210, (1.0, 0.85, 0.5),
         0.16 + 0.08 * math.sin((t - T_WATER) * 2.6) + 0.10 * min(swell, 1.5))  # fmt: skip
    for when, x, y, size in DROPS:
        _drop(c, when, x, y, size, t)
    rain = seg(t, 178.07, 180.86)  # and more between them, coming on
    for n in range(int(26 * rain * rain)):
        when = 178.2 + (180.86 - 178.2) * hash01(n, 91) ** 0.7
        _drop(c, when, 80 + 1760 * hash01(n, 92), 500 + 560 * hash01(n, 93), 0.55, t)


SHOTS = [
    Tab(
        T_GAME,
        "game",
        ("game_lol", (T_WIN, "game_lol_win2", 0.2)),
        cam=((0.5, 0.5, 1.0), (0.5, 0.5, 0.92)),
        over=_game,
        also=_game_ready,
        flat=True,
    ),
    Tab(
        T_CALL,
        "call",
        ("desk_phone_bg",),
        cam=((0.5, 0.5, 1.0), (0.52, 0.52, 0.86)),
        over=_call,
        also=_call_ready,
        flat=True,  # seen from above: what lies on the desk is one piece with it
    ),
    Tab(
        T_LAKE,
        "lake",
        ("lake_bg",),
        cam=((0.5, 0.415, 1.0), (0.52, 0.415, 0.96)),
        over=_lake,
        also=_couple,
        strokes=True,
        flat=True,
    ),
    Tab(
        T_WATER,
        "water",
        ("cam_h_b",),
        cam=((0.5, 0.46, 1.0), (0.56, 0.56, 0.84)),
        sweep=(0.05, 1.0),
        over=_water,
        strokes=True,
        flat=True,
    ),
]
