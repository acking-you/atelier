// Where does the picture jump? Decodes an encoded clip (a draft is enough) and measures every frame
// step: the mean change of the whole picture and of its worst 40 px block (in levels of luma,
// 0..255, at 320x180). A step is listed when it stands out from its neighbourhood (the 31 steps
// round it): the whole picture over 3x the local reference and over 3 levels, or the worst block
// over 3.5x its local reference and over 30 levels. The reference is the 85th percentile of the
// neighbourhood, not its median: the actors are drawings held for two to four frames, so most steps
// are nearly nothing and the ordinary change of drawing must not count as a jump. Steps within a
// frame of a declared cut (the parts' CUTS and part starts) are marked "cut"; everything else is a
// pop to look at.
// It also lists holds: while the picture moves (a local median step over 1.5 levels), a step under
// a third of it is a frame that hardly changed, a stutter in the motion (a time quantised too coarse,
// a doubled frame); those should not exist outside a cut.
//
//   node tools/pops.mjs ../output/draft.mp4 [--t0 S] [--top 20]
//   (--t0: the --t0 the slice was rendered with; render.mjs starts a slice on the frame
//   floor(t0 * 30), so the same snapping is done here and the cuts line up with the frames)
import {spawnSync} from 'node:child_process';
import {FFMPEG, FPS, args, browser, page, serve} from './lib.mjs';

const argv = process.argv.slice(2);
const file = argv.find((x) => !x.startsWith('--') && argv[argv.indexOf(x) - 1] !== '--t0' && argv[argv.indexOf(x) - 1] !== '--top');
const a = args(argv, {t0: 'val', top: 'val'});
if (!file) throw new Error('usage: node tools/pops.mjs CLIP.mp4 [--t0 S] [--top N]');
const t0 = Math.floor(Number(a.t0 || 0) * FPS + 1e-6) / FPS;
const w = 320;
const h = 180;
const raw = spawnSync(FFMPEG, ['-hide_banner', '-loglevel', 'error', '-i', file, '-vf', `scale=${w}:${h},format=gray`,
  '-f', 'rawvideo', '-'], {maxBuffer: 2 ** 32}).stdout;
const n = Math.floor(raw.length / (w * h));
const fps = Number((spawnSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate',
  '-of', 'csv=p=0', file], {encoding: 'utf8'}).stdout.trim().split('/').map(Number).reduce((x, y) => x / y)));
const B = 40;
const mean = [];
const worst = [];
for (let i = 1; i < n; i++) {
  const A0 = (i - 1) * w * h;
  const A1 = i * w * h;
  let s = 0;
  const blocks = new Float64Array(Math.ceil(w / B) * Math.ceil(h / B));
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const d = Math.abs(raw[A1 + y * w + x] - raw[A0 + y * w + x]);
      s += d;
      blocks[Math.floor(y / B) * Math.ceil(w / B) + Math.floor(x / B)] += d;
    }
  }
  mean.push(s / (w * h));
  worst.push(Math.max(...blocks) / (B * B));
}
const {server, url} = await serve();
const b = await browser();
let cutList = [];
try {
  const p = await page(b, url);
  cutList = await p.evaluate(() => window.bc.cuts());
} finally {
  await b.close();
  await server.close();
}
const median = (v, i) => {
  const s = v.slice(Math.max(0, i - 10), i + 11).sort((x, y) => x - y);
  return s[Math.floor(s.length / 2)];
};
const high = (v, i) => {
  const s = v.slice(Math.max(0, i - 15), i + 16).sort((x, y) => x - y);
  return s[Math.floor(s.length * 0.85)];
};
const rows = [];
for (let i = 0; i < mean.length; i++) {
  const t = t0 + (i + 1) / fps;
  const m = high(mean, i);
  const wm = high(worst, i);
  const pop = (mean[i] > 3 * m && mean[i] > 3) || (worst[i] > 3.5 * wm && worst[i] > 30);
  if (!pop) continue;
  const isCut = cutList.some((c) => Math.abs(c - t) <= 1.5 / fps);
  rows.push({t: Number(t.toFixed(3)), mean: Number(mean[i].toFixed(2)), worst: Number(worst[i].toFixed(1)), cut: isCut});
}
const pops = rows.filter((r) => !r.cut);
console.log(`${file}: ${n} frames at ${fps} fps from t=${t0}; ${rows.length} jumps, ${pops.length} not at a declared cut`);
for (const r of rows.slice(0, Number(a.top || 40))) {
  console.log(`  ${r.cut ? 'cut' : 'POP'}  t ${r.t.toFixed(3)}  mean ${r.mean}  worst block ${r.worst}`);
}
const holds = [];
for (let i = 0; i < mean.length; i++) {
  const t = t0 + (i + 1) / fps;
  const m = median(mean, i);
  if (m > 1.5 && mean[i] < m / 3 && !cutList.some((c) => Math.abs(c - t) <= 2.5 / fps)) {
    holds.push(`${t.toFixed(3)} (${mean[i].toFixed(2)} of ${m.toFixed(2)})`);
  }
}
console.log(`  ${holds.length} holds in moving picture${holds.length ? ': ' + holds.slice(0, Number(a.top || 40)).join(', ') : ''}`);
// nothing at all moving for two seconds or more: meant (a panel, a held photograph) or a dead picture?
const still = [];
for (let i = 0, from = -1; i <= mean.length; i++) {
  const idle = i < mean.length && mean[i] < 0.02;
  if (idle && from < 0) from = i;
  if (!idle && from >= 0) {
    if ((i - from) / fps >= 2) still.push(`${(t0 + from / fps).toFixed(2)}-${(t0 + i / fps).toFixed(2)}`);
    from = -1;
  }
}
console.log(`  ${still.length} stretches where nothing moves for 2 s or more${still.length ? ': ' + still.join(', ') : ''}`);
const quiet = mean.slice().sort((x, y) => x - y);
console.log(`  median step ${quiet[Math.floor(quiet.length / 2)].toFixed(2)} levels, 99th percentile ${quiet[Math.floor(quiet.length * 0.99)].toFixed(2)}`);
