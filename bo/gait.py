"""A walk as footfalls (segment 6's end: the man walks on, out of the picture).

Codex's walk drawings were twelve poses with uneven steps, held two frames each: the owner saw a
walk that was not fluid (2026-12-07). Here the walk is ours at every frame, as the swinging arms
of the run already are: each foot is PUT DOWN at a place and a time (a footfall on every beat of
the recording) and stays exactly there until it lifts; the hips go over each foot in an arc, the
leg under them all but straight, and come down to the next heel's strike; knees and ankles follow
by two-bone geometry, and nothing in them changes by more than a few degrees from one frame to
the next (the first version's knees snapped at every heel strike and every toe-off: the owner,
2026-12-08, still not fluid). From standing: the first step is a short one.

Everything is in parts of the figure's standing height, forward +x, up +y, the ground at 0; a
pose is a pure function of the time.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

STRIKE = 16.0  # the foot's toes are up this many degrees as its heel comes down
TOE = 46.0  # and its heel is up this many as its toes leave the ground
SETTLE = 0.10  # seconds from the heel's strike to the whole sole
PEEL = 0.30  # seconds the heel rises before the toes leave
PASSING = 8.0  # the knee of the leg he stands on, degrees, as the other leg passes it
LOADED = 14.0  # and at its most bent, as it takes his weight just after its heel is down
LEAVES, LANDS = 0.90, 0.45  # a swinging foot's pace as it leaves and as it lands, of its mean
LETS = 0.55  # from this part of a step on, the leg he stands on lets him down to the next
FREED = 1.0  # (how fast a leg that carries nothing stops counting, heights a second)
ROUND = 0.0015  # how round the corner between two legs' arcs is, heights


def _clamp(u: float) -> float:
    return 0.0 if u < 0.0 else 1.0 if u > 1.0 else u


def _smooth(u: float) -> float:
    u = _clamp(u)
    return u * u * (3.0 - 2.0 * u)


SWINGS = (24.0, 18.0)  # an arm swings this far back of hanging and this far forward, degrees


def swing(beats: float, going: float, near: bool) -> tuple:
    """An arm in step with the legs: how far the upper arm is turned forward of hanging and
    the forearm up from it (degrees). Each arm goes with the leg of the OTHER side: it is
    furthest back as the heel of its own side comes down and furthest forward as the other
    heel does, once there and back in two steps, never out of time with them (driven by the
    thigh's angle, as it was, the arms hung back and jerked with the swing of the legs: the
    owner, 2026-12-08: arms and legs out of step, an arm and a leg of one side together). The
    forearm follows the upper arm a little late and bends as the arm comes forward."""
    side = 1.0 if near else -1.0  # (the near heel is down on the even footfalls)
    way = -side * math.cos(math.pi * beats)  # -1 back .. +1 forward
    late = -side * math.cos(math.pi * (beats - 0.14))
    back, fore = SWINGS
    up = (fore if way > 0 else back) * way * going - 2.0
    return up, 11.0 + (9.0 + 9.0 * late) * going


@dataclass(frozen=True)
class Leg:
    """One leg at a moment: its joints (hip, knee, ankle), how far the thigh and the shin are
    turned forward from hanging straight down, and the foot from lying flat (degrees, toes up
    positive); whether the foot is on the ground."""

    hip: tuple
    knee: tuple
    ankle: tuple
    thigh: float
    shin: float
    foot: float
    down: bool


@dataclass(frozen=True)
class Pose:
    hip: tuple  # where the hip joint is
    near: Leg
    far: Leg
    lean: float  # the trunk leans forward, degrees
    going: float  # 0 standing .. 1 walking at its full stride
    beats: float  # footfalls since the first (the near foot lands on the even ones: 0, 2, ...)


@dataclass(frozen=True)
class Walk:
    """land: when the first foot comes down (a beat). The near foot takes the first step."""

    land: float
    beat: float = 0.5555556
    step: float = 0.33  # footfall to footfall
    first: tuple = (0.55, 0.86)  # the first two steps, parts of a step
    air: float = 0.49  # seconds a foot is off the ground
    thigh: float = 0.248
    shin: float = 0.244
    ankle: float = 0.046  # the ankle joint above the sole
    heel: float = 0.030  # the heel's edge behind the ankle
    ball: float = 0.088  # the ball of the foot ahead of it
    lift: float = 0.030  # how much higher than its way the ankle swings
    lead: float = 0.012  # the hips are this far ahead of the middle of the feet
    apart: float = 0.03  # as he stands, the far foot is this far behind the near one

    # ---- the footfalls --------------------------------------------------------------------
    def when(self, n: int) -> float:
        return self.land + (n - 1) * self.beat

    def where(self, n: int) -> float:
        """The ankle's x of footfall n (0: where he stands)."""
        if n <= 0:
            return 0.0
        a, b = self.first
        if n == 1:
            return a * self.step
        return (a + b + (n - 2)) * self.step

    @property
    def start(self) -> float:
        """When he begins to move: his weight goes forward before the first foot lifts."""
        return self.land - self.air - 0.14

    @property
    def tall(self) -> float:
        """The hip joint above the ground when he stands (his knees not locked)."""
        return self.ankle + 0.9992 * (self.thigh + self.shin)

    # ---- one foot -------------------------------------------------------------------------
    def _flat(self, x: float, turn: float) -> tuple:
        """The ankle of a foot planted at x and turned (degrees; toes up positive, about the
        heel; heel up negative, about the ball)."""
        a = math.radians(turn)
        ca, sa = math.cos(a), math.sin(a)
        if turn >= 0.0:
            px, py, vx, vy = x - self.heel, 0.0, self.heel, self.ankle
        else:
            px, py, vx, vy = x + self.ball, 0.0, -self.ball, self.ankle
        return px + vx * ca - vy * sa, py + vx * sa + vy * ca

    def _foot(self, far: int, t: float) -> tuple:
        """The ankle (x, y), the foot's turn and whether it is on the ground, for the near foot
        (far 0: it lands on the odd footfalls) or the far one."""
        n0 = 1 + far
        if t < self.when(n0):
            prev, nxt = 0, n0
        else:
            prev = n0 + 2 * int((t - self.when(n0)) / (2 * self.beat) + 1e-9)
            nxt = prev + 2
        x0, x1 = self.where(prev), self.where(nxt)
        if far and not prev:
            x0 = -self.apart
        up = self.when(nxt) - self.air
        if t <= up:  # on the ground
            turn = 0.0
            if prev and t - self.when(prev) < SETTLE:
                turn = STRIKE * (1.0 - _smooth((t - self.when(prev)) / SETTLE))
            # (a foot that leaves from standing has not been walked off: its heel rises less,
            # or the first step is a march's)
            toe = TOE if prev else 0.5 * TOE
            peel = (t - (up - PEEL)) / PEEL
            if peel > 0.0:
                turn = -toe * _smooth(peel) ** 1.3
            ax, ay = self._flat(x0, turn)
            return ax, ay, turn, True
        toe = TOE if prev else 0.5 * TOE
        u = (t - up) / self.air  # in the air: from the toes' leaving to the heel's strike
        ax0, ay0 = self._flat(x0, -toe)
        ax1, ay1 = self._flat(x1, STRIKE)
        # it leaves the ground already going and comes to it still going forward, as fast as
        # the hips: the leg reaches its furthest as the heel strikes, and not before (a foot
        # that eased to its place was there before the hips were, the leg stretched out stiff)
        land = self.when(nxt)
        pace = (self._hip_x(land) - self._hip_x(land - 0.02)) / 0.02  # the hips', as it lands
        k0, k1 = LEAVES, min(1.5, max(LANDS, 1.08 * pace * self.air / (x1 - x0)))
        e = ((k1 + k0 - 2.0) * u + (3.0 - 2.0 * k0 - k1)) * u * u + k0 * u
        ax = ax0 + (ax1 - ax0) * e
        lift = self.lift if prev else 0.6 * self.lift
        ay = ay0 + (ay1 - ay0) * _smooth(u) + lift * math.sin(math.pi * u**0.8)
        turn = -toe + (toe + STRIKE) * _smooth(u / 0.82)
        return ax, ay, turn, False

    # ---- the hips -------------------------------------------------------------------------
    def _knots(self, n: int) -> tuple:
        """Where the hips are at a moment of their way: n 0 as he begins to move, then at each
        footfall, midway between the two feet."""
        if n <= 0:
            return self.start, 0.0
        return self.when(n), 0.5 * (self.where(n - 1) + self.where(n))

    def _hip_x(self, t: float) -> float:
        if t <= self.start:
            return self.lead
        n = 0 if t < self.land else 1 + int((t - self.land) / self.beat + 1e-9)
        (t0, x0), (t1, x1) = self._knots(n), self._knots(n + 1)
        ta, xa = self._knots(n - 1)
        tb, xb = self._knots(n + 2)
        m0 = 0.0 if n == 0 else (x1 - xa) / (t1 - ta)
        m1 = (xb - x0) / (tb - t0)
        h = t1 - t0
        u = (t - t0) / h
        u2, u3 = u * u, u * u * u
        x = (
            (2 * u3 - 3 * u2 + 1) * x0
            + (u3 - 2 * u2 + u) * h * m0
            + (-2 * u3 + 3 * u2) * x1
            + (u3 - u2) * h * m1
        )
        return x + self.lead

    def _long(self, bend: float) -> float:
        """Hip to ankle with the knee bent so many degrees."""
        c = math.cos(math.radians(bend))
        return math.sqrt(self.thigh**2 + self.shin**2 + 2 * self.thigh * self.shin * c)

    def _arc(self, n: int, t: float) -> float:
        """The hips over the ankle of footfall n's leg (0: the leg he stands on as he sets
        off), as far up as its knee, bent as a knee is at that moment of its step, lets them
        be: an arc over the foot. The knee gives a little as it takes his weight, and
        straightens as the other leg passes."""
        ax, ay, _turn, _down = self._foot(1 - n % 2, t)
        phi = (t - self.when(n)) / self.beat
        bend = PASSING + (LOADED - PASSING) * math.exp(-(((phi - 0.18) / 0.17) ** 2))
        long = self._long(bend) if n else 0.9992 * (self.thigh + self.shin)
        d = self._hip_x(t) - ax
        return ay + math.sqrt(max(1e-9, long * long - d * d))

    def _over(self, n: int, t: float) -> float:
        """How high footfall n's leg carries the hips at t: its arc; from the middle of its
        step it lets him down toward the next heel's strike (its own knee giving, its heel
        rising), and he is there as low as the next leg will take him up. Before its heel is
        down and after the next one is, it carries nothing (given as higher and higher, for
        _hip_y's sake)."""
        t0, t1 = self.when(n), self.when(n + 1)
        if n and t < t0:
            return self._arc(n, t0) + FREED * (t0 - t)
        nxt = self._arc(n + 1, t1)
        if t > t1:
            return nxt + FREED * (t - t1)
        mine = self._arc(n, t)
        since = t0 + LETS * self.beat if n else self.start  # (the first step: from the start)
        return mine + (nxt - mine) * _smooth((t - since) / (t1 - since))

    def _hip_y(self, t: float) -> float:
        """The hips go over each foot in an arc and are lowest as the next heel comes down: the
        lower of what the two legs would carry, the corner between the arcs rounded (the knee
        of the leg that lands gives there: his weight). The first version held the hips low
        and only kept them within each leg's reach: the swinging leg was stretched out stiff
        before its heel was down, and its knee gave by twelve degrees in one frame, every step:
        the walk hitched (the owner, 2026-12-08: still not fluid)."""
        k = max(0, 1 + math.floor((t - self.land) / self.beat + 1e-9))
        ys = [self._over(n, t) for n in (k - 1, k, k + 1) if n >= 0]
        low = min(ys)
        return low - ROUND * math.log(sum(math.exp(-(y - low) / ROUND) for y in ys))

    # ---- the pose -------------------------------------------------------------------------
    def _leg(self, hip: tuple, far: int, t: float) -> Leg:
        ax, ay, turn, down = self._foot(far, t)
        dx, dy = ax - hip[0], hip[1] - ay
        d = math.hypot(dx, dy)
        most = 0.9995 * (self.thigh + self.shin)
        if d > most:  # (out of reach: the ankle comes to the leg, not the leg apart)
            ax, ay = hip[0] + dx * most / d, hip[1] - dy * most / d
            dx, dy, d = ax - hip[0], hip[1] - ay, most
        base = math.atan2(dx, dy)  # from straight down, forward positive
        c = (self.thigh**2 + d * d - self.shin**2) / (2 * self.thigh * d)
        th = base + math.acos(max(-1.0, min(1.0, c)))  # the knee bends forward
        knee = (hip[0] + self.thigh * math.sin(th), hip[1] - self.thigh * math.cos(th))
        sh = math.atan2(ax - knee[0], knee[1] - ay)
        return Leg(hip, knee, (ax, ay), math.degrees(th), math.degrees(sh), turn, down)

    def pose(self, t: float) -> Pose:
        hip = (self._hip_x(t), self._hip_y(t))
        going = _smooth((t - self.start) / (self.land + self.beat - self.start))
        # the trunk leans into the walk, and nods a little as each foot takes his weight
        nod = math.cos(2 * math.pi * ((t - self.land) / self.beat - 0.15))
        lean = (2.6 + 0.8 * nod) * going
        return Pose(hip, self._leg(hip, 0, t), self._leg(hip, 1, t), lean, going,
                    (t - self.land) / self.beat)

    def x(self, t: float) -> float:
        """How far he has come (the hips)."""
        return self._hip_x(t) - self.lead
