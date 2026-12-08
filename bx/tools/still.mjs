// Stills and contact sheets of the film, drawn headless by the same code the editor shows.
//
//   node tools/still.mjs --t 61.2 --out _review/x.jpg [--scale 0.5] [--debug] [--lyrics placeholder]
//   node tools/still.mjs --times 10,20,30 --out _review/v1     # one JPEG per time: _review/v1_010.00.jpg ...
// A still is written as PNG when --out ends in .png, JPEG otherwise (review images: keep them JPEG).
//   node tools/still.mjs --sheet 0:72 --n 24 [--cols 6] --out _review/act1.jpg
//   node tools/still.mjs --proof people --t 2 --scale 1 --out _review/people.png   # a kit proof (src/proofs/)
//   node tools/still.mjs --t 11.2 --scale 1 --clean --out _review/key.png  # the bare 16:9 picture (a key frame)
import fs from 'node:fs';
import path from 'node:path';
import {args, browser, lyricsUrl, page, serve} from './lib.mjs';
import data from '../../bc/data/timeline.json' with {type: 'json'};

const a = args(process.argv.slice(2), {t: 'val', times: 'val', sheet: 'val', n: 'val', cols: 'val', out: 'val',
  scale: 'val', debug: 'flag', lyrics: 'val', tile: 'val', proof: 'val', clean: 'flag'});
if (!a.out) throw new Error('--out is required');
const {server, url} = await serve();
const b = await browser();
try {
  const p = await page(b, url, {lyrics: lyricsUrl(a.lyrics), proof: a.proof || null});
  const save = (file, dataUrl) => {
    fs.mkdirSync(path.dirname(path.resolve(file)), {recursive: true});
    fs.writeFileSync(file, Buffer.from(dataUrl.split(',')[1], 'base64'));
    console.log(file);
  };
  const scale = a.scale ? Number(a.scale) : 0.5;
  if (a.sheet) {
    const n = Number(a.n || 12);
    let t0;
    let t1;
    if (a.sheet.includes(':')) [t0, t1] = a.sheet.split(':').map(Number);
    else {
      const ids = a.sheet.split(',');
      t0 = data.sections.find((s) => s.id === ids[0]).t0;
      t1 = data.sections.find((s) => s.id === ids[ids.length - 1]).t1;
    }
    if (!a.proof) t1 = Math.min(t1, data.meta.duration - 0.05);
    const times = Array.from({length: n}, (_, i) => t0 + ((t1 - t0) * (i + 0.5)) / n);
    save(a.out, await p.evaluate(([ts, c, w]) => window.bc.sheet(ts, c, w), [times, Number(a.cols || 4), Number(a.tile || 480)]));
  } else if (a.times) {
    for (const t of a.times.split(',').map(Number)) {
      save(`${a.out}_${t.toFixed(2).padStart(6, '0')}.jpg`,
        await p.evaluate(([tt, s, d]) => window.bc.still(tt, s, d, 'jpeg'), [t, scale, !!a.debug]));
    }
  } else {
    const fmt = a.out.endsWith('.png') ? 'png' : 'jpeg';
    save(a.out, await p.evaluate(([tt, s, d, f, c]) => window.bc.still(tt, s, d, f, c),
      [Number(a.t), scale, !!a.debug, fmt, !!a.clean]));
  }
  for (const msg of await p.evaluate(() => window.bc.problems())) {
    if (!p.bcProblems.includes(msg)) console.error(`[art] ${msg}`);
  }
  if (p.bcErrors.length) console.error(p.bcErrors.join('\n'));
} finally {
  await b.close();
  await server.close();
}
