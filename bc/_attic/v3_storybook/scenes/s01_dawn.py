"""Take 1, the dawn (0 to 24.73): black to the sky over the paddies, the title, the camera comes
down to the ridge path by the camphor tree where the Boy sits with the dog. At departure 1
(LRC 14, 18.48) he gets up and sets off right along the path, the dog trotting after him, and
the camera tracks with them."""
from __future__ import annotations

from bc.kit import fx
from bc.kit.body import figure
from bc.kit.canvas import Cam
from bc.kit.cast import BOY
from bc.kit.core import clamp, lerp, smooth
from bc.kit.dog import dog, dog_gait, dog_lie, dog_mix, dog_stand
from bc.kit.light import LIGHTS, mix_light
from bc.kit.rig import HALF_PI, alive, gait, mixp, sit_ground, speed_keys

from ._util import fade
from ._village import FEET_Y, Valley

SPAN = (0.0, 24.73)

H_BOY = 190.0
S_DOG = 0.27 * H_BOY
SIT_X = 1540.0
RISE = (18.48, 19.7)            # getting up off the root
WALK = speed_keys([(19.9, 0.0), (21.2, 112.0)])
DOG = speed_keys([(20.5, 0.0), (21.6, 118.0)])
DOG_X = 1430.0


def _light(t: float):
    """Predawn to dawn over the first sixteen seconds."""
    return mix_light(LIGHTS["predawn"], LIGHTS["dawn"], smooth(clamp((t - 1.0) / 15.0)))


def walk_x(t: float) -> float:
    return gait(t, SIT_X + 30.0, WALK, BOY, H_BOY, yaw=HALF_PI).x


def boy(F, t: float) -> float:
    """Paint the Boy; returns his ground x."""
    sitting = sit_ground(BOY, knees=0.7, hands="knees")
    g = gait(t, SIT_X + 30.0, WALK, BOY, H_BOY, yaw=HALF_PI)
    w = smooth(clamp((t - RISE[0]) / (RISE[1] - RISE[0])))
    P = sitting if t < RISE[0] else (mixp(sitting, g.pose, w) if t < RISE[1] else g.pose)
    x = lerp(SIT_X, g.x, w)
    P = alive(P.but(joy=0.35), t, seed=3, amt=0.6)
    figure(F, x, FEET_Y, H_BOY, P, BOY, seed=3)
    return x


def pup(F, t: float) -> None:
    g = dog_gait(t, DOG_X, DOG, S_DOG, facing=1)
    w = smooth(clamp((t - 19.2) / 1.3))
    P = dog_mix(dog_lie(), dog_stand(), w) if t < 20.5 else g.pose
    dog(F, g.x, FEET_Y + 2.0, S_DOG, P, facing=1)


def draw(F) -> None:
    t = F.t
    L = _light(t)
    v = Valley(L, "summer", sun=(330.0, 640.0 - 40.0 * smooth(clamp(t / 20.0))),
               stars=1.0 - smooth(clamp(t / 10.0)))
    # the camera: up in the sky, coming down to the tree (4 to 15), then tracking the walk
    tilt = 620.0 * (1.0 - smooth(clamp((t - 4.0) / 11.0)))
    cx = max(1180.0, walk_x(t) - 280.0)
    F.cam = Cam(cx, 540.0, 1.0, ty=tilt).drift(t, 2.0, seed=1, speed=0.25)
    v.back(F)
    with F.layer(1.0):
        v.path(F)
        pup(F, t)
        boy(F, t)
    with F.screen():
        if t > 20.0:
            fx.dragonflies(F, 2, (900, 560, 1700, 820), a=smooth(clamp((t - 20.0) / 2.0)), seed=5)
    v.front(F, motes=0.45)
    fade(F, 0.0, 4.0)
