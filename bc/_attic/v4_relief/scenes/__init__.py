"""Scenes of the film, registered by TIME SPAN on the song's clock.

A scene module in this package defines

    SPAN = (t0, t1)            # seconds of the recording it draws: t0 <= t < t1
    XF = 1.6                   # optional: a dissolve from the scene before, centred on t0
    CUTS = (t, ...)            # optional: its intended hard cuts (bc.pops lists every other jump)
    def draw(F): ...           # F is the bc.kit Frame

A scene that dissolves in (or out) is drawn a little outside its span, so it must draw any time
within half a dissolve of its ends.

Spans may not overlap. A time nobody draws gets the placeholder (a dark blue page), so stills
and renders never fail on a gap. A module that fails to import is skipped with a
message, or stops everything when BC_STRICT=1 (bc.render sets it). Modules whose names start with
an underscore are helpers and are not registered.
"""
from __future__ import annotations

import importlib
import os
import pkgutil
import sys
import traceback

_SPANS: list = []
_CUTS: list = []
_LOADED = False


def _load() -> None:
    global _LOADED
    if _LOADED:
        return
    found = []
    for m in pkgutil.iter_modules(__path__):
        if m.name.startswith("_"):
            continue
        try:
            mod = importlib.import_module(f"{__name__}.{m.name}")
        except Exception:
            if os.environ.get("BC_STRICT"):
                raise
            print(f"[scenes] {m.name} failed to import and is skipped:\n"
                  f"{traceback.format_exc(limit=3)}", file=sys.stderr)
            continue
        spans = getattr(mod, "SPANS", None) or ([mod.SPAN] if hasattr(mod, "SPAN") else [])
        xf = float(getattr(mod, "XF", 0.0))
        for t0, t1 in spans:
            if not t1 > t0:
                raise RuntimeError(f"scene {m.name}: empty span ({t0}, {t1})")
            found.append((float(t0), float(t1), mod.draw, m.name, xf))
        _CUTS.extend(float(c) for c in getattr(mod, "CUTS", ()))
    found.sort()
    for a, b in zip(found, found[1:]):
        if b[0] < a[1]:
            raise RuntimeError(f"scenes {a[3]} ({a[0]}-{a[1]}) and {b[3]} ({b[0]}-{b[1]}) overlap")
    _SPANS[:] = found
    _LOADED = True


def placeholder(F) -> None:
    """Stand-in for a time nobody draws yet: a dark blue page."""
    from bc.kit.paint import fill
    import numpy as np
    with F.screen():
        fill(F.c, np.array([[0, 0], [1920, 0], [1920, 1080], [0, 1080]]), (0.08, 0.09, 0.16))


def part_at(t: float):
    _load()
    for t0, t1, fn, _name, _xf in _SPANS:
        if t0 <= t < t1:
            return fn
    return placeholder


def draw(F) -> None:
    """Draw the scene whose span holds F.t, dissolving across the start of a scene with XF."""
    from ._util import mix_draw
    _load()
    t = F.t
    for k, (t0, t1, fn, _name, xf) in enumerate(_SPANS):
        if not t0 <= t < t1:
            continue
        if xf > 0 and k > 0 and t < t0 + xf * 0.5 and abs(_SPANS[k - 1][1] - t0) < 1e-6:
            mix_draw(F, _SPANS[k - 1][2], fn, (t - (t0 - xf * 0.5)) / xf)
            return
        if k + 1 < len(_SPANS):
            n0, _n1, nfn, _nn, nxf = _SPANS[k + 1]
            if nxf > 0 and abs(n0 - t1) < 1e-6 and t >= n0 - nxf * 0.5:
                mix_draw(F, fn, nfn, (t - (n0 - nxf * 0.5)) / nxf)
                return
        fn(F)
        return
    placeholder(F)


def spans() -> list:
    _load()
    return [(t0, t1, name) for t0, t1, _fn, name, _xf in _SPANS]


def cuts() -> list:
    """Every intended hard cut: the scenes' CUTS and the starts of scenes that do not dissolve."""
    _load()
    return sorted(set(_CUTS) | {t0 for t0, _t1, _f, _n, xf in _SPANS if t0 > 0 and xf <= 0})
