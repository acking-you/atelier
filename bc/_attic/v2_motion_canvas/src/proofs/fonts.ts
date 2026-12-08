// Caption font candidates on a dawn sky (the outro's light).
import {Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {H, W, vgrad} from '../kit/core';
import {CAPTION} from '../film/story';

const FONTS = ['Kaiti SC', 'Songti SC', 'STKaiti', 'Hannotate SC', 'HanziPen SC', 'Libian SC', 'Weibei SC',
  'Xingkai SC', 'Yuanti SC', 'Wawati SC', 'Baoli SC', 'Lantinghei SC'];

export function draw(F: Frame): void {
  F.light = LIGHTS.sunrise;
  F.post.letterbox = 0;
  const c = F.ctx;
  F.screen(() => {
    const L = F.light;
    c.fillStyle = vgrad(c, 0, H, [L.zenith, L.upper, L.horizon]);
    c.fillRect(0, 0, W, H);
    FONTS.forEach((f, i) => {
      const x = 60 + (i % 2) * 960;
      const y = 100 + Math.floor(i / 2) * 165;
      c.font = '24px Menlo, monospace';
      c.fillStyle = 'rgba(20,20,40,0.6)';
      c.fillText(f, x, y - 50);
      c.font = `56px "${f}"`;
      c.fillStyle = 'rgba(255,252,244,1)';
      c.shadowColor = 'rgba(60,40,70,0.35)';
      c.shadowBlur = 12;
      c.fillText(CAPTION, x, y + 20);
      c.shadowBlur = 0;
    });
  });
}
