// A proof shows one kit piece on its own: node tools/still.mjs --proof smoke --t 1 --out _review/p.png
import {Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {css, vgrad, W, H} from '../kit/core';

export function draw(F: Frame): void {
  F.light = LIGHTS.golden;
  F.screen(() => {
    const L = F.light;
    F.ctx.fillStyle = vgrad(F.ctx, 0, H, [L.zenith, L.upper, L.horizon]);
    F.ctx.fillRect(0, 0, W, H);
    F.ctx.fillStyle = css(L.sun);
    F.ctx.beginPath();
    F.ctx.arc(W * 0.6 + Math.sin(F.t) * 100, 600, 60, 0, Math.PI * 2);
    F.ctx.fill();
  });
}
