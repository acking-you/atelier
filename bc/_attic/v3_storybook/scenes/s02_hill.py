"""Take 2, the hill (24.73 to 36.21): noon, towering clouds. LRC 15: the Boy runs right paying
out his kite and it climbs. LRC 16 (29.13): he lies back in the grass with the string round a
finger and the dog lies down by him. LRC 17 (33.24): he sits up; far below a bus raises dust on
the road out of the valley and he watches it go."""
from __future__ import annotations

from bc.kit import props
from bc.kit.body import figure
from bc.kit.canvas import Cam
from bc.kit.cast import BOY
from bc.kit.core import clamp, lerp, mix, smooth
from bc.kit.dog import dog, dog_gait, dog_lie, dog_mix, dog_stand
from bc.kit.light import LIGHTS
from bc.kit.rig import HALF_PI, alive, gait, lie_back, mixp, sit_ground, speed_keys
from bc.kit.vehicle import bus

from ._village import FEET_Y, Valley

SPAN = (24.73, 36.21)
XF = 1.8

H_BOY = 200.0
S_DOG = 0.27 * H_BOY
RUN = speed_keys([(24.0, 150.0), (27.6, 150.0), (28.9, 0.0)])
X0 = 700.0
CLOUDS = [(300, 300, 900, 300, "cumulus", 21), (1300, 250, 1000, 360, "cumulus", 23),
          (1900, 420, 700, 200, "cumulus", 27), (800, 520, 600, 120, "stratus", 29)]


def _boy_x(t: float) -> float:
    return gait(min(t, 28.9), X0, RUN, BOY, H_BOY, yaw=HALF_PI, run=0.7).x


def draw(F) -> None:
    t = F.t
    L = LIGHTS["noon"]
    v = Valley(L, "summer", sun=(1500.0, 120.0), sun_r=30.0, clouds=CLOUDS, trees=(400.0, 2600.0),
               camphor=None, village=(-500.0, 500.0))
    stop_x = _boy_x(28.9)
    cx = lerp(_boy_x(t) - 150.0, stop_x - 150.0, smooth(clamp((t - 28.0) / 2.0)))
    zoom = lerp(1.0, 1.12, smooth(clamp((t - 29.5) / 5.0)))
    F.cam = Cam(cx, 560.0, zoom).drift(t, 2.0, seed=2, speed=0.22)
    # noon cumulus: white bodies with blue-grey undersides, not the sky's own blue
    v.back(F, cloud_drift=6.0, cloud_kw=dict(body=mix(L.sky[1], (0.86, 0.9, 0.96), 0.7),
                                            lit=(1.0, 0.99, 0.96), rim=(1.0, 1.0, 1.0)))
    with F.layer(0.3):
        # far down the valley, on the road along the wood: the bus out of the valley
        u = clamp((t - 33.0) / 3.8)
        if 0.0 < u < 1.0:
            bx = F.cam.cx * 0.3 + 960.0 * 0.7 - 380.0 + 520.0 * u
            bus(F, bx, 744.0, 54.0, L, dist=520.0 * u, mini=True, dusty=True, fog=0.35,
                a=smooth(clamp(u * 5)) * smooth(clamp((1 - u) * 5)))
    with F.layer(1.0):
        v.path(F)
        # the boy
        g = gait(t, X0, RUN, BOY, H_BOY, yaw=HALF_PI, run=0.7)
        lie = lie_back(BOY, reach=0.6)
        sit = sit_ground(BOY, knees=0.6, hands="behind")
        w_lie = smooth(clamp((t - 29.13) / 1.6))
        w_sit = smooth(clamp((t - 33.24) / 1.4))
        if t < 29.13:
            P = g.pose.but(joy=0.8, mopen=0.4)
            x = g.x
        else:
            P = mixp(mixp(g.pose, lie, w_lie), sit.but(hy=-0.3), w_sit) if w_sit > 0 else \
                mixp(g.pose, lie, w_lie)
            x = stop_x
        P = alive(P.but(joy=max(P["joy"], 0.5)), t, seed=3, amt=0.5)
        J = figure(F, x, FEET_Y, H_BOY, P, BOY, seed=3)
        hx, hy = J["handr"]
        climb = smooth(clamp((t - 24.0) / 5.0))
        kx = x + 160.0 + 260.0 * climb + 20.0 * smooth(clamp((t - 29.0) / 3.0))
        ky = hy - 220.0 - 330.0 * climb
        props.kite(F, kx, ky, hx, hy, 58.0, t, L, sag=0.08)
        # the dog follows the run and lies down by him
        dg = dog_gait(t, X0 - 140.0, RUN, S_DOG, facing=1, run=0.8)
        dw = smooth(clamp((t - 29.6) / 1.5))
        dpose = dog_mix(dg.pose if t < 28.9 else dog_stand(), dog_lie(), dw)
        dx = dg.x if t < 28.9 else gait(28.9, X0 - 140.0, RUN, BOY, H_BOY).x
        if t > 33.8:
            dpose = dog_mix(dpose, dog_stand(head=0.3), smooth(clamp((t - 33.8) / 1.0)))
        dog(F, min(dx, x - 70.0), FEET_Y + 4.0, S_DOG, dpose, facing=1)
    v.front(F, motes=0.3, rays=0.0)
