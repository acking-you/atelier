"""The film: which shot the frame of a time shows, and how each shot is joined to the one
before.

    frame(t, scale) -> (h, w, 3) uint8

Times are seconds of the recording (bc/data/timeline.json: beats at 0.305 + 0.5556 k, a bar line
every fourth). The shots of each stretch are in their own module; every shot gives its frame as a
Take (bo/scene.py). A JOIN says how a shot arrives: laid over the one before dab by dab in the
order its canvas was painted (version 8's way, kept where the paint itself is the subject), a
page turned (bo/book.py: the film is an album, opened at the start), the new picture painted
over the old (bo/joins.py), a join made for those two pictures alone, or a cut.

The lyric line sits in the lower bar when BC_LYRICS is set (bc/lyrics.py: a path to the LRC
file, or "placeholder"); no line text lives in this package.

    python -m bo.film --table                 # the shots and their joins
    python -m bo.film --motifs DIR            # write the pictures built by code, for depthmap.py
"""

from __future__ import annotations

import argparse
import multiprocessing as mp
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import Callable

import numpy as np
import skia
from PIL import Image

from bc import lyrics as line
from bc.timeline import get_timeline

from . import (
    book,
    campus,
    city,
    commute,
    ending,
    exam,
    farewell,
    field,
    home,
    joins,
    lastyear,
    leaving,
    meeting,
    nights,
    opening,
    school,
    seasons,
    senior,
    village,
)
from .stage import BAR, ease, seg
from .tableau import Shot8, Tab

END = 337.49


# The cut of the film: version 8's shots, as pages of an album that a hand leafs through. A shot
# shows one pose (the owner saw a changed pose as pasted on, and a cut to a nearer view at every
# change as restless); what moves in it is drawn animation and what the shot itself has.
DROP: set = set()
ONLY = {  # the one state a shot shows (states that are laid in, a train, a light, stay)
    "shoulders": 0,
    "station": 1, "bunks": 1, "eyetest": 1, "dorm": 0, "study": 0, "hoops": 0, "hall": 0,
    "face": 0, "bell": 1, "fling": 1, "station2": 0, "trainwin": 0, "tunnel": 0,
}  # fmt: skip


def _all() -> list:
    out = []
    for m in (
        opening,
        village,
        seasons,
        school,
        senior,
        exam,
        leaving,
        campus,
        nights,
        lastyear,
        farewell,
        commute,
        city,
        meeting,
        home,
        field,
        ending,
    ):
        for s in m.SHOTS:
            if s.name in DROP:
                continue
            if not hasattr(s, "take"):  # a shot drawn by a function in version 8's way
                s = Shot8(s.t0, s.name, s.draw, s.enter, canvas=s.canvas)
            if s.name in ONLY and len(getattr(s, "motifs", ())) > 1:
                k = ONLY[s.name]
                if k and isinstance(s, Tab):
                    # painted by itself: laid over the state before it, that state's figures
                    # showed through as a second outline (the owner saw a ghost at the hilltop)
                    s.motifs, s.src, k = [s.motifs[k]], None, 0
                s.only, s.changes = k, []
            out.append(s)
    out.sort(key=lambda s: s.t0)
    names = [s.name for s in out]
    twice = sorted({n for n in names if names.count(n) > 1})
    if twice:  # a join, a state, a check is looked up by name: two shots of one name share them
        raise ValueError(f"shot names used twice: {twice}")
    for a, b in zip(out, out[1:] + [None]):
        a.t1 = b.t0 if b else END
    return out


SHOTS = _all()


@dataclass(frozen=True)
class Join:
    kind: str = "cut"  # cut | lay | turn | made | over, flash and the rest of bo/joins.py
    lead: float = 0.0  # it begins this long before the shot's own time
    tail: float = 0.0  # and is done this long after
    make: Callable | None = None  # made: make(t, scale, a, b) -> the frame
    how: tuple = ()  # what the kind takes: a whip's way, a push's place, a flash's colour


# How a picture gives way to the next follows the song (the owner, 2026-12-03: the page is not
# turned all the way through; the manner changes, by the tune and the words).
#   - Childhood is an album: another day, another place is another PAGE (a page can be turned
#     back).
#   - Where the place stays and only time goes on, the page is not turned: the same canvas is
#     painted over (SAME: the night of New Year's Eve; the tree through a year, as Monet painted
#     one motif again and again).
#   - From the day he leaves the village (71.45, the second verse: he cannot go back) no page is
#     turned again: each picture is painted OVER the one before, and what is under it is gone.
#   - Made for two pictures alone: the fireworks that whiten into snow, the bus that wipes its
#     own frame (both in the proof the owner approved), the places painted in on the run back.
PAGE = Join("turn", 0.30, 0.46)
PAGES = ("ridge", "kite", "grass", "hilltop", "window", "summer", "road")
SAME = {  # the place stays: where the new paint begins (parts of the band)
    "path": None,
    "yard": (0.5, 0.55),
    "shoulders": (0.62, 0.35),
    "autumn": (0.30, 0.30),
    "winter": (0.30, 0.30),
    "spring": (0.30, 0.30),
    "away": None,
    "midnight": (0.25, 0.6),
}
# the university years (147.53 to 216.42) begin each shot on the music (the owner, 2026-12-05:
# "踩点", and smooth): the new picture is painted over the old from a tenth of a second before the
# beat, so that the first strokes a viewer sees land on it (measured on the render)
BEAT_LEAD = 0.1
ON_BEAT = {"room", "canteen", "training", "riders", "game", "call", "lake", "fair", "library",
           "midnight", "washroom", "caps", "photo", "parting", "escalator",
           "platform", "carriage", "overtime", "towers", "office", "landing"}  # fmt: skip
WHITE = (0.97, 0.97, 1.0)
MADE = {
    "leaving": Join("flash", 0.12, 0.60, how=(WHITE,)),
    "after": Join("made", 50.97 - village.T_GO, village.T_GONE - 50.97, village.bus_wipe),
    # on the first of the two calls, a cut to what he looks up at (the owner, 2026-12-09: the
    # looks up want tension, and to go with the music)
    "nightask": Join("cut"),
    # the examination: four bars, each to be read; the morning comes as light
    "countdown": Join("over", 0.22, 0.32, how=(1, (0.5, 0.45))),
    "examgate": Join("flash", 0.12, 0.55, how=((1.0, 0.97, 0.90),)),
    "hall": Join("over", 0.25, 0.35, how=(3,)),
    "fling": Join("over", 0.12, 0.30, how=(2,)),
    # out of the washroom's gloom into the graduation's hall: a light
    "ceremony": Join("flash", 0.12, 0.60, how=(WHITE,)),
    # the first chorus: the tunnel takes the daylight
    "tunnel": Join("flash", 0.12, 0.42, how=((0.03, 0.02, 0.04),)),
    # on the music (the owner, 2026-12-05): the reflection is painted in from the water, beginning
    # on the hit at 175.85 and whole on the next bar line; the rain begins on the bar line where
    # the pre-chorus does
    "water": Join("over", BEAT_LEAD, 0.57, how=(3, (0.62, 0.72))),
    "rain": Join("over", BEAT_LEAD, 0.5, how=(4,)),
    # the city (2026-12-05): as the train starts, a dark column of the platform passes the lens and
    # leaves us in the carriage; his desk is painted in from his hands; the footbridge comes in
    # slowly over the camera's way down to the boy, the same lamp now at his height
    "carriage": Join("post", 0.0, 0.85, how=(-1.0, True)),
    "overtime": Join("over", BEAT_LEAD, 0.55, how=(2, (0.47, 0.62))),
    "landing": Join("over", 0.3, 0.6, how=(3,)),
    # the last chorus: on the bar after its hit something upright passes close to the lens and the
    # two are running side on; each place of his life gives way to the next the same way, on its
    # bar (they run on behind the post, where they were); the album is the field, drawn back from
    "run_deck": Join("post", 0.0, 0.55, how=(1.0, True, True)),
    "run_avenue": Join("post", 0.0, 0.5, how=(1.0, False, True)),
    "run_river": Join("post", 0.0, 0.5, how=(1.0, False, True)),
    "run_village": Join("post", 0.0, 0.5, how=(1.0, False, True)),
    "run_seasons": Join("post", 0.0, 0.5, how=(1.0, False, True)),
    "run_newyear": Join("post", 0.0, 0.5, how=(1.0, False, True)),
    "run_kite": Join("post", 0.0, 0.5, how=(1.0, False, True)),
    "field": Join("post", 0.0, 0.5, how=(1.0, False, True)),
    # the end (2026-12-07): on the bar a cut to the boy, close; the field is painted back over
    # him from its sun as the light draws back into it (no frame is lost in white); the album
    # is the same picture, drawn back from
    "close": Join("cut"),
    "watches": Join("cut"),
    "alone": Join("cut"),
    "album": Join("cut"),
}


# A shot's place in the film as it was approved gives its join its manner (one of five ways of
# laying the new picture over the old). Shots have been taken out since and one put in: each
# keeps the manner it had (the new one its forerunner's), or every join after them would change.
PLACES = (
    "desk", "ridge", "path", "kite", "grass", "hilltop", "window", "yard", "shoulders",
    "leaving", "after", "summer", "autumn", "winter", "spring", "road", "away", "station",
    "walkup", "schoolgate", "study", "dorm", "bunks", "reading", "running", "drill",
    "ranks", "nightstudy", "race", "glance", "child", "countdown", "examgate", "hall", "tick",
    "fling", "sky", "station2", "trainwin", "watching", "tunnel", "gate", "room", "canteen",
    "training", "riders", "game", "call", "lake", "water", "rain", "fair", "library",
    "midnight", "washroom", "ceremony", "caps", "photo", "parting", "escalator", "platform",
    "carriage", "overtime", "towers", "office", "landing", "run_deck", "run_avenue",
    "run_river", "run_village", "run_seasons", "run_newyear", "run_kite", "field", "close",
    "watches", "alone", "album", "nightask",
)  # fmt: skip


def _joins() -> dict:
    out = {}
    for s in SHOTS:
        k = PLACES.index(s.name)
        if s.name in MADE:
            out[s.name] = MADE[s.name]
        elif s.name in PAGES:
            out[s.name] = PAGE
        elif s.name in SAME:
            lead = BEAT_LEAD if s.name in ON_BEAT else 0.50
            out[s.name] = Join("over", lead, 0.70, how=(k % 5, SAME[s.name]))
        elif s.name in ON_BEAT:
            out[s.name] = Join("over", BEAT_LEAD, 0.55, how=(k % 5,))
        else:
            out[s.name] = Join("over", 0.36, 0.50, how=(k % 5,))
    return out


JOINS = _joins()


def join_of(s) -> Join:
    return JOINS[s.name]


_tl = cache(get_timeline)


def shot_at(t: float) -> int:
    return max(k for k, s in enumerate(SHOTS) if s.t0 <= t + 1e-9)


def _ready(i: int) -> str:
    SHOTS[i].ready()
    return SHOTS[i].name


def prepare(t0: float = 0.0, t1: float = END, workers: int = 8) -> None:
    """Paint and cut what the span needs (kept in bo/_cache), several shots at a time."""
    todo = [k for k, s in enumerate(SHOTS) if s.t0 < t1 + 1.0 and s.t1 + 1.0 > t0]
    if len(todo) <= 1 or workers <= 1:
        for k in todo:
            _ready(k)
        return
    with mp.get_context("spawn").Pool(min(workers, len(todo))) as pool:
        for _name in pool.imap_unordered(_ready, todo):
            pass


def _finish(img: np.ndarray, t: float, scale: float) -> np.ndarray:
    bar = round(BAR * scale)
    img[:bar] = 0
    img[-bar:] = 0
    h, w = img.shape[:2]
    s = skia.Surface(w, h)
    c = s.getCanvas()
    c.drawImage(
        skia.Image.fromarray(
            np.ascontiguousarray(np.dstack([img, np.full((h, w), 255, np.uint8)]))
        ),
        0,
        0,
    )
    line.draw(c, _tl(), t, scale, dark=1.0)
    return np.asarray(s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType))[
        ..., :3
    ].copy()


def frame(t: float, scale: float = 1.0) -> np.ndarray:
    """The frame of time t."""
    i = shot_at(t)
    a = b = None
    if i + 1 < len(SHOTS) and t >= SHOTS[i + 1].t0 - join_of(SHOTS[i + 1]).lead:
        a, b = SHOTS[i], SHOTS[i + 1]  # the next shot is already on its way in
    elif i and t < SHOTS[i].t0 + join_of(SHOTS[i]).tail:
        a, b = SHOTS[i - 1], SHOTS[i]
    if b is None:
        return _finish(SHOTS[i].take(t, scale).array(), t, scale)
    j = join_of(b)
    u = seg(t, b.t0 - j.lead, b.t0 + j.tail)
    if j.kind == "made":
        return _finish(j.make(t, scale, a, b), t, scale)
    old, new = a.take(t, scale).array(), b.take(t, scale).array()
    bar = round(BAR * scale)
    if j.kind == "turn":
        new[bar:-bar] = book.turn(old[bar:-bar], new[bar:-bar], u)
    elif j.kind in joins.KINDS:
        du = (1 / 30) / (j.lead + j.tail)
        new[bar:-bar] = joins.KINDS[j.kind](
            old[bar:-bar], new[bar:-bar], u, j.lead / (j.lead + j.tail), *j.how, du=du
        )
    else:  # the canvas is laid over the one before, dab by dab across the frame
        m = b.veil(t, scale, ease(u))
        new[~m] = old[~m]
    return _finish(new, t, scale)


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--table", action="store_true")
    ap.add_argument("--motifs", metavar="DIR")
    a = ap.parse_args()
    if a.table:
        for s in SHOTS:
            j = join_of(s)
            kind = type(s).__name__
            extra = ""
            if isinstance(s, Tab):
                extra = " ".join(str(m) if isinstance(m, str) else "(built)" for m in s.motifs)
                extra += "  " + " ".join(f"{c[0]:.2f}{'~' if c[1] else '!'}" for c in s.changes)
            print(f"{s.t0:8.2f} {s.t1 - s.t0:5.2f}  {s.name:12s} {kind:6s} {j.kind:5s} {extra}")
    if a.motifs:
        out = Path(a.motifs)
        out.mkdir(parents=True, exist_ok=True)
        for s in SHOTS:
            if isinstance(s, Tab):
                for i, _m in enumerate(s.motifs):
                    key = s.depth_key(i)
                    if key.startswith("_"):
                        Image.fromarray(s.motif_of(i)).save(out / f"{key}.jpg", quality=92)
                        print(out / f"{key}.jpg")


if __name__ == "__main__":
    main()
