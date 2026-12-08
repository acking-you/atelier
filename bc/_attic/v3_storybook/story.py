"""The numbers every part of 《不重逢》 must agree on (STORYBOARD.md is the film beat by beat).

Times are seconds of the recording, measured (bc/data/timeline.json); lyric lines are 0-based LRC
indices, never text.
"""
from __future__ import annotations

# the parts and their spans [t0, t1)
PART = {
    "village": (0.0, 71.45),
    "school": (71.45, 127.527),
    "campus": (127.527, 216.416),
    "city": (216.416, 278.083),
    "run": (278.083, 288.36),
    "field": (288.36, 337.5),
}

# the owner's line: the one caption in the picture (the outro), written one character a beat
CAPTION = "长大是一件无人生还的事情"
CAPTION_T0 = 318.64          # the bar line where the first character starts to appear
CAPTION_FADE = (329.75, 331.97)

# the title and artist come from reference/buchongfeng/meta.json at render time
TITLE_IN = (3.08, 4.6)
TITLE_OUT = (7.6, 9.0)

# measured moments
HIT_CH1 = 127.52             # the first chorus's hit: the white page clears
DROP = 259.05                # the band stops out of the bridge: the soft chorus
HIT_CH4 = 278.08             # the last chorus's hit: the Boy runs
BAND_END = 314.3             # the band stops: the outro
LAST_SOUND = 335.3           # the end of the picture

# the departure motif: he sets out (LRC 14, 19, 24, 37), at 8, 8, 13 and 19
DEPARTURES = ((14, 18.48, 8), (19, 36.21, 8), (24, 71.45, 13), (37, 162.79, 19))

# seeds: a character's seed is its hand (the wobble of its lines)
SEED = {"boy": 3, "teen": 3, "student": 3, "man": 3, "grandma": 11, "mom": 13, "dad": 17, "pal": 19,
        "girl": 23, "roomA": 29, "roomB": 31, "dog": 37}
