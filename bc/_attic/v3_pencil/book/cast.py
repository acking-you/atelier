"""bc.book.cast: the people of 《不重逢》 (DESIGN.md has who they are).

He is one person at every age (`him(age)`): the cowlick is his mark from eight to twenty-six,
glasses from fifteen. The child self 他 is the boy of eight in his own summer light (`CHILD`): his
colours do not take the light of the place he stands in, and a soft warm glow goes with him.
"""
from __future__ import annotations

from dataclasses import replace

from .core import clamp, hexc, lerp
from .figure import Look

__all__ = ["BOY", "CHILD", "him", "GRANDMA", "MOM", "DAD", "PAL", "ROOM_A", "ROOM_B", "GIRL", "crowd_look",
           "SKIN", "HAIR_DARK"]

SKIN = hexc("#F5D9BF")
HAIR_DARK = hexc("#2F2725")

BOY = Look("boy", heads=4.1, skin=SKIN, hair=HAIR_DARK, style="boy", top=hexc("#EEC970"), sleeve=0.0,
           bottom=hexc("#4A5A86"), shorts=True, shoes=hexc("#6A4A3E"), socks=hexc("#F4F0E6"), collar="round",
           hat="straw", cowlick=True, blush=0.55)
CHILD = replace(BOY, name="child", glow=1.0, tint=False)

_TRACK = hexc("#5D7DB8")          # the county school's tracksuit
_WHITE = hexc("#F3F1EA")


def him(age: float, hat: bool = False, pack: bool = False) -> Look:
    """The narrator at an age from 8 to 26."""
    if age < 12.5:
        k = clamp((age - 8.0) / 4.0)
        lk = replace(BOY, heads=lerp(4.1, 4.8, k), hat="straw" if hat else None, blush=lerp(0.55, 0.4, k))
        if age >= 10.0:
            lk = replace(lk, name="boy12", top=hexc("#E9EEF2"), sleeve=0.0, bottom=hexc("#3E4C78"))
        return lk
    if age < 18.5:
        k = clamp((age - 13.0) / 5.0)
        return Look("teen", heads=lerp(5.0, 6.1, k), skin=SKIN, hair=HAIR_DARK, style="boy", top=_TRACK, sleeve=1.0,
                    bottom=_TRACK, stripe=_WHITE, shoes=hexc("#ECEAE2"), collar="round", glasses=age >= 15.0,
                    cowlick=True, blush=0.2, pack=hexc("#3F5C8E") if pack else None, slim=0.95)
    if age < 22.5:
        return Look("student", heads=6.3, skin=SKIN, hair=HAIR_DARK, style="boy", top=hexc("#88905E"), sleeve=1.0,
                    bottom=hexc("#506282"), shoes=hexc("#EDEBE4"), collar="hood", glasses=True, cowlick=True,
                    pack=hexc("#4A4A4A") if pack else None, slim=0.95)
    return Look("man", heads=6.5, skin=SKIN, hair=HAIR_DARK, style="boy", top=hexc("#AFC9E2"), sleeve=1.0,
                bottom=hexc("#3D4352"), shoes=hexc("#3A3434"), collar="shirt", glasses=True, cowlick=True,
                lanyard=hexc("#3E66A8"), pack=hexc("#2F3138") if pack else None, slim=0.95)


GRANDMA = Look("grandma", heads=5.7, skin=hexc("#F0D2B8"), hair=hexc("#C9C6C2"), style="grandma",
               top=hexc("#9A5E57"), sleeve=1.0, bottom=hexc("#4A4752"), shoes=hexc("#3B3533"), stoop=0.45,
               apron=hexc("#6E86A8"), slim=1.0, width=0.95)
MOM = Look("mom", heads=6.3, skin=SKIN, hair=HAIR_DARK, style="mom", top=hexc("#D48B78"), sleeve=1.0,
           bottom=hexc("#55596A"), shoes=hexc("#4A3E3A"), width=0.9, slim=0.92)
DAD = Look("dad", heads=6.6, skin=hexc("#EDCBAE"), hair=HAIR_DARK, style="short", top=hexc("#6F7C63"), sleeve=1.0,
           bottom=hexc("#46454C"), shoes=hexc("#3A3432"), width=1.05)
PAL = Look("pal", heads=5.4, skin=hexc("#F0CFB2"), hair=hexc("#2B2422"), style="buzz", top=_TRACK, sleeve=1.0,
           bottom=_TRACK, stripe=_WHITE, shoes=hexc("#ECEAE2"), belly=0.7, width=1.08, blush=0.35)
ROOM_A = Look("roomA", heads=6.8, skin=hexc("#F2D3B6"), hair=hexc("#3A2B25"), style="curly", top=hexc("#C46E4E"),
              sleeve=1.0, bottom=hexc("#4E5D7A"), shoes=hexc("#3B3735"), width=1.0, slim=0.95)
ROOM_B = Look("roomB", heads=6.2, skin=SKIN, hair=HAIR_DARK, style="parted", top=hexc("#DCCB9C"), sleeve=1.0,
              bottom=hexc("#59606B"), shoes=hexc("#4A4038"), glasses=True, belly=0.3)
GIRL = Look("girl", heads=6.3, skin=hexc("#F7DEC8"), hair=hexc("#3A2C28"), style="bob", top=hexc("#F0E4C8"),
            sleeve=1.0, bottom=hexc("#7F9183"), skirt=True, shoes=hexc("#8A5A4A"), width=0.88, slim=0.9, blush=0.3)

_CROWD_TOPS = ("#7B8698", "#5F6B7E", "#8C8A86", "#6D7A72", "#9A9184", "#58606E", "#A3A9B3", "#7A6F6A")
_CROWD_BOTS = ("#3E4350", "#4A4D55", "#353A44", "#55545A", "#3F4652")


def crowd_look(i: int, tops=_CROWD_TOPS, bottoms=_CROWD_BOTS, style=None, heads=6.5) -> Look:
    """One of the many: a muted, tired grown-up (commuters, a job fair, an office)."""
    from .core import rnd
    st = style or ("short", "short", "parted", "pony", "bob", "short")[int(rnd(i, 1) * 6)]
    return Look(f"crowd{i}", heads=heads + 0.4 * (rnd(i, 2) - 0.5), skin=hexc(("#F2D6BE", "#EBCBB0", "#F5DCC6")[i % 3]),
                hair=hexc(("#2E2724", "#3A2E2A", "#4A3B33")[i % 3]), style=st, top=hexc(tops[int(rnd(i, 3) * len(tops))]),
                sleeve=1.0, bottom=hexc(bottoms[int(rnd(i, 4) * len(bottoms))]), shoes=hexc("#2F2C2C"),
                width=0.92 + 0.16 * rnd(i, 5), belly=0.4 * rnd(i, 6), glasses=rnd(i, 7) < 0.3)
