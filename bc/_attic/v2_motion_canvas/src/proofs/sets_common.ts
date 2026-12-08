// Shared stand-ins for the set proofs: a plain sky, far hills and a field (the real ones are the
// world kit's). Not used by the film.
import type {Frame} from '../kit/frame';
import {H, RGB, W, css, fbm, mix, vgrad, glow} from '../kit/core';
import {face, surf, faceW, look} from '../kit/sets/paint';

export function proofSky(F: Frame, horizonY = 760): void {
  const L = F.light;
  F.screen(() => {
    const c = F.ctx;
    c.fillStyle = vgrad(c, 0, horizonY, [L.zenith, L.upper, L.horizon]);
    c.fillRect(0, 0, W, H);
    if (L.sunA > 0.05 || L.glowA > 0.05) {
      const sx = L.sunX * W;
      const sy = horizonY - L.sunAlt;
      glow(c, sx, sy, L.glowR * 0.8, L.glow, L.glowA * 0.6, 'screen', 2.2);
      if (L.sunA > 0.05) {
        c.fillStyle = css(L.sun, L.sunA);
        c.beginPath();
        c.arc(sx, sy, L.sunR * 0.8, 0, Math.PI * 2);
        c.fill();
      }
    }
    if (L.stars > 0.05) {
      for (let i = 0; i < 160; i++) {
        const x = (i * 197.13) % W;
        const y = ((i * 71.7) % (horizonY * 0.8));
        c.fillStyle = css([1, 1, 1], L.stars * (0.3 + 0.7 * ((i * 13) % 7) / 7));
        c.fillRect(x, y, 1.6, 1.6);
      }
    }
  });
}

export function proofHills(F: Frame, p: number, y: number, col: RGB, seed: number, amp = 90): void {
  F.layer(p, () => {
    const c = F.ctx;
    const [l, , r] = F.view(p, 200);
    c.fillStyle = css(surf(F, col, faceW(F, 'front') * 0.8));
    c.beginPath();
    c.moveTo(l, y + 2000);
    for (let x = l; x <= r + 40; x += 30) c.lineTo(x, y - amp * fbm(x / 700, seed, 4));
    c.lineTo(r + 40, y + 2000);
    c.fill();
  });
}

export function proofField(F: Frame, y: number, y1: number, col: RGB): void {
  const c = F.ctx;
  const [l, , r] = F.view(F.p, 200);
  c.fillStyle = vgrad(c, y, y1, [mix(face(F, col, 'top'), F.light.horizon, 0.15), face(F, col, 'top')]);
  c.fillRect(l, y, r - l, y1 - y);
}
