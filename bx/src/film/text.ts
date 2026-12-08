/**
 * Words on the picture: the lyric line in the lower bar (read from the LRC file at render time, never
 * stored in the code), and the one caption the owner chose for the film (story.ts).
 *
 * The lyric line is off unless the page is given a source: 'placeholder' (counting numerals of the
 * same length, for layout tests) or the LRC text itself. A voice sings the whole line, so the line
 * appears whole: it fades in just before its stamp and leaves before the next line.
 */
import {CUES} from '../kit/timeline';
import {H, LB, W, clamp, smooth} from '../kit/core';

const FILL = '一二三四五六七八九十';
const SIZE = 40; // px at 1080p
const TRACKING = 0.14; // em between characters
const GROUP_GAP = 0.9; // em between the phrase groups of a line
const LEAD = 0.3; // the fade-in ends on the stamp
const FADE = 0.45;
const GAP = 0.12;
export const LYRIC_FONT = '"Songti SC", "STSong", serif';

interface Row {
  tIn: number;
  tOut: number;
  groups: string[];
}

export class Lyrics {
  readonly rows: Row[];

  /** text: the LRC file's content, or null for the placeholder. */
  constructor(text: string | null) {
    const lines = new Map<number, string[]>();
    if (text !== null) {
      text.split(/\r?\n/).forEach((raw, i) => {
        const m = raw.match(/^\[(\d+):(\d+(?:\.\d+)?)\](.*)$/);
        if (m && m[3].trim()) lines.set(i, m[3].trim().split(/\s+/));
      });
    }
    this.rows = CUES.map((c, k) => {
      let groups: string[];
      if (text === null) {
        let n = 0;
        groups = c.groups.map((len) => Array.from({length: len}, () => FILL[n++ % FILL.length]).join(''));
      } else {
        groups = lines.get(c.lrc) ?? [];
      }
      let tOut = c.t_end + 0.25;
      if (k + 1 < CUES.length) tOut = Math.min(tOut, CUES[k + 1].t - LEAD - GAP);
      return {tIn: c.t - LEAD, tOut: Math.max(tOut, c.t + 1), groups};
    });
  }

  draw(ctx: CanvasRenderingContext2D, t: number): void {
    for (const r of this.rows) {
      if (t < r.tIn || t >= r.tOut) continue;
      const aIn = clamp((t - r.tIn) / LEAD);
      const a = smooth(Math.min(aIn, clamp((r.tOut - t) / FADE)));
      if (a <= 0) continue;
      ctx.save();
      ctx.font = `500 ${SIZE}px ${LYRIC_FONT}`;
      ctx.textBaseline = 'alphabetic';
      ctx.fillStyle = `rgba(246,240,228,${a.toFixed(4)})`;
      const chars: Array<[string, number]> = [];
      let x = 0;
      r.groups.forEach((g, gi) => {
        if (gi) x += SIZE * (GROUP_GAP - TRACKING);
        for (const ch of g) {
          chars.push([ch, x]);
          x += ctx.measureText(ch).width + SIZE * TRACKING;
        }
      });
      const total = x - SIZE * TRACKING;
      const x0 = (W - total) / 2;
      const y = H - LB / 2 + SIZE * 0.36 + 4 * (1 - aIn) * (1 - aIn);
      for (const [ch, cx] of chars) ctx.fillText(ch, x0 + cx, y);
      ctx.restore();
    }
  }
}

// ---------------------------------------------------------------------------------------------
// the title (from reference/buchongfeng/meta.json, read at build time) and the owner's caption
// ---------------------------------------------------------------------------------------------
import meta from '../../../reference/buchongfeng/meta.json';
import {CAPTION, CAPTION_FADE, CAPTION_T0, TITLE_IN, TITLE_OUT} from './story';
import {BEAT_S} from '../kit/timeline';
import type {Frame} from '../kit/frame';

export const TITLE_FONT = '"Songti SC", "STSong", serif';
export const CAPTION_FONT = '"Hannotate SC", "Kaiti SC", "STKaiti", serif';

/** The song's title and artist in the dawn sky of the opening. */
export function drawTitle(F: Frame): void {
  const t = F.t;
  if (t < TITLE_IN[0] || t > TITLE_OUT[1]) return;
  const a = Math.min(smooth((t - TITLE_IN[0]) / (TITLE_IN[1] - TITLE_IN[0])),
    1 - smooth((t - TITLE_OUT[0]) / (TITLE_OUT[1] - TITLE_OUT[0])));
  if (a <= 0) return;
  const c = F.ctx;
  F.screen(() => {
    c.save();
    c.textAlign = 'center';
    c.textBaseline = 'alphabetic';
    c.shadowColor = `rgba(40,30,60,${(0.35 * a).toFixed(3)})`;
    c.shadowBlur = 18;
    c.fillStyle = `rgba(255,250,240,${a.toFixed(4)})`;
    const rise = 10 * (1 - a);
    spaced(c, meta.title, W / 2, 392 - rise, `500 92px ${TITLE_FONT}`, 0.42);
    c.fillStyle = `rgba(255,250,240,${(0.85 * a).toFixed(4)})`;
    spaced(c, meta.artist, W / 2, 462 - rise, `400 30px ${TITLE_FONT}`, 0.5);
    c.restore();
  });
}

/** 长大是一件无人生还的事情: written into the sky one character a beat from CAPTION_T0 (a beat's
 *  pause after the first phrase), held, then faded. Drawn into the picture, so the end fade takes it. */
export function drawCaption(F: Frame): void {
  const t = F.t;
  if (t < CAPTION_T0 - 0.1 || t > CAPTION_FADE[1]) return;
  const chars = Array.from(CAPTION);
  const size = 64;
  const track = 0.2;
  const c = F.ctx;
  F.screen(() => {
    c.save();
    c.font = `${size}px ${CAPTION_FONT}`;
    c.textBaseline = 'alphabetic';
    const widths = chars.map((ch) => c.measureText(ch).width);
    const pauseAfter = 4; // after 一件
    const pause = size * 0.55;
    const total = widths.reduce((s, w) => s + w, 0) + size * track * (chars.length - 1) + pause;
    let x = (W - total) / 2;
    const y = 352;
    const out = 1 - smooth((t - CAPTION_FADE[0]) / (CAPTION_FADE[1] - CAPTION_FADE[0]));
    chars.forEach((ch, i) => {
      const beat = i + (i > pauseAfter ? 1 : 0);
      const t0 = CAPTION_T0 + beat * BEAT_S;
      const u = clamp((t - t0) / 0.5);
      const a = smooth(u) * out;
      if (a > 0.002) {
        c.save();
        c.globalAlpha = a;
        c.shadowColor = 'rgba(50,36,64,0.32)';
        c.shadowBlur = 16;
        c.fillStyle = 'rgb(255,251,243)';
        if (u < 1) c.filter = `blur(${((1 - u) * 5 * F.base.a).toFixed(2)}px)`;
        c.fillText(ch, x, y - 6 * (1 - smooth(u)));
        c.restore();
      }
      x += widths[i] + size * track + (i === pauseAfter ? pause : 0);
    });
    c.restore();
  });
}

function spaced(c: CanvasRenderingContext2D, s: string, cx: number, y: number, font: string, track: number): void {
  c.font = font;
  const size = parseFloat(font.replace(/^\d+\s+/, ''));
  const chars = Array.from(s);
  const widths = chars.map((ch) => c.measureText(ch).width);
  const total = widths.reduce((a, w) => a + w, 0) + size * track * (chars.length - 1);
  let x = cx - total / 2;
  const align = c.textAlign;
  c.textAlign = 'left';
  chars.forEach((ch, i) => {
    c.fillText(ch, x, y);
    x += widths[i] + size * track;
  });
  c.textAlign = align;
}
