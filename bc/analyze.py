"""Build bc/data/timeline.json from the recording and its LRC (run once; the film reads only the
JSON).

    python -m bc.analyze

The recording is click-steady at 108 BPM: beat k sits at BEAT0 + k * 60 / 108 for the whole file
(measured by folding the spectral flux at the beat period in 24 s windows: the phase holds at
0.305 +- 0.01 s from the first bar to the outro). Chords change on beats k = 1 (mod 4), so bars
start there; phrases are eight bars (32 beats) except the two lifts before the first two
choruses, which are nine (k = 193..229 and 389..425). Two section starts are measured attacks
rather than bar lines: the drop out of the bridge (259.05 s, the full band stops) and the hit of
the last chorus (278.08 s, k = 500). No lyric text is stored: cues carry the 0-based LRC line
index, its stamp, its character count and the time the line may stay up.

librosa measures the recording here, once; the film (bc/film) reads only the JSON.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / "reference" / "buchongfeng"
AUDIO = REF / "buchongfeng.mp3"
LRC = REF / "buchongfeng.lrc"
OUT = Path(__file__).resolve().parent / "data" / "timeline.json"

FPS = 30
BEAT0, BEAT_S = 0.305, 60.0 / 108.0
CURVE_HZ = 60
HEADER_LINES = 14           # LRC lines 0..13 are credits, not sung
MAX_HOLD = 9.6              # the longest a line may stay up (the chorus lines run about 9.5 s)
LAST_SOUND = 335.3          # the fade is inaudible from here (-60 dB)


def kt(k: float) -> float:
    """The time of beat k."""
    return round(BEAT0 + BEAT_S * k, 4)


# (id, t0, kind): bar lines unless noted
SECTIONS = [
    ("intro", 0.0, "intro"),
    ("v1a", kt(33), "verse"),
    ("v1b", kt(65), "verse"),
    ("inter1", kt(97), "interlude"),
    ("v2", kt(129), "verse"),
    ("pre1", kt(161), "pre"),
    ("lift1", kt(193), "lift"),            # one line, then the held build into the chorus (9 bars)
    ("ch1", kt(229), "chorus"),            # the hit at 127.55
    ("inter2", kt(265), "interlude"),
    ("v3", kt(293), "verse"),
    ("pre2", kt(325), "pre"),
    ("lift2", kt(357), "lift"),
    ("ch2", kt(389), "chorus"),
    ("bridge", kt(425), "bridge"),
    ("ch3", 259.05, "chorus"),             # measured: the band stops; the soft chorus
    ("ch4", kt(500), "chorus"),            # the last chorus's hit
    ("last", kt(545), "chorus"),           # the closing line, to the end of the band
    ("outro", 314.30, "outro"),            # measured: the band stops; the fade
]


def read_lrc():
    rows = []
    for i, raw in enumerate(LRC.read_text(encoding="utf-8").splitlines()):
        m = re.match(r"\[(\d+):(\d+(?:\.\d+)?)\](.*)", raw)
        if not m:
            continue
        # phrase groups (character counts only)
        groups = [len(g) for g in m.group(3).split()]
        rows.append((i, int(m.group(1)) * 60 + float(m.group(2)), sum(groups), groups))
    return rows


def main():
    import librosa
    y, sr = librosa.load(AUDIO, sr=22050, mono=True)
    dur = len(y) / sr
    n_frames = int(np.ceil(dur * FPS - 1e-6))
    hop = 128
    S = np.abs(librosa.stft(y, n_fft=2048, hop_length=hop))
    freqs = librosa.fft_frequencies(sr=sr, n_fft=2048)
    ft = np.arange(S.shape[1]) * hop / sr
    X = np.log1p(10 * S)

    def flux(lo, hi):
        m = (freqs >= lo) & (freqs < hi)
        return np.r_[0.0, np.maximum(0, np.diff(X[m], axis=1)).sum(0)]

    rms = np.sqrt((S ** 2).mean(0)) + 1e-9
    db = 20 * np.log10(rms / np.percentile(rms, 99))
    ct = np.arange(0, dur, 1.0 / CURVE_HZ)

    def smooth(v, seconds):
        k = max(1, int(seconds * sr / hop))
        w = np.hanning(k * 2 + 1)
        return np.convolve(v, w / w.sum(), "same")

    def unit(v, lo, hi):
        return np.clip((np.interp(ct, ft, v) - lo) / (hi - lo), 0, 1)

    loud = unit(smooth(db, 0.8), -24.0, 0.0)            # slow loudness, 0 = silence, 1 = full band
    fast = unit(smooth(db, 0.06), -24.0, 2.0)           # quick envelope (breath of the voice, hits)
    fl_all, fl_low = flux(30, 8000), flux(30, 160)
    hit = unit(smooth(fl_all, 0.02), np.percentile(fl_all, 50), np.percentile(fl_all, 99.7))
    kick = unit(smooth(fl_low, 0.02), np.percentile(fl_low, 60), np.percentile(fl_low, 99.7))
    cent = (freqs[:, None] * S).sum(0) / (S.sum(0) + 1e-9)
    bright = unit(smooth(cent, 0.8), 600.0, 3200.0)

    env = smooth(fl_all, 0.015)
    pk = librosa.util.peak_pick(env, pre_max=12, post_max=12, pre_avg=40, post_avg=40,
                                delta=float(np.percentile(env, 92)) * 0.5, wait=20)
    top = np.percentile(env, 99.9)
    onsets = [[round(float(ft[i]), 3), round(float(min(1.0, env[i] / top)), 3)] for i in pk]

    n_beats = int((dur - BEAT0) / BEAT_S) + 1
    beats = [kt(k) for k in range(n_beats)]
    bars = [kt(k) for k in range(1, n_beats, 4)]

    rows = read_lrc()
    stamps = [r[1] for r in rows]
    cues = []
    for j, (i, t, n, groups) in enumerate(rows):
        if n == 0 or i < HEADER_LINES:
            continue
        nxt = stamps[j + 1] if j + 1 < len(rows) else dur
        nxt_is_text = j + 1 < len(rows) and rows[j + 1][2] > 0
        t_end = min(nxt, t + MAX_HOLD, LAST_SOUND)
        sec = [s for s in SECTIONS if s[1] <= t + 0.6][-1][0]        # a pickup belongs to its bar
        cues.append({"lrc": i, "t": round(t, 3), "t_end": round(t_end, 3), "n_chars": n,
                     "groups": groups, "next_is_text": bool(nxt_is_text), "section": sec})

    sections = []
    for j, (sid, t0, kind) in enumerate(SECTIONS):
        t1 = SECTIONS[j + 1][1] if j + 1 < len(SECTIONS) else n_frames / FPS
        m = (ct >= t0) & (ct < t1)
        sections.append({"id": sid, "t0": t0, "t1": round(t1, 4), "kind": kind,
                         "loud": round(float(loud[m].mean()), 3),
                         "lrc": [c["lrc"] for c in cues if c["section"] == sid]})
    data = {
        "meta": {"audio": str(AUDIO.relative_to(ROOT)), "lrc": str(LRC.relative_to(ROOT)),
                 "duration": round(dur, 4),
                 "fps": FPS, "n_frames": n_frames, "bpm": 108.0, "beat0": BEAT0,
                 "beat_s": round(BEAT_S, 7),
                 "curve_hz": CURVE_HZ, "header_lines": HEADER_LINES, "last_sound": LAST_SOUND},
        "sections": sections, "cues": cues, "beats": beats, "bars": bars, "onsets": onsets,
        "curves": {k: [round(float(x), 3) for x in v]
                   for k, v in dict(loud=loud, fast=fast, hit=hit, kick=kick,
                                    bright=bright).items()},
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, separators=(",", ":")))
    print(f"{OUT}: {dur:.3f} s, {n_frames} frames, {len(beats)} beats, {len(bars)} bars, "
          f"{len(cues)} cues, {len(onsets)} onsets")
    for s in sections:
        print(f"  {s['id']:7s} {s['t0']:8.3f} {s['t1']:8.3f}  {s['kind']:9s} loud {s['loud']:.2f}"
              f"  lrc {s['lrc']}")


if __name__ == "__main__":
    main()
