"""Parts of the film, registered by TIME SPAN on the song's clock.

A part module in this package defines

    SPAN = (t0, t1)            # seconds of the recording it draws: t0 <= t < t1  (or SPANS = ((a, b), ...))
    CUTS = (t, ...)            # optional: its intended hard cuts (bc.pops lists every other jump)
    def draw(F): ...           # F is the bc.book Frame

Spans may not overlap. A time nobody draws gets the placeholder (bare paper, the time written
small), so stills and renders never fail on a gap. A module that fails to import is skipped with a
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
            print(f"[parts] {m.name} failed to import and is skipped:\n{traceback.format_exc(limit=3)}", file=sys.stderr)
            continue
        spans = getattr(mod, "SPANS", None) or ([mod.SPAN] if hasattr(mod, "SPAN") else [])
        for t0, t1 in spans:
            if not t1 > t0:
                raise RuntimeError(f"part {m.name}: empty span ({t0}, {t1})")
            found.append((float(t0), float(t1), mod.draw, m.name))
        _CUTS.extend(float(c) for c in getattr(mod, "CUTS", ()))
    found.sort()
    for a, b in zip(found, found[1:]):
        if b[0] < a[1]:
            raise RuntimeError(f"parts {a[3]} ({a[0]}-{a[1]}) and {b[3]} ({b[0]}-{b[1]}) overlap")
    _SPANS[:] = found
    _LOADED = True


def placeholder(F) -> None:
    """Stand-in for a time nobody draws yet: the bare page."""
    F.post.tooth = 1.0


def part_at(t: float):
    _load()
    for t0, t1, fn, _name in _SPANS:
        if t0 <= t < t1:
            return fn
    return placeholder


def draw(F) -> None:
    part_at(F.t)(F)


def spans() -> list:
    _load()
    return [(t0, t1, name) for t0, t1, _fn, name in _SPANS]


def cuts() -> list:
    """Every intended hard cut: the parts' CUTS and the starts of the parts."""
    _load()
    return sorted(set(_CUTS) | {t0 for t0, _t1, _f, _n in _SPANS if t0 > 0})
