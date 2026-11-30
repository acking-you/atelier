// Prints the dog's paw-slide measure (src/proofs/people_dogcheck.ts) onto the frame.
import {Frame} from '../kit/frame';
import {measure} from './people_dogcheck';

export function draw(F: Frame): void {
  F.post.grain = 0;
  F.post.vignette = 0;
  F.post.letterbox = 0;
  const off = new OffscreenCanvas(64, 64);
  const lines = measure(off.getContext('2d') as unknown as CanvasRenderingContext2D);
  F.screen(() => {
    F.ctx.fillStyle = '#fff';
    F.ctx.fillRect(0, 0, 1920, 1080);
    F.ctx.fillStyle = '#000';
    F.ctx.font = '40px Menlo, monospace';
    lines.forEach((l, i) => F.ctx.fillText(l, 40, 80 + i * 60));
  });
}
