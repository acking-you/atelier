"""The numbers every part of 《不重逢》 version 4 must agree on (bc/STORY_v4.md is the film shot
by shot).

Times are seconds of the recording, measured (bc/data/timeline.json); lyric lines are 0-based LRC
indices, never text.
"""
from __future__ import annotations

# the scene modules and their spans [t0, t1)
PART = {
    "village": (0.0, 77.77),          # P01 to P13
    "school": (77.77, 127.53),        # P14 to P21
    "station": (127.53, 147.53),      # P22, P23
    "train": (147.53, 160.86),        # P24
    "campus_a": (160.86, 180.86),     # P25 to P28
    "jobs": (180.86, 203.08),         # P29 to P31
    "campus_b": (203.08, 236.42),     # P32 to P35
    "city": (236.42, 259.05),         # P36 to P39
    "roadend": (259.05, 337.5),       # P40 to P48
}

# the 48 shots: start times (bc/STORY_v4.md)
SHOT = {
    1: 0.0, 2: 9.75, 3: 18.48, 4: 24.73, 5: 29.13, 6: 33.24, 7: 36.21, 8: 42.27, 9: 46.45, 10: 50.97,
    11: 54.19, 12: 67.53, 13: 71.45, 14: 77.77, 15: 82.59, 16: 89.75, 17: 96.12, 18: 100.36, 19: 106.32,
    20: 116.42, 21: 123.08, 22: 127.53, 23: 137.29, 24: 147.53, 25: 160.86, 26: 168.61, 27: 173.37,
    28: 178.09, 29: 180.86, 30: 187.05, 31: 196.95, 32: 203.08, 33: 214.19, 34: 216.42, 35: 226.11,
    36: 236.42, 37: 243.14, 38: 247.50, 39: 251.94, 40: 259.05, 41: 261.63, 42: 270.56, 43: 278.08,
    44: 288.36, 45: 298.64, 46: 304.04, 47: 314.30, 48: 323.08,
}
END = 337.5

# measured moments
HIT_CH1 = 127.52             # the first chorus's hit
DROP = 259.05                # the band stops out of the bridge
HIT_CH4 = 278.08             # the last chorus's hit
BAND_END = 314.3
LAST_SOUND = 335.3           # the end of the picture: black by here

# the title and artist come from reference/buchongfeng/meta.json at render time
TITLE_IN = (3.08, 4.6)
TITLE_OUT = (7.6, 9.0)

# The words in the picture (bc/STORY_v4.md, "Words in the picture"). The owner's sentences and the
# two lines drafted for the owner; never a lyric line. Each: (phrases, the bar line each phrase
# starts on or None for one character a beat from the first, fade (t0, t1), y and centre x in 1080p px).
WORDS = (
    (("那时候不知道", "哪一次是最后一次"), (58.64, 60.86), (67.53, 69.75), 300.0, 1180.0),
    (("每个人生阶段", "都有自己的苦与乐"), (118.64, 120.86), (125.31, 127.3), 300.0, 960.0),
    (("人生就是", "一个不断告别的过程"), (149.75, None), (158.64, 160.86), 300.0, 960.0),
    (("我们总以为", "还有下一次"), (207.53, 209.75), (214.19, 216.42), 300.0, 960.0),
    (("长大是一件", "无人生还的事情"), (318.64, None), (329.75, 331.97), 330.0, 960.0),
)
