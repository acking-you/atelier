"""Mattes of the people in codex's pictures: bx/art/mattes/NAME.png beside bx/art/raw/NAME.png.

    python bx/matte.py fb_g01 fb_g02 ...           (names of pictures in bx/art/raw)
    python bx/matte.py mid_master@488,388,582,482  (a small figure: that box, enlarged, alone)
    python bx/matte.py --whole fd_m1@760,500,1300,900  (and that is the picture's matte)

Run in an environment of its own that has onnxruntime, numpy and Pillow (they are not in
requirements.txt: the film reads the PNG). The model is ISNet trained to separate drawn
characters from their background (anime-seg, skytnt/anime-seg on the Hugging Face hub, Apache
2.0), fetched on first use. A cut-out made by difference to an empty copy takes in whatever codex
redrew around the figures (city lights, a wet deck's reflections), and the painter then paints
that too, a patch round each figure that changes with every drawing; a matte holds the figures
only. A picture is read in square windows the picture's height across, each at the model's 1024
px, and the windows' mattes are merged by their maximum; a box is read alone, enlarged to 1024.
A matte is 8 bit, the picture's size, 0 outside the figures.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import onnxruntime as ort
from huggingface_hub import hf_hub_download
from PIL import Image

ART = Path(__file__).resolve().parent / "art"
SIDE = 1024


def _run(sess, win: Image.Image) -> np.ndarray:
    x = np.asarray(win.resize((SIDE, SIDE), Image.LANCZOS), np.float32) / 255.0
    m = sess.run(None, {"img": x.transpose(2, 0, 1)[None]})[0][0, 0]
    m = Image.fromarray((np.clip(m, 0.0, 1.0) * 255).astype(np.uint8))
    return np.asarray(m.resize(win.size, Image.BILINEAR), np.float32) / 255.0


def matte(sess, im: Image.Image, box=None) -> np.ndarray:
    w, h = im.size
    out = np.zeros((h, w), np.float32)
    if box is not None:
        x0, y0, x1, y1 = box
        out[y0:y1, x0:x1] = _run(sess, im.crop(box))
        return out
    side = min(h, w)
    for x0 in sorted({*range(0, max(1, w - side), side // 3), max(0, w - side)}):
        out[:, x0 : x0 + side] = np.maximum(
            out[:, x0 : x0 + side], _run(sess, im.crop((x0, 0, x0 + side, h)))
        )
    return out


def main() -> None:
    sess = ort.InferenceSession(
        hf_hub_download("skytnt/anime-seg", "isnetis.onnx"), providers=["CPUExecutionProvider"]
    )
    out = ART / "mattes"
    out.mkdir(exist_ok=True)
    whole = "--whole" in sys.argv  # a small figure in a wide place: its box is all that is read
    for arg in (a for a in sys.argv[1:] if a != "--whole"):
        name, _, box = arg.partition("@")
        im = Image.open(ART / "raw" / f"{name}.png").convert("RGB")
        m = matte(sess, im, tuple(int(v) for v in box.split(",")) if box else None)
        own = box and not whole
        f = out / (f"{name}@{box.replace(',', '_')}.png" if own else f"{name}.png")
        Image.fromarray((m * 255).round().astype(np.uint8)).save(f)
        print(f.name)


if __name__ == "__main__":
    main()
