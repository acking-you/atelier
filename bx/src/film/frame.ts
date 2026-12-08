/**
 * drawFrame(ctx, n): every picture of the film is a pure function of the recording's time.
 *
 * Frame n shows time n / 30 s (the Motion Canvas editor's convention, so the editor and a render
 * agree frame for frame). The part whose span holds the time draws the picture (src/acts/), the
 * Frame finishes it (grade, vignette, grain, letterbox), then the lyric line goes into the lower bar.
 * ctx may carry any base transform (the output scale); the film draws in 1920x1080 units.
 */
import {FPS, H, W} from '../kit/core';
import {Frame} from '../kit/frame';
import {DURATION} from '../kit/timeline';
import {partAt, placeholder} from './registry';
import {Lyrics, drawCaption, drawTitle} from './text';

export const frameTime = (n: number): number => n / FPS;

export interface FrameOptions {
  lyrics?: Lyrics | null;
  debug?: boolean;
  /** Draw this instead of the film's part (src/proofs/: a kit piece shown on its own). */
  proof?: ((F: Frame) => void) | null;
  /** The bare picture: full 16:9, no letterbox, vignette, fade, title, caption or lyric line (a key
   *  frame to hand to the video model). */
  clean?: boolean;
}

export function drawFrame(ctx: CanvasRenderingContext2D, n: number, opts: FrameOptions = {}): void {
  const t = opts.proof ? frameTime(n) : Math.min(Math.max(0, frameTime(n)), DURATION);
  drawAt(ctx, t, n, opts);
}

export function drawAt(ctx: CanvasRenderingContext2D, t: number, n: number, opts: FrameOptions = {}): void {
  ctx.save();
  const F = new Frame(ctx, t, n);
  F.screen(() => {
    ctx.fillStyle = '#000';
    ctx.fillRect(0, 0, W, H);
  });
  const part = opts.proof ? null : partAt(t);
  (opts.proof ?? (part ? part.draw : placeholder))(F);
  if (opts.clean) {
    F.post = {...F.post, letterbox: 0, vignette: 0, fade: 0, grain: 0};
  } else if (!opts.proof) {
    drawTitle(F);
    drawCaption(F);
  }
  F.finish();
  if (opts.lyrics && !opts.clean) F.screen(() => opts.lyrics!.draw(ctx, t));
  if (opts.debug) {
    F.screen(() => {
      ctx.fillStyle = 'rgba(0,0,0,0.6)';
      ctx.fillRect(0, 0, 520, 40);
      ctx.fillStyle = '#fff';
      ctx.font = '22px Menlo, monospace';
      ctx.fillText(`${F.sec.id}  t ${t.toFixed(3)}  f ${n}  ${part ? part.name : '--'}`, 12, 28);
    });
  }
  ctx.restore();
}
