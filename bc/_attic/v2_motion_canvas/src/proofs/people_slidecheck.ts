// Not a picture: a numeric check of foot slide used by a scratch script (exports measure()).
import {gaitAt} from '../kit/people/motion';

export function measure(): string[] {
  const out: string[] = [];
  for (const [v, h, heads] of [[150, 240, 3], [520, 240, 3], [190, 560, 5.2], [640, 560, 5.2]]) {
    let maxSlide = 0;
    let prev: ReturnType<typeof gaitAt> | null = null;
    let stepsPlanted = 0;
    for (let f = 0; f < 180; f++) {
      const g = gaitAt(f / 30, {t0: 0, x0: 0, h, heads, speed: v, onBeat: true});
      if (prev) for (let k = 0; k < 2; k++) {
        if (prev.planted[k] && g.planted[k]) {
          maxSlide = Math.max(maxSlide, Math.abs(g.feet[k] - prev.feet[k]));
          stepsPlanted++;
        }
      }
      prev = g;
    }
    out.push(`v=${v} h=${h} maxSlide/frame=${maxSlide.toFixed(2)} plantedPairs=${stepsPlanted} run=${prev!.run.toFixed(2)}`);
  }
  return out;
}

export function draw(): void {}
