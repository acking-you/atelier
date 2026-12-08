"""What every part of the film shares: the ground line, the lights the left selves keep, and a
few small helpers (bc/scenes/README.md)."""
from __future__ import annotations

from bc.kit.core import clamp, hexc, smooth
from bc.kit.figure import figure
from bc.kit.light import LIGHTS

FEET_Y = 884.0          # where people stand in an outdoor wide (82 % of the height)

# A self that has been left keeps the light of its stage wherever it is seen again (STORY_v4.md,
# "Own light"): the Boy a summer morning, the Schoolboy the gold of a river sunset, the Student
# the yellow of the ginkgo. left_self() paints a figure in that light with a soft glow of its own.
OWN = {
    "boy": LIGHTS["morning"].but(key=(1.36, 1.24, 0.96), amb=(0.6, 0.64, 0.74), rim=(0.9, 0.8, 0.5)),
    "teen": LIGHTS["golden"].but(key=(1.42, 1.12, 0.74), amb=(0.56, 0.5, 0.6), rim=(1.0, 0.72, 0.38)),
    "student": LIGHTS["golden"].but(key=(1.4, 1.2, 0.7), amb=(0.58, 0.54, 0.56), rim=(1.0, 0.84, 0.36)),
}
GLOW = {"boy": hexc("#FFE6A8"), "teen": hexc("#FFC27A"), "student": hexc("#FFD96A")}


def left_self(F, x: float, y: float, h: float, P, look, who: str, a: float = 1.0, **kw) -> dict:
    """A left self (who: 'boy', 'teen', 'student') standing in his own light."""
    L = OWN[who]
    side = F.light.dir[0]
    L = L.but(dir=(abs(L.dir[0]) * (1 if side > 0 else -1), L.dir[1], L.dir[2]),
              rim_dir=(abs(L.rim_dir[0]) * (1 if side > 0 else -1), L.rim_dir[1]))
    return figure(F, x, y, h, P, look, light=L, glow=GLOW[who], a=a, **kw)


def follow(x: float, lo: float | None = None, hi: float | None = None) -> float:
    """A camera x that follows a walker's travelled distance (pass the gait's g.d + x0, never the
    stepping pelvis), kept between lo and hi."""
    if lo is not None:
        x = max(lo, x)
    if hi is not None:
        x = min(hi, x)
    return x


def fade_in(t: float, t0: float, dur: float = 1.0) -> float:
    return smooth(clamp((t - t0) / dur))
