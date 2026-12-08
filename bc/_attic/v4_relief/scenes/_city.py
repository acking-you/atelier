"""Sets, people and helpers of the job fair and the city (p5_jobs: P29 to P31, p6_city: P36 to
P39; bc/STORY_v4.md, "Low cortisol in hard places").

These are the film's hard places, painted like every other page: small figures in large, softly
lit rooms, still or slow cameras, rows and repetition instead of distress. Every set is a relief
sprite keyed by everything it depends on; only people and the things in their hands are lit live.
"""

from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import skia

from bc.kit import build, nature, props, room
from bc.kit.cast import crowd_look, him
from bc.kit.core import ease, hexc, lerp, mix, rnd, shade, sk
from bc.kit.light import LIGHTS
from bc.kit.paint import SCREEN, fill, glow, lin
from bc.kit.relief import Relief

# ---------------------------------------------------------------------------------------------
# small tools
# ---------------------------------------------------------------------------------------------


def kv(t: float, keys):
    """A value eased through keyframes [(t, v), ...] (v a number or a tuple), held outside."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t < t1:
            w = ease((t - t0) / (t1 - t0))
            if isinstance(a, tuple):
                return tuple(x + (y - x) * w for x, y in zip(a, b))
            return a + (b - a) * w
    return keys[-1][1]


def wrap(x: float, lo: float, hi: float) -> float:
    return lo + (x - lo) % (hi - lo)


def bumpy(t: float, a: float, b: float) -> float:
    """0 at a, 1 halfway, 0 at b: a nod, a tap (smooth)."""
    if t <= a or t >= b:
        return 0.0
    return math.sin(math.pi * (t - a) / (b - a)) ** 2


# ---------------------------------------------------------------------------------------------
# lights
# ---------------------------------------------------------------------------------------------
# The hall, the corridor and the interview room: warm indoor daylight from high windows on the
# left, a little flat (the story's colour script for P29 to P31).
HALL = LIGHTS["june"].but(
    sky=(hexc("#8DB8DE"), hexc("#BFD8EA"), hexc("#EFE6D2"), hexc("#FFE9C4")),
    dir=(-0.62, -0.55, 0.56),
    key=(1.12, 0.98, 0.78),
    amb=(0.5, 0.45, 0.46),
    bounce=(0.46, 0.36, 0.28),
    rim=(0.9, 0.68, 0.4),
    rim_dir=(-0.9, -0.4),
    haze=hexc("#D9BD98"),
    warm=0.03,
    sat=1.06,
    contrast=1.04,
    bloom=0.5,
    vignette=0.45,
)
CORRIDOR = HALL.but(
    key=(1.12, 1.02, 0.86), amb=(0.56, 0.53, 0.55), haze=hexc("#E2D3BE"), warm=0.02, sat=1.0
)
IROOM = HALL.but(
    dir=(-0.5, -0.6, 0.62), key=(1.14, 1.0, 0.82), amb=(0.54, 0.5, 0.52), warm=0.02, sat=1.0
)

# ---------------------------------------------------------------------------------------------
# people
# ---------------------------------------------------------------------------------------------
WHITE_SHIRT = hexc("#EFEDE6")
DARK_TOPS = ("#2E3440", "#343A48", "#2B2F38", "#3B3F4C", "#30364A", "#3A3A42")
DARK_BOTS = ("#2A2E38", "#2E323C", "#292C34", "#33363F")

# He at twenty-two in a suit a size too large: the same face, a dark jacket over a white shirt.
SUIT = replace(
    him(20),
    name="suit",
    top=hexc("#2F3644"),
    bottom=hexc("#2B303B"),
    shoes=hexc("#2A2626"),
    open_top=WHITE_SHIRT,
    hood=False,
    bulk=1.1,
)


def suited(i: int) -> object:
    """One of the many young people in dark suits."""
    return crowd_look(1000 + i, tops=DARK_TOPS, bottoms=DARK_BOTS, open_top=WHITE_SHIRT)


def staff(i: int, top="#B5764E") -> object:
    """A recruiter or an interviewer: quiet, kind, a little tired."""
    return replace(
        crowd_look(2000 + i, tops=(top,), bottoms=("#4A4D55", "#3F4652")), name=f"staff{i}"
    )


# ---------------------------------------------------------------------------------------------
# things in hands
# ---------------------------------------------------------------------------------------------
def sheet(
    R: Relief,
    x: float,
    y: float,
    s: float = 30.0,
    rot: float = 0.0,
    z: float = props.ZP + 2,
    seed: int = 0,
) -> None:
    """A CV: a sheet with a small square (the photo) and ruled marks, never letters."""
    props.paper(R, x, y, s, rot, z=z, marks=5, seed=seed)
    c, s_ = math.cos(rot), math.sin(rot)
    px, py = x + (s * 0.18) * c - (-s * 0.3) * s_, y + (s * 0.18) * s_ + (-s * 0.3) * c
    R.c.drawRect(
        skia.Rect.MakeXYWH(px - s * 0.08, py - s * 0.09, s * 0.16, s * 0.18),
        skia.Paint(AntiAlias=True, Color=sk(hexc("#9FB4C8"), 0.9)),
    )


def open_folder(
    R: Relief,
    x: float,
    y: float,
    s: float = 40.0,
    k: float = 1.0,
    col="#3F5F8E",
    z: float = props.ZP + 4,
    seed: int = 3,
) -> None:
    """A folder held open in front of the chest (k 0 shut ... 1 open), the stack of sheets in it
    still thick: its spine at (x, y), s tall."""
    col = hexc(col)
    w = s * 0.7
    with R.part(z):
        # the back cover, and the thick stack lying on it
        R.box(
            x,
            y - s * 0.5,
            x + w * (0.3 + 0.7 * k),
            y + s * 0.5,
            shade(col, -0.05),
            bevel=1.2,
            lift=0.8,
        )
        R.box(
            x + w * 0.06,
            y - s * 0.44,
            x + w * (0.3 + 0.62 * k),
            y + s * 0.44,
            (0.96, 0.95, 0.91),
            bevel=1.6,
            lift=2.6,
        )
    for i in range(6):
        yy = y - s * 0.3 + s * 0.6 * (i + 0.5) / 6
        R.c.drawLine(
            x + w * 0.16,
            yy,
            x + w * (0.2 + 0.52 * k * (0.5 + 0.5 * rnd(seed, i))),
            yy,
            skia.Paint(
                AntiAlias=True,
                Color=sk((0.36, 0.4, 0.48), 0.5 * k),
                StrokeWidth=max(0.6, s * 0.025),
            ),
        )
    with R.part(z + 3.0):
        # the front cover swung open to the left
        fw = w * (1.0 - 0.75 * k)
        R.box(x - fw * k, y - s * 0.5, x + fw * (1.0 - k), y + s * 0.5, col, bevel=1.2, lift=1.2)


# ---------------------------------------------------------------------------------------------
# the job-fair hall (P29)
# ---------------------------------------------------------------------------------------------
HALL_WALL_X0, HALL_WALL_X1 = -400.0, 2500.0
HALL_WINDOWS = [
    (x, 70.0, x + 170.0, 430.0) for x in (-200.0, 170.0, 540.0, 910.0, 1280.0, 1650.0, 2020.0)
]
BANNERS = ("#3F7F86", "#C2643E", "#D9A441", "#7E9A6A", "#9A5A6E", "#4E6E9E")


def hall_wall(F, L):
    """The hall's far wall (layer 0.85): plaster between tall windows, banners, the steel roof
    trusses with their lamps. Anchor: world (0, 0); the windows are left open."""
    w0, w1 = HALL_WALL_X0, HALL_WALL_X1

    def bld(R: Relief):
        wall = hexc("#D9B88C")
        with R.part(0.0):
            R.box(w0, -260, w1, 760, wall, bevel=0.0)
        build.wall_texture(R, w0, 0, w1, 760, wall, 11, stains=0.5)
        wood = hexc("#8E5E3C")
        with R.part(2.0):
            R.box(w0, 548, w1, 760, wood, bevel=0.0, lift=1.0)
        for x in np.arange(w0, w1, 96.0):
            R.line([(x, 556), (x, 760)], 2.0, dz=-1.0)
        with R.part(3.0):
            R.box(w0, 540, w1, 556, shade(wood, 0.08), bevel=3.0)
        with R.part(4.0):
            for l, t, r, b in HALL_WINDOWS:
                # a pilaster between the windows and a lintel over each
                R.box(r + 40, -60, r + 92, 760, shade(wall, 0.04), bevel=5.0)
                R.box(l - 20, t - 34, r + 20, t - 12, shade(wall, 0.05), bevel=4.0)
        pe = skia.Paint(Color=skia.ColorTRANSPARENT)
        pe.setBlendMode(skia.BlendMode.kClear)
        for l, t, r, b in HALL_WINDOWS:
            R.c.drawRect(skia.Rect.MakeLTRB(l, t, r, b), pe)
            room.window_frame(R, l, t, r, b, "#E9E0CC", bars=(3, 4), z=6.0)
        # the roof: a dark band and a steel truss along it
        steel = hexc("#5E544C")
        with R.part(10.0):
            R.box(w0, -260, w1, -40, shade(wall, -0.32), bevel=0.0)
        with R.part(16.0):
            R.limb([(w0, -30), (w1, -30)], [7.0, 7.0], steel)
            R.limb([(w0, 34), (w1, 34)], [5.0, 5.0], steel)
            x = w0
            k = 0
            while x < w1:
                R.limb(
                    [(x, -30), (x + 120, 34)] if k % 2 == 0 else [(x, 34), (x + 120, -30)],
                    [3.2, 3.2],
                    steel,
                )
                x += 120.0
                k += 1
        # banners between the windows: plain cloth with an abstract mark
        for i, (l, t, r, b) in enumerate(HALL_WINDOWS):
            bx = r + 66
            col = hexc(BANNERS[i % len(BANNERS)])
            with R.part(20.0):
                R.limb([(bx - 34, 40), (bx + 34, 40)], [2.0, 2.0], steel)
                P = [(bx - 30, 44), (bx + 30, 44), (bx + 30, 250), (bx, 268), (bx - 30, 250)]
                R.slab(P, col, bevel=3.0, lift=1.0)
            R.c.drawCircle(bx, 104, 15, skia.Paint(AntiAlias=True, Color=sk(shade(col, 0.32), 0.9)))
            for j in range(3):
                R.c.drawRect(
                    skia.Rect.MakeLTRB(bx - 18, 140 + j * 18, bx + 18 - 10 * (j % 2), 146 + j * 18),
                    skia.Paint(AntiAlias=True, Color=sk(shade(col, 0.28), 0.8)),
                )
        # pendant lamps under the truss
        for i in range(-2, 22):
            lx = 60.0 + i * 120.0 + 60.0
            if not (w0 < lx < w1) or i % 2:
                continue
            with R.part(22.0):
                R.limb([(lx, 34), (lx, 96)], [1.2, 1.2], steel)
                R.ball(lx, 104, 17, 10, hexc("#3E4A44"), rz=8.0)
            R.e.drawOval(
                skia.Rect.MakeLTRB(lx - 9, 108, lx + 9, 116),
                skia.Paint(AntiAlias=True, Color=sk(hexc("#FFE2A8"), 0.95)),
            )

    return F.relief(
        ("hallwall", 2), w1 - w0, 1020, bld, L, ox=-w0, oy=260, paint=0.9, ao=0.6, shadow=0.6
    )


def hall_through(F, L, t: float) -> None:
    """What the hall's windows show: a bright sky and the crowns of trees in the sun."""
    for i, (l, t0, r, b) in enumerate(HALL_WINDOWS):
        with room.through(F, l, t0, r, b):
            P = np.array([[l, t0], [r, t0], [r, b], [l, b]], dtype=float)

            lin(F.c, P, (l, t0), (l, b), [L.sky[0], L.sky[1], L.sky[3]], [0.0, 0.55, 1.0])
            F.blit(
                nature.tree(F, "round", 260.0, 70 + i, L.but(key=(1.3, 1.2, 0.95)), fog=0.35),
                l + 60 + 50 * rnd(i, 3),
                b + 120,
                skew=nature.sway(t, 70 + i, 0.004),
            )
            glow(F.c, l + 30, t0 + 40, 220, (1.0, 0.96, 0.84), 0.35, SCREEN)


def hall_shafts(F) -> None:
    """Shafts of the afternoon through the dust of the hall, from each window down toward us."""

    for i, (l, t, r, b) in enumerate(HALL_WINDOWS):
        P = np.array([[l + 10, t + 40], [r, t + 20], [r + 330, 900], [l + 150, 900]])
        lin(
            F.c,
            P,
            (l, t),
            (l + 200, 900),
            [(1.0, 0.9, 0.7), (1.0, 0.86, 0.62)],
            None,
            a=[0.16, 0.0],
            blur=18.0,
            blend=SCREEN,
        )


def hall_floor(F, L):
    """The hall's floor of honey-coloured planks, polished (layer 1): world y 600 down to 1120."""
    x0, x1, y0, y1 = -400.0, 2500.0, 600.0, 1120.0

    def bld(R: Relief):
        sh = skia.GradientShader.MakeLinear(
            [skia.Point(0, y0), skia.Point(0, y1)],
            [sk(hexc("#C79A68")), sk(hexc("#B5834F")), sk(hexc("#8E6038"))],
            [0.0, 0.45, 1.0],
        )
        R.c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), skia.Paint(Shader=sh))
        R.ramp(0.9, y0)
        n = 22
        for k in range(1, n):
            ya = y0 + (y1 - y0) * ((k - 1) / n) ** 1.5
            yy = y0 + (y1 - y0) * (k / n) ** 1.5
            R.line([(x0, yy), (x1, yy)], 1.0 + k * 0.06, dz=-0.6)
            # the planks' butt joints, staggered, and a little colour in each board
            ln = 300.0 + 160.0 * rnd(7, k)
            for j, xb in enumerate(np.arange(x0 - ln * rnd(8, k), x1, ln)):
                R.line([(xb, ya), (xb, yy)], 1.0, dz=-0.5)
                p = skia.Paint(
                    AntiAlias=True,
                    Color=sk(hexc("#E0B47E") if (j + k) % 3 else hexc("#7A4E2E"), 0.12),
                )
                R.c.drawRect(skia.Rect.MakeLTRB(xb + 2, ya + 1, xb + ln - 2, yy - 1), p)
        for i in range(40):
            # worn, warmer patches where people walk
            cx = x0 + (x1 - x0) * rnd(5, i)
            cy = y0 + 60 + (y1 - y0 - 60) * rnd(6, i)
            p = skia.Paint(AntiAlias=True, Color=sk(hexc("#F0CF9A"), 0.1))
            p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 30.0))
            R.c.drawOval(skia.Rect.MakeXYWH(cx - 120, cy - 18, 240, 36), p)

    return F.relief(
        ("hallfloor", 1), x1 - x0, y1 - y0, bld, L, ox=-x0, oy=-y0, paint=0.8, ao=0.3, shadow=0.3
    )


def _marks(R: Relief, cx: float, cy: float, w: float, h: float, col, seed: int) -> None:
    """Abstract marks on a board: a round emblem and a few bars, never letters."""
    cc = shade(col, 0.4)
    R.c.drawCircle(cx - w * 0.3, cy, h * 0.28, skia.Paint(AntiAlias=True, Color=sk(cc, 0.95)))
    R.c.drawCircle(cx - w * 0.3, cy, h * 0.14, skia.Paint(AntiAlias=True, Color=sk(col, 0.9)))
    for j in range(2):
        ln = w * (0.45 - 0.15 * j) * (0.7 + 0.3 * rnd(seed, j))
        R.c.drawRoundRect(
            skia.Rect.MakeLTRB(
                cx - w * 0.1,
                cy - h * 0.2 + j * h * 0.32,
                cx - w * 0.1 + ln,
                cy - h * 0.06 + j * h * 0.32,
            ),
            2,
            2,
            skia.Paint(AntiAlias=True, Color=sk(cc, 0.85)),
        )


def booth_back(F, L, s: float, seed: int, col, fog: float = 0.0):
    """A booth's back: a board on two posts under a blank header, a roll-up banner, a plant.
    Anchor: the middle of its foot; s its scale (1 near, smaller far)."""
    col = hexc(col)

    def bld(R: Relief):
        with R.part(2.0):
            for x in (-160, 160):
                R.limb([(x, 0), (x, -330)], [4.0, 4.0], hexc("#7A746C"))
        with R.part(5.0):
            R.box(-170, -300, 170, -86, col, bevel=4.0, rad=3.0)
            R.box(-176, -340, 176, -298, hexc("#F1E9DA"), bevel=4.0, rad=3.0)
        _marks(R, 0, -319, 300, 30, col, seed)
        # a picture on the board: soft blocks of colour (a photograph of nobody in particular)
        for j in range(3):
            R.c.drawRoundRect(
                skia.Rect.MakeLTRB(-130 + j * 92, -260, -60 + j * 92, -190),
                4,
                4,
                skia.Paint(AntiAlias=True, Color=sk(shade(col, 0.18 + 0.1 * j), 0.9)),
            )
        for j in range(3):
            R.c.drawRect(
                skia.Rect.MakeLTRB(
                    -130, -170 + j * 20, -130 + 180 + 60 * rnd(seed, 9 + j), -162 + j * 20
                ),
                skia.Paint(AntiAlias=True, Color=sk(shade(col, 0.3), 0.75)),
            )
        # the roll-up banner at its side
        bc_ = hexc(BANNERS[(seed + 2) % len(BANNERS)])
        with R.part(9.0):
            R.box(186, -250, 244, -6, bc_, bevel=3.0, rad=2.0)
            R.box(180, -8, 250, 0, hexc("#8A8680"), bevel=2.0, rad=2.0)
        R.c.drawCircle(215, -214, 16, skia.Paint(AntiAlias=True, Color=sk(shade(bc_, 0.4), 0.9)))
        for j in range(4):
            R.c.drawRect(
                skia.Rect.MakeLTRB(196, -170 + j * 26, 234 - 12 * (j % 2), -162 + j * 26),
                skia.Paint(AntiAlias=True, Color=sk(shade(bc_, 0.35), 0.8)),
            )

    spr = F.relief(
        ("booth_b", round(s, 3), seed, col, round(fog, 2)),
        540 * s,
        380 * s,
        lambda R: _scaled(R, s, bld),
        L,
        ox=230 * s,
        oy=360 * s,
        paint=0.7 * s + 0.2,
        fog=fog,
    )
    return spr


def booth_front(
    F,
    L,
    s: float,
    seed: int,
    cloth="#EFE7D6",
    band="#3F7F86",
    fog: float = 0.0,
    leaflets: bool = True,
):
    """A booth's counter: a table with a cloth to the floor, leaflets on it. Anchor: the middle
    of its foot."""
    cl, bd = hexc(cloth), hexc(band)

    def bld(R: Relief):
        with R.part(6.0):
            R.box(-124, -98, 124, 0, cl, bevel=5.0, rad=3.0)
            R.box(-126, -104, 126, -92, shade(cl, 0.03), bevel=3.0, rad=2.0)
        R.c.drawRect(
            skia.Rect.MakeLTRB(-124, -70, 124, -56), skia.Paint(AntiAlias=True, Color=sk(bd, 0.9))
        )
        for j in range(5):
            R.line([(-110 + j * 52, -90), (-104 + j * 50, -4)], 6.0, dz=-1.2, blur=3.0)
        if leaflets:
            props.books(R, 30, -104, 50, 10, seed, n=3, z=10.0)
            with R.part(10.0):
                R.box(-20, -110, 18, -104, hexc("#F4F0E8"), bevel=1.0)
                R.box(84, -116, 108, -104, hexc("#D9D2C2"), bevel=1.5)

    return F.relief(
        ("booth_f", round(s, 3), seed, cl, bd, round(fog, 2), leaflets),
        280 * s,
        150 * s,
        lambda R: _scaled(R, s, bld),
        L,
        ox=140 * s,
        oy=135 * s,
        paint=0.6 * s + 0.2,
        fog=fog,
    )


def _scaled(R: Relief, s: float, bld) -> None:
    """Paint bld at scale s into R (the relief's heights scale with it)."""
    if abs(s - 1.0) < 1e-6:
        bld(R)
        return
    # the same pixels at a finer world unit: copy colours, heights and light across one to one
    sub = Relief(R.w / s, R.h / s, R.dev * s, R.ox / s, R.oy / s)
    bld(sub)
    for src, dst in ((sub._col, R.c), (sub._emi, R.e if sub._emi is not None else None)):
        if src is None or dst is None:
            continue
        dst.save()
        dst.resetMatrix()
        dst.drawImage(src.makeImageSnapshot(), 0, 0)
        dst.restore()
    Hs = sub.H if sub.D is None else sub.H + sub.D
    h, w = min(R.H.shape[0], Hs.shape[0]), min(R.H.shape[1], Hs.shape[1])
    R.H[:h, :w] = Hs[:h, :w] * s


def cv_pile(F, L, n: int = 9):
    """The tall pile of CVs on the counter: bundles of sheets a little askew. Anchor: its foot."""

    def bld(R: Relief):
        y = 0.0
        for i in range(n):
            th = 6.0 + 4.0 * rnd(31, i)
            dx = 4.0 * (rnd(32, i) - 0.5)
            with R.part(4.0 + i * 0.3):
                R.box(-26 + dx, y - th, 26 + dx, y, (0.95, 0.94, 0.9), bevel=1.2, lift=0.5)
            for j in range(int(th / 2.2)):
                R.line([(-25 + dx, y - j * 2.2 - 1), (25 + dx, y - j * 2.2 - 1)], 0.6, dz=-0.4)
            y -= th

    return F.relief(("cvpile", n), 80, 120, bld, L, ox=40, oy=110, paint=0.3)


# ---------------------------------------------------------------------------------------------
# the corridor (P30) and the interview room (P31)
# ---------------------------------------------------------------------------------------------
CORR_WINDOWS = [
    (150.0, 150.0, 430.0, 420.0),
    (640.0, 150.0, 920.0, 420.0),
    (1130.0, 150.0, 1410.0, 420.0),
]
CORR_FLOOR_Y = 852.0


def corridor(F, L):
    """The corridor outside the interview door: a long wall with high windows over a sage dado, a
    polished floor. Anchor: its top left at world (0, 0)."""
    return room.shell(
        F,
        "corridor",
        2000,
        1080,
        L,
        wall="#E2CCA8",
        floor="#9A8670",
        floor_h=1080 - CORR_FLOOR_Y,
        wainscot="#9FB29A",
        holes=CORR_WINDOWS,
        bars=(2, 3),
        frame="#EFE8DA",
        seed=5,
    )


def street_through(F, L, rect, seed: int = 0, t: float = 0.0) -> None:
    """What a window of the corridor or the room shows: the afternoon sky, the building across
    the street, a tree."""

    l, t0, r, b = rect
    with room.through(F, l, t0, r, b):
        P = np.array([[l, t0], [r, t0], [r, b], [l, b]], dtype=float)
        lin(F.c, P, (l, t0), (l, b), [L.sky[0], L.sky[2], L.sky[3]], [0.0, 0.6, 1.0])
        F.blit(
            build.block(
                F,
                520,
                300,
                L.but(key=(1.3, 1.1, 0.8)),
                floors=4,
                bays=5,
                seed=seed + 3,
                wall="#E2C49A",
                fog=0.35,
                door=None,
            ),
            l + (r - l) * 0.5 + 60 * (rnd(seed, 1) - 0.5),
            b + 150,
        )
        F.blit(
            nature.tree(F, "round", 240.0, 90 + seed, L.but(key=(1.3, 1.2, 0.9)), fog=0.2),
            l + (r - l) * (0.2 + 0.6 * rnd(seed, 2)),
            b + 110,
            skew=nature.sway(t, 90 + seed, 0.005),
        )
        glow(F.c, l + 20, t0 + 30, 200, (1.0, 0.95, 0.82), 0.3, SCREEN)


def notice_board(F, L, w: float = 300.0, h: float = 150.0, seed: int = 0):
    """A cork board with pinned papers (marks, never words). Anchor: the middle of its foot."""

    def bld(R: Relief):
        with R.part(2.0):
            R.box(-w / 2 - 8, -h - 8, w / 2 + 8, 8, hexc("#8E6A48"), bevel=3.0)
        with R.part(0.0):
            R.box(-w / 2, -h, w / 2, 0, hexc("#B98A5A"), bevel=0.0)
        for i in range(7):
            pw, ph = 46 + 30 * rnd(seed, i), 56 + 30 * rnd(seed, 10 + i)
            px = -w / 2 + 16 + (w - 40 - pw) * rnd(seed, 20 + i)
            py = -h + 12 + (h - 24 - ph) * rnd(seed, 30 + i)
            col = ((0.97, 0.96, 0.92), hexc("#F2E2A0"), hexc("#CFE0EA"), hexc("#F4D2C4"))[i % 4]
            props.paper(
                R,
                px + pw / 2,
                py + ph / 2,
                ph,
                0.08 * (rnd(seed, 40 + i) - 0.5),
                z=4.0 + i * 0.3,
                marks=4,
                seed=seed + i,
                col=col,
            )
            R.ball(
                px + pw / 2, py + 5, 3.2, col=hexc(("#C8553D", "#3F6E8E", "#D9A441")[i % 3]), rz=3.0
            )

    return F.relief(
        ("noticeboard", round(w), round(h), seed),
        w + 30,
        h + 30,
        bld,
        L,
        ox=w / 2 + 15,
        oy=h + 15,
        paint=0.4,
    )


def water_cooler(F, L):
    def bld(R: Relief):
        with R.part(4.0):
            R.box(-24, -110, 24, 0, hexc("#E8E4DA"), bevel=5.0, rad=4.0)
            R.box(-14, -86, 14, -78, hexc("#4A5466"), bevel=1.5)
        with R.part(10.0):
            R.ball(0, -146, 22, 36, hexc("#9CC4DE"), rz=18.0)

    return F.relief(("cooler",), 80, 200, bld, L, ox=40, oy=190, paint=0.4)


def potted(F, L, s: float = 1.0, seed: int = 0, leaf="#4E7A48"):
    """A pot plant on the floor: a clay pot and a fan of broad leaves. Anchor: the pot's foot."""

    def bld(R: Relief):
        with R.part(4.0):
            R.slab(
                [(-30 * s, -62 * s), (30 * s, -62 * s), (22 * s, 0), (-22 * s, 0)],
                hexc("#B0683E"),
                bevel=8 * s,
            )
            R.box(-33 * s, -70 * s, 33 * s, -60 * s, hexc("#C07848"), bevel=4 * s)
        lf = hexc(leaf)
        for i in range(11):
            a = -math.pi / 2 + 1.5 * (i / 10.0 - 0.5) + 0.2 * (rnd(seed, i) - 0.5)
            ln = (90 + 70 * rnd(seed, 20 + i)) * s
            ex, ey = math.cos(a) * ln, -66 * s + math.sin(a) * ln
            with R.part(8.0 + i):
                R.limb(
                    [(0, -66 * s), (ex * 0.5, -66 * s + (ey + 66 * s) * 0.55 - 10 * s), (ex, ey)],
                    [3 * s, 13 * s, 3 * s],
                    shade(lf, 0.08 * (rnd(seed, 40 + i) - 0.5)),
                    k=0.4,
                )

    return F.relief(
        ("potted", round(s, 2), seed, leaf),
        300 * s,
        260 * s,
        bld,
        L,
        ox=150 * s,
        oy=240 * s,
        paint=0.6,
    )


def blinds(F, L, w: float, h: float, down: float = 0.45, col="#EDE4D0"):
    """Slatted blinds half down a window w x h. Anchor: the window's top left."""

    def bld(R: Relief):
        n = int(h * down / 14.0)
        with R.part(6.0):
            R.box(-6, -10, w + 6, 4, shade(hexc(col), -0.08), bevel=3.0)
        for i in range(n):
            y = i * 14.0
            with R.part(8.0 + (i % 2) * 0.2):
                R.box(0, y, w, y + 11, hexc(col), bevel=2.5, rad=2.0)
        with R.part(9.0):
            R.limb([(w * 0.86, 0), (w * 0.86, n * 14 + 30)], [1.2, 1.2], hexc("#B8AE9A"))

    return F.relief(
        ("blinds", round(w), round(h), round(down, 2), col),
        w + 20,
        h * down + 60,
        bld,
        L,
        ox=10,
        oy=12,
        paint=0.4,
    )


def panel_table(F, L, w: float = 440.0, h: float = 100.0, col="#3E6A6E", seed: int = 0):
    """The interview table: a cloth over it to the floor, papers and glasses of water on top.
    Anchor: the middle of its foot."""
    cc = hexc(col)

    def bld(R: Relief):
        with R.part(6.0):
            R.box(-w / 2, -h, w / 2, 0, cc, bevel=5.0, rad=3.0)
            R.box(-w / 2 - 4, -h - 8, w / 2 + 4, -h + 4, shade(cc, 0.06), bevel=3.0, rad=2.0)
        for j in range(7):
            R.line(
                [(-w / 2 + 30 + j * (w - 60) / 6, -h + 10), (-w / 2 + 34 + j * (w - 60) / 6, -6)],
                7.0,
                dz=-1.4,
                blur=3.0,
            )
        for j, x in enumerate((-w * 0.3, 0.0, w * 0.3)):
            with R.part(12.0):
                R.ball(x + 60, -h - 20, 7, 13, hexc("#D8E6EE"), rz=6.0)
            R.c.drawRect(
                skia.Rect.MakeLTRB(x + 54, -h - 22, x + 66, -h - 12),
                skia.Paint(AntiAlias=True, Color=sk(hexc("#AFC8DA"), 0.7)),
            )

    return F.relief(
        ("ptable", round(w), round(h), cc, seed),
        w + 60,
        h + 80,
        bld,
        L,
        ox=w / 2 + 30,
        oy=h + 50,
        paint=0.5,
    )


def iroom(F, L):
    """The interview room: a warm wall over a wooden dado, a big window, the floor."""
    return room.shell(
        F,
        "iroom",
        1920,
        1080,
        L,
        wall="#E0CFB2",
        floor="#86705E",
        floor_h=220,
        wainscot="#7A604C",
        holes=[IROOM_WINDOW],
        bars=(3, 2),
        frame="#F0E8D8",
        seed=9,
    )


IROOM_WINDOW = (780.0, 150.0, 1320.0, 520.0)


def picture(F, L, w: float = 160.0, h: float = 120.0, seed: int = 0):
    """A framed picture of soft hills (no words). Anchor: its middle."""

    def bld(R: Relief):
        with R.part(4.0):
            R.box(-w / 2 - 10, -h / 2 - 10, w / 2 + 10, h / 2 + 10, hexc("#6E4E36"), bevel=3.5)
        with R.part(5.0):
            R.box(-w / 2, -h / 2, w / 2, h / 2, hexc("#E8DCC0"), bevel=0.5)

        fill(
            R.c,
            np.array(
                [
                    [-w / 2, h * 0.1],
                    [-w * 0.1, -h * 0.2],
                    [w * 0.2, h * 0.05],
                    [w / 2, -h * 0.12],
                    [w / 2, h / 2],
                    [-w / 2, h / 2],
                ]
            ),
            hexc("#8EA67A"),
        )
        fill(
            R.c,
            np.array(
                [
                    [-w / 2, h * 0.3],
                    [w * 0.1, h * 0.1],
                    [w / 2, h * 0.28],
                    [w / 2, h / 2],
                    [-w / 2, h / 2],
                ]
            ),
            hexc("#6E8E5E"),
        )
        R.c.drawCircle(
            w * 0.25, -h * 0.25, h * 0.1, skia.Paint(AntiAlias=True, Color=sk(hexc("#F2C46A")))
        )

    return F.relief(
        ("picture", round(w), round(h), seed),
        w + 30,
        h + 30,
        bld,
        L,
        ox=w / 2 + 15,
        oy=h / 2 + 15,
        paint=0.5,
    )


# ---------------------------------------------------------------------------------------------
# the city (P36 to P39): a grid of small lit rooms, a home block and then an office tower
# ---------------------------------------------------------------------------------------------
GX0, CW, CH, GY0, NCOL, NROW = -240.0, 300.0, 236.0, 170.0, 8, 4
COL_W, SLAB = 18.0, 26.0  # a column at each cell's left, the floor slab under it
HIS = (3, 1)  # his cell (column, row), in both blocks
NIGHT = LIGHTS["night"]
HOME = LIGHTS["lamp"].but(amb=(0.42, 0.38, 0.46), bounce=(0.36, 0.28, 0.24), key=(1.36, 1.08, 0.74))
HOME_DARK = NIGHT.but(
    key=(0.2, 0.24, 0.38), amb=(0.1, 0.12, 0.22), bounce=(0.06, 0.07, 0.12), rim=(0.1, 0.12, 0.2)
)
OFFICE = LIGHTS["tubes"].but(key=(1.08, 1.1, 1.1), amb=(0.5, 0.53, 0.6), bounce=(0.38, 0.38, 0.4))
OFFICE_DARK = HOME_DARK
CITY_GRADE = NIGHT.but(warm=0.03, sat=1.08, bloom=0.85, vignette=0.5)
OFFICE_GRADE = NIGHT.but(warm=-0.05, sat=0.98, bloom=0.8, vignette=0.5)
HOME_TOPS = ("#C8553D", "#E0B04A", "#7FA0C6", "#8E6A9A", "#6E9A6A", "#D98A6A", "#EDE2C8", "#4E7A9A")


def cell_xy(c: int, r: int) -> tuple:
    """The top left of cell (c, r): its interior runs from x + COL_W to x + CW and from y to
    y + CH - SLAB (the floor)."""
    return GX0 + c * CW, GY0 + r * CH


def cell_floor(c: int, r: int) -> float:
    return GY0 + r * CH + CH - SLAB


def cell_clip(F, c: int, r: int):
    x, y = cell_xy(c, r)
    return room.through(F, x + COL_W, y, x + CW, y + CH - SLAB)


def frame_tile(
    F, L, c: int, r: int, office: bool, res: float = 1.0, rail: bool = False, last: bool = False
):
    """The building's frame round one cell: the column at its left, the slab under it (and the
    column at its right for the last one); a balcony rail if asked. Anchor: the cell's top left."""
    conc = hexc("#6E7078") if office else hexc("#B7A894")

    def bld(R: Relief):
        with R.part(14.0):
            R.box(0, -2, COL_W, CH, conc, bevel=4.0)
            if last:
                R.box(CW, -2, CW + COL_W, CH, conc, bevel=4.0)
        with R.part(18.0):
            R.box(-2, CH - SLAB, CW + (COL_W if last else 2), CH, shade(conc, 0.04), bevel=5.0)
            R.box(-2, CH - SLAB - 4, CW + 2, CH - SLAB + 3, shade(conc, 0.1), bevel=2.0)
        if office:
            # a thin mullion line along the slab's face
            R.line([(0, CH - 12), (CW, CH - 12)], 1.6, dz=-0.8)
        if rail:
            rc = hexc("#4A4E56")
            with R.part(24.0):
                R.limb([(COL_W, CH - SLAB - 58), (CW, CH - SLAB - 58)], [2.4, 2.4], rc)
                for k in range(1, 12):
                    xx = COL_W + (CW - COL_W) * k / 12.0
                    R.limb([(xx, CH - SLAB - 58), (xx, CH - SLAB - 2)], [1.2, 1.2], rc)
                pc = hexc(("#B0683E", "#9A5A3E")[(c + r) % 2])
                for k in range(2):
                    px = COL_W + 40 + k * 150 + 30 * rnd(c * 7 + r, k)
                    R.box(px - 12, CH - SLAB - 84, px + 12, CH - SLAB - 60, pc, bevel=3.0, rad=3.0)
                    for j in range(5):
                        a = -math.pi / 2 + (j - 2) * 0.45
                        R.limb(
                            [
                                (px, CH - SLAB - 84),
                                (px + math.cos(a) * 26, CH - SLAB - 84 + math.sin(a) * 26),
                            ],
                            [1.5, 5.0],
                            hexc("#4E7A48"),
                            k=0.5,
                        )

    return F.relief(
        ("frame", c, r, office, rail, last),
        CW + COL_W + 8,
        CH + 8,
        bld,
        L,
        ox=4,
        oy=4,
        res=res,
        paint=0.5 * res,
        ao=0.6,
        shadow=0.6,
    )


def jar(
    R: Relief,
    x: float,
    y: float,
    s: float = 14.0,
    wrapped: bool = True,
    z: float = 96.0,
    seed: int = 0,
) -> None:
    """A jar from home: wrapped in a sheet of newspaper (grey print marks, never letters), or
    unwrapped, red with chilli. (x, y): its foot's middle."""
    with R.part(z):
        if wrapped:
            R.ball(x, y - s * 0.55, s * 0.5, s * 0.58, hexc("#DAD5C8"), rz=s * 0.4)
            R.ball(x + s * 0.05, y - s * 1.12, s * 0.22, s * 0.16, hexc("#D2CCBE"), rz=s * 0.15)
        else:
            R.box(
                x - s * 0.42,
                y - s * 1.0,
                x + s * 0.42,
                y,
                hexc("#B8402E"),
                bevel=s * 0.2,
                rad=s * 0.15,
            )
            R.box(
                x - s * 0.36,
                y - s * 1.16,
                x + s * 0.36,
                y - s * 0.96,
                hexc("#C9A24A"),
                bevel=s * 0.08,
            )
    if wrapped:
        p = skia.Paint(
            AntiAlias=True, Color=sk((0.42, 0.42, 0.44), 0.45), StrokeWidth=max(0.5, s * 0.05)
        )
        for j in range(4):
            yy = y - s * (0.3 + 0.18 * j)
            R.c.drawLine(x - s * 0.3, yy, x + s * (0.05 + 0.25 * rnd(seed, j)), yy, p)
        R.c.drawLine(
            x - s * 0.22,
            y - s * 1.02,
            x + s * 0.22,
            y - s * 1.02,
            skia.Paint(
                AntiAlias=True, Color=sk(hexc("#B8402E"), 0.9), StrokeWidth=max(0.6, s * 0.07)
            ),
        )


def cat(
    F,
    x: float,
    y: float,
    s: float,
    t: float,
    walk: float = 0.0,
    L=None,
    face: int = 1,
    sit_k: float = 1.0,
    a: float = 1.0,
) -> None:
    """A small grey cat, s long, standing on y at x (its middle), lit live. walk: its stride
    phase moves the legs (0 still); sit_k 1 sits, 0 stands."""
    L = L or F.light
    grey, dark = hexc("#8E8E96"), hexc("#6E6E78")
    R = Relief(s * 2.2, s * 1.6, F.dev, s * 1.1, s * 1.4)
    f = face
    body_y = -s * lerp(0.42, 0.36, sit_k)
    with R.part(20.0):
        # legs: pairs swinging against each other
        for k, (bx, ph) in enumerate(((-0.3, 0.0), (0.28, 0.5))):
            for side in (0, 1):
                sw = 0.12 * math.sin((walk + ph + 0.5 * side) * 2 * math.pi) * (1.0 - sit_k)
                lx = f * (bx + sw) * s
                R.limb(
                    [(lx, body_y + s * 0.05), (lx + f * sw * s * 0.5, -s * 0.03)],
                    [s * 0.06, s * 0.05],
                    dark if side == 0 else grey,
                )
    with R.part(24.0):
        R.ball(
            f * -s * 0.05,
            body_y - s * 0.02 - sit_k * s * 0.05,
            s * 0.42,
            s * (0.2 + 0.08 * sit_k),
            grey,
            rz=s * 0.2,
            rot=-f * 0.35 * sit_k,
        )
        tail_sw = 0.2 * math.sin(t * 1.7)
        R.limb(
            [
                (-f * s * 0.42, body_y),
                (-f * s * 0.62, body_y - s * 0.1),
                (-f * s * (0.6 + tail_sw * 0.3), body_y - s * 0.34),
            ],
            [s * 0.05, s * 0.045, s * 0.04],
            dark,
        )
    hx, hy = f * s * 0.34, body_y - s * 0.24 - sit_k * s * 0.12
    with R.part(28.0):
        R.ball(hx, hy, s * 0.17, s * 0.15, grey, rz=s * 0.14)
        for e in (-1, 1):
            R.slab(
                [
                    (hx + e * s * 0.13 - s * 0.05, hy - s * 0.08),
                    (hx + e * s * 0.1, hy - s * 0.24),
                    (hx + e * s * 0.02, hy - s * 0.1),
                ],
                dark,
                bevel=s * 0.02,
            )
    R.c.drawCircle(
        hx + f * s * 0.07,
        hy - s * 0.01,
        s * 0.025,
        skia.Paint(AntiAlias=True, Color=sk((0.15, 0.15, 0.1))),
    )
    F.lit(R, x, y, L, a)


def cardboard_box(F, L, s: float = 44.0, empty: bool = True, front: bool = False):
    """The parcel from home, open: its back (front=False) or the front panel (True), so that
    things go IN it. Anchor: the middle of its foot."""
    col = hexc("#C09A68")

    def bld(R: Relief):
        h = s * 0.7
        if not front:
            with R.part(4.0):
                R.box(-s / 2, -h, s / 2, 0, shade(col, -0.12), bevel=1.5)
                R.slab(
                    [
                        (-s / 2, -h),
                        (-s / 2 - s * 0.28, -h - s * 0.22),
                        (-s / 2 + s * 0.1, -h - s * 0.24),
                        (-s / 2 + s * 0.2, -h),
                    ],
                    shade(col, 0.04),
                    bevel=1.0,
                )
                R.slab(
                    [
                        (s / 2, -h),
                        (s / 2 + s * 0.3, -h - s * 0.2),
                        (s / 2 - s * 0.05, -h - s * 0.26),
                        (s / 2 - s * 0.2, -h),
                    ],
                    shade(col, 0.06),
                    bevel=1.0,
                )
        else:
            with R.part(30.0):
                R.box(-s / 2, -h * 0.72, s / 2, 0, col, bevel=2.0)
            R.c.drawRect(
                skia.Rect.MakeLTRB(-s * 0.12, -h * 0.72, s * 0.12, -h * 0.4),
                skia.Paint(AntiAlias=True, Color=sk(hexc("#D9C49A"), 0.8)),
            )

    return F.relief(("cbox", round(s), front), s * 2, s * 1.4, bld, L, ox=s, oy=s * 1.2, paint=0.3)


# ---- home cells -----------------------------------------------------------------------------
WALLPAPERS = (
    "#E9D2A8",
    "#D9B9A0",
    "#C9D2B0",
    "#B9C8D6",
    "#E6C98A",
    "#D8C0C8",
    "#E2D6BE",
    "#C2B49E",
)
HOME_PLAN = (
    ("plants", "read", "laundry", "cat", "cook", "curtain", "desk", "tv"),
    ("dinner", "tv", "piano", "his", "baby", "cook", "read", "desk"),
    ("curtain", "cook", "desk", "dinner", "tv", "plants", "piano", "laundry"),
    ("read", "baby", "tv", "cook", "desk", "curtain", "dinner", "cat"),
)
HOME_LIT0 = {
    (3, 1),
    (4, 0),
    (0, 1),
    (4, 1),
    (6, 1),
    (5, 0),
    (3, 2),
    (0, 2),
    (5, 2),
    (7, 1),
    (2, 2),
    (4, 3),
    (1, 3),
    (5, 3),
    (7, 0),
}
HOME_DARK_ALWAYS = {(0, 0), (2, 0), (7, 2), (0, 3), (2, 3), (6, 3), (3, 3), (7, 3)}
HOME_ORDER = ((2, 1), (1, 0), (4, 2), (5, 1), (6, 0), (1, 2), (1, 1), (3, 0), (6, 2))


def home_back(F, L, kind: str, c: int, r: int, res: float = 1.0):
    """A home cell's room: its wallpaper, floor, a window or a picture, and its furniture.
    Anchor: the cell's top left."""
    seed = c * 13 + r * 7
    wallc = hexc(WALLPAPERS[(c * 3 + r * 5) % len(WALLPAPERS)])
    fy = CH - SLAB

    def bld(R: Relief):
        x0, x1 = COL_W, CW
        with R.part(0.0):
            R.box(x0, 0, x1, fy, wallc, bevel=0.0)
        build.wall_texture(R, x0, 0, x1, fy, wallc, seed, stains=0.3)
        with R.part(3.0):
            R.box(x0, 0, x1, 10, shade(wallc, -0.12), bevel=2.0)
            R.box(x0, fy - 8, x1, fy, shade(wallc, -0.18), bevel=1.5)
        sh = skia.GradientShader.MakeLinear(
            [skia.Point(0, fy - 14), skia.Point(0, fy)],
            [sk(hexc("#8A6448")), sk(hexc("#6E4E38"))],
            None,
        )
        R.c.drawRect(skia.Rect.MakeLTRB(x0, fy - 12, x1, fy), skia.Paint(Shader=sh))
        if kind in ("read", "desk", "dinner", "his", "plants", "baby"):
            wl = x0 + (24 if kind != "his" else 22)
            with R.part(2.0):
                R.box(wl - 5, 34, wl + 88, 130, hexc("#EDE6D6"), bevel=2.0)
            R.c.drawRect(
                skia.Rect.MakeLTRB(wl, 39, wl + 78, 125), skia.Paint(Color=sk(hexc("#1A2448")))
            )
            for j in range(6):
                R.e.drawRect(
                    skia.Rect.MakeXYWH(
                        wl + 6 + 70 * rnd(seed, j), 70 + 50 * rnd(seed, 10 + j), 4, 5
                    ),
                    skia.Paint(Color=sk(build.LIT_WARM, 0.7)),
                )
            R.c.drawLine(
                wl + 39, 39, wl + 39, 125, skia.Paint(Color=sk(hexc("#EDE6D6")), StrokeWidth=3)
            )
            with R.part(4.0):
                ccol = hexc(HOME_TOPS[seed % len(HOME_TOPS)])
                R.box(wl - 12, 30, wl + 2, 132, ccol, bevel=3.0)
                R.box(wl + 76, 30, wl + 90, 132, ccol, bevel=3.0)
        else:
            with R.part(3.0):
                R.box(x0 + 40, 50, x0 + 96, 96, hexc("#7A5A40"), bevel=2.0)
                R.box(
                    x0 + 45,
                    55,
                    x0 + 91,
                    91,
                    hexc(HOME_TOPS[(seed + 2) % len(HOME_TOPS)]),
                    bevel=1.0,
                )
        _furnish(R, kind, seed, fy)
        if kind == "his":
            _tracksuit(R, x0 + 128, 44)
            with R.part(16.0):
                R.limb([(176, 0), (176, 26)], 0.8, hexc("#3A3A3A"))
                R.ball(176, 32, 16, 9, hexc("#E8C07A"), rz=7.0)
            R.e.drawOval(
                skia.Rect.MakeLTRB(168, 36, 184, 42),
                skia.Paint(AntiAlias=True, Color=sk(hexc("#FFE4B0"), 0.9)),
            )

    return F.relief(
        ("homeback", kind, c, r),
        CW + 8,
        CH,
        bld,
        L,
        ox=4,
        oy=0,
        res=res,
        paint=0.5,
        ao=0.6,
        shadow=0.6,
    )


def _furnish(R: Relief, kind: str, seed: int, fy: float) -> None:
    wood, dark = hexc("#8A6444"), hexc("#5E4634")
    if kind == "his":
        with R.part(10.0):
            R.box(125, fy - 52, 228, fy - 45, wood, bevel=2.0)
            for x in (131, 222):
                R.limb([(x, fy - 46), (x, fy)], [2.2, 2.2], dark)
    elif kind == "cook":
        with R.part(8.0):
            R.box(150, fy - 62, 290, fy, hexc("#D9D2C2"), bevel=3.0)
            R.box(146, fy - 66, 292, fy - 58, hexc("#9A8E7E"), bevel=2.0)
            R.box(30, fy - 140, 80, fy, hexc("#E6E2DA"), bevel=4.0, rad=4.0)
            R.box(170, 40, 280, 70, hexc("#B9A27E"), bevel=3.0)
        with R.part(12.0):
            R.box(222, fy - 84, 262, fy - 66, hexc("#3E4A5A"), bevel=3.0, rad=4.0)
            for j in range(4):
                R.ball(180 + j * 22, 36, 6, 8, hexc(HOME_TOPS[(seed + j) % 8]), rz=5.0)
    elif kind == "tv":
        with R.part(8.0):
            R.box(60, fy - 50, 190, fy - 20, hexc(HOME_TOPS[(seed + 1) % 8]), bevel=8.0, rad=8.0)
            R.box(
                54,
                fy - 84,
                70,
                fy - 20,
                shade(hexc(HOME_TOPS[(seed + 1) % 8]), -0.1),
                bevel=5.0,
                rad=5.0,
            )
            R.box(232, fy - 40, 288, fy, wood, bevel=2.5)
        with R.part(12.0):
            R.slab(
                [(240, fy - 96), (284, fy - 104), (284, fy - 44), (240, fy - 42)],
                hexc("#22242A"),
                bevel=2.0,
            )
    elif kind == "piano":
        with R.part(8.0):
            R.box(120, fy - 120, 250, fy, hexc("#3A2A24"), bevel=4.0)
            R.box(116, fy - 70, 254, fy - 60, hexc("#2A1E1A"), bevel=2.0)
            R.box(120, fy - 64, 250, fy - 56, hexc("#F2EEE4"), bevel=1.0)
            R.box(140, fy - 36, 186, fy - 30, dark, bevel=2.0)
        for j in range(18):
            R.c.drawLine(
                122 + j * 7.2,
                fy - 64,
                122 + j * 7.2,
                fy - 56,
                skia.Paint(Color=sk((0.2, 0.2, 0.2), 0.7), StrokeWidth=1),
            )
    elif kind == "dinner":
        with R.part(8.0):
            R.box(110, fy - 54, 230, fy - 46, wood, bevel=2.0)
            for x in (116, 224):
                R.limb([(x, fy - 47), (x, fy)], [2.2, 2.2], dark)
        with R.part(12.0):
            for j, x in enumerate((140, 170, 200)):
                R.ball(x, fy - 58, 9, 5, hexc(("#F0EBE0", "#E8C080", "#F0EBE0")[j]), rz=4.0)
    elif kind == "read":
        with R.part(8.0):
            R.box(110, fy - 44, 280, fy - 18, hexc("#EDE6D8"), bevel=6.0, rad=5.0)
            R.box(272, fy - 90, 286, fy, wood, bevel=3.0)
            R.box(110, fy - 18, 286, fy - 8, wood, bevel=2.0)
            R.box(160, fy - 52, 280, fy - 36, hexc(HOME_TOPS[(seed + 3) % 8]), bevel=5.0, rad=5.0)
            R.box(36, fy - 50, 70, fy, wood, bevel=2.5)
    elif kind == "desk":
        with R.part(8.0):
            R.box(150, fy - 56, 280, fy - 48, wood, bevel=2.0)
            for x in (156, 274):
                R.limb([(x, fy - 49), (x, fy)], [2.2, 2.2], dark)
            R.box(250, 30, 282, 130, hexc("#7A5A40"), bevel=3.0)
        props.books(R, 170, fy - 56, 40, 20, seed, z=12.0)
        for j in range(4):
            props.books(R, 253, 56 + j * 24, 26, 18, seed + j, n=2, z=10.0)
    elif kind == "laundry":
        with R.part(10.0):
            R.limb([(60, 60), (280, 60)], [1.5, 1.5], hexc("#8A8A8A"))
            for j in range(5):
                x = 80 + j * 42
                col = hexc(HOME_TOPS[(seed + j) % 8])
                R.slab(
                    [
                        (x - 14, 60),
                        (x + 14, 60),
                        (x + 12, 108 + 10 * (j % 2)),
                        (x - 12, 108 + 10 * (j % 2)),
                    ],
                    col,
                    bevel=3.0,
                )
    elif kind == "plants":
        with R.part(8.0):
            R.box(150, fy - 70, 290, fy - 62, wood, bevel=2.0)
            for j in range(5):
                x = 162 + j * 28
                R.box(x - 9, fy - 88, x + 9, fy - 70, hexc("#B0683E"), bevel=2.0)
                R.ball(x, fy - 98, 13, 12, hexc(("#4E7A48", "#6E9A4A", "#3E6A40")[j % 3]), rz=8.0)
    elif kind == "baby":
        with R.part(8.0):
            R.box(200, fy - 64, 282, fy - 8, hexc("#E6DCC8"), bevel=3.0)
            for j in range(6):
                R.limb(
                    [(206 + j * 14, fy - 64), (206 + j * 14, fy - 8)], [1.3, 1.3], hexc("#C9BCA4")
                )
    elif kind in ("cat",):
        with R.part(8.0):
            R.box(70, fy - 50, 230, fy - 20, hexc(HOME_TOPS[(seed + 5) % 8]), bevel=8.0, rad=8.0)
            R.box(
                64,
                fy - 82,
                80,
                fy - 20,
                shade(hexc(HOME_TOPS[(seed + 5) % 8]), -0.1),
                bevel=5.0,
                rad=5.0,
            )
        with R.part(14.0):
            R.ball(160, fy - 56, 16, 9, hexc("#E0A060"), rz=8.0)
            R.ball(176, fy - 60, 7, 6, hexc("#E0A060"), rz=5.0)


def _tracksuit(R: Relief, x: float, y: float) -> None:
    """The old blue tracksuit jacket on a hanger, its back to us (the friend's drawing on it)."""
    blue, white = hexc("#2A58D0"), hexc("#F2F0E8")
    with R.part(6.0):
        R.limb([(x, y - 8), (x, y)], [1.0, 1.0], hexc("#8A8A8A"))
        R.limb([(x - 16, y + 8), (x, y), (x + 16, y + 8)], 1.4, hexc("#8A6444"))
    with R.part(9.0):
        R.slab(
            [(x - 18, y + 6), (x + 18, y + 6), (x + 17, y + 60), (x - 17, y + 60)], blue, bevel=4.0
        )
        R.limb([(x - 17, y + 8), (x - 22, y + 34), (x - 20, y + 58)], [5.5, 5.0, 4.5], blue)
        R.limb([(x + 17, y + 8), (x + 22, y + 34), (x + 20, y + 58)], [5.5, 5.0, 4.5], blue)
    p = skia.Paint(AntiAlias=True, Color=sk(white, 0.9), StrokeWidth=1.6)
    R.c.drawLine(x - 22, y + 12, x - 21, y + 56, p)
    R.c.drawLine(x + 22, y + 12, x + 21, y + 56, p)
    # the friend's drawing on the back: a few marker strokes, too small here to make out
    pm = skia.Paint(AntiAlias=True, Color=sk((0.1, 0.1, 0.14), 0.55), StrokeWidth=0.9)
    pm.setStyle(skia.Paint.kStroke_Style)
    pa = skia.Path()
    pa.moveTo(x - 10, y + 46)
    pa.lineTo(x + 10, y + 46)
    pa.moveTo(x - 6, y + 46)
    pa.lineTo(x - 6, y + 38)
    pa.moveTo(x + 5, y + 46)
    pa.lineTo(x + 5, y + 39)
    R.c.drawPath(pa, pm)


def roof(F, L, office: bool):
    """The block's top: a parapet over the grid, a water tank, an aerial. Anchor: world (0, 0)."""
    conc = hexc("#5E6470") if office else hexc("#A8998A")
    x0, x1 = GX0, GX0 + NCOL * CW + COL_W

    def bld(R: Relief):
        with R.part(16.0):
            R.box(x0 - 6, GY0 - 34, x1 + 6, GY0, conc, bevel=5.0)
        with R.part(10.0):
            R.box(x0 + 220, GY0 - 110, x0 + 330, GY0 - 34, shade(conc, -0.1), bevel=4.0, rad=6.0)
            R.limb([(x0 + 1500, GY0 - 34), (x0 + 1500, GY0 - 170)], [2.0, 1.4], hexc("#4A4E56"))
            R.limb([(x0 + 1470, GY0 - 140), (x0 + 1530, GY0 - 140)], [1.4, 1.4], hexc("#4A4E56"))
            if office:
                R.box(x0 + 900, GY0 - 90, x0 + 1200, GY0 - 34, shade(conc, -0.05), bevel=3.0)
        for i in range(int((x1 - x0) / 60)):
            R.line([(x0 + i * 60, GY0 - 30), (x0 + i * 60, GY0 - 4)], 1.2, dz=-0.6)

    return F.relief(
        ("roof", office), x1 - x0 + 40, 220, bld, L, ox=-(x0 - 20), oy=-(GY0 - 200), paint=0.6
    )


def skyline(F, L, office: bool):
    """Far towers against the night with their own lit windows (layer 0.3). Anchor: the middle of
    its foot."""

    def bld(R: Relief):
        for i in range(16):
            w = 90 + 120 * rnd(77, i)
            hgt = 160 + 320 * rnd(78, i)
            x = -1300 + i * 170 + 60 * rnd(79, i)
            col = hexc("#2A3050") if not office else hexc("#262C44")
            with R.part(2.0 + i):
                R.box(x, -hgt, x + w, 0, shade(col, 0.06 * (rnd(80, i) - 0.5)), bevel=2.0)
            for j in range(int(hgt / 22)):
                for q in range(int(w / 18)):
                    if rnd(i * 97 + j, q) < (0.22 if not office else 0.35):
                        cc = (
                            build.LIT_WARM
                            if (rnd(i, j * 7 + q) < 0.7 or office is False)
                            else build.LIT_COOL
                        )
                        if office:
                            cc = build.LIT_COOL if rnd(i, j * 5 + q) < 0.7 else build.LIT_WARM
                        R.e.drawRect(
                            skia.Rect.MakeXYWH(x + 6 + q * 18, -hgt + 10 + j * 22, 8, 10),
                            skia.Paint(Color=sk(cc, 0.55)),
                        )

    return F.relief(("skyline", office), 3000, 560, bld, L, ox=1500, oy=540, paint=0.8, fog=0.25)


def curtains(F, L, c: int, r: int):
    """Curtains drawn across a room's front: its light comes through them. Anchor: the cell's
    top left."""
    col = hexc(("#9A5A48", "#6E7A52", "#5E6E8E", "#8A6A8A")[(c + r) % 4])

    def bld(R: Relief):
        with R.part(10.0):
            R.limb([(COL_W, 8), (CW, 8)], [2.0, 2.0], hexc("#6A5A4A"))
            for side in (0, 1):
                xa, xb = (COL_W, COL_W + 126) if side == 0 else (CW - 124, CW)
                R.box(xa, 8, xb, CH - SLAB, col, bevel=4.0)
                for k in range(7):
                    xx = xa + (xb - xa) * (k + 0.5) / 7
                    R.c.drawRect(
                        skia.Rect.MakeLTRB(xx - 4, 8, xx + 4, CH - SLAB),
                        skia.Paint(Color=sk(shade(col, -0.08), 0.8)),
                    )
                    R.line([(xx, 10), (xx + 2, CH - SLAB)], 7.0, dz=-2.5, blur=3.0)

    return F.relief(("curtains", c, r), CW + 8, CH, bld, L, ox=4, oy=0, paint=0.4)


# ---- office cells ---------------------------------------------------------------------------
OFFICE_WIN = (30.0, 22.0, 180.0, 134.0)  # the window in each office cell's back wall (cell units)
OFFICE_TOPS = ("#F0EEE8", "#C9D8E8", "#B8BEC8", "#E8E2D4", "#9AA6B8", "#D6CCC0")


def office_back(F, L, c: int, r: int, res: float = 1.0, hole: bool = False):
    """An office cell's back: a pale wall, a tube on the ceiling, a big black window (open if
    hole, for what is seen in it), a dark carpet, and a cabinet or a plant. Anchor: top left."""
    seed = c * 11 + r * 17
    wallc = hexc("#B9BDB8")
    fy = CH - SLAB

    def bld(R: Relief):
        x0, x1 = COL_W, CW
        with R.part(0.0):
            R.box(x0, 0, x1, fy, wallc, bevel=0.0)
        build.wall_texture(R, x0, 0, x1, fy, wallc, seed, stains=0.2)
        with R.part(3.0):
            R.box(x0, 0, x1, 12, shade(wallc, -0.1), bevel=2.0)
        R.c.drawRect(skia.Rect.MakeLTRB(x0, fy - 10, x1, fy), skia.Paint(Color=sk(hexc("#3E4656"))))
        l, t, r_, b = OFFICE_WIN
        with R.part(2.0):
            R.box(l - 6, t - 6, r_ + 6, b + 6, hexc("#5A626E"), bevel=2.5)
        if hole:
            pe = skia.Paint(Color=skia.ColorTRANSPARENT)
            pe.setBlendMode(skia.BlendMode.kClear)
            R.c.drawRect(skia.Rect.MakeLTRB(l, t, r_, b), pe)
        else:
            sh = skia.GradientShader.MakeLinear(
                [skia.Point(0, t), skia.Point(0, b)],
                [sk(hexc("#0C1230")), sk(hexc("#1C2850"))],
                None,
            )
            R.c.drawRect(skia.Rect.MakeLTRB(l, t, r_, b), skia.Paint(Shader=sh))
            for j in range(9):
                R.e.drawRect(
                    skia.Rect.MakeXYWH(
                        l + 6 + (r_ - l - 12) * rnd(seed, j),
                        t + 40 + (b - t - 46) * rnd(seed, 20 + j),
                        3,
                        4,
                    ),
                    skia.Paint(Color=sk(build.LIT_WARM if j % 3 else build.LIT_COOL, 0.6)),
                )
            R.c.drawLine(
                l + 20,
                t + 10,
                l + 60,
                b - 20,
                skia.Paint(AntiAlias=True, Color=sk((1, 1, 1), 0.06), StrokeWidth=10),
            )
        with R.part(3.0):
            R.box(l - 6, (t + b) / 2 - 2, r_ + 6, (t + b) / 2 + 2, hexc("#5A626E"), bevel=1.0)
            R.box((l + r_) / 2 - 2, t, (l + r_) / 2 + 2, b, hexc("#5A626E"), bevel=1.0)
        with R.part(8.0):
            R.box(90, 3, 210, 9, hexc("#D8DEE4"), bevel=1.5)
        extra = int(rnd(seed, 3) * 4)
        if extra == 0:
            with R.part(8.0):
                R.box(x1 - 34, fy - 86, x1 - 6, fy, hexc("#7E8894"), bevel=3.0)
                for j in range(3):
                    R.box(
                        x1 - 30,
                        fy - 82 + j * 28,
                        x1 - 10,
                        fy - 60 + j * 28,
                        hexc("#8E98A4"),
                        bevel=1.5,
                    )
        elif extra == 1:
            with R.part(8.0):
                R.box(x0 + 10, fy - 24, x0 + 30, fy, hexc("#B0683E"), bevel=2.0)
            for j in range(7):
                a = -math.pi / 2 + (j - 3) * 0.35
                with R.part(10.0 + j):
                    R.limb(
                        [
                            (x0 + 20, fy - 24),
                            (x0 + 20 + math.cos(a) * 26, fy - 24 + math.sin(a) * 30),
                        ],
                        [1.2, 4.0],
                        hexc("#4E7A48"),
                        k=0.5,
                    )
        elif extra == 2:
            with R.part(4.0):
                R.box(196, 30, 270, 90, hexc("#F2F2EE"), bevel=1.5)
            for j in range(4):
                R.c.drawRect(
                    skia.Rect.MakeLTRB(204, 40 + j * 12, 204 + 40 + 18 * rnd(seed, j), 44 + j * 12),
                    skia.Paint(
                        Color=sk(hexc(("#3F6E8E", "#C8553D", "#5E8A5A", "#3F6E8E")[j]), 0.6)
                    ),
                )
        on = 0.95 if L.key[2] > 0.8 else 0.12
        R.e.drawRect(skia.Rect.MakeLTRB(92, 9, 208, 12), skia.Paint(Color=sk((on, on, on))))

    return F.relief(
        ("officeback", c, r, hole),
        CW + 8,
        CH,
        bld,
        L,
        ox=4,
        oy=0,
        res=res,
        paint=0.4,
        ao=0.5,
        shadow=0.5,
    )


def office_desk(F, L, c: int, r: int, res: float = 1.0):
    """A desk with a monitor seen edge on (its light toward the chair), an office chair.
    Anchor: the cell's top left."""
    fy = CH - SLAB
    seed = c * 11 + r * 17

    def bld(R: Relief):
        grey, dark = hexc("#C8CCD0"), hexc("#4A4E56")
        with R.part(8.0):
            R.box(168, fy - 64, 288, fy - 57, grey, bevel=2.0)
            R.box(272, fy - 57, 286, fy, shade(grey, -0.08), bevel=2.0)
            R.limb([(176, fy - 58), (176, fy)], 2.2, dark)
        with R.part(12.0):
            R.limb([(262, fy - 64), (262, fy - 76)], 2.0, dark)
            R.slab(
                [(256, fy - 120), (266, fy - 122), (266, fy - 74), (256, fy - 76)],
                hexc("#2A2C32"),
                bevel=1.5,
            )
            R.box(190, fy - 68, 222, fy - 64, hexc("#3A3E46"), bevel=1.0)
            if seed % 3:
                R.box(176, fy - 72, 196, fy - 64, hexc("#E8E4DA"), bevel=1.0)
            R.ball(
                186 + 70 * rnd(seed, 1),
                fy - 70,
                4,
                5,
                hexc(("#C8553D", "#E8E2D4", "#3F6E8E")[seed % 3]),
                rz=4.0,
            )
        on = 0.9 if L.key[2] > 0.8 else 0.15
        R.e.drawRect(
            skia.Rect.MakeLTRB(254, fy - 119, 257, fy - 77),
            skia.Paint(Color=sk((0.72 * on, 0.85 * on, on))),
        )
        with R.part(6.0):
            R.limb([(140, fy - 2), (150, fy - 22), (160, fy - 2)], 2.0, dark)
            R.limb([(150, fy - 22), (150, fy - 42)], 2.4, dark)
            R.box(128, fy - 48, 172, fy - 40, hexc("#3E4656"), bevel=3.0, rad=3.0)
            R.box(118, fy - 100, 128, fy - 46, hexc("#3E4656"), bevel=3.0, rad=3.0)

    return F.relief(
        ("officedesk", c, r), CW + 8, CH, bld, L, ox=4, oy=0, res=res, paint=0.3, ao=0.5, shadow=0.5
    )


def phone_house(
    R: Relief, x: float, y: float, s: float, glow: float, rot: float = 0.0, z: float = 96.0
) -> None:
    """The phone with a call from home: its screen lit, a small house on it (no words). The
    screen is painted opaque, its colour scaled by glow (Relief.shade adds a translucent
    emissive at full strength, so a fade must live in the colour)."""
    props.phone(R, x, y, s, glow=0.0, rot=rot, z=z)
    if glow <= 0:
        return
    c, s_ = math.cos(rot), math.sin(rot)

    def pt(u, v):
        return skia.Point(x + u * c - v * s_, y + u * s_ + v * c)

    scr = skia.Path()
    scr.addPoly(
        [
            pt(-s * 0.19, -s * 0.42),
            pt(s * 0.19, -s * 0.42),
            pt(s * 0.19, s * 0.42),
            pt(-s * 0.19, s * 0.42),
        ],
        True,
    )
    dark = (0.13, 0.14, 0.16)
    R.e.drawPath(scr, skia.Paint(AntiAlias=True, Color=sk(mix(dark, (1.0, 0.92, 0.78), glow))))

    def col(cc):
        return sk(mix(dark, hexc(cc), glow))

    roof = skia.Path()
    roof.addPoly([pt(-s * 0.15, -s * 0.02), pt(0, -s * 0.14), pt(s * 0.15, -s * 0.02)], True)
    body = skia.Path()
    body.addPoly(
        [
            pt(-s * 0.11, -s * 0.02),
            pt(s * 0.11, -s * 0.02),
            pt(s * 0.11, s * 0.12),
            pt(-s * 0.11, s * 0.12),
        ],
        True,
    )
    R.e.drawPath(body, skia.Paint(AntiAlias=True, Color=col("#F4EEE0")))
    R.e.drawPath(roof, skia.Paint(AntiAlias=True, Color=col("#5A5F6B")))
    door, grass = skia.Path(), skia.Path()
    door.addPoly(
        [
            pt(-s * 0.03, s * 0.04),
            pt(s * 0.03, s * 0.04),
            pt(s * 0.03, s * 0.12),
            pt(-s * 0.03, s * 0.12),
        ],
        True,
    )
    grass.addPoly(
        [
            pt(-s * 0.19, s * 0.14),
            pt(s * 0.19, s * 0.14),
            pt(s * 0.19, s * 0.2),
            pt(-s * 0.19, s * 0.2),
        ],
        True,
    )
    R.e.drawPath(door, skia.Paint(AntiAlias=True, Color=col("#8A5A3A")))
    R.e.drawPath(grass, skia.Paint(AntiAlias=True, Color=col("#7A9A5A")))


def morning_backdrop(F, L, w: float = 600.0, h: float = 440.0, res: float = 1.0):
    """The Boy's morning as seen in the black window: a summer sky, far blue hills, paddies on both
    sides of a ridge path that runs away from us, the camphor tree. Anchor: top left; local units.
    """

    def bld(R: Relief):
        lin(
            R.c,
            np.array([[0, 0], [w, 0], [w, h], [0, h]]),
            (0, 0),
            (0, h * 0.6),
            [L.sky[0], L.sky[1], L.sky[2], L.sky[3]],
            [0.0, 0.4, 0.8, 1.0],
        )
        hz = h * 0.56
        for k, (col, amp, base) in enumerate((("#7E9AC0", 46, hz - 6), ("#6A8AA8", 30, hz + 4))):
            pts = [(0, h)]
            for i in range(25):
                x = w * i / 24
                pts.append(
                    (
                        x,
                        base
                        - amp
                        * (0.55 + 0.45 * math.sin(i * 0.9 + k * 2.1) * math.sin(i * 0.37 + k)),
                    )
                )
            pts.append((w, h))
            with R.part(2.0 + k * 2):
                R.slab(pts, hexc(col), bevel=6.0)
        # paddies in rows toward us, green and wet, the path down the middle
        rows = 9
        for i in range(rows):
            y0 = hz + 8 + (h - hz - 8) * (i / rows) ** 1.6
            y1 = hz + 8 + (h - hz - 8) * ((i + 1) / rows) ** 1.6
            with R.part(6.0 + i):
                R.box(
                    -4,
                    y0,
                    w + 4,
                    y1,
                    shade(hexc("#6A9A48"), 0.04 * ((i % 2) - 0.5)),
                    bevel=2.0 + i * 0.4,
                )
            R.c.drawRect(
                skia.Rect.MakeLTRB(0, y0, w, y0 + (y1 - y0) * 0.35),
                skia.Paint(Color=sk(mix(L.sky[2], (1, 1, 1), 0.2), 0.45)),
            )
            n = int(w / (4.0 + 3.0 * i))
            for q in range(n):
                xx = (q + rnd(i, q)) * w / n
                R.dab(xx, y0 + (y1 - y0) * 0.62, 1.2 + 0.5 * i, (y1 - y0) * 0.3, 0.0, 0.6 + 0.2 * i)
        mp = skia.Paint(AntiAlias=True, Color=sk((1.0, 0.98, 0.92), 0.5))
        mp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10.0))
        R.c.drawRect(skia.Rect.MakeLTRB(-20, hz - 8, w + 20, hz + 14), mp)
        cx = w * 0.52
        path = [(cx - 6, hz + 8), (cx + 6, hz + 8), (cx + 70, h), (cx - 70, h)]
        with R.part(20.0):
            R.slab(path, hexc("#B89A6E"), bevel=3.0)
        nature.grass_tufts(R, cx - 66, cx - 10, h - 8, 5, hexc("#5E8C40"), hgt=14.0, z=22.0)
        # the camphor tree on the left, a house far off on the right
        with R.part(14.0):
            R.limb([(w * 0.16, hz + 30), (w * 0.17, hz - 40)], [7.0, 5.0], hexc("#6A5244"))
            for j in range(9):
                R.ball(
                    w * 0.17 + 60 * (rnd(5, j) - 0.5),
                    hz - 80 + 50 * (rnd(6, j) - 0.5),
                    30 + 14 * rnd(7, j),
                    24 + 10 * rnd(8, j),
                    hexc(("#4E8A48", "#5E9A50", "#3E7A40")[j % 3]),
                    rz=16.0,
                )
        with R.part(10.0):
            R.box(w * 0.78, hz - 14, w * 0.86, hz + 4, hexc("#EFE6D4"), bevel=2.0)
            R.slab(
                [(w * 0.77, hz - 13), (w * 0.82, hz - 26), (w * 0.87, hz - 13)],
                hexc("#5A5F6B"),
                bevel=2.0,
            )

    return F.relief(
        ("morningbg", round(w), round(h)), w, h, bld, L, res=res, paint=1.0, ao=0.4, shadow=0.4
    )
