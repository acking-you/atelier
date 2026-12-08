"""Render the film, or a slice of it, and lay the recording under it.

    python -m bo.render --out output/x.mp4 --audio [--draft] [--t0 S --t1 S] [--workers N]
                        [--lyrics LRC|placeholder]
    python -m bo.render --out - --prepare [--t0 S --t1 S]        (paint the canvases only)
    python -m bo.render --still 12.3,14.19 --out bo/_review/x.jpg [--scale 0.5]

Frames are made by number (frame n is time n / 30) in chunks, each chunk by its own process
piping into its own x264; the chunks are joined by a stream copy and the recording is muxed from
audio time 0 (mv/encode.py holds the encoder settings and the container checks). --draft is
half size.
"""

from __future__ import annotations

import argparse
import multiprocessing as mp
import os
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image

from mv.encode import FFMPEG, check_container, encoder_args, plan_chunks

ROOT = Path(__file__).resolve().parent.parent
AUDIO = ROOT / "reference" / "buchongfeng" / "buchongfeng.mp3"
FPS = 30


def _chunk(job: dict) -> int:
    if job["lyrics"]:
        os.environ["BC_LYRICS"] = job["lyrics"]
    from . import film

    f0, f1, scale = job["f0"], job["f1"], job["scale"]
    first = film.frame(f0 / FPS, scale)
    h, w = first.shape[:2]
    cmd = [
        FFMPEG,
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{w}x{h}",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-an",
        *encoder_args(job["draft"], FPS),
        job["path"],
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        proc.stdin.write(first.tobytes())
        for f in range(f0 + 1, f1):
            proc.stdin.write(film.frame(f / FPS, scale).tobytes())
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed on chunk {job['index']}")
    return f1 - f0


def render(
    out: Path,
    t0: float,
    t1: float,
    draft: bool,
    audio: bool,
    workers: int,
    lyrics: str | None = None,
) -> dict:
    from . import film

    f0, f1 = round(t0 * FPS), round(t1 * FPS)
    film.prepare(t0, t1, workers)  # canvases are painted once, before the workers start
    tmp = out.with_name(f".{out.stem}.parts")
    tmp.mkdir(parents=True, exist_ok=True)
    jobs = [
        {
            "index": i,
            "f0": a,
            "f1": b,
            "scale": 0.5 if draft else 1.0,
            "draft": draft,
            "lyrics": lyrics,
            "path": str(tmp / f"{i:03d}.mp4"),
        }
        for i, (a, b) in enumerate(plan_chunks(f0, f1, 1, workers))
    ]
    t = time.time()
    with mp.get_context("spawn").Pool(len(jobs)) as pool:
        done = sum(pool.map(_chunk, jobs))
    (tmp / "list.txt").write_text("".join(f"file '{Path(j['path']).name}'\n" for j in jobs))
    silent = tmp / "all.mp4"
    subprocess.run(
        [
            FFMPEG,
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(tmp / "list.txt"),
            "-c",
            "copy",
            str(silent),
        ],
        check=True,
    )
    if audio:
        subprocess.run(
            [
                FFMPEG,
                "-hide_banner",
                "-loglevel",
                "error",
                "-y",
                "-i",
                str(silent),
                "-ss",
                f"{f0 / FPS:.6f}",
                "-i",
                str(AUDIO),
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-b:a",
                "320k",
                "-af",
                "apad",
                "-t",
                f"{done / FPS:.6f}",
                "-movflags",
                "+faststart",
                str(out),
            ],
            check=True,
        )
    else:
        silent.replace(out)
    for f in tmp.iterdir():
        f.unlink()
    tmp.rmdir()
    info = check_container(out, done, audio)
    info.update(frames=done, wall_s=round(time.time() - t, 1))
    return info


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--out", required=True)
    ap.add_argument("--still")
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--t0", type=float, default=0.0)
    ap.add_argument("--t1", type=float)
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--audio", action="store_true")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument(
        "--lyrics", metavar="LRC", help="the LRC file to print the lines from, or 'placeholder'"
    )
    ap.add_argument("--prepare", action="store_true", help="only paint the canvases of the span")
    a = ap.parse_args()
    lyr = None
    if a.lyrics:
        lyr = a.lyrics if a.lyrics == "placeholder" else str(Path(a.lyrics).resolve())
        os.environ["BC_LYRICS"] = lyr
    from . import film

    if a.prepare:
        film.prepare(a.t0, a.t1 if a.t1 is not None else film.END, a.workers)
        return
    if a.still:
        times = [float(x) for x in a.still.split(",")]
        for t in times:
            out = (
                Path(a.out)
                if len(times) == 1
                else Path(a.out).with_name(f"{Path(a.out).stem}_{t:06.2f}.jpg")
            )
            Image.fromarray(film.frame(t, a.scale)).save(out, quality=92)
            print(out)
        return
    print(
        render(
            Path(a.out),
            a.t0,
            a.t1 if a.t1 is not None else film.END,
            a.draft,
            a.audio,
            a.workers,
            lyr,
        )
    )


if __name__ == "__main__":
    sys.exit(main())
