"""Who is who in a picture: a mask of the people a cutout holds, by Segment Anything 2.1
(facebook/sam2.1-hiera-large on the Hugging Face hub, Apache 2.0), prompted by a box round each
person and, where the box alone leaves out what a person holds, a box round that too.

The matte (bx/matte.py) tells people from their place but not one person from another, and the
difference to an empty copy is small wherever dark clothes lie on dark clothes: commuters in
front of a packed doorway lost a leg and a briefcase to both. A cutout's "who" names, per
picture, the people it holds, each as a box in px of the picture (any points on the same person
may follow its four numbers):

    "who": {"pl_master": [[985, 262, 1150, 874], [995, 595, 1045, 740], [1108, 282, 1262, 874]]}

and gets bx/art/who/KEY/PICTURE.png, the union of their masks (8 bit, the picture's size), which
strips.py then holds the matte to. The model is unsure what a person carries (a backpack, a
briefcase, a bag on a strap, a hat held to the chest and the hand on it): give each its own box.
Each mask is made whole (the holes in it filled, specks apart from it dropped).

    python bx/who.py pl_board          (keys of cutouts in bx/art/spec/*.json)
    python bx/who.py --holes fb_act    (what of each figure a cutout's drawings leave out)

Run in an environment of its own that has torch, torchvision, transformers, scipy and Pillow
(they are not in requirements.txt: the film reads the PNG).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from scipy import ndimage
from transformers import Sam2Model, Sam2Processor

ART = Path(__file__).resolve().parent / "art"
MODEL = "facebook/sam2.1-hiera-large"
PAD = -10  # a point that is not there (the processor's pad value)


def _entry(key: str) -> dict:
    for p in sorted((ART / "spec").glob("*.json")):
        e = json.loads(p.read_text())["assets"].get(key)
        if e is not None:
            return e
    raise SystemExit(f"no asset {key} in bx/art/spec")


def masks(model, proc, dev: str, im: Image.Image, people: list) -> np.ndarray:
    """One soft mask per person (0..1, the picture's size)."""
    boxes = [[float(v) for v in p[:4]] for p in people]
    points = [[list(map(float, q)) for q in p[4:]] for p in people]
    n = max(1, max(len(q) for q in points))
    kw = {
        "input_boxes": [boxes],
        "input_points": [[q + [[0.0, 0.0]] * (n - len(q)) for q in points]],
        "input_labels": [[[1] * len(q) + [PAD] * (n - len(q)) for q in points]],
    }
    inputs = proc(images=im, return_tensors="pt", **kw).to(dev)
    with torch.no_grad():
        out = model(**inputs, multimask_output=False)
    m = proc.post_process_masks(out.pred_masks.cpu(), inputs["original_sizes"], binarize=False)[0]
    return torch.sigmoid(m[:, 0].float()).numpy()


def whole(m: np.ndarray) -> np.ndarray:
    """One person's mask, solid: its holes filled, specks apart from it dropped."""
    solid = ndimage.binary_fill_holes(m >= 0.5)
    lab, n = ndimage.label(solid)
    if n > 1:
        sizes = ndimage.sum(solid, lab, np.arange(1, n + 1))
        solid = np.isin(lab, np.flatnonzero(sizes >= max(200.0, 0.02 * sizes.max())) + 1)
    return solid


def holes(model, proc, dev: str, key: str) -> None:
    """What the model takes for each figure of each drawing of a cutout (prompted by the box of
    each of the drawing's own figures) and the drawing leaves out: a leg that a difference to the
    plate dropped, hair that a box or an outline cut. Prints the holes' area per drawing and, for
    a drawing with more than 150 px of them, writes the picture with its holes in red beside the
    drawing over grey to bx/_review/holes/. A gap the model sees between an arm and the body is
    not a hole; what a person sits on or holds can be (look at the picture)."""
    out = ART.parent / "_review" / "holes"
    out.mkdir(parents=True, exist_ok=True)
    meta = json.loads((ART / "sprites" / f"{key}.json").read_text())
    atlas = np.asarray(Image.open(ART / "sprites" / f"{key}.png").convert("RGBA"), np.float32)
    for i, f in enumerate(meta["frames"]):
        if not f.get("src"):
            continue
        im = Image.open(ART / "raw" / f"{f['src']}.png").convert("RGB")
        W, H = im.size
        lay = np.zeros((H, W, 4), np.float32)
        x0, y0, w, h = round(-f["ax"]), round(-f["ay"]), f["w"], f["h"]
        drawn = atlas[f["y"] : f["y"] + h, f["x"] : f["x"] + w] / 255
        lay[y0 : y0 + h, x0 : x0 + w] = drawn[: H - y0, : W - x0]
        a = lay[..., 3]
        lab, _ = ndimage.label(ndimage.binary_closing(a > 0.5, iterations=4))
        boxes = []
        for k, (ys, xs) in enumerate(ndimage.find_objects(lab)):
            if (lab[ys, xs] == k + 1).sum() >= 600:
                pw, ph = 0.06 * (xs.stop - xs.start), 0.04 * (ys.stop - ys.start)
                boxes.append(
                    [max(0, xs.start - pw), max(0, ys.start - ph)]
                    + [min(W - 1, xs.stop + pw), min(H - 1, ys.stop + ph)]
                )
        if not boxes:
            continue
        fig = masks(model, proc, dev, im, boxes).max(axis=0) >= 0.6
        hole = ndimage.binary_opening(fig & (a < 0.3), iterations=2)
        n = int(hole.sum())
        print(f"{key} #{i} {f['src']}: holes {n} px, {n / max(fig.sum(), 1):.1%}")
        if n > 150:
            ys, xs = np.nonzero(fig | (a > 0.5))
            c = np.s_[max(0, ys.min() - 20) : ys.max() + 20, max(0, xs.min() - 20) : xs.max() + 20]
            red = np.asarray(im, np.float32) / 255
            red[hole] = red[hole] * 0.3 + np.array([0.7, 0.0, 0.0])
            grey = lay[..., :3] * lay[..., 3:4] + 0.8 * (1 - lay[..., 3:4])
            pair = (np.clip(np.hstack([red[c], grey[c]]), 0, 1) * 255).astype(np.uint8)
            Image.fromarray(pair).save(out / f"{key}_{i:02d}.jpg", quality=88)


def main() -> None:
    keys = [a for a in sys.argv[1:] if not a.startswith("-")]
    if not keys:
        raise SystemExit(__doc__)
    dev = "mps" if torch.backends.mps.is_available() else "cpu"
    model = Sam2Model.from_pretrained(MODEL).to(dev).eval()
    proc = Sam2Processor.from_pretrained(MODEL)
    if "--holes" in sys.argv:
        for key in keys:
            holes(model, proc, dev, key)
        return
    for key in keys:
        who = _entry(key).get("who") or {}
        out = ART / "who" / key
        out.mkdir(parents=True, exist_ok=True)
        for src, people in who.items():
            im = Image.open(ART / "raw" / f"{src}.png").convert("RGB")
            print(key, src, len(people), "people")
            m = np.any([whole(p) for p in masks(model, proc, dev, im, people)], axis=0)
            Image.fromarray(m.astype(np.uint8) * 255).save(out / f"{src}.png", optimize=True)


if __name__ == "__main__":
    main()
