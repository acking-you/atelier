"""What each place of a study is: someone, a plant, water, sky, something built, or none of
these: bx/art/kinds/NAME.png beside bx/art/plates/NAME.jpg.

    python bo/kindmap.py vil_j_a ...        (or no names: every study without one)

Run once per study in the tool environment that has torch and transformers (as depthmap.py).
The model is SegFormer B2 trained on ADE20K (fetched from the Hugging Face hub); its 150 classes
are folded into the few the film uses (bo/layers.py: who breathes, what the wind is in, what
ripples, what must not bend). A map is 8 bit, a quarter of the study's size.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from transformers import SegformerForSemanticSegmentation, SegformerImageProcessor

ART = Path(__file__).resolve().parent.parent / "bx" / "art"
MODEL = "nvidia/segformer-b2-finetuned-ade-512-512"
PERSON, PLANT, WATER, SKY, BUILT = 1, 2, 3, 4, 5
FOLD = {
    PERSON: ("person",),
    PLANT: ("tree", "grass", "plant", "flower", "palm", "field"),
    WATER: ("water", "sea", "river", "lake", "pool", "waterfall", "swimming pool"),
    SKY: ("sky",),
    BUILT: (
        "wall", "building", "house", "skyscraper", "door", "windowpane", "fence", "railing",
        "bridge", "tower", "column", "stairs", "stairway", "pole", "streetlight", "signboard",
        "bus", "car", "truck", "van", "bench", "table", "desk", "chair", "bed", "cabinet",
        "shelf", "bookcase", "blackboard", "floor", "ceiling", "road", "sidewalk",
    ),
}  # fmt: skip


def main() -> None:
    out = ART / "kinds"
    out.mkdir(exist_ok=True)
    names = sys.argv[1:] or sorted(
        p.stem for p in (ART / "plates").glob("*.jpg") if not (out / f"{p.stem}.png").exists()
    )
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    proc = SegformerImageProcessor.from_pretrained(MODEL)
    model = SegformerForSemanticSegmentation.from_pretrained(MODEL).to(device).eval()
    table = np.zeros(len(model.config.id2label), np.uint8)
    for kind, words in FOLD.items():
        for i, label in model.config.id2label.items():
            if any(w == part.strip() for part in label.split(",") for w in words):
                table[int(i)] = kind
    for name in names:
        src = Path(name) if Path(name).suffix else ART / "plates" / f"{name}.jpg"
        im = Image.open(src).convert("RGB")
        with torch.no_grad():
            logits = model(**proc(images=im, return_tensors="pt").to(device)).logits
        size = (im.height // 4, im.width // 4)
        up = torch.nn.functional.interpolate(logits, size=size, mode="bilinear")
        kinds = table[up.argmax(1)[0].cpu().numpy()]
        Image.fromarray(kinds).save(out / f"{src.stem}.png")
        print(src.stem, {k: round(float((kinds == k).mean()), 2) for k in range(6)})


if __name__ == "__main__":
    main()
