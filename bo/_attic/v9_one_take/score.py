"""The score: the film's one take set against the recording's clock.

Everything here is a number keyed in time: how fast the one the camera follows is going, where
the camera sits beside them, how close it is, the hour, the wind, the season, which stretch of
the road is where. Times are seconds of the recording (beats at 0.305 + 0.5556 k, a bar line
every fourth: bc/data/timeline.json). No line of the lyrics is written here: a line is named by
its number in the LRC file.
"""

from __future__ import annotations

from bc.ink.gait import speed_keys

from .figure import ease, keyed
from .light import keyed as mood_at
from .world import AUTUMN, CX, SPRING, SUMMER, WINTER, Env, View, W, smooth

BEAT0, BEAT = 0.305, 0.5555556
END = 337.49


def beat(t: float) -> float:
    """The beat nearest to t."""
    return BEAT0 + round((t - BEAT0) / BEAT) * BEAT


# ---- the one the camera follows: metres a second along the road (back toward the start: -) ------
SUBJ = [
    (0, 0),
    (9.6, 0),
    (10.3, 3.4),
    (16.2, 3.4),
    (17.6, 1.15),  # the dragonfly; then he sets out (LRC 14)
    (24.6, 1.15),
    (25.3, 2.5),
    (27.0, 2.5),
    (28.0, 1.15),  # the kite goes up (LRC 15)
    (33.2, 1.15),
    (34.6, 0),
    (36.3, 0),  # he stops: the far bus (LRC 17)
    (36.9, 2.9),
    (37.9, 2.9),
    (38.5, 1.1),
    (41.6, 1.1),
    (42.4, 0),
    (46.3, 0),  # home for New Year: the fireworks
    (46.9, 1.1),
    (48.6, 1.1),
    (49.1, 0),
    (50.9, 0),
    (51.3, 3.0),
    (52.2, 3.0),
    (52.8, 0),  # they leave; he runs after
    (53.1, 1.0),
    (54.0, 1.0),
    (54.3, 0),
    (61.3, 0),
    (62.2, 1.3),  # he sits down to wait: four seasons
    (68.0, 1.3),
    (68.5, 0),
    (69.5, 0),
    (71.5, 9.0),
    (74.0, 11.0),
    (76.8, 0),  # the bus to the county town
    (77.9, 0),
    (78.6, 1.2),
    (84.0, 1.2),
    (84.6, 0),
    (86.2, 0),
    (86.8, 1.2),  # the town; he looks back
    (95.6, 1.3),
    (96.3, 1.3),
    (98.0, 5.5),
    (107.5, 5.5),
    (111.0, 3.0),
    (112.4, 1.3),  # two bicycles
    (116.8, 1.3),
    (117.6, 0),
    (119.8, 0),
    (120.5, 1.3),
    (125.2, 1.3),
    (125.7, 0),  # the papers; the station
    (127.53, 0),
    (129.5, 3.0),
    (132.0, 6.0),
    (135.0, 10.0),
    (137.3, 14.0),
    (141.0, 22.0),
    (144.0, 22.0),  # the train
    (146.5, 9.0),
    (148.6, 0),
    (149.6, 0),
    (150.2, 1.3),
    (156.2, 1.3),
    (157.4, 5.0),
    (162.4, 5.0),
    (163.4, 1.25),  # the avenue: three bicycles
    (173.4, 1.25),
    (174.2, 0.9),
    (182.6, 0.9),
    (183.6, 0),
    (187.0, 0),
    (187.8, 1.0),
    (190.0, 1.25),  # the lake; the rain
    (198.6, 1.25),
    (199.2, 0.7),
    (199.7, 0),
    (203.6, 0),
    (204.4, 1.2),
    (209.5, 1.2),
    (210.0, 0),  # graduation; parting
    (212.9, 0),
    (213.5, 1.3),
    (215.6, 1.3),
    (216.2, 0),  # the city's platform
    (227.53, 0),
    (229.5, 4.0),
    (232.0, 12.0),
    (236.4, 16.0),
    (240.5, 8.0),
    (243.1, 0),  # the metro
    (243.9, 0),
    (244.5, 1.3),
    (251.5, 1.3),
    (253.5, 0.6),
    (255.5, 0),  # the night street; the child ahead
    (278.08, 0),
    (278.7, 4.3),
    (288.9, 4.3),
    (290.15, 0),  # the run: on along the road, back through every place
    (323.6, 0),
    (324.4, 1.2),
    (END, 1.2),  # he walks on
]
S = speed_keys(SUBJ, 0.0)  # where the camera's subject is at t (metres from the start)
MEET = [
    (262.7, 0),
    (263.3, 0.75),
    (268.9, 0.75),
    (269.5, 0),
]  # the man walks to the child while the camera holds
HERO = [k for k in SUBJ if k[0] < 262.7] + MEET + [k for k in SUBJ if k[0] >= 278.08]
HERO_X = speed_keys(HERO, 0.0)
# when the walker runs (0 a walk ... 1 a run)
HERO_RUN = [
    (9.6, 0),
    (10.0, 1),
    (16.2, 1),
    (17.4, 0),
    (24.6, 0),
    (25.2, 0.7),
    (27.0, 0.7),
    (27.8, 0),
    (36.4, 0),
    (36.9, 1),
    (37.9, 1),
    (38.4, 0),
    (50.9, 0),
    (51.3, 1),
    (52.2, 1),
    (52.7, 0),
    (278.1, 0),
    (278.6, 1),
    (288.9, 1),
    (290.0, 0),
]

RIDGE_AHEAD = 5.5  # the path into the paddies is this far beyond where the man stops
# the camera: how far ahead of the subject it is centred (m), how close, how far it is raised (px)
LEAD = [
    (0, 2.5),
    (9.6, 2.5),
    (11, 4.0),
    (17, 3.0),
    (33, 3.0),
    (36.4, 4.6),
    (42.3, 1.5),
    (46.5, 3.5),
    (49, 2.5),
    (53.0, 2.5),
    (55.0, 4.0),
    (61.0, 6.5),
    (64.5, 3.0),
    (68.4, 1.5),
    (77, 1.5),
    (78.6, 3.0),
    (84, 0.3),
    (87, 3.0),
    (96, 3.5),
    (107, 4.5),
    (112, 3.0),
    (118, 1.5),
    (126, 3.5),
    (127.5, 3.5),
    (148, 3.0),
    (156, 3.5),
    (163, 3.0),
    (181, 3.0),
    (183.6, -1.0),
    (187.5, 3.0),
    (199.7, 1.0),
    (204.4, 3.0),
    (210, 2.0),
    (216, 3.0),
    (243.5, 3.0),
    (251.9, 4.6),
    (255.5, 3.4),
    (278.0, 3.4),
    (280.0, 5.0),
    (289.0, 5.5),
    (291.2, RIDGE_AHEAD + 4.65),
    (323.6, RIDGE_AHEAD + 4.65),
    (END, -0.35),
]
ZOOM = [
    (0, 1.0),
    (27, 1.0),
    (30.5, 0.82),
    (35, 0.9),
    (42.3, 0.9),
    (44, 0.84),
    (46.5, 0.92),
    (54.2, 0.88),
    (62.8, 0.88),
    (64.5, 1.0),
    (70, 1.0),
    (72.5, 0.86),
    (77, 1.0),
    (89.5, 1.0),
    (91.5, 0.85),
    (96, 1.0),
    (100.4, 0.9),
    (107, 1.0),
    (118.6, 1.0),
    (122, 0.8),
    (127, 0.9),
    (137, 0.85),
    (148.5, 1.0),
    (152, 0.9),
    (163, 1.0),
    (173.4, 0.95),
    (181, 1.0),
    (187, 0.9),
    (198.6, 0.95),
    (203, 0.85),
    (210, 1.0),
    (216.4, 0.9),
    (227.5, 0.95),
    (236.4, 0.8),
    (243, 0.75),
    (247.5, 0.9),
    (252, 1.0),
    (259, 1.0),
    (268, 1.18),
    (277.8, 1.22),
    (279.2, 0.95),
    (288, 0.9),
    (296.4, 0.9),
    (303, 1.45),
    (309.9, 1.45),
    (314.3, 1.0),
    (324, 0.92),
    (END, 0.85),
]
TILT = [
    (0, 340),
    (1.5, 340),
    (9.6, 0),
    (29, 0),
    (31, 40),
    (35, 0),
    (42, 0),
    (43.5, 95),
    (46.5, 0),
    (118.6, 0),
    (121.5, 120),
    (125.5, 150),
    (127.4, 0),
    (236.4, 0),
    (240, 130),
    (247, 40),
    (252, 0),
    (329.2, 0),
    (335.2, 330),
    (END, 330),
]
MOOD = [
    (0, "predawn"),
    (5, "predawn"),
    (10.5, "sunrise"),
    (18.5, "morning"),
    (25, "noon"),
    (33, "noon"),
    (36.3, "sunset"),
    (39.5, "dusk"),
    (42, "night"),
    (46.3, "night"),
    (48.5, "grey"),
    (53.9, "grey"),
    (54.6, "gold"),
    (56.4, "gold"),
    (57.0, "morning"),
    (58.6, "morning"),
    (59.2, "grey"),
    (60.9, "grey"),
    (61.6, "morning"),
    (63, "sunrise"),
    (70, "sunrise"),
    (73, "morning"),
    (80, "gold"),
    (82.6, "dusk"),
    (85, "night"),
    (88.8, "night"),
    (90.6, "morning"),
    (95, "morning"),
    (97, "gold"),
    (100.4, "sunset"),
    (107, "sunset"),
    (108.6, "noon"),
    (126, "noon"),
    (127.5, "gold"),
    (136, "gold"),
    (138.5, "sunset"),
    (141.5, "dusk"),
    (144.5, "night"),
    (148.6, "night"),
    (151.5, "morning"),
    (152.5, "gold"),
    (164, "gold"),
    (168.6, "sunset"),
    (171.5, "dusk"),
    (174, "night"),
    (179.8, "night"),
    (181.5, "rain"),
    (196, "rain"),
    (198.6, "noon"),
    (208, "noon"),
    (210, "gold"),
    (213, "sunset"),
    (216.4, "dusk"),
    (228, "dusk"),
    (232, "night"),
    (278.1, "night"),
    (281, "sunset"),
    (283.2, "gold"),
    (285.4, "morning"),
    (289.0, "finale"),
    (END, "finale"),
]
WIND = [
    (0, 0.2),
    (9.7, 0.35),
    (24.7, 0.6),
    (29, 0.7),
    (34, 0.3),
    (46.5, 0.25),
    (54, 0.3),
    (63, 0.35),
    (71, 0.6),
    (77, 0.3),
    (100, 0.5),
    (118, 0.4),
    (127.5, 0.9),
    (137, 0.8),
    (147, 0.3),
    (152, 0.45),
    (181, 0.5),
    (198.6, 0.4),
    (216.4, 0.7),
    (220, 0.3),
    (227.5, 0.8),
    (243, 0.3),
    (259, 0.2),
    (275.9, 0.3),
    (277.9, 1.0),
    (279, 0.9),
    (288, 0.5),
    (296, 0.45),
    (314, 0.35),
    (END, 0.3),
]
WET = [
    (0, 0),
    (179.5, 0),
    (181, 1),
    (197, 1),
    (198.6, 0),
    (249.5, 0),
    (251.5, 1),
    (280.9, 1),
    (281.6, 0),
]


def cam_x(t: float) -> float:
    return S(t) + keyed(LEAD, t)


def view(t: float) -> View:
    return View(cam_x(t), keyed(ZOOM, t), keyed(TILT, t))


# ---- which stretch of the road is where --------------------------------------------------------
# Where the camera travels (on foot, by bus, by bicycle, by train) one place follows another along
# the road. Where he hardly moves and the song turns, the place round him is painted over instead
# (a page turned on a bar line): those places lie far along the same road, and a turn brings one
# of them here.
def _far(t_front: float, name: str, spot: float) -> tuple[float, list]:
    """A place painted in at t_front: how far along the road it lies from here, and its zone."""
    return spot - cam_x(t_front + 0.5), [(spot - 700.0, "paddies"), (spot - 60.0, name)]


SH_ST, _Z0 = _far(
    123.0828, "station", 13010.0
)  # the station is painted over the school as the birds go up
SH_BARE, _Z1 = _far(180.8606, "bare", 4010.0)
SH_CITY, _Z2 = _far(187.05, "city", 6010.0)
SH_LAWN, _Z3 = _far(198.6383, "lawn", 8010.0)
SH_PART, _Z4 = _far(209.75, "city", 10010.0)
_P = S(216.2) + SH_PART  # where the city's platform is
_Q = S(243.1) + SH_PART  # and where the metro lets him off
ZONES = (
    [(-1e9, "paddies")]
    + [
        (S(t), name)
        for t, name in ((73.4, "town"), (89.2, "field"), (97.6, "river"), (110.4, "town"))
    ]
    + _Z1
    + _Z2
    + _Z3
    + _Z4
    + [(_P - 10.0, "metro"), (_P + 16.0, "cityrail"), (_Q - 14.0, "metro"), (_Q + 6.0, "bridge")]
    + _Z0
    + [
        (S(127.53) + SH_ST + 24.0, "rail"),
        (S(141.2) + SH_ST, "outskirts"),
        (S(148.6) + SH_ST - 15.0, "station"),
        (S(148.6) + SH_ST + 12.0, "avenue"),
        (S(172.8) + SH_ST - 6.0, "lake"),
    ]
)
HOME = (
    14.5  # where on the first road the man stops at the end: a bank into the paddies is just beyond
)
STOP = HERO_X(290.15)  # where the man is when he stops
# the states of the world: (from when, season, how far along the road the place painted is). Each
# change is painted across the frame from the left in SWEEP seconds.
SWEEP = 0.85
STATES = [
    (-9.0, SUMMER, 0.0),
    (46.45, WINTER, 0.0),
    (54.1939, SUMMER, 0.0),
    (56.4161, AUTUMN, 0.0),
    (58.6383, WINTER, 0.0),
    (60.8606, SPRING, 0.0),
    (72.2, SUMMER, 0.0),
    (123.0828, SUMMER, SH_ST),
    (150.6, AUTUMN, SH_ST),
    (180.8606, AUTUMN, SH_BARE),
    (187.05, SUMMER, SH_CITY),
    (198.6383, SUMMER, SH_LAWN),
    (209.75, SUMMER, SH_PART),
    # the run: he runs on, and the road he came by is painted in ahead of him, place by place
    (280.8606, AUTUMN, S(157.0) + SH_ST - cam_x(281.0)),  # the avenue,
    (283.0828, SUMMER, S(113.0) - cam_x(283.2)),  # the school,
    (285.305, SUMMER, HOME - STOP),
]  # the road he set out on
RUN = 280.0  # from here the paint comes from ahead


def shift_at(t: float) -> float:
    """How far along the road the place painted round the camera lies, once any turn is done."""
    return [s for s in STATES if s[0] <= t][-1][2]


def state(t: float) -> tuple:
    """(season, shift, season2, shift2, front x): the state of the world at t; the second state
    and the front only while a change is being painted across."""
    i = max(k for k, s in enumerate(STATES) if s[0] <= t)
    t0, season, shift = STATES[i]
    if i and t < t0 + SWEEP:
        _t, s0, sh0 = STATES[i - 1]
        u = (t - t0) / SWEEP
        return (
            s0,
            sh0,
            season,
            shift,
            (-320.0 + (W + 640.0) * u) if t0 < RUN else (W + 320.0 - (W + 640.0) * u),
        )
    return season, shift, None, None, -1e9


def laid_in(t: float, hero_sx: float | None = None):
    """How the canvas is painted in at the start (large marks first, the sky before the land),
    and how it is let go at the very end."""
    if 9.0 <= t <= 334.8:
        return None
    if t < 9.0:
        prog = 1.25 * smooth((t - 0.3) / 8.2) ** 0.8

        def f(sx, size, h):
            due = 0.72 * h + 0.28 * (1.0 - smooth(size / 90.0))
            return smooth((prog - due) / 0.10)

        return f
    gone = smooth((t - 334.8) / 2.4)
    ahead, _edge = frontier(334.8, 1e9 if hero_sx is None else hero_sx)
    return lambda sx, size, h: (1.0 - smooth((gone * 1.3 - h) / 0.25)) * ahead(sx, size, h)


def frontier(t: float, hero_sx: float):
    """At the end the canvas ahead of him is not painted yet: marks appear as he comes to them."""
    k = smooth((t - 322.0) / 3.5)
    if k <= 0 or t > 334.8:
        return None, None
    edge = max(hero_sx + 330.0, 1380.0) + (1 - k) * 900.0

    def f(sx, size, h):
        return smooth((edge - sx + (h - 0.5) * 420.0 + smooth(size / 90.0) * 160.0) / 110.0)

    return f, edge + 150.0


def env(t: float, hero_sx: float = CX) -> tuple[Env, float, float | None]:
    """The world at t: (env, how much of the first wash is on the cloth, where the wash ends)."""
    season, shift, season2, shift2, front = state(t)
    e = Env(
        t=t,
        mood=mood_at(MOOD, t),
        wind=keyed(WIND, t),
        season=season,
        season2=season2,
        front=front,
        shift=shift,
        shift2=None if season2 is None or shift2 == shift else shift2,
        wet=keyed(WET, t),
        zones=sorted(ZONES),
        front_dir=1.0 if t < RUN else -1.0,
    )
    under, edge = 1.0, None
    e.reveal = laid_in(t, hero_sx)
    if t < 9.0:
        under = ease((t - 0.2) / 6.0)
    elif t > 334.8:
        under = 1.0 - ease((t - 334.8) / 2.4)
        edge = frontier(334.8, hero_sx)[1]
    else:
        e.reveal, edge = frontier(t, hero_sx)
    return e, under, edge
