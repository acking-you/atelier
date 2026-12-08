"""bc.kit.stage: wide strips of a layer, painted in chunks that join without seams.

    band(F, ("paddies", 3), x0, x1, top, bottom, painter)

painter(c, xa, xb) paints world x from xa to xb (and a little beyond) in world coordinates; each
chunk is a sprite of `chunk` world units plus an apron, placed under a hard pixel clip of exactly
its own range, so every device pixel comes from one chunk and a pan never shows a join. Painters
place their things by world position with per-thing seeds, so neighbouring chunks agree.
"""
from __future__ import annotations

import math

import skia

__all__ = ["band", "APRON"]

APRON = 24.0


def band(F, key, x0: float, x1: float, top: float, bottom: float, painter, chunk: float = 1024.0,
         res: float = 1.0, a: float = 1.0) -> None:
    l, _t, r, _b = F.view(80.0)
    lo, hi = max(l, x0), min(r, x1)
    if hi <= lo:
        return
    i0 = int(math.floor((lo - x0) / chunk))
    i1 = int(math.floor((hi - x0) / chunk))
    h = bottom - top
    for i in range(i0, i1 + 1):
        xa = x0 + i * chunk
        xb = min(xa + chunk, x1)

        def paint(c, xa=xa, xb=xb):
            c.translate(-(xa - APRON), -top)
            c.clipRect(skia.Rect.MakeLTRB(xa - APRON, top, xb + APRON, bottom))
            painter(c, xa - APRON, xb + APRON)
        spr = F.sprite(("band", key, i, round(chunk), round(top), round(bottom)), xb - xa + 2 * APRON,
                       h, paint, res=res)
        c = F.c
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(xa, top - 1.0, xb, bottom + 1.0), False)
        F.blit(spr, xa - APRON, top, a)
        c.restore()
