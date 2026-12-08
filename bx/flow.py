"""Shots as moving pictures: Google Flow (Omni 1.2 Flash) animates a shot from its first key frame
to its last, and the take that is picked is upscaled to 1080p and conformed to the film's 30 frames
a second.

    python -m bx.flow gen ID [ID ...] [--takes 1]     # ask Flow for takes, one at a time
    python -m bx.flow gen --missing [PREFIX]          # every shot with no take yet, in film order
    python -m bx.flow sheet ID [--take N]             # look: two pictures a second of each take
    python -m bx.flow seq ID TAKE --at S [--n 16] [--crop W:H:X:Y]   # consecutive pictures
    python -m bx.flow draft [PREFIX]                  # newest takes into the film as they are
    python -m bx.flow board [PREFIX]                  # look: six pictures of every clip in the film
    python -m bx.flow check [PREFIX]                  # jumps, held drawings and stale chains
    python -m bx.flow pick ID TAKE [--in S] [--hold]  # Flow's 4K of it -> art/clips/ID/ at 1080p
    python -m bx.flow final [PREFIX]                  # ... for every draft in the film, in order
    python -m bx.flow ls [PREFIX]                     # shots, takes, picks, credits spent
    python -m bx.flow prompt ID                       # what would be sent

A shot is written in bx/art/shots/*.json (ids unique over all files):

    {"shots": {"vil_j": {"t0": 50.97, "t1": 54.19, "tail": 0.8,
                         "first": "vil_j_a", "last": "vil_j_b",
                         "camera": "The camera is locked off and does not move.",
                         "say": "The coach drives away down the road ... [<52.5>s] He stops ..."}}}

first and last are art assets (bx/art.py, kind "key"): finished 16:9 pictures of the film. last is
for a camera that does not move (it is the first frame edited); when the camera travels it is left
out and the take grows from the first frame and the words, because between two paintings that do
not match the model makes the ground jump. first may be "@ID": the picture the clip ID shows at
its end, taken from its take in the film, so that a chain of clips is one unbroken movement.
"sky" is the outline (film px) of where the sky can be seen past what stands still: pick then
writes a mask of the open sky beside each picture (the outline less whatever is not sky-coloured:
arms, heads, branches), through which the film draws fireworks (inSky).
"in" is a run-up: seconds of take before the clip's first picture (pick starts there unless --in
says otherwise), so that an action which must fall on the music can be slid onto its beat.
tail (0.5) is how many seconds past t1 the clip must still run, for the dissolve or wipe into the
next shot. In "say", <T> is a time of the recording and becomes the take's own second. "res" (1920)
is the width the clip is kept at: 2208 for a shot that code pushes in on (clipCam), so that it
stays sharp.

Flow draws 24 pictures a second and the film shows 30: every picture of a take is shown once, so a
take runs a quarter faster in the film than it was made, and a shot of S seconds needs 1.25 S
seconds of take. With a last frame a take is at most 10 seconds (8 of film), without one 15: a
longer shot is two shots that share a key frame (the last of one is the first of the next).

Flow is driven through gflow-cli on the owner's own signed-in session (PRODUCTION.md, Flow): one
request at a time, a pause between requests, a credit cap on each, and it stops at the first
refusal instead of trying again. Takes are kept in bx/art/raw/takes/ (not in git); a pick writes
bx/art/clips/ID/0000.jpg ... and bx/art/clips/ID.json, which the film draws with clip().
"""
from __future__ import annotations

import argparse
import fcntl
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

from bx.art import load, picture_of
from bx.where import ART, HERE, RAW, ROOT, out_path

SHOTS = ART / "shots"
TAKES = RAW / "takes"
CLIPS = ART / "clips"
GFLOW = os.environ.get("GFLOW", str(Path.home() / ".local/share/gflow-venv/bin/gf"))
MODEL = "omni-1.2-flash"
FPS_FILM, FPS_TAKE = 30, 24
PACE = FPS_FILM / FPS_TAKE       # seconds of take for a second of film
CREDITS_PER_S = 3                # Omni 1.2 Flash at 720p
LOST = 2                         # pictures Flow's 1080p file is shorter than the take
# seconds between two requests to Flow. Its bot check counts cadence over hours: on 2026-12-02 it
# refused one request after ninety a few seconds apart, and again after five at three minutes
# apart 45 minutes later. FLOW_PAUSE="lo,hi" overrides.
PAUSE = tuple(float(x) for x in os.environ.get("FLOW_PAUSE", "480,720").split(","))
RIFE = HERE / "_tools" / "rife" / "rife-ncnn-vulkan-20221029-macos"   # README.md, Setting up
LOOK = (
    "Hand-drawn 2D animation: flat cel-shaded characters with thin dark-brown outlines on a soft "
    "gouache-painted background. Keep exactly this style and these character designs in every "
    "frame; no 3D look, no photorealism. One continuous shot, no cuts.")
MOTION = (
    "Full, fluid animation ON ONES: every one of the 24 frames a second is a new drawing, an "
    "in-between of the one before and the one after. No held frames, no limited animation on twos "
    "or threes, no stepped or stuttering movement: everything that moves, moves a little in every "
    "single frame. Natural motion with weight: feet stay planted on the ground, arms swing "
    "opposite to the legs, hair and cloth follow the movement. Whoever stands or sits stays on "
    "the spot: feet and seat do not shift, limbs do not change shape. Vehicles stay on their "
    "road; everything keeps its size for its distance; the background stays exactly as painted. "
    "Nothing falls or drifts through the air. No text, no captions, no subtitles. No dialogue, no "
    "music, only quiet natural ambience.")


def shots() -> dict:
    out: dict = {}
    for f in sorted(SHOTS.glob("*.json")):
        for k, v in json.loads(f.read_text()).get("shots", {}).items():
            if k in out:
                raise SystemExit(f"{f.name}: shot id {k} is already defined in {out[k]['_file']}")
            out[k] = {**v, "_file": f.name}
    return out


def take_seconds(s: dict) -> int:
    """Whole seconds of take a shot needs: its length and tail at the take's pace, and the two
    pictures the 1080p file loses."""
    if "duration" in s:
        return int(s["duration"])
    need = (s["t1"] - s["t0"] + s.get("tail", 0.5)) * PACE + (LOST + 1) / FPS_TAKE + s.get("in", 0)
    top = 10 if s.get("last") else 15
    secs = max(3, math.ceil(need - 1e-6))
    if secs > top:
        raise SystemExit(f"this shot needs {secs} s of take and Flow gives at most {top}: make it "
                         "two shots that share a key frame")
    return secs


def on_take_clock(text: str, s: dict) -> str:
    def sub(m):
        at = max(0.0, (float(m.group(1)) - s["t0"]) * PACE + s.get("in", 0))
        return f"{at:.1f}".rstrip("0").rstrip(".")
    return re.sub(r"<(\d+(?:\.\d+)?)>", sub, text)


def image_of(asset: str, assets: dict) -> Path:
    p = picture_of(asset)
    if p is None and asset in assets:
        p = out_path(asset, assets[asset])
    if p is None or not p.exists():
        raise FileNotFoundError(f"the picture {asset} does not exist yet (python -m bx.art gen)")
    return p


def prompt_of(s: dict) -> str:
    camera = s.get("camera", "The camera is locked off and does not move.")
    return " ".join([LOOK, camera, on_take_clock(s["say"], s).strip(), MOTION])


def project() -> str:
    f = RAW / "flow_project"
    pid = os.environ.get("FLOW_PROJECT") or (f.read_text().strip() if f.exists() else "")
    if not pid:
        raise SystemExit(f"no Flow project: put its id into {f.relative_to(ROOT)} "
                         "(gf project list)")
    return pid


# ---- Flow, one request at a time -----------------------------------------------------------------
def _gflow(args: list[str], timeout: int = 1800) -> tuple[int, dict, str]:
    """Run gflow under the queue's lock. Returns its exit code, its JSON answer and its output."""
    TAKES.mkdir(parents=True, exist_ok=True)
    with (TAKES / ".lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        r = subprocess.run([GFLOW, *args], stdin=subprocess.DEVNULL, capture_output=True, text=True,
                           timeout=timeout)
        # never one request on the heels of another: Flow's bot check refused one after ninety
        # requests a few seconds apart (2026-12-02)
        time.sleep(random.uniform(*PAUSE))
    out = r.stdout
    at = out.rfind('{\n  "status"')
    try:
        answer = json.loads(out[at:]) if at >= 0 else {}
    except ValueError:
        answer = {}
    return r.returncode, answer, out[-3000:] + r.stderr[-1000:]


def _takes(key: str) -> dict[int, Path]:
    """The takes of a shot as Flow made them (not their upscaled copies): number -> file."""
    out = {}
    for p in TAKES.glob(f"{key}.t*.mp4"):
        m = re.fullmatch(re.escape(key) + r"\.t(\d+)\.mp4", p.name)
        if m:
            out[int(m.group(1))] = p
    return dict(sorted(out.items()))


def _next_take(key: str) -> int:
    return max(_takes(key), default=0) + 1


def generate(key: str, s: dict, assets: dict) -> tuple[bool, str]:
    """One take of a shot. False when Flow refused in a way that must stop the queue."""
    chain = None
    try:
        if s["first"].startswith("@"):
            first, chain = join_picture(s["first"][1:])
        else:
            first = image_of(s["first"], assets)
        last = image_of(s["last"], assets) if s.get("last") else None
        secs = take_seconds(s)
    except (FileNotFoundError, SystemExit) as e:
        return True, f"{key}: {e}"
    n = _next_take(key)
    out = TAKES / f"{key}.t{n}.mp4"
    prompt = prompt_of(s)
    cap = secs * CREDITS_PER_S + 3
    args = ["video", "i2v", "--initial-frame", str(first)]
    if last:
        args += ["--end-frame", str(last)]
    args += ["--aspect", "16:9", "--model", MODEL, "--duration", str(secs), "--resolution", "720p",
             "--count", "1", "--max-credits", str(cap), "--project", project(), "--out-file",
             str(out), "--json", prompt]
    t0 = time.time()
    code, answer, tail = _gflow(args)
    if code == 15 and not out.exists():   # gflow's own browser died before the request: once more
        code, answer, tail = _gflow(args)
    if code != 0 or not out.exists():
        err = answer.get("error", {})
        why = f"{err.get('title', '')}: {err.get('detail', '')}".strip(": ") or tail[-400:]
        hint = err.get("remediation_hint", "")
        # a refusal by Flow's guard or by quota is not to be tried again: the queue stops
        stop = code in (10, 21, 22) or "UNUSUAL_ACTIVITY" in tail
        return not stop, f"{key} take {n}: Flow said no (exit {code}): {why} {hint}"[:700]
    rec = {"media_id": answer.get("media_id"), "credits": answer.get("quoted_credits"),
           "seconds": secs, "prompt": prompt, "first": s["first"], "last": s.get("last"),
           "chain": chain, "secs": round(time.time() - t0)}
    (TAKES / f"{key}.t{n}.json").write_text(json.dumps(rec, indent=1))
    with (TAKES / "_credits.jsonl").open("a") as f:
        f.write(json.dumps({"shot": key, "take": n, "credits": rec["credits"] or 0}) + "\n")
    return True, (f"{key} take {n}: {secs} s of take in {rec['secs']} s, {rec['credits']} credits "
                  f"-> {out.name}")


def spent() -> int:
    f = TAKES / "_credits.jsonl"
    if not f.exists():
        return 0
    return sum(json.loads(x).get("credits", 0) for x in f.read_text().splitlines() if x.strip())


# ---- looking, and putting a take into the film ---------------------------------------------------
def _probe(p: Path) -> tuple[int, float]:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets",
                        "-show_entries", "stream=nb_read_packets,r_frame_rate", "-of", "csv=p=0",
                        str(p)], capture_output=True, text=True)
    rate, n = r.stdout.strip().split(",")[:2]
    a, b = rate.split("/")
    return int(n), float(a) / float(b)


def _ffmpeg(args: list[str]) -> None:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"ffmpeg: {r.stderr[-400:]}")


def _gray(p: Path, w: int = 480, h: int = 270) -> np.ndarray:
    """Every picture of a film file, small and grey."""
    raw = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(p), "-vf",
                          f"scale={w}:{h}", "-fps_mode", "passthrough", "-f", "rawvideo",
                          "-pix_fmt", "gray", "-"], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.uint8).reshape(-1, h, w).astype(np.float32)


def _moves(fr: np.ndarray, block: int = 30) -> np.ndarray:
    """How much moves from each picture to the next: the mean change of the tenth of the picture
    that changes most (a figure's movement is not drowned by a still background)."""
    d = np.abs(np.diff(fr, axis=0))
    n, h, w = d.shape
    d = d.reshape(n, h // block, block, w // block, block).mean(axis=(2, 4)).reshape(n, -1)
    return np.sort(d, axis=1)[:, -max(1, d.shape[1] // 10):].mean(axis=1)


def held_runs(mv: np.ndarray, big: float = 2.0, ratio: float = 0.3,
              longest: int = 2) -> list[tuple[int, int]]:
    """Drawings held for two or three pictures in the middle of a movement (the model animating on
    twos or threes): (a, n) says picture a is followed by n copies of itself and then by a new
    drawing. A real pause (a longer hold, or stillness before a movement) is not one."""
    runs, i = [], 0
    while i < len(mv):
        if i >= 1 and mv[i - 1] > big:           # picture i is a new drawing
            j = i
            while j < len(mv) and mv[j] < ratio * mv[i - 1]:
                j += 1
            n = j - i
            if 1 <= n <= longest and j < len(mv) and mv[j] > max(big, mv[i:j].max() / ratio):
                runs.append((i, n))
                i = j
                continue
        i += 1
    return runs


def unhold(frames: list[Path], mv: np.ndarray) -> int:
    """Held drawings become in-betweens: each copy is replaced by RIFE's picture at its own time
    between the drawing before and the drawing after. Returns how many were made."""
    made = 0
    for a, n in held_runs(mv):
        for k in range(1, n + 1):
            r = subprocess.run([str(RIFE / "rife-ncnn-vulkan"), "-0", str(frames[a]), "-1",
                                str(frames[a + n + 1]), "-o", str(frames[a + k]), "-s",
                                f"{k / (n + 1):.4f}", "-m", str(RIFE / "rife-v4.6")],
                               capture_output=True, text=True)
            if r.returncode != 0:
                raise SystemExit(f"rife: {r.stderr[-300:]}")
            made += 1
    return made


def sky_mask(rgb: np.ndarray, inside: np.ndarray, tol: float) -> np.ndarray:
    """The open sky of a picture, 0..1: inside the shot's sky outline, what has the sky's colour
    at that height (the median of its row). The outline follows what stands still (roofs, walls);
    the colour leaves out what moves in front of the sky (arms thrown up, a head) and what is too
    fine to outline (bare branches)."""
    from scipy import ndimage

    sky = np.zeros(inside.shape, bool)
    for y in np.flatnonzero(inside.any(axis=1)):
        row = inside[y]
        ref = np.median(rgb[y][row], axis=0)
        sky[y] = row & (np.abs(rgb[y] - ref).max(axis=1) < tol)
    sky = ndimage.binary_erosion(sky, iterations=1)   # off the outlines of what stands in front
    return np.clip(ndimage.gaussian_filter(sky.astype(np.float32), 0.8), 0.0, 1.0)


def write_sky(pngs: list[Path], d: Path, outline: list, tol: float) -> None:
    """NNNN.sky.png beside each picture of a clip: white, opaque where the sky is open (half size).
    The film draws fireworks through it, so that they burst behind whatever is in front."""
    from PIL import Image, ImageDraw

    inside = None
    for p in pngs:
        im = Image.open(p).convert("RGB")
        small = im.resize((im.width // 2, im.height // 2), Image.BILINEAR)
        if inside is None:
            poly = Image.new("L", small.size, 0)
            k = small.width / 1920
            ImageDraw.Draw(poly).polygon([(x * k, y * k) for x, y in outline], fill=255)
            inside = np.asarray(poly) > 0
        a = sky_mask(np.asarray(small, dtype=np.float32) / 255, inside, tol)
        out = np.full(a.shape + (4,), 255, np.uint8)
        out[..., 3] = (a * 255).astype(np.uint8)
        Image.fromarray(out, "RGBA").save(d / f"{p.stem}.sky.png")


def jumps(fr: np.ndarray) -> list[tuple[int, str]]:
    """Pictures where a take breaks: the camera's travel changes at a stroke (the ground jumping
    toward a last frame that does not match), or the picture changes far more than it has been
    changing (a dissolve or a cut inside the take). (picture, what)."""
    h, w = fr.shape[1:]

    def shift(a: np.ndarray, b: np.ndarray) -> tuple[int, int]:
        r = np.fft.rfft2(a - a.mean()) * np.conj(np.fft.rfft2(b - b.mean()))
        c = np.fft.irfft2(r / (np.abs(r) + 1e-9), s=a.shape)
        y, x = np.unravel_index(int(c.argmax()), c.shape)
        return (y - h if y > h // 2 else y), (x - w if x > w // 2 else x)

    def rest(a: np.ndarray, b: np.ndarray, dy: int, dx: int) -> float:
        hh, ww = h - abs(dy), w - abs(dx)
        a = a[max(0, dy):max(0, dy) + hh, max(0, dx):max(0, dx) + ww]
        b = b[max(0, -dy):max(0, -dy) + hh, max(0, -dx):max(0, -dx) + ww]
        return float(np.abs(a - b).mean())

    v = np.array([shift(fr[i], fr[i + 1]) for i in range(len(fr) - 1)])
    r = np.array([rest(fr[i], fr[i + 1], *v[i]) for i in range(len(fr) - 1)])
    out = []
    for i in range(6, len(r)):
        was = np.median(v[i - 6:i], axis=0)
        usual = float(np.percentile(r[max(0, i - 12):i], 80))
        turn = float(np.abs(v[i] - was).max())
        if turn > 6:
            out.append((i + 1, f"the camera's travel changes by {turn * 1920 / w:.0f} px"))
        elif r[i] > 2.5 * usual + 1.2:
            out.append((i + 1, f"the picture changes {r[i]:.1f} levels where {usual:.1f} is usual"))
    return out


def join_picture(prev: str) -> tuple[Path, dict]:
    """The picture the clip prev shows at its t1, where the next clip of a chain takes over: from
    its take in the film (its newest take is put in as a draft if none is), at the take's size."""
    s = shots()[prev]
    if not picked(prev):
        if not _takes(prev):
            raise FileNotFoundError(f"the clip {prev} it starts from has no take yet")
        print(pick(prev, s, max(_takes(prev)), s.get("in", 0.0), True, "720p"), flush=True)
    m = picked(prev)
    src = TAKES / f"{prev}.t{m['take']}.mp4"
    k = min(_probe(src)[0] - 1, m.get("in", 0) + round((s["t1"] - s["t0"]) * FPS_FILM))
    out = TAKES / "_join" / f"{prev}.t{m['take']}.{k}.png"
    out.parent.mkdir(exist_ok=True)
    if not out.exists():
        _ffmpeg(["-i", str(src), "-vf", f"select='eq(n\\,{k})'", "-frames:v", "1", str(out)])
    return out, {"clip": prev, "take": m["take"], "frame": k}


def check(pre: str, all_shots: dict) -> None:
    """What a viewer would notice in the takes that are in the film (or the newest, where none
    is): jumps, drawings held in mid-movement, and chains whose first frame is out of date."""
    for k, s in sorted(all_shots.items(), key=lambda kv: kv[1]["t0"]):
        takes = _takes(k)
        if not k.startswith(pre) or not takes:
            continue
        m = picked(k)
        n = m.get("take", max(takes))
        fr = _gray(takes[n])
        notes = [f"picture {i} ({s['t0'] + (i - m.get('in', 0)) / FPS_FILM:.2f} s): {what}"
                 for i, what in jumps(fr)]
        runs = held_runs(_moves(fr))
        if runs and not m.get("inbetweens"):
            notes.append(f"{sum(c for _, c in runs)} held drawings in mid-movement")
        rec = json.loads((TAKES / f"{k}.t{n}.json").read_text())
        if s["first"].startswith("@"):
            prev, c = picked(s["first"][1:]), rec.get("chain") or {}
            if prev.get("take") != c.get("take"):
                notes.append(f"STALE: made from take {c.get('take')} of {c.get('clip')}, the film "
                             f"has take {prev.get('take')}")
        if rec.get("first") != s["first"] or rec.get("last") != s.get("last"):
            notes.append("STALE: its key frames have changed since this take")
        print(f"{k} take {n}: " + ("; ".join(notes) if notes else "clean"), flush=True)


def sheet(key: str, take: int | None, out: Path) -> None:
    takes = [p for n, p in _takes(key).items() if take in (None, n)]
    if not takes:
        print(f"{key}: no takes")
    for p in takes:
        n, fps = _probe(p)
        cols = max(1, min(8, math.ceil(n / fps * 2)))
        tile = f"{cols}x{math.ceil(n / fps * 2 / cols)}"
        row = out.with_name(f"{out.stem}.{p.stem.split('.')[-1]}.jpg")
        _ffmpeg(["-i", str(p), "-vf", f"fps=2,scale=400:-1,tile={tile}:padding=2", "-frames:v", "1",
                 "-q:v", "4", str(row)])
        print(f"{row}  ({p.name}: {n} pictures = {n / FPS_FILM:.2f} s of film; two a second of "
              "take, reading order)")


def seq(key: str, take: int, at: float, n: int, crop: str | None, out: Path) -> None:
    tile = f"{min(n, 8)}x{math.ceil(n / 8)}"
    vf = (f"crop={crop}," if crop else "") + f"scale=300:-1,tile={tile}:padding=2"
    _ffmpeg(["-ss", f"{at:.3f}", "-i", str(TAKES / f"{key}.t{take}.mp4"), "-frames:v", str(n),
             "-vf", vf, "-frames:v", "1", "-q:v", "4", str(out)])
    print(f"{out}  ({n} consecutive pictures of take {take} from its second {at})")


def pick(key: str, s: dict, take: int, start: float, hold: bool, scale: str = "4k") -> str:
    """A take into the film: Flow's own 4K of it brought down to 1080p (crisper by far than its
    1080p; 50 credits), one picture for each frame of the film. scale "1080p" costs nothing;
    "720p" is the take as it is, enlarged here, for drafts (no request to Flow)."""
    rec_f = TAKES / f"{key}.t{take}.json"
    if not rec_f.exists():
        return f"{key}: take {take} is not on record"
    rec = json.loads(rec_f.read_text())
    big = TAKES / (f"{key}.t{take}.mp4" if scale == "720p" else f"{key}.t{take}.{scale}.mp4")
    if not big.exists():
        tmp = TAKES / "_up"
        shutil.rmtree(tmp, ignore_errors=True)
        code, answer, tail = _gflow(["video", "upscale", rec["media_id"], "--scale", scale,
                                     "--out", str(tmp), "-o", "json"])
        got = Path(answer["path"]) if answer.get("path") else None
        if code in (10, 21, 22) or "UNUSUAL_ACTIVITY" in tail:
            raise SystemExit(f"{key}: Flow refused ({tail[-200:]}); the queue stops here: see "
                             "PRODUCTION.md, Flow")
        if code != 0 or got is None or not got.exists():
            return f"{key} take {take}: the {scale} did not come (exit {code}): {tail[-300:]}"
        shutil.move(str(got), str(big))
        shutil.rmtree(tmp, ignore_errors=True)
        if scale == "4k":
            with (TAKES / "_credits.jsonl").open("a") as f:
                f.write(json.dumps({"shot": key, "take": take, "credits": 50, "for": "4k"}) + "\n")
    have, fps = _probe(big)
    first = round(start * fps)
    want = round((s["t1"] - s["t0"] + s.get("tail", 0.5)) * FPS_FILM)
    need = round((s["t1"] - s["t0"]) * FPS_FILM)
    n = min(want, have - first)
    if n < need and not hold:
        return (f"{key}: take {take} has {have - first} pictures from its second {start} and the "
                f"shot needs {need}: start earlier, ask for a longer take, or --hold its last")
    d, work = CLIPS / key, CLIPS / f"_{key}"
    for x in (d, work):
        shutil.rmtree(x, ignore_errors=True)
        x.mkdir(parents=True)
    wide = int(s.get("res", 1920))   # wider than the frame for a shot that code pushes in on
    # every picture of the take once, in order: no resampling in time (ffmpeg would drop one in
    # five to keep the take's own rate)
    _ffmpeg(["-i", str(big), "-vf",
             f"select='gte(n\\,{first})',scale={wide}:{wide * 9 // 16}:flags=lanczos",
             "-fps_mode", "passthrough", "-frames:v", str(n), "-start_number", "0",
             str(work / "%04d.png")])
    pngs = sorted(work.glob("*.png"))
    if len(pngs) != n:
        raise SystemExit(f"{key}: {len(pngs)} pictures came out, {n} were asked for")
    made = unhold(pngs, _moves(_gray(big)[first:first + n])) if RIFE.exists() else 0
    if s.get("sky"):
        write_sky(pngs, d, s["sky"], float(s.get("sky_tol", 0.09)))
    _ffmpeg(["-start_number", "0", "-i", str(work / "%04d.png"), "-fps_mode", "passthrough",
             "-q:v", "2", "-start_number", "0", str(d / "%04d.jpg")])
    if len(list(d.glob("*.jpg"))) != n:
        raise SystemExit(f"{key}: the pictures did not all reach {d}")
    shutil.rmtree(work)
    got_n = n
    meta = {"id": key, "n": got_n, "t0": s["t0"], "t1": s["t1"], "ext": "jpg", "take": take,
            "from": scale, "in": first, "inbetweens": made, "sky": bool(s.get("sky"))}
    (CLIPS / f"{key}.json").write_text(json.dumps(meta))
    short = "" if got_n >= want else f"; {want - got_n} short of its tail (the last is held)"
    return (f"{key}: take {take} ({scale}) -> {got_n} frames, {made} of them in-betweens for held "
            f"drawings, in {d.relative_to(ROOT)} (the shot is {need}{short})")


def picked(key: str) -> dict:
    m = CLIPS / f"{key}.json"
    return json.loads(m.read_text()) if m.exists() else {}


def draft(pre: str, all_shots: dict) -> None:
    """The newest take of every shot into the film as it is, unless that take is in already."""
    for k, s in sorted(all_shots.items(), key=lambda kv: kv[1]["t0"]):
        takes = _takes(k)
        if k.startswith(pre) and takes and picked(k).get("take") != max(takes):
            print(pick(k, s, max(takes), s.get("in", 0.0), True, "720p"), flush=True)


def final(pre: str, all_shots: dict) -> None:
    """Flow's 4K for every take that is in the film as a draft, in film order (50 credits each)."""
    for k, s in sorted(all_shots.items(), key=lambda kv: kv[1]["t0"]):
        m = picked(k)
        if k.startswith(pre) and m and m.get("from") != "4k":
            print(pick(k, s, m["take"], m.get("in", 0) / FPS_TAKE, True, "4k"), flush=True)


def board(pre: str, all_shots: dict, out: Path, rows: int = 6) -> None:
    """Pages of what is in the film: for each clip six pictures from its first frame to the frame
    at the shot's end (the tail is not shown), with its id."""
    from PIL import Image, ImageDraw

    keys = [k for k, s in sorted(all_shots.items(), key=lambda kv: kv[1]["t0"])
            if k.startswith(pre) and picked(k)]
    w, h, bar = 320, 180, 14
    for page in range(math.ceil(len(keys) / rows)):
        part = keys[page * rows:(page + 1) * rows]
        sheet_ = Image.new("RGB", (6 * w, len(part) * (h + bar)), (0, 0, 0))
        pen = ImageDraw.Draw(sheet_)
        for r, k in enumerate(part):
            m, s = picked(k), all_shots[k]
            last = min(m["n"], round((s["t1"] - s["t0"]) * FPS_FILM)) - 1
            for c in range(6):
                f = CLIPS / k / f"{round(c * last / 5):04d}.jpg"
                small = Image.open(f).convert("RGB").resize((w, h))
                sheet_.paste(small, (c * w, r * (h + bar) + bar))
            pen.text((4, r * (h + bar) + 1), f"{k}   {s['t0']:.2f} to {s['t1']:.2f}   take "
                     f"{m.get('take')} ({m.get('from')})   {m['n']} frames", fill=(255, 255, 255))
        f = out.with_name(f"{out.stem}_{page + 1:02d}.jpg")
        sheet_.save(f, quality=85)
        print(f"{f}  ({' '.join(part)})")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["gen", "sheet", "seq", "pick", "draft", "final", "board",
                                    "check", "ls", "prompt"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--takes", type=int, default=1)
    ap.add_argument("--missing", action="store_true")
    ap.add_argument("--take", type=int)
    ap.add_argument("--at", type=float, default=0.0)
    ap.add_argument("--in", dest="start", type=float)
    ap.add_argument("--hold", action="store_true")
    ap.add_argument("--scale", default="4k", choices=["4k", "1080p", "720p"])
    ap.add_argument("--n", type=int, default=16)
    ap.add_argument("--crop")
    ap.add_argument("--out")
    a = ap.parse_args()
    all_shots = shots()
    _, assets = load()
    review = HERE / "_review"
    if a.cmd == "ls":
        pre = a.args[0] if a.args else ""
        for k, s in all_shots.items():
            if k.startswith(pre):
                m = picked(k)
                now = f"take {m.get('take', '?')} ({m.get('from', '?')})" if m else "-"
                print(f"{k:22s} {s['t0']:8.2f} {s['t1']:8.2f}  takes {len(_takes(k))}  in the "
                      f"film: {now}")
        print(f"credits spent through this tool: {spent()}")
        return
    if a.cmd in ("draft", "final", "board", "check"):
        pre = a.args[0] if a.args else ""
        if a.cmd == "draft":
            draft(pre, all_shots)
        elif a.cmd == "final":
            final(pre, all_shots)
        elif a.cmd == "check":
            check(pre, all_shots)
        else:
            board(pre, all_shots, Path(a.out or review / f"board_{pre or 'all'}.jpg"))
        return
    if a.cmd == "gen" and a.missing:
        pre = a.args[0] if a.args else ""
        todo = sorted((k for k in all_shots if k.startswith(pre) and not _takes(k)),
                      key=lambda k: all_shots[k]["t0"])
        print(f"{len(todo)} shots without a take: {' '.join(todo)}", flush=True)
        a.args = todo
        if not todo:
            return
    if not a.args or a.args[0] not in all_shots:
        raise SystemExit(f"not a shot in bx/art/shots: {a.args[:1]}")
    key = a.args[0]
    if a.cmd == "prompt":
        for k in a.args:
            s = all_shots[k]
            print(f"--- {k}: {take_seconds(s)} s of take, first {s['first']}, last "
                  f"{s.get('last')}\n{prompt_of(s)}\n")
    elif a.cmd == "gen":
        for k in a.args:
            if k not in all_shots:
                raise SystemExit(f"not a shot: {k}")
        for k in a.args:
            for _ in range(a.takes):
                go_on, line = generate(k, all_shots[k], assets)
                print(line, flush=True)
                if not go_on:
                    raise SystemExit("the queue stops here: Flow refused; see PRODUCTION.md, Flow")
        print(f"credits spent through this tool: {spent()}")
    elif a.cmd == "sheet":
        sheet(key, a.take, Path(a.out or review / f"take_{key}.jpg"))
    elif a.cmd == "seq":
        take = int(a.args[1])
        out = Path(a.out or review / f"seq_{key}_t{take}_{a.at:.1f}.jpg")
        seq(key, take, a.at, a.n, a.crop, out)
    elif a.cmd == "pick":
        s = all_shots[key]
        start = s.get("in", 0.0) if a.start is None else a.start
        print(pick(key, s, int(a.args[1]), start, a.hold, a.scale))


if __name__ == "__main__":
    sys.exit(main())
