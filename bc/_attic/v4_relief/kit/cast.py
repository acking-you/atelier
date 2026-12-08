"""bc.kit.cast: the people of 《不重逢》 (bc/STORY_v4.md, "Cast").

He is one person at every age: him(age). The cowlick is his mark from eight to thirty, glasses from
fifteen. Heights (world units at 1080p, HEIGHT) follow the story's sizes: small figures in big
places.
"""
from __future__ import annotations

from dataclasses import replace

from .core import clamp, hexc, lerp, rnd
from .figure import Look

__all__ = ["BOY", "him", "GRANDMA", "GRANDMA_OLD", "PAL", "GIRL", "ROOM_A", "ROOM_B", "crowd_look", "HEIGHT",
           "height_of", "SKIN", "HAIR"]

SKIN = hexc("#F4D2B2")
HAIR = hexc("#2B2321")
_TRACK = hexc("#4F74B4")          # the county school's tracksuit
_WHITE = hexc("#F2F0E8")

BOY = Look("boy", heads=3.55, skin=SKIN, hair=HAIR, style="boy", top=hexc("#F0C552"), sleeve=0.25,
           bottom=hexc("#3F5288"), shorts=True, shoes=hexc("#7A4A36"), socks=hexc("#F4F0E6"), hat="straw",
           cowlick=True, blush=0.6, bulk=1.04)

HEIGHT = {"boy": 172.0, "boy9": 180.0, "boy10": 188.0, "boy11": 196.0, "teen13": 206.0, "teen17": 232.0,
          "student": 240.0, "man": 244.0, "grandma": 206.0, "pal13": 200.0, "pal17": 226.0, "girl": 226.0,
          "adult": 240.0}


def him(age: float, hat: bool = False, pack: bool = False) -> Look:
    """The narrator at an age from 8 to 30."""
    if age < 12.5:
        k = clamp((age - 8.0) / 4.0)
        return replace(BOY, name=f"boy{int(age)}", heads=lerp(3.55, 3.95, k), hat="straw" if hat else None,
                       blush=lerp(0.6, 0.45, k))
    if age < 18.5:
        k = clamp((age - 13.0) / 4.0)
        return Look("teen", heads=lerp(4.05, 4.6, k), skin=SKIN, hair=HAIR, style="boy", top=_TRACK, sleeve=1.0,
                    bottom=_TRACK, stripe=_WHITE, shoes=hexc("#ECEAE2"), glasses=age >= 15.0, cowlick=True,
                    blush=0.35, pack=hexc("#C9B48A") if pack else None, pack_style="roll")
    if age < 22.5:
        return Look("student", heads=4.8, skin=SKIN, hair=HAIR, style="boy", top=hexc("#7E8A52"), sleeve=1.0,
                    bottom=hexc("#48597C"), shoes=hexc("#EDEBE4"), hood=True, glasses=True, cowlick=True, blush=0.25,
                    pack=hexc("#4A4A4A") if pack else None)
    return Look("man", heads=4.9, skin=SKIN, hair=HAIR, style="boy", top=hexc("#A9C6E4"), sleeve=1.0,
                bottom=hexc("#363C4C"), shoes=hexc("#3A3030"), glasses=True, cowlick=True, blush=0.2,
                lanyard=hexc("#3E66A8") if pack else None)


def height_of(age: float) -> float:
    """His height (world units) at an age."""
    pts = ((8, 172.0), (9, 180.0), (10, 188.0), (11, 196.0), (13, 206.0), (17, 232.0), (20, 240.0), (26, 244.0))
    if age <= pts[0][0]:
        return pts[0][1]
    for (a0, h0), (a1, h1) in zip(pts, pts[1:]):
        if age <= a1:
            return lerp(h0, h1, (age - a0) / (a1 - a0))
    return pts[-1][1]


GRANDMA = Look("grandma", heads=4.25, skin=hexc("#EECBAA"), hair=hexc("#8C8E9A"), style="bun", top=hexc("#8E4A4E"),
               sleeve=1.0, bottom=hexc("#3F3C4A"), shoes=hexc("#2E2A2C"), stoop=0.35, apron=hexc("#5E7AA6"),
               blush=0.3, bulk=1.06, belly=0.3)
GRANDMA_OLD = replace(GRANDMA, name="grandma_old", stoop=0.6, hair=hexc("#A6A8B2"))
PAL = Look("pal", heads=4.1, skin=hexc("#EFCBA8"), hair=hexc("#2A2220"), style="buzz", top=_TRACK, sleeve=1.0,
           bottom=_TRACK, stripe=_WHITE, shoes=hexc("#ECEAE2"), belly=0.7, bulk=1.12, blush=0.5)
PAL17 = replace(PAL, name="pal17", heads=4.5)
GIRL = Look("girl", heads=4.75, skin=hexc("#F7DAC2"), hair=hexc("#3A2A26"), style="bob", top=hexc("#F1E3C4"),
            sleeve=1.0, bottom=hexc("#6F8A78"), skirt=True, shoes=hexc("#8A5A4A"), socks=hexc("#F4F0E6"), blush=0.5,
            bulk=0.94)
ROOM_A = Look("roomA", heads=5.0, skin=hexc("#F0CFAE"), hair=hexc("#3A2B25"), style="curly", top=hexc("#C2623E"),
              sleeve=1.0, bottom=hexc("#46567A"), shoes=hexc("#3B3735"))
ROOM_B = Look("roomB", heads=4.7, skin=SKIN, hair=HAIR, style="parted", top=hexc("#D9C792"), sleeve=1.0,
              bottom=hexc("#55606E"), shoes=hexc("#4A4038"), glasses=True, belly=0.4, bulk=1.06)

_CROWD_TOPS = ("#7B8698", "#5F6B7E", "#8C8A86", "#6D7A72", "#9A9184", "#58606E", "#A3A9B3", "#7A6F6A")
_CROWD_BOTS = ("#3E4350", "#4A4D55", "#353A44", "#55545A", "#3F4652")
_STYLES = ("short", "short", "parted", "bob", "short", "buzz")


def crowd_look(i: int, tops=_CROWD_TOPS, bottoms=_CROWD_BOTS, style=None, heads: float = 4.9, **kw) -> Look:
    """One of the many: a quiet grown-up (neighbours, recruiters, commuters)."""
    return Look(f"crowd{i}", heads=heads + 0.3 * (rnd(i, 2) - 0.5), skin=hexc(("#F2D2B6", "#EBC7A8", "#F5D8C0")[i % 3]),
                hair=hexc(("#2E2724", "#3A2E2A", "#4A3B33")[i % 3]), style=style or _STYLES[int(rnd(i, 1) * 6)],
                top=hexc(tops[int(rnd(i, 3) * len(tops))]), sleeve=1.0, bottom=hexc(bottoms[int(rnd(i, 4) * len(bottoms))]),
                shoes=hexc("#2F2C2C"), bulk=0.96 + 0.12 * rnd(i, 5), belly=0.4 * rnd(i, 6), glasses=rnd(i, 7) < 0.3,
                skirt=(style or _STYLES[int(rnd(i, 1) * 6)]) == "bob" and rnd(i, 8) < 0.5, blush=0.25, **kw)
