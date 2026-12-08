"""Where a finished render jumps, stutters or stands still, read against what the film means to
do; whether its sound is the recording's, in time; and whether a frame is the same frame
whichever process makes it.

    python -m bo.check output/buchongfeng-mv-v10.mp4 [--t0 S] [--top 40]
    python -m bo.check output/buchongfeng-mv-v10.mp4 --sync
    python -m bo.check output/buchongfeng-mv-v10.mp4 --alive
    python -m bo.check --same 24
    python -m bo.check --edges
    python -m bo.check output/buchongfeng-mv-v12-check.mp4 --approved

The file is decoded small and grey; the step from each frame to the next is measured over the
picture band (its mean, and its worst block of an 8 by 6 grid). A step that stands out from
its neighbours is a jump. The film says which jumps it means: cuts, the cut that comes with a
change of pose, a join (bo/joins.py, a page turned, a canvas laid over another), a flash.
Anything else is listed as unexplained, and is what to look at. Also listed: frames that repeat
the frame before while the picture is moving (a stutter), and stretches of two seconds where
nothing moves.

--sync lays the file's sound against the recording at three places and gives the lag. --alive
measures how much of the picture moves by itself once the camera's own pan and zoom are taken
away (version 8's fault was that nothing did). --same
makes that many frames in two fresh processes and says whether they agree to the last bit (they
must: a frame is a function of its time, and render processes meet in the middle of shots).
--edges says whether any shot's frame looks past the edge of its canvas at any depth.
--approved decodes the whole film beside the clips the owner approved (output/, each over its
own span) and lists the stretches where the two differ by more than an encoder does: each must
be something the owner asked to have changed since (bo/DESIGN.md), or it is a regression (a
shot renamed once repainted a field: a shot's name seeds its brush).
"""

from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys

import numpy as np

from mv.encode import FFMPEG

FPS = 30
SIZE = (320, 180)


def steps(path: str) -> tuple[np.ndarray, np.ndarray]:
    w, h = SIZE
    cmd = [
        FFMPEG,
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        path,
        "-vf",
        f"scale={w}:{h},format=gray",
        "-f",
        "rawvideo",
        "-",
    ]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    mean, worst, last = [0.0], [0.0], None
    top = round(h * 131.5 / 1080) + 1
    while True:
        raw = proc.stdout.read(w * h)
        if len(raw) < w * h:
            break
        f = np.frombuffer(raw, np.uint8).reshape(h, w)[top : h - top].astype(np.float32)
        if last is not None:
            d = np.abs(f - last)
            mean.append(float(d.mean()))
            bh, bw = d.shape[0] // 6, d.shape[1] // 8
            worst.append(float(d[: bh * 6, : bw * 8].reshape(6, bh, 8, bw).mean((1, 3)).max()))
        last = f
    proc.wait()
    return np.array(mean), np.array(worst)


def meant() -> tuple[list, list]:
    """What the film means to do: [(t, what)] for jumps in one frame, [(t0, t1, what)] for spans."""
    from . import film
    from .tableau import beat

    at, spans = [], []
    for k, s in enumerate(film.SHOTS):
        j = film.join_of(s)
        if k:
            if j.kind == "cut":
                at.append((s.t0, f"cut to {s.name}"))
            else:
                spans.append((s.t0 - j.lead - 0.04, s.t0 + j.tail + 0.07, f"{s.name}: {j.kind}"))
        for t, lay in getattr(s, "changes", ()):
            if lay:
                spans.append((t, t + lay + 0.05, f"{s.name}: a state laid in"))
            else:
                at.append((t, f"{s.name}: pose cut"))
        for t in getattr(s, "drawn", ()):  # a drawing of an action laid over the shot changes
            at.append((t, f"{s.name}: a drawing"))
        for p in getattr(s, "panels", ()):
            spans.append((p[3], p[3] + p[4] + 0.05, f"{s.name}: a panel"))
    at += [(t, "winter: his head turns") for t in (59.5, 60.2)]
    at += [(beat(208.64), "the class photograph's flash")]
    spans += [
        (41.9, 46.45, "fireworks"),
        (146.2, 148.6, "out of the tunnel"),
        (140.86, 147.5, "tunnel lamps"),
        (133.9, 135.2, "he leans to the glass: a large figure, a drawing every three frames"),
        (130.2, 131.5, "her hand comes down"),
        (276.6, 279.0, "the hit"),
        (169.75, 171.84, "the telephone buzzes on each beat; his finger turns the call away"),
        (168.30, 169.30, "they win at their game: three large figures, a drawing every 2 frames"),
        (14.05, 14.85, "the leap"),
        (16.38, 16.5, "he slows"),
    ]
    return at, spans


def alive(path: str, every: int = 5) -> None:
    """How much of the picture moves by itself, beyond the camera's own pan and zoom: for pairs
    of neighbouring frames, the way every place moves is found, the one move of the whole frame
    (a shift, a turn, a change of size) is taken away, and what is left is measured. A flat
    picture under a camera leaves nothing; depth, wind, breath and figures leave something."""
    import cv2

    w, h = 480, 270
    cmd = [FFMPEG, "-hide_banner", "-loglevel", "error", "-i", path]
    cmd += ["-vf", f"scale={w}:{h},format=gray", "-f", "rawvideo", "-"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    top = round(h * 131.5 / 1080) + 1
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    gy, gx = np.mgrid[8 : h - 2 * top - 8 : 6, 8 : w - 8 : 6]
    pts = np.stack([gx.ravel(), gy.ravel()], 1).astype(np.float32)
    left, share, last, n = [], [], None, 0
    while True:
        raw = proc.stdout.read(w * h)
        if len(raw) < w * h:
            break
        f = np.frombuffer(raw, np.uint8).reshape(h, w)[top : h - top]
        if n % every == 1 and last is not None:
            if np.abs(f.astype(np.float32) - last).mean() < 9.0:  # not across a cut or a join
                fl = dis.calc(last, f, None)[gy, gx].reshape(-1, 2)
                m, _ok = cv2.estimateAffinePartial2D(pts, pts + fl, method=cv2.LMEDS)
                if m is not None:
                    whole = pts @ m[:, :2].T + m[:, 2] - pts
                    r = np.hypot(*(fl - whole).T)
                    left.append(float(r.mean()))
                    share.append(float((r > 0.2).mean()))
        last = f
        n += 1
    proc.wait()
    left, share = np.array(left), np.array(share)
    print(
        f"{path}: {len(left)} pairs; what moves by itself, px a frame at {w} across: "
        f"median {np.median(left):.3f}, mean {left.mean():.3f}; share of the picture that does: "
        f"median {np.median(share) * 100:.0f} %, in a quarter of the pairs under "
        f"{np.percentile(share, 25) * 100:.0f} %"
    )


def edges() -> None:
    """Whether any tableau's frame looks past the edge of its canvas, at any depth, at any time
    (it would show the canvas's own mirror image there)."""
    from . import film
    from .stage import BAR, H, W
    from .tableau import Tab

    bad = []
    for s in film.SHOTS:
        if not isinstance(s, Tab):
            continue
        sp = s.space(0)
        cw, ch = sp.size
        nears = [float(sp.ap.near.min()), float(sp.ap.near.max())] + [c.near for c in sp.ap.cards]
        worst = 0.0
        for t in np.linspace(s.t0, s.t1 - 0.01, 60):
            eye = s.eye(t)
            for near in nears:
                phi = float(sp.phi(near))
                g = float(sp._gain(phi, eye))
                cx = sp.home[0] + phi * (eye.x - sp.home[0])
                cy = sp.home[1] + phi * (eye.y - sp.home[1])
                hx, hy = sp.wide / 2 / g, sp.wide * (H / 2 - BAR) / W / g
                worst = max(worst, hx - cx, cx + hx - cw, hy - cy, cy + hy - ch)
        if worst > 1.0:
            bad.append(f"{s.name} {worst:.0f} px")
    print(f"{len(bad)} tableaux look past their canvas" + (": " + ", ".join(bad) if bad else ""))


def _sound(path: str, t: float, secs: float = 6.0) -> np.ndarray:
    cmd = [FFMPEG, "-hide_banner", "-loglevel", "error", "-ss", f"{t}", "-t", f"{secs}", "-i", path]
    cmd += ["-vn", "-ac", "1", "-ar", "8000", "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32)


def sync(path: str, t0: float = 0.0) -> None:
    """The lag of the file's sound behind the recording, at three places."""
    from .render import AUDIO

    for t in (20.0, 150.0, 300.0):
        a, b = _sound(path, t - t0), _sound(str(AUDIO), t)
        n = min(len(a), len(b))
        if n < 8000:
            print(f"  t {t:5.0f}: not in the file")
            continue
        a, b = a[:n] - a[:n].mean(), b[:n] - b[:n].mean()
        fa, fb = np.fft.rfft(a, 2 * n), np.fft.rfft(b, 2 * n)
        xc = np.fft.irfft(fa * np.conj(fb))
        k = int(np.argmax(xc))
        lag = (k if k < n else k - 2 * n) / 8000.0
        r = float(xc[k] / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12))
        print(f"  t {t:5.0f}: lag {lag * 1000:+.2f} ms, correlation {r:.3f}")


# the clips the owner approved, each segment's last (output/), and the time of its first frame
APPROVED = (
    ("buchongfeng-seg1b-000-097", 0.0),
    ("buchongfeng-seg2-092-128", 91.9667),
    ("buchongfeng-seg3-121-148", 120.8667),
    ("buchongfeng-seg4g-143-216", 143.0),
    ("buchongfeng-seg5h-212-278", 212.0),
    ("buchongfeng-seg6p-274-337", 274.0),
)


def _small(path: str, t0: float, n: int):
    """n frames of a file from t0, small and grey, one at a time."""
    w, h = 480, 270
    cmd = [FFMPEG, "-hide_banner", "-loglevel", "error", "-ss", f"{t0:.4f}", "-i", path]
    cmd += ["-frames:v", str(n), "-vf", f"scale={w}:{h},format=gray", "-f", "rawvideo", "-"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    while True:
        buf = proc.stdout.read(w * h)
        if len(buf) < w * h:
            break
        yield np.frombuffer(buf, np.uint8).reshape(h, w).astype(np.float32)
    proc.stdout.close()
    proc.wait()


def approved(path: str, more: float = 2.0) -> None:
    """Where the film differs from the clips the owner approved: the stretches in which a
    frame's picture band is more than `more` levels from the approved frame on average (two
    encodings of one render differ by about one)."""
    from pathlib import Path

    here = Path(path).resolve().parent
    seen: dict[int, float] = {}  # frame of the film -> its difference from the latest clip
    for name, t0 in APPROVED:
        clip = here / f"{name}.mp4"
        if not clip.exists():
            print(f"  {name}: not there")
            continue
        info = subprocess.run([FFMPEG, "-hide_banner", "-i", str(clip)], capture_output=True,
                              text=True).stderr  # fmt: skip
        dur = info.split("Duration: ")[1].split(",")[0]
        hh, mm, ss = dur.split(":")
        n = round((int(hh) * 3600 + int(mm) * 60 + float(ss)) * FPS)
        f0 = round(t0 * FPS)
        for k, (a, b) in enumerate(zip(_small(str(clip), 0.0, n), _small(path, f0 / FPS, n))):
            seen[f0 + k] = float(np.abs(a - b)[34:236].mean())  # (a later clip's word is last)
    spans, start, peak = [], None, 0.0
    frames = sorted(seen)
    for f in frames + [frames[-1] + 2]:
        d = seen.get(f, 0.0)
        if d > more and (start is None or f - last <= 8):
            start = f if start is None else start
            peak, last = max(peak, d), f
        elif start is not None and f - last > 8:
            spans.append((start / FPS, (last + 1) / FPS, peak))
            start, peak = (f, d) if d > more else (None, 0.0)
            last = f
    print(
        f"{path}: {len(frames)} frames beside the approved clips; differs in {len(spans)} stretches"
    )
    for a, b, p in spans:
        print(f"  {a:7.2f} to {b:7.2f}  ({b - a:5.2f} s)  by up to {p:5.1f} levels")


def _hashes(times: str) -> None:
    import os

    os.environ["BC_LYRICS"] = "placeholder"
    from . import film

    for t in times.split(","):
        print(t, hashlib.sha1(film.frame(float(t), 0.5).tobytes()).hexdigest())


def same(n: int) -> None:
    """Frames made in two fresh processes, compared to the last bit."""
    from . import film

    rng = np.random.default_rng(3)
    ts = sorted(rng.uniform(0.5, film.END - 0.5, n))
    # ... and one just inside each end of a few shots, where their joins are
    ts += [s.t0 + 0.07 for s in film.SHOTS[5::9]]
    arg = ",".join(f"{t:.4f}" for t in ts)
    runs = [
        subprocess.run(
            [sys.executable, "-m", "bo.check", "--hashes", arg], capture_output=True, text=True
        ).stdout
        for _ in range(2)
    ]
    a, b = (dict(line.split() for line in r.strip().splitlines()) for r in runs)
    odd = [t for t in a if a[t] != b.get(t)]
    print(f"{len(a)} frames made twice in fresh processes: {len(a) - len(odd)} the same")
    for t in odd:
        print(f"  differs at t {t}")


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("path", nargs="?")
    ap.add_argument("--t0", type=float, default=0.0)
    ap.add_argument("--top", type=int, default=40)
    ap.add_argument("--sync", action="store_true")
    ap.add_argument("--alive", action="store_true")
    ap.add_argument("--same", type=int)
    ap.add_argument("--edges", action="store_true")
    ap.add_argument("--approved", action="store_true")
    ap.add_argument("--hashes", help=argparse.SUPPRESS)
    a = ap.parse_args()
    if a.approved:
        return approved(a.path)
    if a.hashes:
        return _hashes(a.hashes)
    if a.same:
        return same(a.same)
    if a.edges:
        return edges()
    if a.sync:
        return sync(a.path, a.t0)
    if a.alive:
        return alive(a.path)
    mean, worst = steps(a.path)
    n = len(mean)
    at, spans = meant()
    rows = []
    for i in range(1, n):
        lo, hi = max(1, i - 6), min(n, i + 7)
        around = np.median(np.r_[mean[lo:i], mean[i + 1 : hi]]) if hi - lo > 2 else 0.0
        around_w = np.median(np.r_[worst[lo:i], worst[i + 1 : hi]]) if hi - lo > 2 else 0.0
        if (mean[i] > 2.5 and mean[i] > 3.5 * around + 0.5) or (
            worst[i] > 30 and worst[i] > 4 * around_w + 4
        ):
            t = a.t0 + i / FPS
            why = next((w for tt, w in at if abs(tt - t) < 0.05), None)
            why = why or next((w for t0, t1, w in spans if t0 - 0.04 <= t <= t1), None)
            rows.append((t, mean[i], worst[i], why))
    odd = [r for r in rows if r[3] is None]
    print(
        f"{a.path}: {n} frames; {len(rows)} jumps, {len(rows) - len(odd)} meant, "
        f"{len(odd)} unexplained"
    )
    for t, m, w, _why in odd[: a.top]:
        print(f"  ?    t {t:8.3f}  mean {m:5.2f}  worst block {w:5.1f}")
    kinds: dict[str, int] = {}
    for r in rows:
        if r[3]:
            key = r[3].split(":")[-1].strip() if ":" in r[3] else r[3].split(" ")[0]
            kinds[key] = kinds.get(key, 0) + 1
    print("  meant:", ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())))
    moving = np.array([np.median(mean[max(0, i - 5) : i + 6]) for i in range(n)])
    stutter = [a.t0 + i / FPS for i in range(2, n - 1) if mean[i] < 0.02 and moving[i] > 0.35]
    print(
        f"  {len(stutter)} frames repeat in moving picture"
        + (": " + ", ".join(f"{t:.2f}" for t in stutter[: a.top]) if stutter else "")
    )
    still, run = [], 0
    for i in range(n):
        run = run + 1 if mean[i] < 0.03 else 0
        if run == 2 * FPS:
            still.append(a.t0 + (i - run + 1) / FPS)
    print(
        f"  {len(still)} stretches of 2 s where nothing moves"
        + (": " + ", ".join(f"{t:.1f}" for t in still) if still else "")
    )
    # a hold: a third of a second or more in which the picture all but stands (a camera pinned
    # at the start or end of a shot shows as one)
    holds, run = [], 0
    for i in range(n + 1):
        if i < n and mean[i] < 0.12:
            run += 1
            continue
        if run >= 10:
            holds.append((a.t0 + (i - run) / FPS, run / FPS))
        run = 0
    print(
        f"  {len(holds)} holds of a third of a second or more"
        + (": " + ", ".join(f"{t:.2f} ({d:.2f} s)" for t, d in holds[: a.top]) if holds else "")
    )
    print(
        f"  median step {np.median(mean):.2f} levels, 99th percentile {np.percentile(mean, 99):.2f}"
    )


if __name__ == "__main__":
    main()
