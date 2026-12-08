"""Puppets from kits: a figure pinned together from drawn pieces and moved on the rig.

A kit is a sheet of the pieces of one body in side view (bx/art/sprites/kit_*.png, drawn by the
codex CLI from the cast's model sheets: head, torso, an upper arm, a forearm with its hand, a
thigh, a lower leg, a foot), each drawn hanging straight down. Every piece is painted once in the
canvas's own dabs (dabs.Strip), its two pins are found from its shape, and it is carried by a
bone of version 5's rig (bc/ink/figure.py). A figure is then a new pose at every frame, never two
at once, with nothing hidden that has to be made up (a whole drawing cut apart has no trunk
behind its arm), and every hand and foot is the one that was drawn.

    boy = Figure("kit_boy", BOY)                    # the pieces by name, and the build
    J = boy.draw(c, x, y, px, pose, head="hat")     # feet at (x, y), px tall; gives the joints
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from functools import cache

import numpy as np
import skia

from bc.ink.figure import Build, Look, Pose, _ik2, hand_at, mixp, solve
from bc.ink.gait import gait, speed_keys

from . import dabs

CUBIC = skia.SamplingOptions(skia.CubicResampler.Mitchell())
FAR_TINT = (0.84, 0.82, 0.90)  # the arm and leg on the far side, a little in shade


@dataclass(frozen=True)
class Spec:
    """Who a kit is: which piece is what, the build its pieces are pinned to, and what to mend.
    pieces: name -> the number of its drawing on the sheet. fat: name -> how much wider (or
    narrower) than drawn a piece is laid. head_k: the head's size against the build's."""

    kit: str
    pieces: dict
    build: Build
    stand: float  # the whole figure's height on the sheet, px (for the size of the dabs)
    fat: dict = field(default_factory=dict)
    head_k: float = 1.0
    neck: float = 0.16  # how much of the head piece's height is its neck
    wrist: float = 0.66  # where the wrist is along the forearm piece
    pelvis: float = 0.86  # where the hips are pinned on the torso piece, from its top
    mend_shoulder: bool = True
    skin: tuple = (0.96, 0.72, 0.50)
    more: tuple = ()  # (name, kit, number): pieces taken from another kit (legs, shoes)
    name: str = ""

    def __hash__(self):
        return hash((self.kit, self.name, tuple(sorted(self.pieces.items())), self.more))


def _pins(alpha: np.ndarray) -> dict:
    """The shape of a piece that hangs straight down: its box, and the middle and half width of
    its top and bottom ends."""
    ys, xs = np.nonzero(alpha > 40)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    h = y1 - y0 + 1

    def end(a, b):
        rows = alpha[int(y0 + a * h) : int(y0 + b * h) + 1] > 40
        cols = np.nonzero(rows.any(0))[0]
        return (cols.min() + cols.max()) / 2.0, (cols.max() - cols.min() + 1) / 2.0

    top, bot = end(0.02, 0.12), end(0.88, 0.98)
    return {"box": (x0, y0, x1, y1), "top": top, "bot": bot, "h": h, "w": x1 - x0 + 1}


class Figure:
    def __init__(self, spec: Spec):
        self.spec = spec
        self.look = Look(spec.name or spec.kit, build=spec.build)
        strip = dabs.Strip(spec.kit, stand=spec.stand)
        self.parts = {}
        todo = [(name, strip, i) for name, i in spec.pieces.items()]
        todo += [(n, dabs.Strip(k, stand=spec.stand), i) for n, k, i in spec.more]
        for name, src, i in todo:
            img = src.poses[3][i]
            a = np.asarray(
                img.toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType)
            ).copy()
            if name == "torso" and spec.mend_shoulder:
                # the sheet marks where the arm is pinned with a round of skin on the shoulder:
                # it is painted over in the colour of what he wears there
                rgb = a[..., :3].astype(np.float32)
                h = a.shape[0]
                top = np.zeros(a.shape[:2], bool)
                top[: int(0.62 * h)] = True
                skin = (
                    top
                    & (a[..., 3] > 40)
                    & (np.abs(rgb - np.array(spec.skin, np.float32) * 255).max(-1) < 46)
                )
                if skin.any():
                    cloth = (a[..., 3] > 200) & top & ~skin
                    cloth &= rgb.sum(-1) > np.percentile(rgb[cloth].sum(-1), 35)
                    a[skin, :3] = np.median(rgb[cloth], axis=0).astype(np.uint8)
                img = skia.Image.frombytes(
                    np.ascontiguousarray(a).tobytes(),
                    (a.shape[1], a.shape[0]),
                    skia.kRGBA_8888_ColorType,
                    skia.kUnpremul_AlphaType,
                )
            p = _pins(a[..., 3])
            self.parts[name] = (img, p, self._bone(name, p))

    def _bone(self, name: str, p: dict) -> tuple:
        """The two pins of a piece, in its own px: where its bone starts and ends."""
        x0, y0, x1, y1 = p["box"]
        (tx, tr), (bx, br), h, w = p["top"], p["bot"], p["h"], p["w"]
        s = self.spec
        kind = name.split("_")[0]
        if kind in ("upper", "thigh"):
            return (tx, y0 + tr), (bx, y1 - br)
        if kind == "shin":
            return (tx, y0 + tr), (bx, y1 - 0.5 * br)
        if kind == "fore":
            return (tx, y0 + tr), (tx + (bx - tx) * s.wrist, y0 + s.wrist * h)
        if kind == "foot":  # the ankle at the top of its stub; the toe at the tip of the sole
            return (tx, y0 + 0.16 * h), (x1 - 0.10 * w, y1 - 0.14 * h)
        if kind == "torso":  # from the hips up to the base of the neck
            return (bx, y0 + s.pelvis * h), (tx, y0 + 0.03 * h)
        if kind == "head":  # from the base of the neck up through the skull
            return (bx, y1 - 0.25 * s.neck * h), (bx, y0 + 0.30 * h)
        mid = (x0 + x1) / 2.0  # anything else (a hat, a bag) is laid upright by its middle
        return (mid, y0), (mid, y1)

    def _lay(self, c, name, a, b, paint, wide=None, fixed=None):
        """Lay a piece with its bone from a to b (canvas px). fixed: its scale, when the bone
        only gives its place and its turn (the head)."""
        img, _p, (sa, sb) = self.parts[name]
        ux, uy = sb[0] - sa[0], sb[1] - sa[1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        k = fixed or math.hypot(dx, dy) / (math.hypot(ux, uy) + 1e-9)
        ang = math.atan2(dy, dx) - math.atan2(uy, ux)
        fat = (wide or 1.0) * self.spec.fat.get(name, 1.0)
        c.save()
        c.translate(a[0], a[1])
        c.rotate(math.degrees(ang))
        # the bone lies along the piece: wider is across it
        base = math.degrees(math.atan2(uy, ux))
        c.rotate(base)
        c.scale(k, k * fat)
        c.rotate(-base)
        c.translate(-sa[0], -sa[1])
        c.drawImage(img, 0, 0, CUBIC, paint)
        c.restore()

    def draw(
        self,
        c: skia.Canvas,
        x: float,
        y: float,
        px: float,
        pose: Pose,
        head: str = "head",
        tint=None,
        alpha: float = 1.0,
        hold=None,
        pack: str | None = None,
        legs: tuple | None = None,
        behind=None,
    ) -> dict:
        """Draw the figure px tall with its ground point at (x, y), in the pose (pose["face"]
        below 0: facing left). head names the head piece; hold(c, J, px) is drawn before the
        near arm (what the hand carries); pack names a piece carried on the back, behind(c, J,
        px) draws something there. hold and behind draw in the figure's own px (the ground point
        at 0, 0, x to its front). Gives back the joints in canvas px."""
        J0 = solve(self.look, pose)
        sg = 1.0 if pose["face"] >= 0 else -1.0
        J = {n: (q[0] * px, -q[1] * px) for n, q in J0.items()}
        B = self.spec.build

        def paint(k=(1.0, 1.0, 1.0)):
            t = tint or (1.0, 1.0, 1.0)
            p = skia.Paint(AntiAlias=True, Alphaf=alpha)
            m = [t[0] * k[0], 0, 0, 0, 0, 0, t[1] * k[1], 0, 0, 0, 0, 0, t[2] * k[2], 0, 0]
            p.setColorFilter(skia.ColorFilters.Matrix(m + [0, 0, 0, 1, 0]))
            return p

        near, far = paint(), paint(FAR_TINT)
        th, sh_, ft = legs or ("thigh", "shin", "foot")
        c.save()
        c.translate(x, y)
        # (a face between -1 and 1 is a turn on the spot: the figure is seen narrower for a frame
        # or two as it comes round, as a cut-out turns)
        c.scale(sg * max(0.22, min(1.0, abs(pose["face"]))), 1.0)

        def arm(side, p):
            self._lay(c, "upper", J["sh"], J["elb" + side], p)
            e, w = J["elb" + side], J["wr" + side]
            self._lay(c, "fore", e, w, p)

        def leg(side, p):
            self._lay(c, th, J["pel"], J["knee" + side], p)
            self._lay(c, sh_, J["knee" + side], J["ank" + side], p)
            self._lay(c, ft, J["ank" + side], J["toe" + side], p)

        arm("l", far)
        leg("l", far)
        if behind is not None:  # what is carried on the back
            behind(c, J, px)
        if pack:
            self._lay(c, pack, J["neck"], J["waist"], near)
        self._lay(c, "torso", J["pel"], J["neck"], near)
        hd = self.parts["head"]  # every head of a kit is drawn at the bare head's scale
        k_head = self.spec.head_k * 2.0 * B.R * px / (hd[1]["h"] * (1.0 - self.spec.neck))
        self._lay(c, head, J["neck"], J["head"], near, fixed=k_head)
        leg("r", near)
        if hold is not None:
            hold(c, J, px)
        arm("r", near)
        c.restore()
        return {n: (x + sg * q[0], y + q[1]) for n, q in J.items()}


@cache
def figure(spec: Spec) -> Figure:
    return Figure(spec)


# ---- someone with a way to go -------------------------------------------------------------------
@dataclass
class Mover:
    """Someone who goes along the road: who (a Spec), how tall (m), where they are at t_at (m
    along the road), and how fast they go when ([(t, m/s)], to the right +). run: [(t, 0..1)]."""

    spec: Spec
    h: float
    x_at: float
    t_at: float
    speed: list
    run: tuple = ((0.0, 0.0),)
    cadence: float = 1.0
    phase: float = 0.0
    arms: float = 1.0

    def __post_init__(self):
        self.dist = speed_keys(self.speed, self.speed[0][0])
        self.x0 = self.x_at - self.dist(self.t_at)

    def x(self, t: float) -> float:
        return self.x0 + self.dist(t)

    def v(self, t: float) -> float:
        return (self.dist(t + 0.02) - self.dist(t - 0.02)) / 0.04

    def running(self, t: float) -> float:
        return keyed(list(self.run), t)

    def _gait(self, t: float, running: bool, base, hold: str, sgn: int) -> Pose:
        dist = (lambda q: -self.dist(q)) if sgn < 0 else self.dist
        return gait(
            t,
            0.0,
            dist,
            figure(self.spec).look,
            self.h,
            face=1,
            cadence=2.0 if running else self.cadence,
            run=1.0 if running else 0.0,
            phase=self.phase,
            arms=self.arms * (0.7 if running else 1.0),
            hold=hold,
            base=base,
            arc=True,
        ).pose

    def pose(self, t: float, base: Pose | None = None, hold: str = "", face=None) -> Pose:
        """The pose at t: the mean of the gait over a twentieth of a second round t. Where the
        pace changes (setting off, stopping, a walk becoming a run) the gait re-plants a foot or
        re-times a step from one instant to the next; the mean turns such an instant into three
        frames of quick movement, and leaves an even gait as it is (a foot that stands, stands)."""
        out = None
        for k, d in enumerate((-0.025, -0.0125, 0.0, 0.0125, 0.025)):
            p = self._pose(t + d, base, hold, face)
            out = p if out is None else mixp(out, p, 1.0 / (k + 1))
        return out

    def _pose(self, t: float, base: Pose | None = None, hold: str = "", face=None) -> Pose:
        """The gait's own pose at t. A walk and a run each keep their own even beat; between them
        the pose is a blend of the two (one figure, its joints part way), never a gait whose
        beat is being changed under it (that sends the legs through many steps in a moment)."""
        vv = self.v(t)
        r = self.running(t)
        sgn = -1 if vv < -1e-3 else 1
        if r <= 0.0:
            p = self._gait(t, False, base, hold, sgn)
        elif r >= 1.0:
            p = self._gait(t, True, base, hold, sgn)
        else:
            w = r * r * (3 - 2 * r)
            p = mixp(self._gait(t, False, base, hold, sgn), self._gait(t, True, base, hold, sgn), w)
        still = abs(vv) < 0.1
        breath = 0.006 * math.sin(t * 1.7 + self.phase) if still else 0.0
        return p.but(face=float(sgn) if face is None else face, lean=p["lean"] + breath)


def keyed(keys, t: float) -> float:
    """A number keyed in time [(t, value), ...], eased between keys, held outside them."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (ta, a), (tb, b) in zip(keys, keys[1:]):
        if t < tb:
            u = (t - ta) / (tb - ta)
            return a + (b - a) * u * u * (3 - 2 * u)
    return keys[-1][1]


# ---- the dog ----------------------------------------------------------------------------------
class Dog:
    """The yellow dog from its kit (head, body, tail, front and hind legs in two pieces each),
    on four legs of its own: at a trot the diagonal pairs go together, and each paw stays where
    it is put until its leg has passed over it. Sizes are in parts of its height at the shoulder."""

    PIECES = {"head": 0, "body": 1, "tail": 2, "f_up": 3, "f_lo": 4, "h_up": 5, "h_lo": 6}
    LONG = 0.78  # hip to shoulder
    HIP, SHO = 0.70, 0.74  # how high they are
    UP, LO = 0.38, 0.40  # a leg's two pieces

    def __init__(self, kit: str = "kit_dog", stand: float = 900.0):
        strip = dabs.Strip(kit, stand=stand)
        self.parts = {}
        for name, i in self.PIECES.items():
            img = strip.poses[3][i]
            a = np.asarray(
                img.toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType)
            )
            self.parts[name] = (img, _pins(a[..., 3]))

    def _bone(self, name: str) -> tuple:
        _img, p = self.parts[name]
        x0, y0, x1, y1 = p["box"]
        (tx, tr), (bx, br), h, w = p["top"], p["bot"], p["h"], p["w"]
        if name == "body":  # from the hip to the shoulder, level
            return (x0 + 0.13 * w, y0 + 0.46 * h), (x1 - 0.15 * w, y0 + 0.46 * h)
        if name == "head":  # from the base of the neck upward
            return (bx, y1 - 0.12 * h), (bx, y0 + 0.3 * h)
        if name == "tail":  # from its root, at the lower left, upward
            return (x0 + 0.30 * w, y1 - 0.18 * h), (x0 + 0.30 * w, y0 + 0.2 * h)
        if name.endswith("_up"):
            return (tx, y0 + 0.8 * tr), (bx, y1 - br)
        return (tx, y0 + tr), (bx - 0.25 * br, y1 - 0.10 * h)  # down to the paw's pad

    def _lay(self, c, name, a, b, paint, fixed=None):
        img, _p = self.parts[name]
        sa, sb = self._bone(name)
        ux, uy = sb[0] - sa[0], sb[1] - sa[1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        k = fixed or math.hypot(dx, dy) / (math.hypot(ux, uy) + 1e-9)
        c.save()
        c.translate(a[0], a[1])
        c.rotate(math.degrees(math.atan2(dy, dx) - math.atan2(uy, ux)))
        c.scale(k, k)
        c.translate(-sa[0], -sa[1])
        c.drawImage(img, 0, 0, CUBIC, paint)
        c.restore()

    def draw(
        self,
        c: skia.Canvas,
        x: float,
        y: float,
        px: float,
        t: float,
        dist=None,
        sit: float = 0.0,
        face: float = 1.0,
        tint=None,
        wag: float = 1.0,
        step: float = 0.2778,
        hop: float = 0.0,
        alpha: float = 1.0,
    ) -> None:
        """The dog px tall at the shoulder, the ground under its chest at (x, y). dist(t): how far
        it has gone, in its own heights (None: it stays). sit 0..1; step: seconds a pair of legs
        takes; hop lifts all of it (a leap)."""

        def paint(k=(1.0, 1.0, 1.0)):
            q = tint or (1.0, 1.0, 1.0)
            p = skia.Paint(AntiAlias=True, Alphaf=alpha)
            m = [q[0] * k[0], 0, 0, 0, 0, 0, q[1] * k[1], 0, 0, 0, 0, 0, q[2] * k[2], 0, 0]
            p.setColorFilter(skia.ColorFilters.Matrix(m + [0, 0, 0, 1, 0]))
            return p

        near, far = paint(), paint((0.90, 0.86, 0.86))
        T = step
        going = 0.0
        if dist is not None:
            going = min(1.0, abs(dist(t + 0.02) - dist(t - 0.02)) / 0.04 / 0.6)
        bob = 0.016 * math.sin(t / T * math.pi) * going
        hip = (-self.LONG, self.HIP * (1 - 0.42 * sit) + bob + hop)
        sho = (0.0, self.SHO - 0.05 * sit + 0.6 * bob + hop)

        def foot(root, ph):
            if dist is None or going <= 0:
                fx, fy = 0.03, 0.0
            else:
                u = (t / (2 * T) + ph) % 1.0
                k0 = math.floor(t / (2 * T) + ph)
                t_land = (k0 - ph) * 2 * T
                here = dist(t)
                on = 0.55  # the part of a stride a paw stands
                a = dist(t_land + on * T) - here  # where it stands, from its root
                if u < on:
                    fx, fy = a, 0.0
                else:
                    e = (u - on) / (1 - on)
                    e2 = e * e * (3 - 2 * e)
                    b = dist(t_land + 2 * T + on * T) - here
                    fx, fy = a + (b - a) * e2, 0.10 * math.sin(math.pi * e) * going
            if sit > 0 and root is hip:
                fx = fx * (1 - sit) + 0.30 * sit
            return (root[0] + fx, fy + hop * (1.0 if hop > 0 else 0.0))

        def leg(root, ph, up, lo, p, fwd):
            f = foot(root, ph)
            # (y is up here: the knee of a front leg bends back, the hock of a hind leg forward)
            knee, f2 = _ik2(root[0], root[1], f[0], f[1], self.UP, self.LO, fwd)
            self._lay(c, up, pt(root), pt(knee), p)
            self._lay(c, lo, pt(knee), pt(f2), p)

        def pt(q):
            return (q[0] * px, -q[1] * px)

        c.save()
        c.translate(x, y)
        c.scale(face, 1.0)
        leg(hip, 0.5, "h_up", "h_lo", far, 1.0)
        leg(sho, 0.0, "f_up", "f_lo", far, -1.0)
        w = math.sin(t * 9.0) * wag
        root = (hip[0] - 0.02, hip[1] + 0.06)
        tip = (
            root[0] + 0.25 * math.sin(0.25 * w - 0.15),
            root[1] + 0.25 * math.cos(0.25 * w - 0.15),
        )
        self._lay(c, "tail", pt(root), pt(tip), near, fixed=0.52 * px / self.parts["tail"][1]["h"])
        self._lay(c, "body", pt(hip), pt(sho), near)
        nod = 0.05 * math.sin(t * 1.3) + 0.10 * math.sin(t / T * math.pi) * going * 0.3
        neck = (sho[0] + 0.02, sho[1] + 0.02)
        lean = 0.42 + nod - 0.25 * sit
        top = (neck[0] + 0.3 * math.sin(lean), neck[1] + 0.3 * math.cos(lean))
        neck = (neck[0] + 0.02, neck[1] + 0.02)
        self._lay(c, "head", pt(neck), pt(top), near, fixed=0.62 * px / self.parts["head"][1]["h"])
        leg(hip, 0.0, "h_up", "h_lo", near, 1.0)
        leg(sho, 0.5, "f_up", "f_lo", near, -1.0)
        c.restore()


@cache
def dog() -> Dog:
    return Dog()


# ---- a bicycle, and who rides it ----------------------------------------------------------------
class Bike:
    """The bicycle from its kit: its frame and a wheel that turns twice. Places on the frame's
    drawing are in its own px (PPM of them a metre): the rear axle, the crank, the saddle's top,
    the grip, the front axle."""

    REAR, CRANK, SADDLE, GRIP, FRONT = (12, 322), (218, 340), (142, 80), (324, 14), (483, 327)
    PPM = 442.0
    WHEEL_R, CRANK_R = 0.33, 0.17  # metres
    GEAR = 0.73  # metres travelled for a radian of the crank

    def __init__(self):
        strip = dabs.Strip("kit_bike", stand=1300.0)
        a = np.asarray(
            strip.poses[3][0].toarray(
                colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType
            )
        ).copy()
        ax, ay = strip.anchor
        self.off = (ax, ay)  # where the drawing's own corner lies in the painted picture
        ys, xs = np.nonzero(a[..., 3] > 40)
        self.corner = (xs.min(), ys.min())
        cx, cy = self.corner[0] + self.CRANK[0], self.corner[1] + self.CRANK[1]
        a[cy - 30 : cy + 60, cx + 34 : cx + 140, 3] = 0  # the drawn crank arm and pedal: ours turn
        self.frame = skia.Image.frombytes(
            np.ascontiguousarray(a).tobytes(), (a.shape[1], a.shape[0]),
            skia.kRGBA_8888_ColorType, skia.kUnpremul_AlphaType,
        )  # fmt: skip
        w = np.asarray(
            strip.poses[3][1].toarray(
                colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType
            )
        ).copy()
        r, g, b = (w[..., q].astype(np.int16) for q in range(3))
        w[(r > g + 28) & (b > g + 28), 3] = 0  # what is left of the key colour between the spokes
        self.wheel = skia.Image.frombytes(
            np.ascontiguousarray(w).tobytes(), (w.shape[1], w.shape[0]),
            skia.kRGBA_8888_ColorType, skia.kUnpremul_AlphaType,
        )  # fmt: skip
        ys, xs = np.nonzero(w[..., 3] > 40)
        self.hub = ((xs.min() + xs.max()) / 2.0, (ys.min() + ys.max()) / 2.0)
        self.wheel_px = (xs.max() - xs.min() + ys.max() - ys.min()) / 4.0

    def place(self, name: str) -> tuple:
        """A place of the bicycle, in metres from the ground point under the crank (x forward,
        y up)."""
        px, py = getattr(self, name)
        return (px - self.CRANK[0]) / self.PPM, self.WHEEL_R + (self.REAR[1] - py) / self.PPM

    def pedal(self, dist: float, far: bool = False) -> tuple:
        a = dist / self.GEAR + (math.pi if far else 0.0)
        cx, cy = self.place("CRANK")
        return cx + self.CRANK_R * math.sin(a), cy + self.CRANK_R * math.cos(a)

    def draw(self, c: skia.Canvas, k: float, dist: float, paint: skia.Paint) -> None:
        """Draw it with the ground point under its crank at the canvas's origin, k px a metre,
        when it has gone dist metres."""
        for name in ("REAR", "FRONT"):
            x, y = self.place(name)
            s = self.WHEEL_R * k / self.wheel_px
            c.save()
            c.translate(x * k, -y * k)
            c.rotate(math.degrees(dist / self.WHEEL_R))
            c.scale(s, s)
            c.drawImage(self.wheel, -self.hub[0], -self.hub[1], CUBIC, paint)
            c.restore()
        s = k / self.PPM
        c.save()
        c.scale(s, s)
        c.translate(
            -self.CRANK[0] - self.corner[0],
            -(self.REAR[1] + self.WHEEL_R * self.PPM) - self.corner[1],
        )
        c.drawImage(self.frame, 0, 0, CUBIC, paint)
        c.restore()
        cx, cy = self.place("CRANK")
        for far in (True, False):  # the two crank arms and their pedals
            px, py = self.pedal(dist, far)
            col = (0.45, 0.46, 0.5) if far else (0.72, 0.73, 0.76)
            dabs.dab(c, cx * k, -cy * k, px * k, -py * k, max(1.5, 0.022 * k), col, 5)
            dabs.dab(c, (px - 0.05) * k, -py * k, (px + 0.05) * k, -py * k, max(1.5, 0.03 * k),
                     (0.5, 0.3, 0.22), 6)  # fmt: skip


@cache
def bike() -> Bike:
    return Bike()


def riding(spec: Spec, h: float, dist: float, up: float = 0.0, t: float = 0.0) -> Pose:
    """The pose of someone h metres tall on the bicycle when it has gone dist metres: on the
    saddle, hands on the grips, feet going round with the pedals. up 0..1: standing on the
    pedals, leaning over the bar."""
    b = bike()
    B = spec.build
    leg = B.leg * h
    sx, sy = b.place("SADDLE")
    pel = (sx + 0.03 + 0.16 * up, sy + 0.06 + 0.13 * up)
    P = Pose(
        pf=pel[0] / leg, pu=(pel[1] - leg) / leg, lean=0.36 + 0.22 * up + 0.01 * math.sin(t * 2.1)
    )
    for side, far in (("l", True), ("r", False)):
        px, py = b.pedal(dist, far)
        P[side + "f"] = ((px - 0.02) / leg, (py + 0.075 - B.ankle * h) / leg)
        P[side + "a"] = -0.12 + 0.22 * math.sin(dist / b.GEAR + (math.pi if far else 0.0))
    gx, gy = b.place("GRIP")
    for side in "lr":
        P[side + "h"] = hand_at(Look("rider", build=B), P, side, (gx - 0.02) / h, (gy + 0.02) / h)
    return P


# ---- the cast ---------------------------------------------------------------------------------
BOY = Spec(
    "kit_boy",
    {
        "head_hat": 0,
        "head": 1,
        "torso": 2,
        "upper": 3,
        "fore": 4,
        "thigh": 5,
        "shin": 6,
        "foot": 7,
    },
    Build(R=0.118, neck=0.010, torso=0.345, leg=0.405, arm=0.295, foot=0.15, ankle=0.035),
    stand=1150.0,
    fat={"torso": 0.70, "thigh": 0.84, "upper": 0.9},
    name="boy",
)
MAN = Spec(
    "kit_man",
    {
        "head": 0,
        "head_hat": 1,
        "torso": 2,
        "upper": 3,
        "fore": 4,
        "thigh": 5,
        "shin": 6,
        "foot": 7,
        "hat": 8,
    },
    Build(R=0.079, neck=0.020, torso=0.345, leg=0.482, arm=0.335, foot=0.14, ankle=0.03),
    stand=1600.0,
    fat={"torso": 0.80, "thigh": 0.86, "shin": 0.9},
    mend_shoulder=False,
    name="man",
)
TEEN = Spec(
    "kit_teen",
    {
        "head": 0,
        "head_g": 1,
        "torso": 2,
        "upper": 3,
        "fore": 4,
        "thigh": 5,
        "shin": 6,
        "foot": 7,
    },
    Build(R=0.088, neck=0.016, torso=0.343, leg=0.47, arm=0.325, foot=0.14, ankle=0.03),
    stand=1500.0,
    fat={"torso": 0.80, "thigh": 0.82, "shin": 0.86},
    mend_shoulder=False,
    name="teen",
)
STUDENT = Spec(
    "kit_student",
    {"head": 0, "torso": 1, "upper": 2, "fore": 3, "thigh": 4, "shin": 5, "foot": 6, "pack": 7},
    Build(R=0.082, neck=0.018, torso=0.343, leg=0.48, arm=0.33, foot=0.14, ankle=0.03),
    stand=1600.0,
    fat={"torso": 0.86, "thigh": 0.84, "shin": 0.9},
    mend_shoulder=False,
    name="student",
)
PAL = Spec(
    "kit_pal",
    {"head": 0, "torso": 1, "upper": 2, "fore": 3, "thigh": 4, "shin": 5, "foot": 6},
    Build(R=0.092, neck=0.014, torso=0.348, leg=0.46, arm=0.32, foot=0.14, ankle=0.03),
    stand=1500.0,
    fat={"torso": 0.92, "thigh": 0.70, "shin": 0.84},
    mend_shoulder=False,
    name="pal",
)
_LONG = dict(R=0.080, neck=0.018, torso=0.345, leg=0.482, arm=0.33, foot=0.14, ankle=0.03)
MATE_A = Spec(  # the tall roommate
    "kit_mates",
    {"head": 0, "torso": 1, "upper": 2, "fore": 3},
    Build(**_LONG),
    stand=1600.0,
    fat={"torso": 0.86, "thigh": 0.52, "shin": 0.72},
    mend_shoulder=False,
    more=(("thigh", "kit_legs", 0), ("shin", "kit_legs", 1), ("foot", "kit_legs", 2)),
    name="mate_a",
)
MATE_B = Spec(  # the small one with round glasses
    "kit_mates",
    {"head": 4, "torso": 5, "upper": 6, "fore": 7},
    Build(**{**_LONG, "R": 0.086}),
    stand=1600.0,
    fat={"torso": 0.86, "thigh": 0.52, "shin": 0.72},
    mend_shoulder=False,
    more=(("thigh", "kit_legs", 3), ("shin", "kit_legs", 4), ("foot", "kit_legs", 5)),
    name="mate_b",
)
