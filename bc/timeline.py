"""The song's clock: sections, lyric cues (index and time only), the beat and bar grid, curves.

Read from bc/data/timeline.json (built once by `python -m bc.analyze`). Everything is a pure
function of the recording's time in seconds; video time 0 is audio time 0. No lyric text lives
here: a line is its 0-based LRC index.
"""
from __future__ import annotations

import bisect
import json
import math
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent / "data" / "timeline.json"


@dataclass(frozen=True)
class Section:
    id: str
    t0: float
    t1: float
    kind: str            # intro verse pre lift chorus interlude bridge outro
    loud: float          # mean loudness 0..1
    lrc: tuple           # LRC line indices sung in it
    index: int

    @property
    def dur(self) -> float:
        return self.t1 - self.t0

    def u(self, t: float) -> float:
        return (t - self.t0) / (self.t1 - self.t0)


@dataclass(frozen=True)
class Cue:
    lrc: int             # 0-based line index in the LRC file
    t: float             # the line's stamp
    t_end: float         # the line may stay up until here
    n_chars: int
    groups: tuple        # character count of each phrase group of the line
    next_is_text: bool
    section: str


class Timeline:
    def __init__(self, data: dict):
        m = data["meta"]
        self.meta = m
        self.duration, self.fps, self.n_frames = m["duration"], m["fps"], m["n_frames"]
        self.beat0, self.beat_s, self.bpm = m["beat0"], m["beat_s"], m["bpm"]
        self.bar_s = 4.0 * self.beat_s
        self.audio, self.lrc_path, self.last_sound = m["audio"], m["lrc"], m["last_sound"]
        self.sections = [Section(s["id"], s["t0"], s["t1"], s["kind"], s["loud"], tuple(s["lrc"]),
                                 i)
                         for i, s in enumerate(data["sections"])]
        self._sec = {s.id: s for s in self.sections}
        self._sec_t0 = [s.t0 for s in self.sections]
        self.cues = [Cue(c["lrc"], c["t"], c["t_end"], c["n_chars"], tuple(c["groups"]),
                         c["next_is_text"], c["section"]) for c in data["cues"]]
        self._cue = {c.lrc: c for c in self.cues}
        self._cue_t = [c.t for c in self.cues]
        self.beats = np.asarray(data["beats"], dtype=np.float64)
        self.bars = np.asarray(data["bars"], dtype=np.float64)
        self.onsets = np.asarray(data["onsets"], dtype=np.float64).reshape(-1, 2)
        self._hz = m["curve_hz"]
        self._curves = {k: np.asarray(v, dtype=np.float64) for k, v in data["curves"].items()}

    # ---- sections and cues --------------------------------------------------------------
    def section(self, sid: str) -> Section:
        return self._sec[sid]

    def section_at(self, t: float) -> Section:
        return self.sections[max(0, bisect.bisect_right(self._sec_t0, t) - 1)]

    def cue(self, lrc: int) -> Cue:
        return self._cue[lrc]

    def line_t(self, lrc: int) -> float:
        return self._cue[lrc].t

    def cue_at(self, t: float) -> Cue | None:
        """The line being sung at t (from its stamp to its t_end), else None."""
        i = bisect.bisect_right(self._cue_t, t) - 1
        if i < 0:
            return None
        c = self.cues[i]
        return c if t < c.t_end else None

    # ---- grid ---------------------------------------------------------------------------
    def beat_at(self, t: float) -> tuple[int, float]:
        """(beat number k, fraction through it). k is negative before the first beat."""
        x = (t - self.beat0) / self.beat_s
        k = math.floor(x)
        return k, x - k

    def beat_time(self, k: float) -> float:
        return self.beat0 + self.beat_s * k

    def bar_at(self, t: float) -> tuple[int, int, float]:
        """(bar number, beat inside the bar from 0, fraction through the bar)."""
        i = max(0, int(np.searchsorted(self.bars, t, side="right")) - 1)
        b0 = float(self.bars[i])
        b1 = float(self.bars[i + 1]) if i + 1 < len(self.bars) else b0 + self.bar_s
        return i, int((t - b0) / self.beat_s + 1e-6), (t - b0) / (b1 - b0)

    def bar_time(self, t: float) -> float:
        """The bar line at or after t."""
        i = int(np.searchsorted(self.bars, t - 1e-6, side="left"))
        return float(self.bars[min(i, len(self.bars) - 1)])

    def beats_between(self, t0: float, t1: float) -> np.ndarray:
        return self.beats[(self.beats >= t0) & (self.beats < t1)]

    def bars_between(self, t0: float, t1: float) -> np.ndarray:
        return self.bars[(self.bars >= t0) & (self.bars < t1)]

    def onsets_between(self, t0: float, t1: float, min_strength: float = 0.0) -> np.ndarray:
        """Rows (time, strength 0..1) of the recording's measured attacks in [t0, t1)."""
        o = self.onsets
        return o[(o[:, 0] >= t0) & (o[:, 0] < t1) & (o[:, 1] >= min_strength)]

    def pulse(self, t: float, every: int = 1, tau: float = 0.18, phase: int = 0) -> float:
        """1 on the beat (every `every` beats from beat `phase`), decaying with time constant
        tau."""
        k, _f = self.beat_at(t)
        last = k - ((k - phase) % every)
        return math.exp(-max(0.0, t - self.beat_time(last)) / tau)

    # ---- curves -------------------------------------------------------------------------
    def curve(self, name: str, t: float) -> float:
        """One of the measured curves at t: loud (slow loudness), fast (quick envelope), hit
        (attacks), kick (low attacks), bright."""
        v = self._curves[name]
        x = min(max(t, 0.0) * self._hz, len(v) - 1.0)
        i = int(x)
        j = min(i + 1, len(v) - 1)
        return float(v[i] + (v[j] - v[i]) * (x - i))


@lru_cache(maxsize=1)
def get_timeline() -> Timeline:
    return Timeline(json.loads(DATA.read_text()))
