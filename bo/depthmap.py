"""Depth maps for the studies: bx/art/depth/NAME.png beside bx/art/plates/NAME.jpg.

    python bo/depthmap.py vil_j_a vil_j_b ...        (or no names: every study without one)

Run once per study, in an environment of its own that has torch and transformers (they are not
in requirements.txt: the film itself needs neither, it reads the PNG). The model is Depth
Anything V2 Small (Apache 2.0), fetched from the Hugging Face hub on first use. A map is 16 bit,
half the study's size, 0 far to 65535 near; bo/layers.py reads it. A name may also be a path to
a picture built by code (python -m bo.film --motifs DIR writes those): its map goes beside the
others under the picture's own name.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from transformers import pipeline

ART = Path(__file__).resolve().parent.parent / "bx" / "art"
MODEL = "depth-anything/Depth-Anything-V2-Small-hf"


def main() -> None:
    out = ART / "depth"
    out.mkdir(exist_ok=True)
    names = sys.argv[1:] or sorted(
        p.stem for p in (ART / "plates").glob("*.jpg") if not (out / f"{p.stem}.png").exists()
    )
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    pipe = pipeline("depth-estimation", model=MODEL, device=device)
    for name in names:
        src = Path(name) if Path(name).suffix else ART / "plates" / f"{name}.jpg"
        name = src.stem
        im = Image.open(src).convert("RGB")
        d = pipe(im)["predicted_depth"].squeeze().float().cpu().numpy()
        d = (d - d.min()) / (d.max() - d.min() + 1e-9)
        half = (im.width // 2, im.height // 2)  # depth is smooth: half the study's size is enough
        Image.fromarray((d * 65535).astype(np.uint16)).resize(half, Image.BICUBIC).save(
            out / f"{name}.png"
        )
        print(name, d.shape)


if __name__ == "__main__":
    main()
