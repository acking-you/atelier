"""Pose guides for codex: sheets of plain mannequins in the poses of a walk, drawn by us, that
codex repaints as the character, pose for pose.

Asked for a walk, codex lifts the same foot in every sheet and spaces its drawings unevenly (one
step two drawings, the next one); the owner saw a walk that limps and stutters. Asked to repaint
a mannequin, it keeps the pose: so the alternation of the feet and the even spacing of a cycle
are ours, computed here, and the drawing is codex's. The left shoe is red on the guides and on
codex's drawings, so that the feet cannot be confused (bx/art.py turns it back).
"""

from __future__ import annotations

import math

from PIL import Image, ImageDraw

KEY = (255, 0, 255)
SKIN, BODY, JEANS = (238, 200, 170), (150, 150, 140), (80, 104, 150)
LINE, LEFT_SHOE, RIGHT_SHOE = (60, 50, 50), (232, 32, 32), (246, 246, 246)


def _smooth(u: float) -> float:
    return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, u)))


def foot(phase: float, stance: float = 0.6) -> tuple:
    """One foot over a cycle (phase 0..1, 0 = its heel strikes ahead): how far forward of the hip
    it is (-1 behind .. 1 ahead), how high it is lifted (0..1), and how far its heel is up."""
    p = phase % 1.0
    if p < stance:  # on the ground, going back under the body as the body goes on
        u = p / stance
        heel = _smooth((u - 0.75) / 0.25)  # the heel rises before the toes leave
        return 1.0 - 2.0 * u, 0.0, heel
    u = (p - stance) / (1.0 - stance)  # in the air, swinging forward
    return -1.0 + 2.0 * _smooth(u), math.sin(math.pi * u) * (1.0 - 0.35 * u), 1.0 - _smooth(u)


def _ellipse(d, cx, cy, rx, ry, fill):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=fill, outline=LINE, width=2)


def _limb(d, a, b, w, fill):
    d.line([a, b], fill=LINE, width=w + 4)
    d.line([a, b], fill=fill, width=w)
    for p in (a, b):
        d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=fill)


def back_walker(d, cx: float, ground: float, tall: float, phase: float, carry: str = "") -> None:
    """A mannequin walking away from us, seen from behind and a little above, its feet on
    the ground line at x cx; phase 0 is the left heel striking ahead. carry: "suitcase" (pulled
    at the right side), "right" (something in the right hand), "front" (a box or a bundle held in
    both arms), "umbrella" (its shaft held in both hands), "" (the arms swing)."""
    s = tall / 420.0
    bob = 5 * s * math.cos(4 * math.pi * phase)  # high as a leg passes the other, low at contact
    top = ground - tall + 6 * s - bob
    hip_y = top + 228 * s
    # the head, the body
    _ellipse(d, cx, top + 30 * s, 27 * s, 31 * s, (90, 60, 40))
    d.polygon([(cx - 50 * s, top + 78 * s), (cx + 50 * s, top + 78 * s), (cx + 40 * s, hip_y),
               (cx - 40 * s, hip_y)], fill=BODY, outline=LINE)  # fmt: skip
    for side, lead in ((-1, 0.0), (1, 0.5)):  # left (our left: his left, from behind), right
        fwd, lift, heel = foot(phase + lead)
        hx = cx + side * 19 * s
        ax = hx - side * 6 * s * lift  # the swinging foot comes in under the body
        ay = ground - fwd * 14 * s - lift * 70 * s - 10 * s
        bend = 30 * s * lift  # the knee goes forward (up the sheet) as the foot comes up
        kx, ky = (hx + ax) / 2 + side * 5 * s * lift, (hip_y + ay) / 2 - bend
        _limb(d, (hx, hip_y), (kx, ky), int(30 * s), JEANS)
        _limb(d, (kx, ky), (ax, ay), int(26 * s), JEANS)
        shoe = LEFT_SHOE if side < 0 else RIGHT_SHOE
        if lift > 0.05 or heel > 0.3:  # the sole shows, tilted up toward us
            tilt = max(lift, heel)
            _ellipse(d, ax, ay + 8 * s, 13 * s, (9 + 12 * tilt) * s, shoe)
        else:
            _ellipse(d, ax, ay + 6 * s, 15 * s, 8 * s, shoe)
    # the arms: they swing against the legs; or one holds the suitcase's handle; or both are
    # bent in front of the body (a box, a quilt, an umbrella's shaft), their hands not seen
    if carry in ("front", "umbrella"):
        for side in (-1, 1):
            sx, sy = cx + side * 50 * s, top + 86 * s
            ex, ey = cx + side * 56 * s, top + 168 * s
            _limb(d, (sx, sy), (ex, ey), int(18 * s), BODY)
            _limb(d, (ex, ey), (cx + side * 24 * s, top + 150 * s), int(16 * s), BODY)
        if carry == "umbrella":
            d.line([(cx, top + 150 * s), (cx, top - 30 * s)], fill=LINE, width=int(5 * s))
            d.pieslice([cx - 95 * s, top - 75 * s, cx + 95 * s, top + 25 * s], 180, 360,
                       fill=(40, 50, 90), outline=LINE)  # fmt: skip
        return
    for side in (-1, 1):
        fwd, _lift, _heel = foot(phase + (0.0 if side < 0 else 0.5))
        sx, sy = cx + side * 50 * s, top + 86 * s
        if carry == "right" and side > 0:  # a hand that carries something at the side
            hx2, hy2 = cx + 58 * s, top + 226 * s
            _limb(d, (sx, sy), (hx2, hy2), int(18 * s), BODY)
            d.ellipse([hx2 - 30 * s, hy2, hx2 + 30 * s, hy2 + 30 * s], fill=(200, 40, 40),
                      outline=LINE)  # fmt: skip
            continue
        if carry == "suitcase" and side > 0:
            hx2, hy2 = cx + 62 * s, top + 230 * s
            _limb(d, (sx, sy), (hx2, hy2), int(18 * s), BODY)
            bx = hx2 + 30 * s
            d.line([(hx2, hy2), (bx, ground - 120 * s)], fill=LINE, width=int(5 * s))
            d.rectangle([bx - 26 * s, ground - 124 * s, bx + 30 * s, ground - 8 * s],
                        fill=(70, 90, 70), outline=LINE, width=2)  # fmt: skip
            continue
        swing = -fwd  # the arm goes back as its own leg goes forward
        hx2 = sx + side * 4 * s
        hy2 = top + 224 * s + 10 * s * swing
        _limb(d, (sx, sy), (hx2, hy2), int(18 * s), BODY)
        _ellipse(d, hx2, hy2 + 8 * s, 8 * s, 10 * s, SKIN)


def walk_sheet(phases: list, carry: str = "", rows: int = 2, size=(1672, 941)) -> Image.Image:
    """A sheet of mannequins walking away from us, one for each phase, in reading order, each
    row's feet on one ground line, on the key colour."""
    w, h = size
    per = -(-len(phases) // rows)
    im = Image.new("RGB", size, KEY)
    d = ImageDraw.Draw(im)
    cw, ch = w / per, h / rows
    tall = 0.84 * ch
    for k, ph in enumerate(phases):
        r, c = divmod(k, per)
        back_walker(d, (c + 0.5) * cw - (8 if carry else 0), (r + 1) * ch - 0.09 * ch, tall, ph,
                    carry)  # fmt: skip
    return im


def _rot(p, c, deg):
    a = math.radians(deg)
    x, y = p[0] - c[0], p[1] - c[1]
    return c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a)


def bench_pair(d, cx: float, ground: float, tall: float, p: float) -> None:
    """Two mannequins sitting side by side, seen from the front, he on the left, she on the right;
    p (0..1) how far she has leant her head onto his shoulder, slowly at first and at the end."""
    s = tall / 400.0
    lean = _smooth(p)
    head = _smooth(max(0.0, (p - 0.15) / 0.85))
    his = _smooth(max(0.0, (p - 0.6) / 0.4))
    top = ground - tall
    seat = top + 250 * s
    for who, x0, cloth in (
        ("him", cx - 52 * s, (110, 112, 60)),
        ("her", cx + 52 * s, (236, 220, 190)),
    ):
        # the legs and the feet, sitting: the thighs come toward us (short), the shins go down
        leg = JEANS if who == "him" else (170, 190, 225)
        for side in (-1, 1):
            kx = x0 + side * 24 * s
            d.rounded_rectangle([kx - 17 * s, seat - 6 * s, kx + 17 * s, seat + 34 * s],
                                radius=10 * s, fill=leg, outline=LINE, width=2)  # fmt: skip
            d.rectangle([kx - 12 * s, seat + 30 * s, kx + 12 * s, ground - 14 * s], fill=leg,
                        outline=LINE, width=2)  # fmt: skip
            _ellipse(d, kx, ground - 8 * s, 15 * s, 8 * s, (240, 240, 240))
        hips = (x0, seat)
        turn = -9.0 * lean if who == "her" else 0.0
        body = [(x0 - 46 * s, top + 92 * s), (x0 + 46 * s, top + 92 * s), (x0 + 40 * s, seat),
                (x0 - 40 * s, seat)]  # fmt: skip
        d.polygon([_rot(q, hips, turn) for q in body], fill=cloth, outline=LINE)
        neck = _rot((x0, top + 88 * s), hips, turn)
        tilt = turn + (-20.0 * head if who == "her" else 6.0 * his)
        c = _rot((neck[0], neck[1] - 40 * s), neck, tilt)
        _ellipse(d, c[0], c[1], 30 * s, 34 * s, SKIN)
        hair = _rot((neck[0], neck[1] - 62 * s), neck, tilt)
        _ellipse(d, hair[0], hair[1], 32 * s, 16 * s, (60, 40, 30))
        for side in (-1, 1):  # the hands lie in the lap
            sh = _rot((x0 + side * 44 * s, top + 100 * s), hips, turn)
            _limb(d, sh, (x0 + side * 14 * s, seat - 10 * s), int(16 * s), cloth)


def bench_sheet(ps: list, rows: int = 2, size=(1672, 941)) -> Image.Image:
    """A sheet of the two on the bench, one for each moment of her leaning, in reading order."""
    w, h = size
    per = -(-len(ps) // rows)
    im = Image.new("RGB", size, KEY)
    d = ImageDraw.Draw(im)
    cw, ch = w / per, h / rows
    tall = min(0.86 * ch, 1.6 * cw)
    for k, p in enumerate(ps):
        r, c = divmod(k, per)
        bench_pair(d, (c + 0.5) * cw, (r + 1) * ch - 0.06 * ch, tall, p)
    return im


def clapper(d, cx: float, ground: float, tall: float, phase: float) -> None:
    """A mannequin sitting cross-legged facing us, clapping: phase 0 the palms meet (on the
    beat), 0.5 the hands are widest apart. The hands are drawn plainly, so that where they are
    cannot be missed."""
    s = tall / 400.0
    apart = 0.5 - 0.5 * math.cos(2 * math.pi * phase)  # 0 at the clap, 1 at the widest
    top = ground - tall
    # the crossed legs: a wide low shape, the feet tucked in
    d.ellipse([cx - 120 * s, ground - 70 * s, cx + 120 * s, ground], fill=(95, 105, 70),
              outline=LINE, width=2)  # fmt: skip
    d.polygon([(cx - 70 * s, top + 120 * s), (cx + 70 * s, top + 120 * s), (cx + 62 * s,
               ground - 50 * s), (cx - 62 * s, ground - 50 * s)], fill=(110, 120, 80),
              outline=LINE)  # fmt: skip
    _ellipse(d, cx, top + 62 * s, 40 * s, 46 * s, SKIN)
    _ellipse(d, cx, top + 26 * s, 46 * s, 20 * s, (80, 90, 60))  # the cap
    hy = top + 205 * s - 18 * s * (1 - apart)  # the hands rise a little to meet
    for side in (-1, 1):
        sx, sy = cx + side * 66 * s, top + 128 * s
        ex, ey = cx + side * 80 * s, top + 220 * s
        hx = cx + side * (6 + 64 * apart) * s
        _limb(d, (sx, sy), (ex, ey), int(30 * s), (110, 120, 80))
        _limb(d, (ex, ey), (hx, hy), int(26 * s), (110, 120, 80))
        d.polygon([(hx - side * 2 * s, hy - 34 * s), (hx + side * 16 * s, hy - 30 * s),
                   (hx + side * 18 * s, hy + 6 * s), (hx - side * 2 * s, hy + 8 * s)],
                  fill=SKIN, outline=LINE)  # fmt: skip


def clap_sheet(phases: list, rows: int = 2, size=(1672, 941)) -> Image.Image:
    """A sheet of a seated clapper, one for each phase of the clap, in reading order."""
    w, h = size
    per = -(-len(phases) // rows)
    im = Image.new("RGB", size, KEY)
    d = ImageDraw.Draw(im)
    cw, ch = w / per, h / rows
    tall = min(0.82 * ch, 1.5 * cw)
    for k, ph in enumerate(phases):
        r, c = divmod(k, per)
        clapper(d, (c + 0.5) * cw, (r + 1) * ch - 0.06 * ch, tall, ph)
    return im


def _knee(h, p, a, b):
    """Where the knee is, the hip at h and the foot at p, thigh a and shin b long, the knee
    forward (to the right: they ride to the right)."""
    dx, dy = p[0] - h[0], p[1] - h[1]
    d = min(math.hypot(dx, dy), a + b - 1e-3)
    base = math.atan2(dy, dx)
    off = math.acos(max(-1.0, min(1.0, (a * a + d * d - b * b) / (2 * a * d))))
    k1 = (h[0] + a * math.cos(base - off), h[1] + a * math.sin(base - off))
    k2 = (h[0] + a * math.cos(base + off), h[1] + a * math.sin(base + off))
    return k1 if k1[0] > k2[0] else k2


def rider(d, cx: float, ground: float, tall: float, phase: float) -> None:
    """A mannequin riding a bicycle to the right, seen from the side; phase 0..1 is a turn of
    the pedals, 0 the near pedal straight up, going round forward (clockwise as we see it). The
    near shoe is red; the far leg is behind the frame."""
    s = tall / 330.0
    r = 60 * s
    rear, front = (cx - 105 * s, ground - r), (cx + 105 * s, ground - r)
    bb = (cx - 8 * s, ground - r - 4 * s)
    seat, bar = (cx - 44 * s, ground - 170 * s), (cx + 82 * s, ground - 182 * s)
    hip = (seat[0], seat[1] - 6 * s)
    shoulder, head = (cx + 8 * s, ground - 268 * s), (cx + 26 * s, ground - 305 * s)
    crank = 27 * s
    ang = 2 * math.pi * phase
    near = (bb[0] + crank * math.sin(ang), bb[1] - crank * math.cos(ang))
    far = (bb[0] - crank * math.sin(ang), bb[1] + crank * math.cos(ang))
    # the far leg, behind everything
    k = _knee(hip, far, 96 * s, 92 * s)
    _limb(d, hip, k, int(26 * s), (60, 76, 110))
    _limb(d, k, far, int(22 * s), (60, 76, 110))
    _ellipse(d, far[0] + 8 * s, far[1], 15 * s, 7 * s, (200, 200, 200))
    # the bicycle
    for w in (rear, front):
        d.ellipse([w[0] - r, w[1] - r, w[0] + r, w[1] + r], outline=(40, 40, 40), width=int(5 * s))
        for q in range(6):
            a2 = q * math.pi / 3 + ang * 0.4
            d.line([w, (w[0] + r * math.cos(a2), w[1] + r * math.sin(a2))], fill=(120, 120, 120),
                   width=1)  # fmt: skip
    frame, head_tube = (90, 170, 210), (cx + 70 * s, ground - 150 * s)
    for a1, b1 in ((rear, bb), (bb, seat), (seat, rear), (bb, head_tube), (seat, head_tube),
                   (head_tube, front), (head_tube, bar)):  # fmt: skip
        d.line([a1, b1], fill=frame, width=int(7 * s))
    d.ellipse([bb[0] - 12 * s, bb[1] - 12 * s, bb[0] + 12 * s, bb[1] + 12 * s], fill=(70, 70, 70))
    # the body, the arms
    d.polygon([(hip[0] - 18 * s, hip[1]), (hip[0] + 16 * s, hip[1] + 4 * s),
               (shoulder[0] + 22 * s, shoulder[1] + 6 * s), (shoulder[0] - 20 * s, shoulder[1])],
              fill=BODY, outline=LINE)  # fmt: skip
    _limb(d, shoulder, bar, int(18 * s), BODY)
    _ellipse(d, head[0], head[1], 27 * s, 31 * s, SKIN)
    # the near leg, the crank, the red shoe
    d.line([bb, near], fill=(30, 30, 30), width=int(7 * s))
    k = _knee(hip, near, 96 * s, 92 * s)
    _limb(d, hip, k, int(28 * s), JEANS)
    _limb(d, k, near, int(24 * s), JEANS)
    _ellipse(d, near[0] + 8 * s, near[1], 16 * s, 8 * s, LEFT_SHOE)


def ride_sheet(phases: list, rows: int = 2, size=(1672, 941)) -> Image.Image:
    """A sheet of the rider, one for each phase of a turn of the pedals, in reading order."""
    w, h = size
    per = -(-len(phases) // rows)
    im = Image.new("RGB", size, KEY)
    d = ImageDraw.Draw(im)
    cw, ch = w / per, h / rows
    tall = min(0.84 * ch, 1.15 * cw)
    for k, ph in enumerate(phases):
        r, c = divmod(k, per)
        rider(d, (c + 0.5) * cw, (r + 1) * ch - 0.05 * ch, tall, ph)
    return im


def side_walker(d, cx: float, ground: float, tall: float, phase: float, face: int = -1) -> None:
    """A mannequin walking, seen from the side, facing left (face -1) or right (1); phase 0..1 is
    one cycle of two steps, 0 the near leg's heel striking ahead. The near shoe is red; the far
    leg and arm are drawn darker, behind."""
    s = tall / 400.0
    f = float(face)
    # highest as the body passes over the straight leg, lowest with both feet down
    hip = (cx, ground - 219 * s + 6 * s * (0.5 + 0.5 * math.cos(4 * math.pi * phase)))
    shoulder = (cx + 6 * s * f, hip[1] - 125 * s)
    stride = 100 * s
    thigh, shin = 105 * s, 100 * s

    def foot_at(p):  # p 0..1 for this leg, 0 the heel strike ahead
        if p < 0.6:  # stance: the foot slides back under the body
            u = p / 0.6
            return cx + f * stride * (0.5 - u), ground - 8 * s, 0.0
        u = (p - 0.6) / 0.4  # swing: forward, lifted
        return cx + f * stride * (-0.5 + u), ground - 8 * s - 34 * s * math.sin(math.pi * u), u

    def knee_of(h, a):
        dx, dy = a[0] - h[0], a[1] - h[1]
        dd = min(math.hypot(dx, dy), thigh + shin - 0.5)
        c = max(-1.0, min(1.0, (thigh * thigh + dd * dd - shin * shin) / (2 * thigh * dd)))
        base = math.atan2(dy, dx)
        k1 = (
            h[0] + thigh * math.cos(base + c * 0 + math.acos(c)),
            h[1] + thigh * math.sin(base + math.acos(c)),
        )
        k2 = (
            h[0] + thigh * math.cos(base - math.acos(c)),
            h[1] + thigh * math.sin(base - math.acos(c)),
        )
        return k1 if (k1[0] - k2[0]) * f > 0 else k2  # the knee bends forward

    def leg(p, col, shoe):
        x, y, _ = foot_at(p % 1.0)
        a = (x, y - 6 * s)
        k = knee_of(hip, a)
        _limb(d, hip, k, int(30 * s), col)
        _limb(d, k, a, int(24 * s), col)
        _ellipse(d, a[0] + f * 12 * s, a[1] + 6 * s, 20 * s, 8 * s, shoe)

    def arm(p, col):
        ang = 0.45 * math.sin(2 * math.pi * p)  # swings against the leg of its side
        el = (shoulder[0] + f * 70 * s * math.sin(ang), shoulder[1] + 70 * s * math.cos(ang))
        ha = (el[0] + f * 62 * s * math.sin(ang + 0.25), el[1] + 62 * s * math.cos(ang + 0.25))
        _limb(d, shoulder, el, int(22 * s), col)
        _limb(d, el, ha, int(18 * s), col)

    far = (60, 70, 96)
    leg(phase + 0.5, far, (150, 150, 150))  # the far leg, half a cycle on
    arm(phase, far)  # the far arm swings with the near leg
    d.polygon([(hip[0] - 26 * s, hip[1] + 6 * s), (hip[0] + 26 * s, hip[1] + 6 * s),
               (shoulder[0] + 30 * s, shoulder[1]), (shoulder[0] - 30 * s, shoulder[1])],
              fill=BODY, outline=LINE)  # fmt: skip
    _ellipse(d, shoulder[0] + f * 10 * s, shoulder[1] - 48 * s, 30 * s, 36 * s, SKIN)
    leg(phase, JEANS, LEFT_SHOE)  # the near leg, its shoe red
    arm(phase + 0.5, BODY)  # the near arm swings against it


def side_walk_sheet(phases: list, rows: int = 2, face: int = -1, size=(1672, 941)) -> Image.Image:
    """A sheet of the side walker, one for each phase, in reading order."""
    w, h = size
    per = -(-len(phases) // rows)
    im = Image.new("RGB", size, KEY)
    d = ImageDraw.Draw(im)
    cw, ch = w / per, h / rows
    tall = min(0.84 * ch, 1.6 * cw)
    for k, ph in enumerate(phases):
        r, c = divmod(k, per)
        side_walker(d, (c + 0.5) * cw, (r + 1) * ch - 0.05 * ch, tall, ph, face)
    return im


def _spline(points: list, p: float) -> tuple:
    """A closed Catmull-Rom curve through (phase, x, y) points (phases 0..1, in order): the
    point at phase p."""
    n = len(points)
    p %= 1.0
    k = max(i for i in range(n) if points[i][0] <= p)
    p0, p1, p2, p3 = (points[(k + j) % n] for j in (-1, 0, 1, 2))
    t1 = p1[0]
    t2 = p2[0] + (1.0 if k + 1 >= n else 0.0)
    u = (p - t1) / (t2 - t1)
    out = []
    for j in (1, 2):
        a, b, c, e = p0[j], p1[j], p2[j], p3[j]
        out.append(
            0.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - e) * u * u
                   + (-a + 3 * b - 3 * c + e) * u ** 3)
        )  # fmt: skip
    return out[0], out[1]


# A running foot over one cycle (phase 0 = its strike), relative to the hip: forward of it and
# lifted above the ground, in leg lengths. On the ground from 0 to 0.35 (it goes back under the
# body), then off behind, the heel kicked up, the knee driven forward and high, the shin reaching.
RUN_STANCE = 0.35
RUN_SWING = [
    (0.35, -0.55, 0.0), (0.47, -0.62, 0.38), (0.60, -0.25, 0.52), (0.72, 0.20, 0.40),
    (0.84, 0.44, 0.22), (0.94, 0.42, 0.06),
]  # fmt: skip


def run_foot(phase: float, reach: float = 0.85) -> tuple:
    """One running foot (phase 0..1, 0 its strike under the body a little ahead of the hip): how
    far forward of the hip (leg lengths) and how high above the ground. reach: how far the body
    goes over the planted foot (leg lengths): shorter for a jog."""
    p = phase % 1.0
    k = reach / 0.85
    if p < RUN_STANCE:  # on the ground, going back under the body at the body's speed
        u = p / RUN_STANCE
        return k * (0.30 - 0.85 * u), 0.0
    pts = [(0.0, 0.30, 0.0)] + RUN_SWING  # the strike closes the loop
    x, y = _spline(pts, p)
    return k * x, max(0.0, y)


def side_runner(
    d,
    cx: float,
    ground: float,
    tall: float,
    phase: float,
    face: int = -1,
    child: bool = False,
    reach: float = 0.85,
    hold: bool = False,
) -> None:
    """A mannequin running, seen from the side, facing left (face -1) or right (1); phase 0..1 is
    one cycle of two strides, 0 the near foot striking. Both feet are off the ground between the
    strides; the body leans into the run, highest in the air and lowest over the planted foot;
    the arms, bent at the elbow, pump against the legs. child: a child's proportions (a larger
    head, shorter legs). reach: run_foot's (a jog reaches less). hold: the near hand holds
    something against the ribs (a hat), that arm still. The near shoe is red; the far leg and arm
    are drawn darker, behind."""
    s = tall / 400.0
    f = float(face)
    head_r = (40 if child else 31) * s
    leg = (176 if child else 205) * s  # hip to ankle, straight
    thigh, shin = 0.52 * leg, 0.50 * leg
    trunk = (110 if child else 128) * s

    def hip_height(p):  # lowest over the planted foot (0.17, 0.67), highest in the air
        return 0.93 * leg + 0.045 * tall * (
            0.5 - 0.5 * math.cos(4 * math.pi * (p - 0.17) + math.pi)
        )

    hy = ground - 10 * s - hip_height(phase)
    hip = (cx, hy)
    lean = math.radians(13)
    shoulder = (cx + f * trunk * math.sin(lean), hy - trunk * math.cos(lean))
    head = (shoulder[0] + f * (head_r * 0.55), shoulder[1] - head_r * 1.25)

    def ankle(p):
        x, y = run_foot(p, reach)
        return cx + f * x * leg, ground - 10 * s - y * leg

    def knee_of(h, a):
        dx, dy = a[0] - h[0], a[1] - h[1]
        dd = max(1e-3, min(math.hypot(dx, dy), thigh + shin - 0.5))
        c = max(-1.0, min(1.0, (thigh * thigh + dd * dd - shin * shin) / (2 * thigh * dd)))
        base = math.atan2(dy, dx)
        ks = [(h[0] + thigh * math.cos(base + sg * math.acos(c)),
               h[1] + thigh * math.sin(base + sg * math.acos(c))) for sg in (1, -1)]  # fmt: skip
        return max(ks, key=lambda k: k[0] * f)  # the knee bends forward

    def draw_leg(p, col, shoe):
        a = ankle(p)
        k = knee_of(hip, a)
        _limb(d, hip, k, int(30 * s), col)
        _limb(d, k, a, int(24 * s), col)
        _ellipse(d, a[0] + f * 12 * s, a[1] + 5 * s, 20 * s, 8 * s, shoe)

    def draw_arm(p, col, still=False):
        sw = -0.75 * math.cos(2 * math.pi * p)  # back as the leg of its side strikes ahead
        up, fore = 66 * s, 56 * s
        if still:  # the hand against the ribs, holding: a round thing in it
            el = (shoulder[0] - f * 8 * s, shoulder[1] + up)
            ha = (shoulder[0] + f * 34 * s, shoulder[1] + 52 * s)
            _limb(d, shoulder, el, int(22 * s), col)
            _limb(d, el, ha, int(18 * s), col)
            d.ellipse([ha[0] - 34 * s, ha[1] - 30 * s, ha[0] + 34 * s, ha[1] + 30 * s],
                      fill=(214, 186, 120), outline=LINE, width=2)  # fmt: skip
            return
        el = (shoulder[0] + f * up * math.sin(sw), shoulder[1] + up * math.cos(sw))
        bend = sw + math.radians(95)  # the forearm bent up and forward
        ha = (el[0] + f * fore * math.sin(bend), el[1] + fore * math.cos(bend))
        _limb(d, shoulder, el, int(22 * s), col)
        _limb(d, el, ha, int(18 * s), col)

    far = (60, 70, 96)
    draw_leg(phase + 0.5, far, (150, 150, 150))
    draw_arm(phase + 0.5, far)  # the far arm, forward as the near leg strikes
    d.polygon([(hip[0] - 26 * s, hip[1] + 6 * s), (hip[0] + 26 * s, hip[1] + 6 * s),
               (shoulder[0] + 30 * s, shoulder[1]), (shoulder[0] - 30 * s, shoulder[1])],
              fill=BODY, outline=LINE)  # fmt: skip
    _ellipse(d, head[0], head[1], head_r * 0.92, head_r, SKIN)
    draw_leg(phase, JEANS, LEFT_SHOE)  # the near leg, its shoe red
    draw_arm(phase, BODY, hold)  # the near arm, back as its leg strikes


def side_run_sheet(phases: list, rows: int = 2, face: int = -1, size=(1672, 941),
                   **how) -> Image.Image:  # fmt: skip
    """A sheet of the side runner, one for each phase, in reading order (how: side_runner's
    child, reach, hold)."""
    w, h = size
    per = -(-len(phases) // rows)
    im = Image.new("RGB", size, KEY)
    d = ImageDraw.Draw(im)
    cw, ch = w / per, h / rows
    tall = min(0.80 * ch, 1.5 * cw)
    for k, ph in enumerate(phases):
        r, c = divmod(k, per)
        side_runner(d, (c + 0.5) * cw, (r + 1) * ch - 0.05 * ch, tall, ph, face, **how)
    return im


def back_runner(d, cx: float, ground: float, tall: float, phase: float, child: bool = True):
    """A mannequin running away from us, seen from behind and a little above; phase 0 is the
    left foot striking. Between the strides both feet are off the ground; the foot that has
    pushed off kicks up behind, its sole toward us; the arms, bent, swing against the legs."""
    s = tall / 420.0
    head_r = (40 if child else 30) * s
    p = phase % 1.0
    up = 9 * s * (0.5 - 0.5 * math.cos(4 * math.pi * (p - 0.17) + math.pi))  # high in the air
    top = ground - tall + 8 * s - up
    hip_y = top + (2 * head_r + 140 * s if child else 228 * s)
    _ellipse(d, cx, top + head_r, head_r * 0.9, head_r, (90, 60, 40))
    sh_y = top + 2 * head_r + 14 * s
    d.polygon([(cx - 46 * s, sh_y), (cx + 46 * s, sh_y), (cx + 38 * s, hip_y),
               (cx - 38 * s, hip_y)], fill=BODY, outline=LINE)  # fmt: skip
    for side, lead in ((-1, 0.0), (1, 0.5)):
        fwd, lift = run_foot(p + lead)
        hx = cx + side * 19 * s
        ay = ground - 10 * s - fwd * 20 * s - lift * 190 * s - up * 0.4
        ax = hx - side * 4 * s * lift
        kx, ky = (hx + ax) / 2 + side * 6 * s * lift, (hip_y + ay) / 2 - 26 * s * lift
        _limb(d, (hx, hip_y), (kx, ky), int(30 * s), JEANS)
        _limb(d, (kx, ky), (ax, ay), int(26 * s), JEANS)
        shoe = LEFT_SHOE if side < 0 else RIGHT_SHOE
        tilt = min(1.0, lift * 2.5)
        _ellipse(d, ax, ay + 8 * s, 14 * s, (8 + 12 * tilt) * s, shoe)
    for side in (-1, 1):
        fwd, _ = run_foot(p + (0.0 if side < 0 else 0.5))
        sw = -fwd  # the arm goes forward as its own leg goes back
        sx, sy = cx + side * 46 * s, sh_y + 8 * s
        ex, ey = sx + side * 16 * s, sy + 56 * s - 18 * s * sw
        hx2, hy2 = ex - side * 14 * s, ey - 16 * s - 90 * s * max(0.0, sw) + 30 * s * max(0.0, -sw)
        _limb(d, (sx, sy), (ex, ey), int(18 * s), BODY)
        _limb(d, (ex, ey), (hx2, hy2), int(16 * s), BODY)
        _ellipse(d, hx2, hy2, 8 * s, 9 * s, SKIN)


def back_run_sheet(phases: list, rows: int = 2, size=(1672, 941), child: bool = True):
    """A sheet of mannequins running away from us, one for each phase, in reading order."""
    w, h = size
    per = -(-len(phases) // rows)
    im = Image.new("RGB", size, KEY)
    d = ImageDraw.Draw(im)
    cw, ch = w / per, h / rows
    tall = 0.80 * ch
    for k, ph in enumerate(phases):
        r, c = divmod(k, per)
        back_runner(d, (c + 0.5) * cw, (r + 1) * ch - 0.06 * ch, tall, ph, child)
    return im
