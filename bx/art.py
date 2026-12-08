"""The film's picture assets: made with the local codex CLI, then keyed, cut and packed.

    python -m bx.art gen ID [ID ...] [--force] [-j 2]   # ask codex for the pictures, then cut them
    python -m bx.art fix ID "what to change" [--ref ID]  # go on with that picture's codex session
    python -m bx.art cut ID [ID ...]                     # key and cut again
    python -m bx.art sheet ID [ID ...] --out FILE.jpg    # look: frames numbered, anchors marked
    python -m bx.art grid ID --out FILE.jpg              # a plate with a grid in film pixels
    python -m bx.art pace ID                             # the stride of a walk or run cycle
    python -m bx.art ls [PREFIX]                         # what is specified, what exists

What to make is written in bx/art/spec/*.json (one file per part of the film, ids unique over all):

    {"cast": {"boy": {"sheet": "boy_sheet", "is": "the boy", "keep": "his face, hair, hat"}},
     "assets": {"boy_run": {"kind": "strip", "who": ["boy"], "n": 8, "prompt": "..."}}}

Kinds: sheet (a model sheet, kept in art/ref/ and attached to later prompts), plate (a background
painting, art/plates/ID.jpg), picture (a whole frame with its characters, also a plate), key (a
key frame of a shot for bx/flow.py: a picture; with "composite": T it is repainted from the film's
own rough frame at time T, with "edit": ID it is another key frame of the same shot edited, so
that the background stays as it is), strip (the drawings of an action on a key colour:
art/sprites/ID.png and ID.json), prop (objects, like strip), layer (a painted piece of scenery on
the key colour). One codex session per picture; its thread id is kept in art/raw/ID.json so that
fix can continue the conversation. Prompts are our own descriptions of pictures: no lyric text and
nothing personal.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

from mv.engine.palette import match_colour

from . import strips
from .where import HERE, KEYS, PLATES, RAW, REF, ROOT, SPEC, SPRITES, out_path, rows_of

HOME_IMAGES = Path.home() / ".codex" / "generated_images"
MODEL, EFFORT = "gpt-6.2-astra", "max"  # the strongest (the owner, 2026-12-06)

LEAD = (
    "Use your built-in image generation tool exactly once to create one image, then reply with "
    "only the word done. Do not run shell commands and do not read or write files. "
)
AGAIN = (
    " Use your built-in image generation tool exactly once to make the corrected image, keeping "
    "everything else as it was (designs, style, layout, background), then reply with only the "
    "word done."
)
NOTEXT = " No text, no letters, no numbers, no labels, no watermark, no border."
CHAR_STYLE = (
    "Style: hand-drawn 2D animation cel art, like the character drawings of a hand-drawn "
    "animated feature film. Clean, confident thin dark-brown outlines of even weight; flat "
    "colours with exactly one soft shadow tone; no gradients, no airbrushing, no 3D rendering, "
    "no photorealism. Simple appealing faces: small dark oval eyes with one tiny highlight, "
    "short simple brows, a tiny nose mark, a small expressive mouth, soft blush on the cheeks. "
    "Gentle, natural storybook proportions; hands and feet drawn simply but correctly; bodies "
    "with weight and balance, never stiff."
)
BG_STYLE = (
    "Style: a hand-painted background painting for a hand-drawn animated feature film, gouache "
    "and poster colour on paper: visible soft brushwork, rich natural light and deep atmosphere, "
    "simplified shapes with lovingly observed detail, soft edges, no outlines, no line art, no "
    "photographic texture, no 3D rendering."
)
FILM_STYLE = (
    "Style: one frame of a hand-drawn animated feature film: the characters in clean cel art "
    "(thin dark-brown outlines, flat colours with one soft shadow tone, simple appealing faces) "
    "over a hand-painted gouache background with soft brushwork and rich natural light; no 3D "
    "rendering, no photorealism."
)
PROP_STYLE = (
    "Style: hand-drawn 2D animation cel art for props: clean thin dark-brown outlines of even "
    "weight, flat colours with one soft shadow tone, no gradients, no 3D rendering, no "
    "photorealism."
)
# our own pictures that carry the look: attached to every prompt that has no model sheet of its own
STYLE_SCENE, STYLE_CAST = "vil_ridge_bg", "boy_sheet"
LOOK_SCENE = (
    "the look of this film: paint in exactly this style (the gouache brushwork, the soft light, "
    "the palette); it is a style reference only, nothing of its content is repeated"
)
LOOK_CAST = (
    "the look of this film's characters: draw in exactly this style (the thin dark-brown line, "
    "the flat colours with one soft shadow tone, the proportions, the simple faces); it shows a "
    "different character, who does not appear"
)
OUT_OF_PLATE = " No people, no animals, no vehicles."
# a strip drawn over mannequins posed by us (kind "strip" with "guide": bx/pose.py)
GUIDE_EDIT = (
    "a sheet of plain mannequins that we posed, one for each drawing: repaint every mannequin as "
    "the character described below, keeping its pose exactly (where each leg and each foot is, "
    "which foot is lifted and how high, how high the body is, where the arms are), at its size "
    "and in its place on the sheet; a red shoe stays bright red"
)
# copies of one drawing, each to be changed (kind "strip" with "keys" and "change")
COPIES_EDIT = (
    "a sheet of copies of one drawing of this film: change each copy only as described below, "
    "keeping everything else in it exactly as it is (every face, every body, every colour), in its "
    "place and at its size"
)
# in-betweens drawn between keys laid out by us (kind "strip" with "keys")
KEYS_EDIT = (
    "a row of this film's drawings with empty places between them: keep every drawing that is "
    "there exactly as it is, in its place and at its size, and draw the missing drawings in the "
    "empty places, at the same size, on the same ground line, as described below"
)
# a key frame made from another one (kind "key" with "edit": an asset): the same shot a moment later
EDIT_OF = (
    "another frame of this very shot, finished. The new picture is the SAME shot at another "
    "moment: make it by editing this image. Keep the whole background exactly as it is, "
    "stroke for stroke"
    "(nothing of the place, the light or the camera changes), keep the style and every design, "
    "and change only what the description below says is different"
)
# a strip made from another one (kind "strip" with "edit": an asset): its other half, in-betweens
STRIP_EDIT = (
    "this film's own animation sprite sheet, drawn earlier: make the new sheet by editing it. Keep "
    "its layout exactly: the same number of drawings in the same places, each the same size and on "
    "the same ground line, on the same flat background colour, the same characters with every "
    "design, colour and line as they are; change only what the description below says"
)
# a key frame made from the film's own rough composite (kind "key" with "composite": a film time)
REPAINT = (
    "a rough composite of this frame of the film: its place, composition, camera and light are "
    "right, but its figures were pasted on, sometimes at the wrong size or place. Repaint it as "
    "ONE coherent, finished frame in exactly the same style, keeping the place, the composition, "
    "the camera and the light, and filling the whole 16:9 frame edge to edge (no black bands). "
    "The figures stand IN the scene: the right size for their distance, feet and seats in true "
    "contact, lit by the scene's light, with soft contact shadows; everybody has two arms and two "
    "legs"
)
LETTERBOX = (
    " The film is shown letterboxed to 2.35:1: the top eighth and the bottom eighth of the image "
    "will be hidden, so everything that matters lies inside the middle three quarters of the "
    "height."
)


# ---- the specification ---------------------------------------------------------------------------
def load() -> tuple[dict, dict]:
    cast: dict = {}
    assets: dict = {}
    for f in sorted(SPEC.glob("*.json")):
        d = json.loads(f.read_text())
        for k, v in d.get("cast", {}).items():
            if k in cast:
                raise SystemExit(f"{f.name}: cast name {k} is already defined")
            cast[k] = v
        for k, v in d.get("assets", {}).items():
            if k in assets:
                raise SystemExit(
                    f"{f.name}: asset id {k} is already defined in {assets[k]['_file']}"
                )
            assets[k] = {**v, "_file": f.name}
    return cast, assets


def picture_of(key: str) -> Path | None:
    """The file to attach when another prompt refers to this asset (as codex made it)."""
    for p in (
        RAW / f"{key}.png",
        REF / f"{key}.png",
        PLATES / f"{key}.jpg",
        SPRITES / f"{key}.png",
    ):
        if p.exists():
            return p
    return None


def composite_still(key: str, t: float) -> Path:
    """The film's bare picture at time t (tools/still.mjs --clean): the stuff of a key frame."""
    out = RAW / "_composite" / f"{key}@{t:.2f}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():  # kept: the film changes under it as its shots are rewired to clips
        return out
    res = subprocess.run(
        [
            "node",
            "tools/still.mjs",
            "--t",
            f"{t:.3f}",
            "--scale",
            "1",
            "--clean",
            "--out",
            str(out),
        ],
        cwd=HERE,
        capture_output=True,
        text=True,
    )
    if res.returncode != 0 or not out.exists():
        raise FileNotFoundError(
            f"{key}: could not render the composite at {t}: {res.stderr[-300:]}"
        )
    return out


def compose(key: str, e: dict, cast: dict, assets: dict) -> tuple[list[Path], str]:
    """The attachments and the prompt for one picture."""
    kind = e["kind"]
    files: list[Path] = []
    said: list[str] = []

    def attach(p: Path, what: str) -> None:
        files.append(p)
        said.append(f"Attached image {len(files)} is {what}.")

    if e.get("guide"):
        attach(strips.guide_sheet(key, e), GUIDE_EDIT)
    elif e.get("keys"):
        attach(strips.keys_sheet(key, e), COPIES_EDIT if e.get("change") else KEYS_EDIT)
    elif kind in ("key", "strip", "prop") and e.get("edit"):
        p = picture_of(e["edit"])
        if p is None:
            raise FileNotFoundError(f"{key}: the picture {e['edit']} to edit does not exist yet")
        attach(p, EDIT_OF if kind == "key" else STRIP_EDIT)
    elif kind == "key" and "composite" in e:
        attach(composite_still(key, float(e["composite"])), REPAINT)
    for name in e.get("who", []):
        c = cast[name]
        p = picture_of(c["sheet"])
        if p is None:
            raise FileNotFoundError(
                f"{key}: the model sheet {c['sheet']} of {name} does not exist yet"
            )
        attach(p, f"the model sheet of {c['is']}: keep {c['keep']} exactly")
    for r in e.get("refs", []):
        rid, what = (r, None) if isinstance(r, str) else (r["id"], r.get("as"))
        p = picture_of(rid)
        if p is None:
            raise FileNotFoundError(f"{key}: the reference {rid} does not exist yet")
        rk = assets.get(rid, {}).get("kind", "plate")
        default = {
            "sheet": "a model sheet: keep its design exactly",
            "plate": "another painting from the same film: keep its style, palette and light",
            "picture": "another frame from the same film: keep its style, its place and its light",
        }.get(rk, "another drawing of the same subject: keep the design and the colours exactly")
        attach(p, what or default)
    # the look: a model sheet carries it for its character; any other picture gets one of our own
    # (a scene the plate of the worked example, a new face the boy's sheet). Scenes are composed
    # from the words of their prompt: frames of version 2 are not shown to codex any more
    own_style = bool(e.get("style"))
    staged = kind == "key" and ("composite" in e or e.get("edit"))  # it carries the look
    scene = kind in ("plate", "picture", "layer", "key")
    if scene and key != STYLE_SCENE and not own_style and not staged:
        look = picture_of(STYLE_SCENE)
        if look is not None and look not in files:
            attach(look, LOOK_SCENE)
    elif kind in ("sheet", "strip") and not e.get("who") and not own_style and key != STYLE_CAST:
        look = picture_of(STYLE_CAST)
        if look is not None and look not in files:
            attach(look, LOOK_CAST)
    lead = (" ".join(said) + " ") if said else ""
    shape = {"portrait": "one 9:16 portrait image", "square": "one square image"}.get(
        e.get("aspect", ""), "one 16:9 landscape image"
    )
    body = e["prompt"].strip()
    if kind == "sheet":
        style = PROP_STYLE if e.get("style") == "prop" else CHAR_STYLE
        text = (
            f"Create {shape}: a model sheet on a plain, flat, very light warm-grey background. "
            f"{lead}{body} {style}{NOTEXT}"
        )
    elif kind == "plate" or (kind == "layer" and e.get("key") == "none"):
        empty = "" if e.get("people") else OUT_OF_PLATE
        box = (
            LETTERBOX if kind == "plate" and "aspect" not in e and e.get("letterbox", True) else ""
        )
        text = f"Create {shape}. {lead}{body}{box} {BG_STYLE}{empty}{NOTEXT}"
    elif kind in ("picture", "key"):
        box = LETTERBOX if "aspect" not in e and e.get("letterbox", True) else ""
        text = f"Create {shape}. {lead}{body}{box} {e.get('style') or FILM_STYLE}{NOTEXT}"
    else:
        n, rows = int(e.get("n", 1)), rows_of(e)
        name = KEYS[e.get("key", "magenta")][1]
        ground = "" if kind == "layer" else " no floor, no cast shadows,"
        bg = (
            f"on a perfectly flat, uniform background of {name}, with{ground} no gradient and no "
            "texture; nothing in the picture has the background's colour"
        )
        if n == 1:
            lay = "One drawing, complete, with a clear margin of background all round it."
        else:
            per = -(-n // rows)
            arr = "in one row" if rows == 1 else f"in reading order, {rows} rows of {per}"
            feet = (
                ""
                if kind == "layer"
                else ", the feet of each row standing on one common ground line"
            )
            lay = (
                f"{n} separate drawings {arr}, evenly spaced with clear empty gaps of "
                "background "
                "between them (no drawing touches or overlaps another), all at exactly the same "
                f"scale{feet}."
            )
        whole = " Each piece has a clean, complete silhouette against the background."
        style = {"strip": CHAR_STYLE, "prop": PROP_STYLE, "layer": BG_STYLE + whole}[kind]
        sort = (
            "a sheet of painted scenery pieces" if kind == "layer" else "an animation sprite sheet"
        )
        text = f"Create {shape}: {sort} {bg}. {lead}{lay} {body} {e.get('style') or style}{NOTEXT}"
    return files, LEAD + text


# ---- codex ---------------------------------------------------------------------------------------
def _codex(args: list[str], started: float) -> tuple[str | None, Path | None, str, str]:
    cwd = RAW / "_cwd"
    cwd.mkdir(parents=True, exist_ok=True)
    res = subprocess.run(
        ["codex", *args],
        cwd=cwd,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=1500,
    )
    thread, said = None, ""
    for line in res.stdout.splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if ev.get("type") == "thread.started":
            thread = ev.get("thread_id")
        if ev.get("type") == "item.completed" and ev.get("item", {}).get("type") == "agent_message":
            said = ev["item"].get("text", "")
    err = "\n[stderr] " + res.stderr[-2000:] if res.returncode else ""
    return thread, None, said, res.stdout[-20000:] + err


def _newest(thread: str, since: float) -> Path | None:
    files = [p for p in (HOME_IMAGES / thread).glob("*.png") if p.stat().st_mtime >= since - 2]
    return max(files, key=lambda p: p.stat().st_mtime) if files else None


def _matched(raw: Path, e: dict) -> None:
    """With "match": ID, a new picture's colours are brought to that picture's at once: in a
    chain of edits each would else be a little bluer than the one it was made from."""
    ref = picture_of(e["match"]) if e.get("match") else None
    if ref is None:
        return
    a = np.asarray(Image.open(raw).convert("RGB"))
    b = np.asarray(Image.open(ref).convert("RGB").resize(a.shape[1::-1]))
    Image.fromarray(match_colour(a, b)).save(raw)


def _keep_old(key: str) -> None:
    raw = RAW / f"{key}.png"
    if raw.exists():
        old = RAW / "_old"
        old.mkdir(parents=True, exist_ok=True)
        n = len(list(old.glob(f"{key}.*.png")))
        shutil.move(str(raw), str(old / f"{key}.{n:02d}.png"))


def generate(key: str, cast: dict, assets: dict, force: bool = False) -> str:
    e = assets[key]
    if e["kind"] in ("join", "cutout", "changed"):
        return f"{key}: " + cut(key, e)
    raw = RAW / f"{key}.png"
    if raw.exists() and not force:
        cut(key, e)
        return f"{key}: kept (cut again)"
    try:
        files, prompt = compose(key, e, cast, assets)
    except FileNotFoundError as err:
        return f"{key}: {err}"
    cmd = [
        "exec",
        "-m",
        MODEL,
        "-c",
        f"model_reasoning_effort={EFFORT}",
        "-s",
        "read-only",
        "--skip-git-repo-check",
        "--json",
    ]
    for p in files:
        cmd += ["-i", str(p)]
    cmd += ["--", prompt]
    RAW.mkdir(parents=True, exist_ok=True)
    for attempt in range(2):
        t0 = time.time()
        thread, _, said, log = _codex(cmd, t0)
        (RAW / f"{key}.jsonl").write_text(log)
        img = _newest(thread, t0) if thread else None
        if img is not None:
            break
        time.sleep(60)  # a busy service: once more after a minute
    if img is None:
        return f"{key}: no image came back ({said or log[-300:]})"
    _keep_old(key)
    shutil.copy(img, raw)
    _matched(raw, e)
    (RAW / f"{key}.json").write_text(
        json.dumps(
            {
                "thread": thread,
                "prompt": prompt,
                "files": [str(p) for p in files],
                "secs": round(time.time() - t0, 1),
                "turns": 1,
            },
            indent=1,
        )
    )
    return f"{key}: made in {time.time() - t0:.0f} s; " + cut(key, e)


def fix(key: str, say: str, cast: dict, assets: dict, ref: str | None = None) -> str:
    """Say something to the codex session that made this picture; take the new one if it comes.
    A picture with no session on record gets a new one, opened on the picture itself."""
    state_f = RAW / f"{key}.json"
    extra = None
    if ref:
        extra = picture_of(ref) if not Path(ref).exists() else Path(ref)
        if extra is None:
            return f"{key}: the reference {ref} does not exist"
    t0 = time.time()
    if state_f.exists():
        state = json.loads(state_f.read_text())
        cmd = [
            "exec",
            "resume",
            state["thread"],
            "-m",
            MODEL,
            "-c",
            f"model_reasoning_effort={EFFORT}",
            "--json",
        ]
        if extra:
            cmd += ["-i", str(extra)]
        cmd += ["--", say.strip() + AGAIN]
        _, _, said, log = _codex(cmd, t0)
    else:
        raw = RAW / f"{key}.png"
        if not raw.exists():
            return f"{key}: no picture and no codex session on record; use gen"
        files, prompt = compose(key, assets[key], cast, assets)
        files = files + [raw] + ([extra] if extra else [])
        n_pic = len(files) - (1 if extra else 0)
        prompt += (
            f" Attached image {n_pic} is that picture as it stands: make it again exactly "
            "as it is (every drawing in the same pose, place and size; the same "
            "composition, "
            f"style and background), changing only this: {say.strip()}"
        )
        cmd = [
            "exec",
            "-m",
            MODEL,
            "-c",
            f"model_reasoning_effort={EFFORT}",
            "-s",
            "read-only",
            "--skip-git-repo-check",
            "--json",
        ]
        for p in files:
            cmd += ["-i", str(p)]
        cmd += ["--", prompt]
        thread, _, said, log = _codex(cmd, t0)
        if not thread:
            return f"{key}: codex did not start ({log[-300:]})"
        state = {"thread": thread, "prompt": prompt, "files": [str(p) for p in files], "turns": 0}
    with (RAW / f"{key}.jsonl").open("a") as f:
        f.write("\n" + log)
    img = _newest(state["thread"], t0)
    if img is None:
        return f"{key}: codex said: {said or log[-300:]}"
    _keep_old(key)
    shutil.copy(img, RAW / f"{key}.png")
    _matched(RAW / f"{key}.png", assets[key])
    state["turns"] = state.get("turns", 1) + 1
    state.setdefault("fixes", []).append(say)
    state_f.write_text(json.dumps(state, indent=1))
    return f"{key}: remade in {time.time() - t0:.0f} s; " + cut(key, assets[key])


# ---- keying and cutting --------------------------------------------------------------------------
def key_out(im: Image.Image, key: str = "magenta") -> np.ndarray:
    """RGBA float (0..1) of a picture drawn on the key colour: soft edges, the key unmixed from
    them, and what is left of the key's colour pulled out of the subject (fur, hair and brushwork
    have wide soft edges that the key shines through)."""
    C = np.asarray(im.convert("RGB"), dtype=np.float32) / 255.0
    edge = np.concatenate(
        [
            C[:6].reshape(-1, 3),
            C[-6:].reshape(-1, 3),
            C[:, :6].reshape(-1, 3),
            C[:, -6:].reshape(-1, 3),
        ]
    )
    K = np.median(edge, axis=0)
    R, G, B = C[..., 0], C[..., 1], C[..., 2]
    if key == "green":
        m = G - np.maximum(R, B)
        mk = float(K[1] - max(K[0], K[2]))
        own = np.zeros_like(m, dtype=bool)
    else:
        m = np.minimum(R, B) - G
        mk = float(min(K[0], K[2]) - K[1])
        # a red or a violet of the subject is not the key, however saturated
        own = np.abs(R - B) > 0.38 * np.maximum(np.maximum(R, B), 1e-3)
    a = 1.0 - np.clip((m - 0.10 * mk) / (0.78 * mk), 0.0, 1.0)
    a[own & (a > 0.35)] = 1.0
    d = np.sqrt(((C - K) ** 2).sum(axis=2))
    a[d < 0.2] = 0.0
    # specks of the background's dither that survive far from the subject
    solid = a > 0.5
    lab, n = ndimage.label(solid)
    if n:
        sizes = ndimage.sum(solid, lab, index=np.arange(1, n + 1))
        small = np.isin(lab, np.flatnonzero(sizes < 24) + 1)
        a[small] = 0.0
    # holes of half-keyed pixels inside the subject are the subject's own colour
    core = ndimage.binary_erosion(a > 0.98, iterations=2)
    inside = ndimage.binary_fill_holes(ndimage.binary_dilation(core, iterations=2))
    deep = ndimage.binary_erosion(inside, iterations=3)
    a[deep & (a < 1.0) & (d > 0.45)] = 1.0
    soft = (a > 0.02) & (a < 0.98)
    F = C.copy()
    aa = a[soft][:, None]
    F[soft] = np.clip((C[soft] - (1.0 - aa) * K) / aa, 0.0, 1.0)
    # a faint glow of the subject on the background is not the subject
    a[a <= 0.12] = 0.0
    a = np.clip((a - 0.12) / 0.88, 0.0, 1.0)
    # what is left of the key: pull its colour out, wholly near the edge, mostly elsewhere
    near = ndimage.binary_dilation(a < 0.5, iterations=6)
    if key == "green":
        over = np.clip(
            F[..., 1] - np.maximum(F[..., 0], F[..., 2]) - np.where(near, 0.0, 0.06), 0.0, 1.0
        )
        F[..., 1] -= over * (a > 0)
    else:
        spill = np.minimum(F[..., 0], F[..., 2]) - F[..., 1]
        over = np.clip(spill - np.where(near, 0.0, 0.06), 0.0, 1.0) * (a > 0) * (near | ~own)
        F[..., 0] -= over
        F[..., 2] -= over
    return np.dstack([F, a])


def _runs(occupied: np.ndarray) -> list[tuple[int, int]]:
    """[start, end) of the stretches where occupied is true."""
    x = np.flatnonzero(np.diff(np.concatenate([[0], occupied.astype(np.int8), [0]])))
    return [(int(x[i]), int(x[i + 1])) for i in range(0, len(x), 2)]


def _split(occupied: np.ndarray, n: int) -> tuple[list[tuple[int, int]], bool]:
    """Cut an occupancy profile into n pieces at its n - 1 widest gaps; False if it had to guess."""
    runs = _runs(occupied)
    if not runs:
        return [], False
    if n == 1:
        return [(runs[0][0], runs[-1][1])], True
    gaps = sorted(((runs[i + 1][0] - runs[i][1], i) for i in range(len(runs) - 1)), reverse=True)
    if len(gaps) < n - 1:
        lo, hi = runs[0][0], runs[-1][1]
        w = (hi - lo) / n
        return [(int(lo + i * w), int(lo + (i + 1) * w)) for i in range(n)], False
    cuts = sorted(i for _, i in gaps[: n - 1])
    out, start = [], 0
    for c in cuts:
        out.append((runs[start][0], runs[c][1]))
        start = c + 1
    out.append((runs[start][0], runs[-1][1]))
    return out, True


def _bodies(solid: np.ndarray, n: int, rows: int) -> np.ndarray | None:
    """Label the n drawings of a sheet 1..n in reading order (0 elsewhere). A drawing is one
    connected shape, or several that stand close together (a group whose members do not touch);
    loose bits (a flying sandal, a drop of sweat) go to the drawing nearest to them. None when it
    cannot be told."""
    lab, count = ndimage.label(ndimage.binary_dilation(solid, iterations=2))
    if count < n:
        return None
    idx = np.arange(1, count + 1)
    sizes = ndimage.sum(solid, lab, index=idx)
    big = [int(i) for i in idx[sizes >= 0.04 * sizes.max()]]
    if len(big) < n:
        return None
    boxes = {i: s for i, s in zip(idx, ndimage.find_objects(lab)) if i in big}
    cy = {i: (boxes[i][0].start + boxes[i][0].stop) / 2 for i in big}
    # rows: split the shapes at the widest gaps between their heights on the sheet
    by_y = sorted(big, key=lambda i: cy[i])
    by_gap = sorted(range(1, len(by_y)), key=lambda j: cy[by_y[j]] - cy[by_y[j - 1]], reverse=True)
    cuts = sorted(by_gap[: rows - 1])
    row_sets = [by_y[a:b] for a, b in zip([0] + cuts, cuts + [len(by_y)])]
    per = -(-n // rows)
    groups: list[list[int]] = []
    for r, members in enumerate(row_sets):
        want = min(per, n - r * per)
        cl = [[i] for i in sorted(members, key=lambda i: boxes[i][1].start)]
        if len(cl) < want:
            return None
        while len(cl) > want:
            # join the two neighbours that stand closest together
            def gap(j):
                left = max(boxes[i][1].stop for i in cl[j])
                right = min(boxes[i][1].start for i in cl[j + 1])
                return right - left

            j = min(range(len(cl) - 1), key=gap)
            cl[j : j + 2] = [cl[j] + cl[j + 1]]
        groups += cl
    owner = np.zeros(lab.shape, dtype=np.int32)
    for g, members in enumerate(groups):
        for i in members:
            owner[lab == i] = g + 1
    rest = (lab > 0) & (owner == 0)
    if rest.any():
        _, (iy, ix) = ndimage.distance_transform_edt(owner == 0, return_indices=True)
        owner[rest] = owner[iy[rest], ix[rest]]
    return owner


def _grid(solid: np.ndarray, n: int, rows: int, per: int) -> np.ndarray:
    """Label the drawings by equal cells, `per` to a row (the rows split at the widest empty bands):
    for a strip whose drawings are groups with wider gaps inside them than between them (spec
    `"cells": "grid"`)."""
    bands, _ = _split(solid.any(axis=1), rows)
    owner = np.zeros(solid.shape, dtype=np.int32)
    w = solid.shape[1]
    for r, (y0, y1) in enumerate(bands):
        for c in range(min(per, n - r * per)):
            x0, x1 = round(c * w / per), round((c + 1) * w / per)
            owner[y0:y1, x0:x1][solid[y0:y1, x0:x1]] = r * per + c + 1
    return owner


def _near(owner: np.ndarray, i: int) -> np.ndarray:
    """The pixels of drawing i with its soft edge (the owner map is of solid pixels, grown)."""
    return ndimage.binary_dilation(owner == i, iterations=2) & ((owner == i) | (owner == 0))


def cut(key: str, e: dict) -> str:
    if e["kind"] == "join":
        return strips.join(key, e)
    if e["kind"] == "cutout":
        return strips.cutout(key, e)
    if e["kind"] == "changed":
        return strips.changed(key, e)
    raw = RAW / f"{key}.png"
    if not raw.exists():
        return "nothing to cut"
    kind = e["kind"]
    out = out_path(key, e)
    out.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(raw)
    if kind == "sheet":
        im.convert("RGB").save(out)
        return f"-> {out.relative_to(ROOT)}"
    if kind in ("plate", "picture", "key"):
        im.convert("RGB").save(out, quality=93, subsampling=0)
        return f"-> {out.relative_to(ROOT)} {im.size[0]}x{im.size[1]}"
    n, rows = int(e.get("n", 1)), rows_of(e)
    per = -(-n // rows)
    if e.get("key") == "none":
        # a painting used whole (or in equal parts) as scenery: nothing to key
        rgb = np.asarray(im.convert("RGB"), dtype=np.float32) / 255.0
        A = np.dstack([rgb, np.ones(rgb.shape[:2], dtype=np.float32)])
        hh, ww = rgb.shape[:2]
        cells = [
            (
                round(c * ww / per),
                round(r * hh / rows),
                round((c + 1) * ww / per),
                round((r + 1) * hh / rows),
            )
            for r in range(rows)
            for c in range(per)
        ][:n]
        ok = True
    else:
        A = key_out(im, e.get("key", "magenta"))
        solid = A[..., 3] > 0.3
        owner = _grid(solid, n, rows, per) if e.get("cells") == "grid" else _bodies(solid, n, rows)
        if owner is not None:
            cells = []
            for i in range(n):
                ys, xs = np.nonzero(owner == i + 1)
                cells.append((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
            # each drawing keeps only its own pixels: a neighbour's hand may reach into its
            # rectangle
            A = A.copy()
            ok = True
        else:
            bands, ok = _split(solid.any(axis=1), rows)
            cells = []
            for r, (y0, y1) in enumerate(bands):
                want = min(per, n - r * per)
                cols, ok2 = _split(solid[y0:y1].any(axis=0), want)
                ok = ok and ok2
                cells += [(x0, y0, x1, y1) for x0, x1 in cols]
            ok = False if e.get("key") != "none" else ok
    alpha = A[..., 3]
    owner = locals().get("owner")
    note = (
        ""
        if ok and len(cells) == n
        else f" WARNING: found {len(cells)} drawings for n={n}, or had to guess"
    )
    mode = e.get("anchor", "centroid")
    nudge = e.get("nudge", {})
    pad = 3
    frames, tiles, stand = [], [], 0.0
    per_row = -(-n // rows)
    for i, (x0, y0, x1, y1) in enumerate(cells):
        mine = alpha if owner is None else np.where(_near(owner, i + 1), alpha, 0.0)
        sub = mine[y0:y1, x0:x1]
        ys = np.flatnonzero((sub > 0.3).any(axis=1))
        xs = np.flatnonzero((sub > 0.3).any(axis=0))
        if not len(ys) or not len(xs):
            continue
        # the ground line of a row of drawings is the lowest solid pixel of that row
        row = cells[(i // per_row) * per_row : (i // per_row + 1) * per_row]
        top, base = y0 + int(ys[0]), max(c[3] for c in row)
        bx0, bx1, by0 = x0 + int(xs[0]), x0 + int(xs[-1]) + 1, top
        by1 = y0 + int(ys[-1]) + 1
        ox, oy = max(0, bx0 - pad), max(0, by0 - pad)
        tile = A[oy : by1 + pad, ox : bx1 + pad].copy()
        tile[..., 3] = mine[oy : by1 + pad, ox : bx1 + pad]
        w = mine[by0:by1, bx0:bx1]
        col = w.sum(axis=0)
        if isinstance(mode, list):  # a fixed mark, picture px: the drawings of a run painted
            ax = float(mode[0])  #    over guides of one size lie as codex painted them (it keeps
            #                        the head where the guide's is, to a pixel)
        elif mode == "bbox":
            ax = (bx0 + bx1) / 2
        elif mode == "feet":
            low = mine[max(by0, by1 - max(4, (by1 - by0) // 9)) : by1, bx0:bx1].sum(axis=0)
            ax = bx0 + float((low * np.arange(len(low))).sum() / max(low.sum(), 1e-6))
        elif mode == "cell":
            ax = (x0 + x1) / 2
        elif mode == "torso":  # the middle of the chest and belly: the body stays still while a
            #                    foot on the ground goes back under it, as drawn (a run's cycle;
            #                    codex does not place its figures exactly on our guide's)
            tall = by1 - by0
            band = mine[max(by0, by1 - int(0.80 * tall)) : by1 - int(0.50 * tall), bx0:bx1]
            c2 = band.sum(axis=0)
            ax = bx0 + float((c2 * np.arange(len(c2))).sum() / max(c2.sum(), 1e-6))
        elif mode == "origin":  # marked at the picture's corner: drawn there, it lies as painted
            ax = 0.0
        else:
            ax = bx0 + float((col * np.arange(len(col))).sum() / max(col.sum(), 1e-6))
        ay = float(mode[1]) if isinstance(mode, list) else 0.0 if mode == "origin" else float(base)
        dx, dy = nudge.get(str(i), (0, 0))
        frames.append(
            {
                "w": tile.shape[1],
                "h": tile.shape[0],
                "ax": round(ax - ox + dx, 1),
                "ay": round(ay - oy + dy, 1),
            }
        )
        tiles.append(tile)
        stand = max(stand, base - top)
    if not tiles:
        return "nothing but background in the picture"
    return strips.atlas(key, e, list(zip(frames, tiles)), stand) + note


def pace(key: str) -> str:
    """How far a walk or run cycle carries the figure, from its feet: each foot on the ground slides
    back under the body from one drawing to the next; summed round the cycle that is the distance of
    one cycle. Printed as 'step', a part of the standing height, for kit/art.ts paceOf()."""
    meta = json.loads((SPRITES / f"{key}.json").read_text())
    atlas = (
        np.asarray(Image.open(SPRITES / f"{key}.png").convert("RGBA"), dtype=np.float32)[..., 3]
        / 255.0
    )
    stand, fs = meta["stand"], meta["frames"]
    feet = []
    for f in fs:
        tile = atlas[f["y"] : f["y"] + f["h"], f["x"] : f["x"] + f["w"]]
        y1 = int(round(f["ay"]))
        low = tile[max(0, y1 - max(5, int(0.04 * stand))) : y1]
        runs = _runs((low > 0.5).any(axis=0)) if low.size else []
        feet.append([((a + b) / 2 - f["ax"]) for a, b in runs if b - a >= 0.03 * stand])
    n = len(fs)
    moves = []
    for i in range(n):
        ds = []
        for c in feet[i]:
            later = [c - c2 for c2 in feet[(i + 1) % n] if 0.0 < c - c2 < 0.5 * stand]
            if later:
                ds.append(min(later))
        if ds:
            moves.append(float(np.median(ds)))
    if len(moves) < n / 2:
        return f"{key}: too few drawings with a foot on the ground to measure ({len(moves)} of {n})"
    cycle = float(np.mean(moves)) * n
    step = cycle / 2 / (stand / meta["tall"])
    return (
        f"{key}: one cycle carries {cycle:.0f} source px, a step of {step:.2f} of the standing "
        f"height (measured on {len(moves)} of {n} drawings): paceOf(h, beats, {step:.2f})"
    )


# ---- looking -------------------------------------------------------------------------------------
def _font(size: int):
    for name in ("/System/Library/Fonts/Menlo.ttc", "/System/Library/Fonts/Helvetica.ttc"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def sheet(keys: list[str], assets: dict, out: Path, width: int = 1800, bg=(96, 104, 112)) -> None:
    rows = []
    font = _font(20)
    for key in keys:
        e = assets.get(key)
        p = out_path(key, e) if e else picture_of(key)
        if p is None or not p.exists():
            print(f"{key}: not made yet")
            continue
        if p.suffix == ".png" and p.with_suffix(".json").exists() and p.parent == SPRITES:
            meta = json.loads(p.with_suffix(".json").read_text())
            atlas = Image.open(p).convert("RGBA")
            fs = meta["frames"]
            cw = max(max(f["ax"], f["w"] - f["ax"]) for f in fs) * 2 + 16
            ch = max(f["ay"] for f in fs) + 40
            cell_w = min(cw, max(60, width / len(fs)))
            s = cell_w / cw
            row = Image.new("RGB", (width, int(ch * s) + 30), bg)
            d = ImageDraw.Draw(row)
            base = int((max(f["ay"] for f in fs) + 8) * s) + 26
            d.line([(0, base), (width, base)], fill=(60, 66, 72), width=1)
            for i, f in enumerate(fs):
                tile = atlas.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))
                tile = tile.resize(
                    (max(1, round(f["w"] * s)), max(1, round(f["h"] * s))), Image.LANCZOS
                )
                cx = int((i + 0.5) * cell_w)
                row.paste(tile, (round(cx - f["ax"] * s), round(base - f["ay"] * s)), tile)
                d.line([(cx, base - 6), (cx, base + 6)], fill=(255, 80, 80), width=1)
                d.text((cx - 6, 2), str(i), fill=(255, 255, 255), font=font)
            d.text(
                (6, row.size[1] - 24),
                f"{key}  stand {meta['stand']:.0f}px  x{s:.2f}",
                fill=(230, 230, 230),
                font=font,
            )
        else:
            im = Image.open(p).convert("RGB")
            w = min(width, 1100)
            row = Image.new("RGB", (width, round(im.size[1] * w / im.size[0]) + 28), bg)
            row.paste(im.resize((w, round(im.size[1] * w / im.size[0])), Image.LANCZOS), (0, 0))
            ImageDraw.Draw(row).text((6, row.size[1] - 24), key, fill=(230, 230, 230), font=font)
        rows.append(row)
    if not rows:
        return
    page = Image.new(
        "RGB", (width, sum(r.size[1] for r in rows) + 6 * (len(rows) - 1)), (40, 44, 48)
    )
    y = 0
    for r in rows:
        page.paste(r, (0, y))
        y += r.size[1] + 6
    out.parent.mkdir(parents=True, exist_ok=True)
    page.save(out, quality=88)
    print(out)


def grid(key: str, assets: dict, out: Path, step: int = 100) -> None:
    p = picture_of(key) if key not in assets else out_path(key, assets[key])
    im = Image.open(p).convert("RGB")
    w = 1920
    h = round(im.size[1] * w / im.size[0])
    im = im.resize((w, h), Image.LANCZOS)
    d = ImageDraw.Draw(im, "RGBA")
    font = _font(18)
    for x in range(0, w, step):
        d.line([(x, 0), (x, h)], fill=(255, 255, 255, 110 if x % 500 else 200), width=1)
        d.text((x + 3, 2), str(x), fill=(255, 255, 0, 255), font=font)
    for y in range(0, h, step):
        d.line([(0, y), (w, y)], fill=(255, 255, 255, 110 if y % 500 else 200), width=1)
        d.text((3, y + 2), str(y), fill=(255, 255, 0, 255), font=font)
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, quality=85)
    print(f"{out}  (the plate drawn 1920 wide is {w}x{h}; grid every {step} px)")


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("cmd", choices=["gen", "fix", "cut", "sheet", "grid", "ls", "prompt", "pace"])
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("-j", type=int, default=2)
    ap.add_argument("--out")
    ap.add_argument("--ref")
    ap.add_argument("--width", type=int, default=1800)
    a = ap.parse_args()
    cast, assets = load()
    if a.cmd == "ls":
        pre = a.ids[0] if a.ids else ""
        for k, e in assets.items():
            if k.startswith(pre):
                have_raw = (RAW / f"{k}.png").exists()
                state = "made" if out_path(k, e).exists() else "raw" if have_raw else "-"
                print(f"{k:28s} {e['kind']:8s} {state:5s} {e['_file']}")
        return
    unknown = [k for k in a.ids if k not in assets and a.cmd not in ("sheet", "grid")]
    if a.cmd == "fix":
        unknown = [a.ids[0]] if a.ids and a.ids[0] not in assets else []
    if unknown:
        raise SystemExit(f"not in bx/art/spec: {', '.join(unknown)}")
    if a.cmd == "prompt":
        for k in a.ids:
            files, prompt = compose(k, assets[k], cast, assets)
            print(f"--- {k}\n{[str(f.relative_to(ROOT)) for f in files]}\n{prompt}\n")
    elif a.cmd == "gen":
        todo = list(dict.fromkeys(a.ids))
        while todo:
            # a picture waits for the pictures it refers to, when they are being made in this call
            def needs(k):
                e = assets[k]
                refs = [cast[w]["sheet"] for w in e.get("who", [])]
                refs += [r if isinstance(r, str) else r["id"] for r in e.get("refs", [])]
                refs += [e[w] for w in ("edit", "from", "plate") if e.get(w)]
                refs += [c[0] for c in e.get("keys", []) if c]
                refs += [p if isinstance(p, str) else p["id"] for p in e.get("of", [])]
                return [r for r in refs if r in todo and r != k]

            wave = [k for k in todo if not needs(k)] or todo[:1]
            with ThreadPoolExecutor(max(1, a.j)) as pool:
                for line in pool.map(lambda k: generate(k, cast, assets, a.force), wave):
                    print(line, flush=True)
            todo = [k for k in todo if k not in wave]
    elif a.cmd == "fix":
        if len(a.ids) != 2:
            raise SystemExit('fix takes an id and one sentence: fix ID "what to change"')
        print(fix(a.ids[0], a.ids[1], cast, assets, a.ref))
    elif a.cmd == "cut":
        for k in a.ids:
            print(f"{k}: {cut(k, assets[k])}")
    elif a.cmd == "pace":
        for k in a.ids:
            print(pace(k))
    elif a.cmd == "sheet":
        sheet(a.ids, assets, Path(a.out or HERE / "_review" / "sheet.jpg"), a.width)
    elif a.cmd == "grid":
        grid(a.ids[0], assets, Path(a.out or HERE / "_review" / f"grid_{a.ids[0]}.jpg"))


if __name__ == "__main__":
    sys.exit(main())
