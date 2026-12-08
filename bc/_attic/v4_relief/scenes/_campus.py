"""Sets, props and helpers of the university part of 《不重逢》 (bc/STORY_v4.md P24 to P28, P32 to
P35): the carriage of the train and the land in its window, the campus gate and its ginkgo
avenue, the dorm roof, the dorm room in cross-section, and the small things people hold there.

Everything static is a sprite (F.relief, band) keyed by what it depends on, the light included;
only figures and the things in their hands are lit live.
"""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import skia

from bc.kit import build, nature, room
from bc.kit.cast import him
from bc.kit.core import clamp, ease, hexc, lerp, mix, rnd, shade, sk, smooth
from bc.kit.figure import Pose, hand_at, solve
from bc.kit.paint import fill, glow, lin, oval, stroke
from bc.kit.relief import Relief

# He at eighteen, between the school's tracksuit and the student's hoodie: plain clothes.
HIM18 = replace(him(20), name="him18", glasses=False, hood=False, top=hexc("#3D4D66"),
                bottom=hexc("#3A3A44"), shoes=hexc("#4A3C34"))


# ---------------------------------------------------------------------------------------------
# small helpers
# ---------------------------------------------------------------------------------------------
def kf(t: float, keys, fn=ease):
    """A value (a number or a tuple) through keyframes [(t, v), ...], eased between each pair and
    held outside them."""
    if t <= keys[0][0]:
        return keys[0][1]
    for i in range(1, len(keys)):
        if t < keys[i][0]:
            (t0, a), (t1, b) = keys[i - 1], keys[i]
            w = fn((t - t0) / (t1 - t0))
            if isinstance(a, tuple):
                return tuple(x + (y - x) * w for x, y in zip(a, b))
            return a + (b - a) * w
    return keys[-1][1]


def wrist(look, P: Pose, k: str) -> tuple:
    """Wrist k of pose P as a body point (f, u) in units of h."""
    J = solve(look, P)
    w = J["wr" + k]
    return (w[0], w[1])


def reach(look, P: Pose, k: str, pt, out: float = 0.06) -> tuple:
    """The hand value that puts wrist k at body point pt = (f, u)."""
    return hand_at(look, P, k, pt[0], pt[1], out)


def egg_held(R: Relief, x: float, y: float, s: float, shell: float = 0.0, left: float = 1.0,
             z: float = 100.0, seed: int = 0) -> None:
    """The boiled egg in a hand: s long; shell 1 still in its shell ... 0 peeled; left 1 whole ...
    0 eaten (it shrinks from the top, the bitten end flat)."""
    if left <= 0.02:
        return
    white = hexc("#F7F3EA")
    brown = hexc("#E2C39C")
    ry = s * 0.5 * (0.35 + 0.65 * left)
    cy = y + s * 0.5 * (1.0 - (0.35 + 0.65 * left))
    with R.part(z):
        R.ball(x, cy, s * 0.42, ry, white if shell < 0.5 else brown, rz=s * 0.4)
    if 0.0 < shell < 1.0:
        # the shell that is left: patches over the lower part, fewer as it is peeled
        for i in range(7):
            if rnd(seed, i) > shell:
                continue
            a = 2.0 * math.pi * rnd(seed, 20 + i)
            px, py = x + math.cos(a) * s * 0.24, cy + abs(math.sin(a)) * ry * 0.5
            R.c.drawOval(skia.Rect.MakeLTRB(px - s * 0.16, py - s * 0.12, px + s * 0.16, py + s * 0.12),
                         skia.Paint(AntiAlias=True, Color=sk(brown if shell >= 0.5 else brown, 0.95)))
    elif shell <= 0.0 and left < 0.98:
        # the yolk showing in the bitten end
        R.c.drawOval(skia.Rect.MakeLTRB(x - s * 0.2, cy - ry + s * 0.02, x + s * 0.2, cy - ry + s * 0.16),
                     skia.Paint(AntiAlias=True, Color=sk(hexc("#F2C24A"))))


# ---------------------------------------------------------------------------------------------
# the train (P24): the carriage, side on like a doll's house, and the land in its windows
# ---------------------------------------------------------------------------------------------
WIN = (420.0, 150.0, 1500.0, 650.0)          # the big window of his bay (screen = world)
WIN_L = (-120.0, 150.0, 250.0, 650.0)        # the bays to either side
WIN_R = (1670.0, 150.0, 2040.0, 650.0)
FLOOR_Y = 884.0
SEAT_Y = 807.0                               # the top of a seat's cushion

TRAIN_WALL = hexc("#ECDDBF")
TRAIN_DADO = hexc("#3E6E66")
SEAT = hexc("#743A34")


def carriage(F, L):
    """The carriage's inside (anchor: top left of the frame): the far wall with three windows cut
    out, the luggage rack, the ceiling, the floor and the cut edge of the floor at the bottom."""
    def build_(R: Relief):
        W, Hh = 1920.0, 1080.0
        with R.part(0.0):
            R.box(-40, 0, W + 40, FLOOR_Y - 40, TRAIN_WALL, bevel=0.0)
        build.wall_texture(R, -40, 110, W + 40, FLOOR_Y - 40, TRAIN_WALL, seed=5, stains=0.3)
        # the dado below the windows
        with R.part(1.5):
            R.box(-40, 700, W + 40, FLOOR_Y - 40, TRAIN_DADO, bevel=1.5)
        R.line([(-40, 700), (W + 40, 700)], 3.0, dz=1.6)
        # the ceiling's curve, the rack and its brackets
        with R.part(8.0):
            sh = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, 100)],
                                                [sk(shade(TRAIN_WALL, 0.05)), sk(shade(TRAIN_WALL, -0.04))], None)
            R.slab([(-40, -10), (W + 40, -10), (W + 40, 86), (-40, 86)], None, bevel=14.0,
                   paint=skia.Paint(AntiAlias=True, Shader=sh))
        rail = hexc("#B9B6AE")
        with R.part(16.0):
            R.limb([(-40, 122), (W + 40, 122)], [3.4, 3.4], rail)
            R.limb([(-40, 104), (W + 40, 104)], [2.6, 2.6], rail)
            for x in (330.0, 1585.0):
                R.limb([(x, 96), (x - 14, 126), (x, 136)], [3.0, 3.0, 3.0], rail)
        # things on the rack: a bag, a box tied with string, a rolled mat
        with R.part(22.0):
            R.box(520, 70, 650, 118, hexc("#5E6E52"), bevel=8.0, rad=10.0)
            R.box(1180, 64, 1320, 118, hexc("#B88E5E"), bevel=5.0, rad=4.0)
            R.box(770, 52, 930, 118, hexc("#4F6E8E"), bevel=9.0, rad=9.0)
            R.ball(1390, 100, 60, 18, hexc("#7A8A5E"))
            R.ball(150, 96, 70, 22, hexc("#8C5A48"))
        R.line([(1250, 64), (1250, 118)], 2.0, dz=1.2)
        # the window openings, their frames and the curtains tied at the side
        for (l, t, r, b) in (WIN, WIN_L, WIN_R):
            with R.part(6.0):
                R.box(l - 18, t - 18, r + 18, b + 18, hexc("#CFCBC2"), bevel=6.0, rad=26.0)
            pe = skia.Paint(AntiAlias=True, Color=skia.ColorTRANSPARENT)
            pe.setBlendMode(skia.BlendMode.kClear)
            R.c.drawRoundRect(skia.Rect.MakeLTRB(l, t, r, b), 20, 20, pe)
            with R.part(9.0):
                # the sash rail low across the glass and the sill
                R.box(l, 398, r, 410, hexc("#D9D6CE"), bevel=3.0)
                R.box(l - 26, b + 10, r + 26, b + 26, hexc("#BDB8AE"), bevel=4.0, rad=3.0)
            pe2 = skia.Paint(AntiAlias=True, Color=skia.ColorTRANSPARENT)
            pe2.setBlendMode(skia.BlendMode.kClear)
            R.c.drawRect(skia.Rect.MakeLTRB(l + 2, t + 2, r - 2, 396), pe2)
            R.c.drawRect(skia.Rect.MakeLTRB(l + 2, 412, r - 2, b - 2), pe2)
        cur = hexc("#E4D3A8")
        for (x0, x1) in ((WIN[0] - 30, WIN[0] + 60), (WIN[2] - 60, WIN[2] + 30), (WIN_L[2] - 50, WIN_L[2] + 30),
                         (WIN_R[0] - 30, WIN_R[0] + 50)):
            with R.part(14.0):
                ws = (0.3, 0.18, 0.34, 0.18)
                acc = 0.0
                for k in range(4):
                    xx = x0 + (x1 - x0) * (acc + ws[k] / 2)
                    acc += ws[k]
                    rr = (x1 - x0) * ws[k] * 0.55
                    R.limb([(xx, 140), (lerp(xx, (x0 + x1) / 2, 0.5), 330), (lerp(xx, (x0 + x1) / 2, 0.8), 420),
                            (lerp(xx, (x0 + x1) / 2, 0.3) + (k - 1.5) * 6, 520 + 14 * k)],
                           [rr, rr * 0.9, rr * 0.45, rr * 1.1], shade(cur, -0.035 * (k % 2) + 0.01 * k))
                R.limb([(x0, 418), (x1, 418)], [4.0, 4.0], hexc("#A8553E"))
        # the floor, toward us, and the cut edge of the carriage at the bottom
        sh = skia.GradientShader.MakeLinear([skia.Point(0, FLOOR_Y - 40), skia.Point(0, 1010)],
                                            [sk(hexc("#8E7458")), sk(hexc("#A88A66")), sk(hexc("#7E654C"))],
                                            [0.0, 0.5, 1.0])
        R.c.drawRect(skia.Rect.MakeLTRB(-40, FLOOR_Y - 40, W + 40, 1010), skia.Paint(Shader=sh))
        X, Y = R.grid()
        R.field(np.where((Y > FLOOR_Y - 40) & (Y < 1010), (Y - FLOOR_Y + 40) * 1.2 + 2.0, 0.0).astype(np.float32))
        for i in range(1, 5):
            yy = FLOOR_Y - 40 + (1010 - FLOOR_Y + 40) * (i / 5) ** 1.2
            R.line([(-40, yy), (W + 40, yy)], 1.4, dz=-0.8)
        with R.part(160.0):
            R.box(-40, 1006, W + 40, 1100, hexc("#2C2A30"), bevel=6.0)
            R.box(-40, 1000, W + 40, 1014, hexc("#4A5A58"), bevel=3.0)

    return F.relief(("carriage", 1), 1920.0, 1080.0, build_, L, paint=0.8, ao=0.6, shadow=0.6)


def train_seat(F, L, facing: int = 1, cushion: float = 270.0):
    """A pair seat side on: its high padded back on the side it is faced away from, the cushion
    with its front roll, a white cloth over the top of the back, the dark under it and its iron
    legs; anchored at the floor under the back's foot."""
    def build_(R: Relief):
        s = -facing
        bx0, bx1 = (-34.0, 34.0)
        top = SEAT_Y - 238.0 - FLOOR_Y
        cy0 = -(FLOOR_Y - SEAT_Y)
        cx0, cx1 = (bx1 - 14, bx1 + cushion) if facing > 0 else (bx0 - cushion, bx0 + 14)
        dark = hexc("#3A2624")
        with R.part(20.0):
            R.box(min(cx0, bx0) + 10, cy0 + 20, max(cx1, bx1) - 10, -6, dark, bevel=3.0)
        with R.part(26.0):
            for x in (cx0 + 26, cx1 - 26):
                R.limb([(x, cy0 + 36), (x + 6 * facing, -2)], [3.4, 3.0], hexc("#77736E"))
                R.ball(x + 6 * facing, -2, 6, 3, hexc("#5E5A56"))
        with R.part(34.0):
            # the back: padded, a little narrower at the top
            P = [(bx0 + 4, top + 26), (bx0 + 8 * s + 4, top), (bx1 + 8 * s - 4, top), (bx1 - 4, top + 26),
                 (bx1, -40), (bx0, -40)]
            R.slab(_rounded(P, 20.0), SEAT, bevel=18.0)
        for i in range(4):
            R.line([(bx0 + 8, top + 70 + i * 52), (bx1 - 8, top + 70 + i * 52)], 2.0, dz=-2.0, blur=1.0)
        with R.part(48.0):
            R.box(bx0 - 6 + 8 * s, top - 6, bx1 + 6 + 8 * s, top + 64, hexc("#F1ECE0"), bevel=7.0, rad=16.0)
        R.line([(bx0 + 8 * s, top + 52), (bx1 + 8 * s, top + 52)], 2.0, dz=-1.0, blur=1.0)
        with R.part(56.0):
            R.box(cx0, cy0 - 8, cx1, cy0 + 30, SEAT, bevel=13.0, rad=15.0)
        with R.part(62.0):
            fx = cx1 if facing > 0 else cx0
            R.limb([(fx - facing * 6, cy0 - 2), (fx - facing * 6, cy0 + 26)], [15, 15], shade(SEAT, -0.04))
    w = cushion + 160.0
    return F.relief(("tseat", facing, round(cushion), 2), 2 * w, 330.0, build_, L, ox=w, oy=310.0, paint=0.6)


def _rounded(P, r: float) -> skia.Path:
    """A closed path through P with its corners rounded by r."""
    pa = skia.Path()
    n = len(P)
    pts = [np.asarray(p, dtype=np.float64) for p in P]
    for i in range(n):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
        u = (a - b) / (np.linalg.norm(a - b) + 1e-9)
        v = (c - b) / (np.linalg.norm(c - b) + 1e-9)
        rr = min(r, np.linalg.norm(a - b) * 0.45, np.linalg.norm(c - b) * 0.45)
        p0, p1 = b + u * rr, b + v * rr
        if i == 0:
            pa.moveTo(*p0)
        else:
            pa.lineTo(*p0)
        pa.quadTo(float(b[0]), float(b[1]), float(p1[0]), float(p1[1]))
    pa.close()
    return pa


def train_table(F, L):
    """The small table under the window, fixed to the wall on a bracket, with a jar of tea and a
    folded napkin (anchor: the middle of its top's front edge)."""
    def build_(R: Relief):
        with R.part(16.0):
            R.limb([(-20, 6), (-20, 70)], [5, 4], hexc("#8E8A84"))
            R.limb([(-20, 70), (90, 6)], [3.5, 3.5], hexc("#8E8A84"))
        with R.part(30.0):
            R.box(-140, -14, 140, 6, hexc("#B08458"), bevel=5.0, rad=4.0)
            R.box(-140, 2, 140, 10, hexc("#8E6A48"), bevel=2.0)
        with R.part(44.0):
            R.box(68, -84, 106, -14, hexc("#D2B36A"), bevel=9.0, rad=7.0)
            R.box(66, -94, 108, -80, hexc("#C8362E"), bevel=3.0, rad=3.0)
        with R.part(36.0):
            R.ball(30, -24, 20, 12, hexc("#C8463A"))
        with R.part(34.0):
            R.box(-112, -22, -42, -14, hexc("#F1ECE0"), bevel=2.0)
    return F.relief(("ttable", 2), 340.0, 220.0, build_, L, ox=170.0, oy=120.0, paint=0.5)


def floor_things(F, L):
    """What stands on the carriage's floor (anchor: x 0 at the floor line): a striped woven bag
    under the far seat and a thermos flask."""
    def build_(R: Relief):
        with R.part(30.0):
            R.box(1250, -70, 1390, 6, hexc("#E4DED2"), bevel=12.0, rad=14.0)
        for i, yy in enumerate((-52, -28)):
            R.c.drawRect(skia.Rect.MakeLTRB(1252, yy, 1388, yy + 9),
                         skia.Paint(AntiAlias=True, Color=sk(hexc("#C8463A" if i == 0 else "#3E66A8"), 0.9)))
        R.line([(1262, -70), (1300, -92), (1340, -92), (1378, -70)], 3.0, dz=2.0)
        with R.part(40.0):
            R.box(1500, -86, 1530, 4, hexc("#D2533E"), bevel=8.0, rad=10.0)
            R.box(1503, -98, 1527, -84, hexc("#E9E4D8"), bevel=4.0, rad=4.0)
    return F.relief(("tfloor", 1), 1920.0, 140.0, build_, L, ox=0.0, oy=110.0, paint=0.5)


def train_dist():
    """Distance the train has travelled (layer-1 world units) since 146 s: brisk over the land,
    slower over the bridge so that its girders pass like slow pages."""
    from bc.kit.gait import speed_keys
    return speed_keys([(146.0, 520.0), (154.4, 520.0), (155.8, 300.0), (166.0, 300.0)])


def crop_fields(L, top: float, bottom: float, seed: int, cols=("#7FA650", "#A9B85A", "#6E9A48", "#C8BE6A")):
    """A band painter (relief=True) for the plain: long strips of crops of different greens and
    yellows, row behind row, their furrows running along, a line of grass between strips."""
    cols = [hexc(c) for c in cols]

    def painter(R: Relief, xa: float, xb: float):
        rows = 6
        edges = [top + (bottom - top) * ((i / rows) ** 1.6) for i in range(rows + 1)]
        R.ramp(1.2, top)
        for i in range(rows):
            y0, y1 = edges[i], edges[i + 1]
            seg = 300.0 + 500.0 * rnd(seed, 10 + i)
            g0, g1 = int(math.floor((xa - seg) / seg)), int(math.ceil((xb + seg) / seg))
            for g in range(g0, g1 + 1):
                sd = g * 71 + i * 313 + seed * 7
                x0 = g * seg + seg * 0.4 * rnd(seed, 30 + i)
                col = shade(cols[int(rnd(sd, 1) * len(cols))], 0.04 * (rnd(sd, 2) - 0.5))
                with R.part(1.0 + i):
                    R.box(x0, y0, x0 + seg + 2, y1, col, bevel=(y1 - y0) * 0.3)
                nf = max(1, int((y1 - y0) / 5.0))
                for k in range(nf):
                    yy = y0 + (y1 - y0) * (k + 0.5) / nf
                    R.line([(x0, yy), (x0 + seg, yy)], 1.2 + 0.2 * i, dz=-0.5)
            R.line([(xa - 10, y1), (xb + 10, y1)], 2.0 + 0.6 * i, dz=1.2)
    return painter


def water(F, x0: float, x1: float, y0: float, y1: float, L, a: float = 1.0) -> None:
    """Open water from x0 to x1 (current layer): the sky in it, lighter far off, and long slow
    glints drifting on it (live; cheap)."""
    if x1 <= x0:
        return
    far = mix(L.sky[3], L.sky[2], 0.5)
    near = shade(mix(L.sky[1], L.sky[0], 0.4), -0.08)
    lin(F.c, np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]]), (0.0, y0), (0.0, y1),
        [mix(far, (1, 1, 1), 0.15), far, near], [0.0, 0.25, 1.0], a)
    p = skia.Paint(AntiAlias=True, Color=sk(mix(L.sun, (1, 1, 1), 0.4), 0.22 * a))
    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 1.2))
    l, _t, r, _b = F.view(40.0)
    for i in range(60):
        yy = y0 + (y1 - y0) * (i / 60.0) ** 1.4
        ln = 30.0 + 140.0 * rnd(7, i) * (0.3 + (yy - y0) / (y1 - y0))
        xx = l + ((rnd(8, i) * 3000.0 + F.t * 9.0 * (1 + rnd(9, i))) % (r - l + 200.0)) - 100.0
        if xx + ln < x0 or xx > x1:
            continue
        F.c.drawRect(skia.Rect.MakeLTRB(max(x0, xx), yy, min(x1, xx + ln), yy + 1.2 + (yy - y0) * 0.012), p)


def reeds(F, key, L, w: float = 160.0, h: float = 46.0, seed: int = 0):
    """A clump of reeds at the water's edge (anchor: middle of its foot)."""
    def build_(R: Relief):
        for i in range(int(w / 5.0)):
            x = -w / 2 + w * rnd(seed, i)
            hh = h * (0.5 + 0.5 * rnd(seed, 50 + i))
            with R.part(4.0 + 4.0 * rnd(seed, 90 + i)):
                R.limb([(x, 2), (x + hh * 0.15 * (rnd(seed, 70 + i) - 0.4), -hh)], [1.6, 0.6],
                       shade(hexc("#7E9A4E"), 0.08 * (rnd(seed, 30 + i) - 0.5)))
    return F.relief(("reeds", key, round(w), round(h), seed), w + 30, h + 20, build_, L, ox=w / 2 + 15, oy=h + 10,
                    paint=0.4)


def girder(c, x0: float, y0: float, x1: float, y1: float, w: float, col, L) -> None:
    """One member of the bridge's truss, a steel bar seen from very near: dark, its upper edge
    catching the sky."""
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * w / 2, dx / ln * w / 2
    P = np.array([[x0 + nx, y0 + ny], [x1 + nx, y1 + ny], [x1 - nx, y1 - ny], [x0 - nx, y0 - ny]])
    lin(c, P, (x0 + nx, y0 + ny), (x0 - nx, y0 - ny), [shade(col, 0.12), col, shade(col, -0.12)], [0.0, 0.3, 1.0])
    for k in range(int(ln / 60.0)):
        u = (k + 0.5) / int(ln / 60.0)
        oval(c, x0 + dx * u, y0 + dy * u, w * 0.12, w * 0.12, shade(col, 0.2), 0.8)


# ---------------------------------------------------------------------------------------------
# the campus: the gate and the ginkgo avenue (P25, P27, P28, P34, P35)
# ---------------------------------------------------------------------------------------------
# World (layer-1 units). The avenue runs between two gates: he comes in at the first (P25), walks
# the Girl to her dorm in the middle (P27, P28), and leaves by the second (P34, P35), beyond which
# the street has the subway's steps. Left is back and right is forward, as everywhere in the film.
GATE1, GATE2 = 900.0, 4600.0
DORM_X = 3250.0
LAMPS = tuple(1260.0 + 520.0 * k for k in range(7))          # along the avenue's back edge
STREET_LAMPS = (380.0, -300.0, 5020.0, 5640.0)
SUBWAY = (5180.0, 5480.0)                                     # the stairwell's two ends
GROUND_Y = 860.0                                              # the walk's back edge
GOLD = hexc("#E8B93C")
GREEN = hexc("#79A24A")
STONE = hexc("#E9E2D4")


def p_at(x1: float, p: float, cref: float) -> float:
    """The x in a layer of parallax p that lines up with layer-1 x1 when the camera is at cref."""
    return x1 - (1.0 - p) * (cref - 960.0)


def gate(F, L, w: float = 660.0, h: float = 450.0):
    """The university's gate, frontal: four white stone pillars, a wide middle opening and two
    narrow ones, little tiled roofs with lifted eaves, a dark red plaque that carries marks, not
    words. Anchored at the middle of its foot."""
    roofc, red, gold = hexc("#4A5162"), hexc("#7A3A32"), hexc("#D9B45A")

    def roof(R, cx, y, half, depth, seed):
        P = [(cx - half - 26, y + 4), (cx - half, y - depth * 0.5), (cx - half * 0.4, y - depth),
             (cx + half * 0.4, y - depth), (cx + half, y - depth * 0.5), (cx + half + 26, y + 4)]
        with R.part(30.0):
            R.slab(_rounded(P, 10.0), roofc, bevel=8.0)
        build.tiles(R, [(cx - half - 20, y), (cx + half + 20, y), (cx + half * 0.4, y - depth + 4),
                        (cx - half * 0.4, y - depth + 4)], roofc, rows=4, pitch=depth / 4.0, seed=seed, z=36.0)
        with R.part(40.0):
            R.limb([(cx - half * 0.42, y - depth - 2), (cx + half * 0.42, y - depth - 2)], [6, 6], shade(roofc, -0.1))

    def build_(R: Relief):
        xi, xo = 150.0, w / 2 - 28.0
        ti, to = -h + 120.0, -h + 210.0
        for x, top in ((-xo, to), (-xi, ti), (xi, ti), (xo, to)):
            with R.part(20.0):
                R.box(x - 24, top, x + 24, 0, STONE, bevel=10.0, rad=3.0)
            with R.part(26.0):
                R.box(x - 32, -46, x + 32, 0, shade(STONE, -0.06), bevel=6.0, rad=3.0)
                R.box(x - 30, top - 6, x + 30, top + 18, shade(STONE, 0.02), bevel=5.0, rad=2.0)
        with R.part(22.0):
            R.box(-xi - 10, ti + 16, xi + 10, ti + 50, STONE, bevel=8.0)
            R.box(-xi, ti + 120, xi, ti + 146, STONE, bevel=7.0)
            for s in (-1, 1):
                R.box(min(s * xi, s * xo) - 6, to + 16, max(s * xi, s * xo) + 6, to + 44, STONE, bevel=7.0)
        with R.part(30.0):
            R.box(-78, ti + 56, 78, ti + 114, red, bevel=5.0, rad=3.0)
        with R.part(34.0):
            R.box(-60, ti + 66, 60, ti + 104, shade(red, -0.08), bevel=3.0, rad=2.0)
        for i in range(3):
            R.c.drawOval(skia.Rect.MakeXYWH(-46 + i * 36, ti + 78, 20, 14), skia.Paint(AntiAlias=True, Color=sk(gold)))
        R.line([(-70, ti + 60), (70, ti + 60)], 2.0, dz=1.0)
        roof(R, 0.0, ti + 16, xi + 30, 70.0, 3)
        for s in (-1, 1):
            roof(R, s * (xi + xo) / 2, to + 16, (xo - xi) / 2 + 26, 50.0, 4 + s)
        for x in (-xo, -xi, xi, xo):
            R.line([(x - 12, -60), (x - 12, ti + 40)], 1.4, dz=-0.8)

    return F.relief(("gate", round(w), round(h)), w + 160, h + 60, build_, L, ox=w / 2 + 80, oy=h + 30, paint=0.8)


def doorway(F, L, w: float = 120.0, h: float = 190.0):
    """The dorm's entrance: two steps, a frame and a little canopy round an opening (left
    transparent: the light inside is drawn live). Anchored at the middle of its foot."""
    def build_(R: Relief):
        frame, step = hexc("#D9CDB6"), hexc("#B9B2A6")
        with R.part(10.0):
            R.box(-w / 2 - 22, -h - 18, -w / 2, 0, frame, bevel=5.0)
            R.box(w / 2, -h - 18, w / 2 + 22, 0, frame, bevel=5.0)
            R.box(-w / 2 - 22, -h - 18, w / 2 + 22, -h, frame, bevel=5.0)
        with R.part(24.0):
            R.box(-w / 2 - 44, -h - 46, w / 2 + 44, -h - 22, hexc("#8E9AA8"), bevel=6.0, rad=3.0)
        with R.part(14.0):
            R.box(-w / 2 - 34, -12, w / 2 + 34, 0, step, bevel=3.0)
            R.box(-w / 2 - 20, -22, w / 2 + 20, -11, shade(step, 0.04), bevel=3.0)
    return F.relief(("doorway", round(w), round(h)), w + 120, h + 80, build_, L, ox=w / 2 + 60, oy=h + 60, paint=0.5)


def dorm(F, L, lit: float):
    """The girls' dorm along the avenue: five floors of windows, a lit window here and there at
    night (anchored at the middle of its foot; the doorway is laid over its middle)."""
    return build.block(F, 640.0, 470.0, L, floors=5, bays=7, seed=12, wall="#D9C4AA", lit=lit, door=None,
                       roof="tile", roof_col="#6A5048", stains=0.5)


def subway(F, L):
    """The subway's entrance in the street: a glass canopy over the head of the steps and the
    steps going down to the right into the dark (anchor: the head of the steps at the ground)."""
    span = SUBWAY[1] - SUBWAY[0]

    def build_(R: Relief):
        dark = hexc("#2E2C34")
        with R.part(0.0):
            R.box(-10, 0, span + 10, 330, dark, bevel=0.0)
        n = 12
        for i in range(n):
            x0 = i * span / n
            y0 = 8 + i * 300.0 / n
            with R.part(4.0 + i):
                R.box(x0, y0, span + 10, y0 + 300.0 / n + 2, shade(hexc("#A49E96"), -0.05 * i), bevel=2.0)
        with R.part(30.0):
            R.limb([(-20, -150), (-20, 4)], [4, 4], hexc("#5E6670"))
            R.limb([(span + 30, -150), (span + 30, 4)], [4, 4], hexc("#5E6670"))
            R.box(-60, -176, span + 70, -150, hexc("#6E7884"), bevel=5.0, rad=4.0)
        R.e.drawRect(skia.Rect.MakeLTRB(-50, -170, span + 60, -156), skia.Paint(Color=sk(hexc("#CFE6F4"), 0.55)))
        R.e.drawRect(skia.Rect.MakeLTRB(span * 0.6, 220, span + 8, 320), skia.Paint(Color=sk(hexc("#FFE6B0"), 0.5)))
    return F.relief(("subway", round(span), 2), span + 200, 560, build_, L, ox=100.0, oy=200.0, paint=0.5)


def subway_front(F, L):
    """The low wall in front of the stairwell and its railing: drawn after the walker, so that
    he goes down behind it."""
    span = SUBWAY[1] - SUBWAY[0]

    def build_(R: Relief):
        with R.part(40.0):
            R.box(-30, 22, span + 40, 300, hexc("#B7AFA4"), bevel=8.0, rad=3.0)
            R.box(-34, 14, span + 44, 30, hexc("#CFC8BC"), bevel=4.0)
        with R.part(50.0):
            R.limb([(-20, 14), (-20, -56), (span + 30, -56), (span + 30, 14)], [3, 3, 3, 3], hexc("#7A848E"))
            for i in range(1, 6):
                x = -20 + (span + 50) * i / 6
                R.limb([(x, 14), (x, -56)], [1.8, 1.8], hexc("#7A848E"))
    return F.relief(("subway_front", round(span), 2), span + 200, 400, build_, L, ox=100.0, oy=80.0, paint=0.5)


def leaf_ground(L, y: float, depth: float, seed: int, leaves: float, kind: str = "stone", earth="#B49A7C",
                grass="#7A9A4A"):
    """The walk's ground (nature.ground) with fallen ginkgo leaves scattered over it."""
    base = nature.ground(L, y, depth, seed, earth=earth, grass=grass, stones=0.0, kind=kind, below=230.0,
                         flowers=("#F2C94C", "#E8B93C", "#F4EFE0"))

    def painter(R: Relief, xa: float, xb: float):
        base(R, xa, xb)
        if kind == "floor":
            gr = hexc(grass)
            nature.grass_tufts(R, xa, xb, y + depth + 4.0, seed + 12, gr, hgt=20.0, per=0.3, z=depth * 1.5 + 6.0,
                               flowers=("#F2C94C", "#F4EFE0"))
            for row in range(1, 7):
                yy = y + depth + 4.0 + 230.0 * (row / 7.0) ** 1.2
                nature.grass_tufts(R, xa, xb, yy, seed + 13 + row, shade(gr, -0.03 * row), hgt=22.0 + 5.0 * row,
                                   per=0.3, jitter=10.0, z=depth * 1.5 + 6.0 + row * 9.0)
        if leaves <= 0:
            return
        g0, g1 = int(math.floor(xa / 7.0)) - 1, int(math.ceil(xb / 7.0)) + 1
        for g in range(g0, g1):
            sd = g * 37 + seed * 101
            if rnd(sd, 1) > leaves:
                continue
            x = g * 7.0 + 7.0 * rnd(sd, 2)
            yy = y + depth * rnd(sd, 3) ** 0.7 + (rnd(sd, 6) * 90.0 if rnd(sd, 7) < 0.3 else 0.0)
            cc = shade(GOLD, 0.12 * (rnd(sd, 4) - 0.5), 1.0, 0.12 * (rnd(sd, 5) - 0.5))
            R.c.drawOval(skia.Rect.MakeLTRB(x - 6.0, yy - 2.6, x + 6.0, yy + 2.6),
                         skia.Paint(AntiAlias=True, Color=sk(cc, 0.95)))
            R.dab(x, yy, 5.5, 2.6, 0.0, dz=0.8)
    return painter


def lamp_light(F, x: float, y: float, k: float, hgt: float = 300.0) -> None:
    """A lamp's own light (live): its lantern lit, the glow round it and the pool on the ground."""
    if k <= 0.003:
        return
    c = F.c
    warm = hexc("#FFD9A0")
    c.drawRoundRect(skia.Rect.MakeLTRB(x - 11, y - hgt - 2, x + 11, y - hgt + 18), 5, 5,
                    skia.Paint(AntiAlias=True, Color=sk(hexc("#FFF0C8"), clamp(k))))
    glow(c, x, y - hgt + 8, 130.0, warm, 0.5 * k)
    glow(c, x, y - hgt + 8, 40.0, (1.0, 0.95, 0.8), 0.7 * k)
    glow(c, x, y - hgt * 0.45, 260.0, warm, 0.1 * k)
    glow(c, x, y + 22.0, 300.0, warm, 0.42 * k, sy=0.16)


def cyclist(F, x: float, y: float, h: float, t: float, look, face: int, seed: int = 0, L=None) -> None:
    """Someone riding a bicycle past (small, far): the bike in strokes, the rider pedalling, each
    foot on its pedal through the crank's turn (no foot slides: the pedals carry them)."""
    from bc.kit.figure import HALF_PI, figure
    c = F.c
    r = 0.2 * h
    crank = 2.0 * math.pi * t * 1.1 + seed
    rear, front = x - face * 0.32 * h, x + face * 0.36 * h
    col = hexc(("#3E6E8E", "#8E3E3A", "#4E6E4A", "#5A5A62")[seed % 4])
    dark = (0.18, 0.18, 0.2)
    for wx in (rear, front):
        p = skia.Paint(AntiAlias=True, Color=sk(dark), StrokeWidth=max(1.2, 0.018 * h))
        p.setStyle(skia.Paint.kStroke_Style)
        c.drawCircle(wx, y - r, r, p)
    bb = (x + face * 0.02 * h, y - r * 0.95)
    seatp = (x - face * 0.08 * h, y - 0.5 * h)
    head = (front - face * 0.05 * h, y - 0.56 * h)
    stroke(c, np.array([[rear, y - r], bb, seatp, [rear, y - r]]), 0.024 * h, col)
    stroke(c, np.array([bb, head, [front, y - r]]), 0.024 * h, col)
    stroke(c, np.array([seatp, head]), 0.022 * h, col)
    leg = 0.44 * h
    cu = (bb[0], bb[1])
    P = Pose(yaw=HALF_PI * face, pu=0.07, lean=0.32, hp=-0.1)
    # pedals in body space: forward and up in leg lengths from the ground point under the pelvis
    cf = (cu[0] - (x - face * 0.06 * h)) * face / leg
    cv = (y - cu[1]) / leg
    rr = 0.13
    lf = (cf + rr * math.cos(crank), cv + rr * math.sin(crank) + 0.04)
    rf = (cf + rr * math.cos(crank + math.pi), cv + rr * math.sin(crank + math.pi) + 0.04)
    P = P.but(lf=lf, rf=rf, lh=(0.78, -0.3, 0.12), rh=(0.78, -0.3, 0.12))
    figure(F, x - face * 0.06 * h, y, h, P, look, seed=seed, shadow=0.0, light=L)


def avenue_back(F, L, season: str, t: float, lamps=None, bikes: bool = False, gold_tree: float = 0.0,
                dorm_lit: float = 0.0, door_lit: float = 0.0, sun=None, clouds: bool = True, sky_light=None) -> None:
    """Everything of the campus behind the people (F.cam set by the caller): sky, far city,
    campus buildings, the back row of ginkgos, the walk with its gates, lamps, dorm and the
    subway's steps. season: 'gold' (autumn), 'winter' (bare, night), 'june' (green). lamps(i, x)
    gives each lamp's light 0..1. gold_tree: the one ginkgo by the second gate turning gold."""
    from bc.kit.stage import band
    lamps = lamps or (lambda i, x: 0.0)
    night = L.night
    with F.layer(0.0):
        Lsky = sky_light or L
        nature.sky(F, -200.0, 700.0, Lsky)
        if sun is not None:
            nature.sun(F, sun[0], sun[1], 28.0, Lsky)
        if night > 0.5:
            nature.stars(F, 90, -400.0, 2400.0, -100.0, 560.0, a=0.7 * night, seed=21)
    if clouds:
        with F.layer(0.02):
            nature.clouds(F, [(300.0, 250.0, 560.0, 170.0, "cumulus", 23), (1350.0, 180.0, 700.0, 200.0, "cumulus", 25),
                              (2100.0, 330.0, 500.0, 90.0, "bank", 27), (-300.0, 380.0, 520.0, 80.0, "bank", 29)],
                          L, drift=2.5, a=1.0 - 0.6 * night)
    far = shade(mix(L.sky[2], L.haze, 0.55), -0.06)
    with F.layer(0.06):
        band(F, "av_m", -2000, 4000, 420, 700, nature.mountains(L, 640.0, 150.0, 41, far, wl=900.0, sharp=0.4),
             relief=True, fog=0.45, paint=1.6, ao=0.3, shadow=0.3, rim=0.6)
        for i in range(16):
            x = -600.0 + i * 230.0 + 90.0 * rnd(43, i)
            hh = 120.0 + 160.0 * rnd(44, i)
            F.blit(build.block(F, 70.0 + 50.0 * rnd(45, i), hh, L, floors=max(4, int(hh / 22)), bays=3, seed=80 + i,
                               fog=0.55, wall="#D9DDE2", lit=0.5 * night, door=None, stains=0.0), x, 660.0)
        nature.mist(F, 650.0, 40.0, a=0.35 * (1.0 - night), seed=44)
    with F.layer(0.25):
        band(F, "av_h", -2000, 5000, 600, 760, nature.hills(L, 724.0, 50.0, 47, hexc("#6E9A5A"),
                                                          wood=hexc("#5E8A4A") if season != "gold" else hexc("#C9A23E")),
             relief=True, fog=0.3, paint=1.0)
        F.blit(build.block(F, 230.0, 470.0, L, floors=8, bays=3, seed=50, wall="#E6D6BC", roof="tile",
                           roof_col="#5A5060", lit=0.7 * night, door=None, fog=0.25), 1250.0, 728.0)
        F.blit(build.block(F, 620.0, 260.0, L, floors=4, bays=8, seed=51, wall="#C98A6A", roof="tile",
                           roof_col="#5A5060", lit=0.6 * night, door=None, fog=0.25), 520.0, 730.0)
        F.blit(build.block(F, 560.0, 300.0, L, floors=4, bays=7, seed=52, wall="#E9DDC8", roof="flat",
                           lit=0.6 * night, door=None, fog=0.25), 2050.0, 730.0)
        F.blit(build.block(F, 700.0, 280.0, L, floors=4, bays=9, seed=53, wall="#C98A6A", roof="tile",
                           roof_col="#5A5060", lit=0.6 * night, door=None, fog=0.25), 2900.0, 730.0)
    leaf = {"gold": GOLD, "winter": GOLD, "june": GREEN}[season]
    bare = season == "winter"
    with F.layer(0.5):
        band(F, "av_l", -2000, 6000, 760, 860, leaf_ground(L, 778.0, 26.0, 55, 0.2 if season == "gold" else 0.0,
                                                           kind="floor", earth="#8EA05A", grass="#6E9048"),
             relief=True, paint=0.8)
        for i in range(10):
            x = -200.0 + i * 470.0 + 160.0 * rnd(56, i)
            F.blit(nature.tree(F, "ginkgo" if 300 < x < 2800 else "plane", 210.0 + 70.0 * rnd(57, i), 60 + i, L,
                               leaf=leaf if 300 < x < 2800 else None, bare=bare, fog=0.12), x, 782.0,
                   skew=nature.sway(t, 60 + i, 0.006))
        if bikes:
            from bc.kit.cast import crowd_look
            for i in range(4):
                face = 1 if i % 2 == 0 else -1
                v = 150.0 + 40.0 * rnd(58, i)
                span = 3400.0
                x = -600.0 + ((rnd(59, i) * span + face * v * t) % span)
                cyclist(F, x, 806.0, 130.0, t, crowd_look(30 + i, heads=4.8), face, seed=i, L=L)
    with F.layer(0.8):
        g1, g2 = p_at(GATE1 + 60.0, 0.8, 1300.0), p_at(GATE2 - 60.0, 0.8, 4500.0)
        for i in range(24):
            x = -400.0 + i * 300.0 + 90.0 * rnd(61, i)
            inside = g1 < x < g2
            hh = 400.0 + 80.0 * rnd(62, i)
            spr = nature.tree(F, "ginkgo" if inside else "plane", hh, 70 + i % 9, L, leaf=leaf if inside else None,
                              bare=bare)
            F.blit(spr, x, 852.0, skew=nature.sway(t, 70 + i, 0.007))
    with F.layer(1.0):
        lv = 0.8 if season == "gold" else (0.05 if season == "june" else 0.0)
        band(F, "av_street1", -3000, GATE1, 820, 1100, leaf_ground(L, GROUND_Y, 60.0, 63, 0.03, kind="road",
                                                                  earth="#ACA59C"), relief=True, paint=0.7)
        band(F, "av_walk_" + season, GATE1, GATE2, 820, 1100, leaf_ground(L, GROUND_Y, 60.0, 64, lv, kind="floor",
                                                                          earth="#C2A882"), relief=True, paint=0.7)
        band(F, "av_street2a", GATE2, SUBWAY[0], 820, 1100, leaf_ground(L, GROUND_Y, 60.0, 65, 0.02, kind="road",
                                                                       earth="#ACA59C"), relief=True, paint=0.7)
        band(F, "av_street2b", SUBWAY[1], 9000, 820, 1100, leaf_ground(L, GROUND_Y, 60.0, 66, 0.02, kind="road",
                                                                      earth="#ACA59C"), relief=True, paint=0.7)
        F.blit(subway(F, L), SUBWAY[0], GROUND_Y + 24.0)
        # the special ginkgo by the second gate: green like the rest in June, or gold
        sx = GATE2 - 250.0
        if season == "june":
            if gold_tree < 1.0:
                F.blit(nature.tree(F, "ginkgo", 600.0, 90, L, leaf=GREEN), sx, GROUND_Y - 4.0,
                       skew=nature.sway(t, 90, 0.007))
            if gold_tree > 0.0:
                F.blit(nature.tree(F, "ginkgo", 600.0, 90, L, leaf=GOLD), sx, GROUND_Y - 4.0, a=gold_tree,
                       skew=nature.sway(t, 90, 0.007))
        F.blit(dorm(F, L, dorm_lit), DORM_X, GROUND_Y + 2.0)
        if door_lit > 0:
            c = F.c
            fill(c, np.array([[DORM_X - 60, GROUND_Y - 188], [DORM_X + 60, GROUND_Y - 188], [DORM_X + 60, GROUND_Y - 20],
                              [DORM_X - 60, GROUND_Y - 20]]), mix(hexc("#3A3034"), hexc("#FFD9A0"), door_lit))
            glow(c, DORM_X, GROUND_Y - 100, 220.0, hexc("#FFD9A0"), 0.45 * door_lit)
            glow(c, DORM_X, GROUND_Y + 20, 200.0, hexc("#FFD9A0"), 0.3 * door_lit, sy=0.25)
        else:
            fill(F.c, np.array([[DORM_X - 60, GROUND_Y - 188], [DORM_X + 60, GROUND_Y - 188],
                                [DORM_X + 60, GROUND_Y - 20], [DORM_X - 60, GROUND_Y - 20]]), hexc("#4A4048"))
        F.blit(doorway(F, L), DORM_X, GROUND_Y + 2.0)
        for gx in (GATE1, GATE2):
            F.blit(gate(F, L), gx, GROUND_Y + 14.0)
        for i, x in enumerate(LAMPS + STREET_LAMPS):
            F.blit(build.lamp_post(F, 300.0, L, lit=0.0), x, GROUND_Y + 6.0)
            lamp_light(F, x, GROUND_Y + 6.0, lamps(i, x))
        F.blit(room.bench(F, 200.0, 52.0, L), 2050.0, GROUND_Y + 8.0)
        F.blit(build.bus_stop(F, 240.0, L, col="#3F78B8"), 3720.0, GROUND_Y + 8.0)


def front_trunk(F, L, leaf, bare: bool, seed: int):
    """A tree right in front of the lens: its trunk rising out of the picture, a bough and a few
    clumps of leaves at the top edge (anchor: the trunk's foot, below the frame)."""
    leaf = hexc(leaf)

    def build_(R: Relief):
        bark = hexc("#3A2E2A")
        lean = (rnd(seed, 1) - 0.5) * 60.0
        with R.part(20.0):
            R.limb([(0, 40), (lean * 0.5, -500), (lean, -1300)], [46, 38, 30], bark)
            a = -1.0 if rnd(seed, 2) < 0.5 else 1.0
            R.limb([(lean * 0.7, -900), (lean + a * 160, -1100), (lean + a * 300, -1240)], [18, 12, 8], bark)
        for i in range(5):
            R.line([(-20 + 9 * i + lean * 0.2, -40), (-16 + 9 * i + lean * 0.8, -1100)], 2.5, dz=-2.0, blur=1.0)
        if not bare:
            for i in range(26):
                u = rnd(seed, 10 + i)
                x = lean + (u - 0.5) * 520.0 + (rnd(seed, 30 + i) - 0.5) * 80.0
                y = -1160.0 - 160.0 * rnd(seed, 50 + i) + 120.0 * abs(u - 0.5)
                with R.part(40.0 + 10.0 * rnd(seed, 70 + i)):
                    R.ball(x, y, 46 + 30 * rnd(seed, 90 + i), 34 + 20 * rnd(seed, 110 + i),
                           shade(leaf, -0.12 + 0.1 * (rnd(seed, 130 + i) - 0.5)))
                for j in range(6):
                    R.dab(x + (rnd(seed * 7 + i, j) - 0.5) * 60, y + (rnd(seed * 11 + i, j) - 0.5) * 40, 9, 6,
                          rnd(seed * 13 + i, j) * 3.0, dz=3.0)
    return F.relief(("ftrunk", seed, leaf, bare), 800.0, 1700.0, build_, L, ox=400.0, oy=1450.0, paint=1.2, rim=1.4)


def bough(F, L, leaf, bare: bool = False, seed: int = 0, w: float = 900.0):
    """A ginkgo bough hanging into the top of the picture from the left, in front of everything:
    a dark curving branch, short twigs, and fans of leaves in clusters along them (anchor: where
    it enters the frame, its top left)."""
    leaf = hexc(leaf)

    def fan(R, x, y, s, ang, col, z):
        pa = skia.Path()
        a0, a1 = ang - 0.7, ang + 0.7
        stem = (x - math.cos(ang) * s * 0.5, y - math.sin(ang) * s * 0.5)
        pa.moveTo(x, y)
        pa.lineTo(x + math.cos(a0) * s, y + math.sin(a0) * s)
        pa.quadTo(x + math.cos(ang - 0.3) * s * 1.18, y + math.sin(ang - 0.3) * s * 1.18,
                  x + math.cos(ang) * s * 0.92, y + math.sin(ang) * s * 0.92)
        pa.quadTo(x + math.cos(ang + 0.3) * s * 1.18, y + math.sin(ang + 0.3) * s * 1.18,
                  x + math.cos(a1) * s, y + math.sin(a1) * s)
        pa.close()
        with R.part(z):
            R.slab(pa, col, bevel=s * 0.3)
        R.line([stem, (x, y)], 1.2, dz=0.6)

    def build_(R: Relief):
        bark = hexc("#3A2E2A")
        pts = [(0.0, 0.0), (w * 0.28, 50.0), (w * 0.6, 112.0), (w, 130.0)]
        with R.part(20.0):
            R.limb(pts, [28, 19, 11, 4], bark)
            R.limb([pts[1], (w * 0.42, 150.0), (w * 0.5, 210.0)], [10, 6, 3], bark)
        for k in range(22):
            u = 0.08 + 0.9 * rnd(seed, k)
            bx = float(np.interp(u, [0, 0.28, 0.6, 1], [p[0] for p in pts]))
            by = float(np.interp(u, [0, 0.28, 0.6, 1], [p[1] for p in pts]))
            a = math.pi / 2 + (rnd(seed, 40 + k) - 0.5) * 2.0
            ln = 30.0 + 50.0 * rnd(seed, 60 + k)
            tx, ty = bx + math.cos(a) * ln, by + math.sin(a) * ln
            with R.part(24.0):
                R.limb([(bx, by), ((bx + tx) / 2 + 6, (by + ty) / 2), (tx, ty)], [3.4, 2.4, 1.4], bark)
            if bare:
                continue
            for j in range(7):
                v = rnd(seed * 3 + k, j)
                lx = bx + (tx - bx) * (0.4 + 0.6 * v) + (rnd(seed * 5 + k, j) - 0.5) * 26.0
                ly = by + (ty - by) * (0.4 + 0.6 * v) + (rnd(seed * 7 + k, j) - 0.3) * 24.0
                col = shade(leaf, 0.16 * (rnd(seed * 9 + k, j) - 0.5), 1.0, 0.12 * (rnd(seed * 11 + k, j) - 0.5))
                fan(R, lx, ly, 13.0 + 9.0 * rnd(seed * 13 + k, j), a + (rnd(seed * 17 + k, j) - 0.5) * 1.8, col,
                    28.0 + 8.0 * rnd(seed * 19 + k, j))
    return F.relief(("bough", seed, leaf, bare, round(w), 2), w + 160, 400.0, build_, L, ox=20.0, oy=50.0, paint=0.3,
                    rim=1.6, shadow=0.5)


def avenue_front(F, L, season: str, t: float, gate_lamps: float = 0.0) -> None:
    """The front row of ginkgo trunks and the dark growth in front of the lens."""
    from bc.kit.stage import band
    leaf = {"gold": GOLD, "winter": GOLD, "june": GREEN}[season]
    with F.layer(1.0):
        F.blit(subway_front(F, L), SUBWAY[0], GROUND_Y + 24.0)
    with F.layer(1.3):
        band(F, "av_fr_" + season, -3000, 9000, 950, 1300,
             nature.fringe(L, 1120.0, 140.0, 83, col="#3E5A30" if season != "gold" else "#5A5A2A"),
             relief=True, paint=1.0, rim=1.4)



# ---------------------------------------------------------------------------------------------
# the dorm roof on New Year's Eve (P26)
# ---------------------------------------------------------------------------------------------
FIREWORK_COLS = (hexc("#FFC46A"), hexc("#FF8A7A"), hexc("#9AD8A8"), hexc("#FFE6A0"), hexc("#C9A8FF"),
                 hexc("#7AC8FF"))


def firework(F, x: float, y: float, t0: float, r: float, col, seed: int = 0) -> float:
    """One soft, slow bloom bursting at time t0 at (x, y) (current layer): a faint rising trail
    before it, then sparks opening on a slowing ring, sagging a little and dimming over about three
    seconds; nothing flashes. Returns how bright it is now (for the light it throws)."""
    t = F.t
    c = F.c
    rise = 0.7
    if t < t0 - rise:
        return 0.0
    if t < t0:
        u = (t - (t0 - rise)) / rise
        yy = y + 260.0 * (1.0 - smooth(u))
        stroke(c, np.array([[x, yy + 40.0], [x, yy]]), 2.0, mix(col, (1, 1, 1), 0.5), 0.35 * u, blur=1.5)
        glow(c, x, yy, 10.0, mix(col, (1, 1, 1), 0.6), 0.5 * u)
        return 0.0
    u = t - t0
    life = 3.2
    if u > life:
        return 0.0
    grow = 1.0 - math.exp(-u * 2.4)
    fade = smooth(u / 0.35) * (1.0 - smooth((u - 0.8) / (life - 0.8)))
    rr = r * grow
    sag = 22.0 * u * u
    glow(c, x, y + sag * 0.5, rr * 1.7, col, 0.32 * fade)
    glow(c, x, y + sag * 0.5, rr * 0.5, mix(col, (1, 1, 1), 0.3), 0.18 * fade * (1.0 - grow * 0.6))
    n = 36
    p = skia.Paint(AntiAlias=True, Color=sk(mix(col, (1, 1, 1), 0.35), clamp(0.9 * fade)))
    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 1.6))
    pl = skia.Paint(AntiAlias=True, Color=sk(col, clamp(0.22 * fade)), StrokeWidth=1.6)
    pl.setStyle(skia.Paint.kStroke_Style)
    pl.setStrokeCap(skia.Paint.kRound_Cap)
    pl.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 1.4))
    for i in range(n):
        a = 2.0 * math.pi * (i + 0.3 * rnd(seed, i)) / n
        k = 0.82 + 0.18 * rnd(seed, 40 + i)
        px, py = x + math.cos(a) * rr * k, y + math.sin(a) * rr * k + sag
        tx, ty = x + math.cos(a) * rr * k * 0.8, y + math.sin(a) * rr * k * 0.8 + sag * 0.7
        c.drawLine(tx, ty, px, py, pl)
        mx, my = x + math.cos(a) * rr * k * 0.9, y + math.sin(a) * rr * k * 0.9 + sag * 0.85
        c.drawCircle(mx, my, 1.6, p)
        tw = 0.6 + 0.4 * math.sin(t * 9.0 + i * 1.7) if u > 1.6 else 1.0
        c.drawCircle(px, py, 2.6 * (1.0 - 0.4 * u / life) * tw, p)
    return fade


def roof_set(F, L):
    """The dorm's flat roof at night, side on (anchor: x 0 at the parapet's top line, y the roof
    surface people stand on = FEET_Y): the roof slab, a low parapet along the front, the stair hut
    with its door (lit live by the scene), a water tank on legs, a washing line with a towel."""
    def build_(R: Relief):
        conc = hexc("#9C9AA4")
        with R.part(0.0):
            R.box(-1200, -10, 3200, 60, shade(conc, -0.05), bevel=4.0)
        X, Y = R.grid()
        R.field(np.where((Y > -10) & (Y < 60), (Y + 10) * 1.0, 0.0).astype(np.float32))
        for i in range(12):
            R.line([(-1200 + i * 360, -10), (-1200 + i * 360 + 50, 60)], 1.4, dz=-0.8)
        # the stair hut at the left
        with R.part(20.0):
            R.box(-900, -330, -460, 0, hexc("#C9BFB0"), bevel=6.0)
            R.box(-930, -356, -430, -326, shade(conc, 0.05), bevel=6.0)
        with R.part(14.0):
            R.box(-750, -230, -620, 0, hexc("#3A3238"), bevel=2.0)
        # the water tank on its legs
        with R.part(16.0):
            for x in (840, 1020):
                R.limb([(x, 0), (x, -180)], [6, 6], hexc("#6E6A70"))
            R.box(800, -330, 1060, -170, hexc("#B9B4AE"), bevel=40.0, rad=40.0)
        for i in range(4):
            R.line([(806, -300 + i * 40), (1054, -300 + i * 40)], 1.6, dz=-1.0)
        # the washing line and a towel pegged on it
        with R.part(24.0):
            R.limb([(-380, 0), (-380, -260)], [4, 4], hexc("#6E6A70"))
            R.limb([(120, 0), (120, -260)], [4, 4], hexc("#6E6A70"))
        R.line([(-380, -256), (-130, -240), (120, -256)], 1.6, dz=2.0)
        with R.part(28.0):
            R.box(-270, -250, -190, -150, hexc("#D9785A"), bevel=4.0)
        # pots of something green by the parapet
        for i, x in enumerate((-420, 600, 680)):
            with R.part(26.0):
                R.box(x - 26, -50, x + 26, 0, hexc("#A8553E"), bevel=4.0, rad=4.0)
                for j in range(6):
                    R.ball(x + (rnd(i, j) - 0.5) * 50, -60 - 30 * rnd(i, 10 + j), 16, 12, hexc("#4E7A4A"))
        # the parapet in front, its coping catching the light
        with R.part(60.0):
            R.box(-1200, 60, 3200, 240, hexc("#8E8C96"), bevel=6.0)
            R.box(-1210, 48, 3210, 72, hexc("#B4B0B8"), bevel=5.0)
    return F.relief(("roof", 2), 4400.0, 700.0, build_, L, ox=1200.0, oy=420.0, paint=0.8)



def crate(F, L, hh: float = 78.0):
    """A wooden crate (or a low one, a step) to sit on, hh tall (anchor: the middle of its foot)."""
    def build_(R: Relief):
        with R.part(20.0):
            R.box(-48, -hh, 48, 0, hexc("#9A7650"), bevel=5.0, rad=3.0)
        for i in range(1, int(hh / 26) + 1):
            R.line([(-46, -hh + i * 26), (46, -hh + i * 26)], 2.0, dz=-1.5)
    return F.relief(("crate", round(hh)), 140.0, 120.0, build_, L, ox=70.0, oy=100.0, paint=0.5)



# ---------------------------------------------------------------------------------------------
# the dorm room in June (P32, P33)
# ---------------------------------------------------------------------------------------------
ROOM_FY = 890.0                          # the back edge of the floor
ROOM_FEET = 918.0                        # where people stand in the room
ROOM_WIN = (1390.0, 450.0, 1630.0, 700.0)
WARDROBE_X = 1215.0
DESK_X = 1470.0
DOOR_X = 1730.0
CASE_X = 1300.0
TRACK = hexc("#4F74B4")


def wardrobe(F, L, open_k: float, suit: bool):
    """A tall two-door wardrobe (anchor: the middle of its foot); its right door swings open
    (open_k 0 shut ... 1 open, in tenths) on an empty inside with, at the bottom, the old blue
    tracksuit folded (until it is taken)."""
    w, h = 170.0, 430.0
    wood = hexc("#B48A60")
    k = round(clamp(open_k) * 10) / 10

    def build_(R: Relief):
        with R.part(10.0):
            R.box(-w / 2, -h, w / 2, 0, wood, bevel=6.0, rad=3.0)
            R.box(-w / 2 - 6, -h - 12, w / 2 + 6, -h, shade(wood, -0.08), bevel=4.0)
        with R.part(12.0):
            R.box(-w / 2 + 6, -h + 14, -4, -10, shade(wood, 0.02), bevel=3.0, rad=2.0)
        with R.part(-6.0 if k > 0 else 12.0):
            if k > 0:
                R.box(0, -h + 14, w / 2 - 10, -12, hexc("#4A3A30"), bevel=0.0)
        if k > 0:
            with R.part(-2.0):
                R.box(2, -h * 0.55, w / 2 - 12, -h * 0.55 + 8, shade(wood, -0.12), bevel=2.0)
            if suit:
                with R.part(1.0):
                    R.box(10, -46, w / 2 - 18, -14, TRACK, bevel=6.0, rad=5.0)
                R.c.drawRect(skia.Rect.MakeLTRB(14, -34, w / 2 - 22, -30), skia.Paint(Color=sk(hexc("#F2F0E8"))))
        # the right door: shut flat, or swung out toward us, narrowing as it turns
        xl = lerp(4.0, w / 2 - 4.0, k)
        xr = lerp(w / 2 - 6.0, w / 2 + 22.0, k)
        with R.part(12.0 + 20.0 * k):
            R.box(xl, -h + 14 - 4 * k, xr, -10 + 4 * k, shade(wood, 0.04 * k), bevel=3.0 + 1.0 * k, rad=2.0)
        if k == 0:
            R.line([(0, -h + 14), (0, -10)], 2.0, dz=-1.5)
            for x in (-14, 14):
                with R.part(16.0):
                    R.ball(x, -h * 0.5, 4, 4, hexc("#D9C9A0"))
        else:
            with R.part(16.0):
                R.ball(-14, -h * 0.5, 4, 4, hexc("#D9C9A0"))
    return F.relief(("wardrobe", k, suit), w + 120, h + 60, build_, L, ox=w / 2 + 50, oy=h + 30, paint=0.6)


def room_bits(F, L):
    """The rest of the emptied room (anchor: top left of the frame): a stripped desk and shelf at
    the left, coat hooks and a thermos by the door, a bin."""
    def build_(R: Relief):
        wood, metal = hexc("#B98A5E"), hexc("#7A848E")
        with R.part(20.0):
            R.box(60, 700, 330, 716, wood, bevel=4.0)
            for x in (74, 316):
                R.limb([(x, 716), (x, ROOM_FEET - 6)], [4, 4], metal)
        with R.part(16.0):
            R.box(90, 470, 300, 484, wood, bevel=3.0)
            R.box(90, 560, 300, 574, wood, bevel=3.0)
        with R.part(24.0):
            R.box(110, 520, 150, 560, hexc("#C8463A"), bevel=4.0, rad=3.0)
        for i, x in enumerate((1840.0, 1880.0)):
            with R.part(20.0):
                R.ball(x, 520, 6, 6, metal)
        with R.part(26.0):
            R.box(1820, 526, 1860, 640, hexc("#E9E4D8"), bevel=6.0, rad=8.0)
        with R.part(24.0):
            R.box(1600, ROOM_FEET - 60, 1650, ROOM_FEET - 4, hexc("#6E8A6A"), bevel=6.0, rad=8.0)
        # what is left to go: a carton tied with string, old books tied in a stack
        with R.part(30.0):
            R.box(380, ROOM_FEET - 96, 520, ROOM_FEET - 6, hexc("#C49A68"), bevel=5.0, rad=3.0)
        R.line([(450, ROOM_FEET - 96), (450, ROOM_FEET - 6)], 2.0, dz=1.5)
        R.line([(380, ROOM_FEET - 52), (520, ROOM_FEET - 52)], 2.0, dz=1.5)
        for i, cc in enumerate(("#8E4A3E", "#3E5E8E", "#E9E2D0", "#5E7A4A", "#C9A24A")):
            with R.part(30.0 + i):
                R.box(548 + 4 * (i % 2), ROOM_FEET - 14 - i * 13, 640 - 3 * (i % 3), ROOM_FEET - 3 - i * 13, hexc(cc),
                      bevel=2.5, rad=1.5)
        R.line([(594, ROOM_FEET - 72), (594, ROOM_FEET - 3)], 1.6, dz=1.2)
    return F.relief(("room_bits", 2), 1920.0, 1080.0, build_, L, paint=0.6)


def jacket_back(R: Relief, cx: float, cy: float, s: float, fold: float = 0.0, z: float = 110.0) -> None:
    """The old tracksuit jacket held up by its shoulders, its back to us: blue with white stripes
    down the sleeves, and on its back the friend's drawing in marker: a roof's edge and two small
    figures sitting on it, a sun (marks only). fold 0 open ... 1 folded small."""
    k = 1.0 - 0.72 * fold
    w, hh = s * k, s * (0.95 - 0.55 * fold)
    with R.part(z):
        R.slab(_rounded([(cx - w * 0.42, cy), (cx + w * 0.42, cy), (cx + w * 0.4, cy + hh),
                         (cx - w * 0.4, cy + hh)], 6.0), TRACK, bevel=4.0)
        if fold < 0.6:
            for s_ in (-1, 1):
                R.limb([(cx + s_ * w * 0.4, cy + 4), (cx + s_ * w * 0.58, cy + hh * 0.9)],
                       [w * 0.12, w * 0.1], TRACK, k=0.5)
    if fold < 0.6:
        pw = skia.Paint(AntiAlias=True, Color=sk((0.96, 0.95, 0.92)), StrokeWidth=max(1.0, s * 0.025))
        pw.setStyle(skia.Paint.kStroke_Style)
        for s_ in (-1, 1):
            R.c.drawLine(cx + s_ * w * 0.42, cy + 6, cx + s_ * w * 0.56, cy + hh * 0.88, pw)
        a = 1.0 - fold / 0.6
        pm = skia.Paint(AntiAlias=True, Color=sk((0.12, 0.12, 0.16), a), StrokeWidth=max(1.0, s * 0.02))
        pm.setStyle(skia.Paint.kStroke_Style)
        pm.setStrokeCap(skia.Paint.kRound_Cap)
        y0 = cy + hh * 0.62
        R.c.drawLine(cx - w * 0.3, y0 + 6, cx + w * 0.3, y0 - 6, pm)
        for j, dx in enumerate((-0.1, 0.1)):
            hx, hy = cx + w * dx, y0 - w * 0.17 - (dx * 0.2) * w
            R.c.drawCircle(hx, hy, w * 0.045, pm)
            R.c.drawLine(hx, hy + w * 0.045, hx, hy + w * 0.13, pm)
            R.c.drawLine(hx, hy + w * 0.13, hx + w * 0.06, hy + w * 0.17, pm)
            R.c.drawLine(hx, hy + w * 0.08, hx + w * (0.06 if j == 0 else -0.06), hy + w * 0.11, pm)
        R.c.drawCircle(cx + w * 0.26, cy + hh * 0.26, w * 0.06, pm)
        for i in range(6):
            ang = i * math.pi / 3
            R.c.drawLine(cx + w * 0.26 + math.cos(ang) * w * 0.09, cy + hh * 0.26 + math.sin(ang) * w * 0.09,
                         cx + w * 0.26 + math.cos(ang) * w * 0.12, cy + hh * 0.26 + math.sin(ang) * w * 0.12, pm)


def broom(R: Relief, hand_a, hand_b, floor_y: float, z: float = 104.0) -> None:
    """A bamboo broom along the line of both hands (the higher one at the top) down to the floor."""
    if hand_a[1] > hand_b[1]:
        hand_a, hand_b = hand_b, hand_a
    ax, ay = float(hand_a[0]), float(hand_a[1])
    bx, by = float(hand_b[0]), float(hand_b[1])
    dx, dy = bx - ax, by - ay
    ln = math.hypot(dx, dy) or 1.0
    ux, uy = dx / ln, dy / ln
    t_ = (floor_y - 18.0 - ay) / max(uy, 0.2)
    ex, ey = ax + ux * t_, ay + uy * t_
    with R.part(z):
        R.limb([(ax - ux * 20, ay - uy * 20), (ex, ey)], [2.6, 2.6], hexc("#C9A86A"))
        P = [(ex - 10, ey - 4), (ex + 10, ey - 4), (ex + 26 * ux + 22, floor_y), (ex + 26 * ux - 22, floor_y)]
        R.slab(P, hexc("#B08A48"), bevel=3.0)


def case_live(F, x: float, y: float, L, lid: float, stand: float, s: float = 96.0) -> None:
    """The suitcase on the floor (live): lying open (lid 1 standing up behind it ... 0 shut), then
    stood up on its wheels (stand 0 lying ... 1 upright), turning about its right foot."""
    col = hexc("#4F6E8E")
    R = Relief(260.0, 260.0, F.dev, 130.0, 200.0)
    ang = -stand * math.pi / 2
    ca, sa = math.cos(ang), math.sin(ang)
    px, py = s * 0.5, 0.0                        # the pivot: its right foot

    def rot(P):
        return [(px + (u - px) * ca - (v - py) * sa, py + (u - px) * sa + (v - py) * ca) for u, v in P]
    th = s * 0.3
    body = rot([(-s * 0.5, -th), (s * 0.5, -th), (s * 0.5, 0.0), (-s * 0.5, 0.0)])
    with R.part(20.0):
        R.slab(_rounded(body, 6.0), col, bevel=6.0)
    if lid > 0.01 and stand < 0.01:
        a2 = -math.pi / 2 * lid
        c2, s2 = math.cos(a2), math.sin(a2)
        lidP = [(-s * 0.5, -th), (s * 0.5, -th), (s * 0.5, -th - s * 0.14), (-s * 0.5, -th - s * 0.14)]
        hx, hy = -s * 0.5, -th
        lidR = [(hx + (u - hx) * c2 - (v - hy) * s2, hy + (u - hx) * s2 + (v - hy) * c2) for u, v in lidP]
        with R.part(14.0):
            R.slab(_rounded(lidR, 5.0), shade(col, -0.05), bevel=5.0)
        R.c.drawRect(skia.Rect.MakeLTRB(-s * 0.46, -th + 3, s * 0.46, -th + 9),
                     skia.Paint(AntiAlias=True, Color=sk(hexc("#2E3A48"))))
    if stand > 0.98:
        with R.part(22.0):
            R.limb([(px - th * 0.5, -s - 2), (px - th * 0.5, -s - 30)], [2.0, 2.0], hexc("#8A8F96"))
    F.lit(R, x, y, L)



def case_pulled(R: Relief, hand, gy: float, s: float = 80.0, col="#4F6E8E", facing: float = 1.0,
                z: float = 66.0) -> None:
    """bc.kit.props.suitcase with a facing that may pass smoothly from +1 to -1 (someone turning
    round with the case: it swings from one side of the hand to the other instead of jumping)."""
    col = hexc(col)
    hx, hy = float(hand[0]), float(hand[1])
    bx = hx - facing * s * 0.42
    top = gy - s * 0.86
    with R.part(z):
        R.limb([(hx, hy), (bx + facing * s * 0.1, top + 2)], [1.8, 1.8], hexc("#8A8F96"))
        R.box(bx - s * 0.27, top, bx + s * 0.27, gy - s * 0.08, col, bevel=s * 0.07, lift=2.0, rad=s * 0.08)
        R.ball(bx - s * 0.18, gy - s * 0.045, s * 0.05, col=hexc("#2E2E32"))
        R.ball(bx + s * 0.18, gy - s * 0.045, s * 0.05, col=hexc("#2E2E32"))
    for i in range(3):
        yy = top + (gy - s * 0.08 - top) * (i + 1) / 4
        R.line([(bx - s * 0.24, yy), (bx + s * 0.24, yy)], 2.0, dz=-1.0, blur=0.6)
