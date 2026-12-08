"""Where the film's picture assets live, and the two facts about a strip that the tools share."""

from __future__ import annotations

from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
ART = HERE / "art"
SPEC, REF, PLATES = ART / "spec", ART / "ref", ART / "plates"
SPRITES, RAW = ART / "sprites", ART / "raw"
KEYS = {
    "magenta": ((255, 0, 255), "pure magenta (hex #FF00FF everywhere)"),
    "green": ((0, 255, 0), "pure green (hex #00FF00 everywhere)"),
}


def out_path(key: str, e: dict) -> Path:
    kind = e["kind"]
    if kind == "sheet":
        return REF / f"{key}.png"
    if kind in ("plate", "picture", "key"):
        return PLATES / f"{key}.jpg"
    return SPRITES / f"{key}.png"


def rows_of(e: dict) -> int:
    n = int(e.get("n", 1))
    return int(e.get("rows", 1 if n <= 5 else 2))
