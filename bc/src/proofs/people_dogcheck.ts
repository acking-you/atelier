// Not a picture: paw slide of the dog's gaits (exports measure()); drawn into a throwaway canvas.
import {Frame} from '../kit/frame';
import {dog} from '../kit/people/animals';

export function measure(ctx: CanvasRenderingContext2D): string[] {
  const out: string[] = [];
  for (const [act, v] of [['walk', 170], ['trot', 300], ['run', 520]] as const) {
    let worst = 0;
    let pairs = 0;
    let prev: Array<[number, number]> | null = null;
    for (let f = 0; f < 120; f++) {
      const t = f / 30;
      const F = new Frame(ctx, t, f);
      const d = v * t;
      const a = dog(F, {x: 100 + d, y: 500, h: 100, facing: 1, act, dist: d, t});
      const paws = a.paws!.map((p) => [p[0], p[1]] as [number, number]);
      if (prev) for (let k = 0; k < 4; k++) {
        if (paws[k][1] >= 499.99 && prev[k][1] >= 499.99) {
          worst = Math.max(worst, Math.abs(paws[k][0] - prev[k][0]));
          pairs++;
        }
      }
      prev = paws;
    }
    out.push(act + ': worst planted-paw slide per frame ' + worst.toFixed(3) + ' over ' + pairs + ' pairs');
  }
  return out;
}
export function draw(): void {}
