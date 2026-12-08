// Render the film (or a slice) to H.264 and mux the original recording.
//
//   node tools/render.mjs --out ../output/buchongfeng-mv.mp4 --audio [--lyrics LRC|placeholder]
//                         [--draft] [--t0 S --t1 S] [--workers N] [--proof NAME]
//
// Each worker is a headless Edge page that draws its GOP-aligned range of frames with the film's
// own code (render.html) and sends them raw over a WebSocket (from a SharedWorker, src/relay.ts says
// why) to this process, which pipes them into one x264 encoder per chunk. The chunks are joined with
// a stream copy; --audio muxes the recording from
// audio time t0 as AAC 320k, padded or cut to the picture. The container is checked before the
// file is called done. Final: 1920x1080, 30 fps. --draft: 960x540, 30 fps, faster encoder.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {FPS, ROOT, args, browser, checkContainer, encoder, ffmpeg, frameSocket, lyricsUrl, page, planChunks, serve} from './lib.mjs';
import data from '../../bc/data/timeline.json' with {type: 'json'};

const a = args(process.argv.slice(2), {out: 'val', t0: 'val', t1: 'val', draft: 'flag', workers: 'val',
  audio: 'flag', lyrics: 'val', proof: 'val'});
if (!a.out) throw new Error('--out is required');
const out = path.resolve(a.out);
const draft = !!a.draft;
const scale = draft ? 0.5 : 1;
const w = Math.round(1920 * scale);
const h = Math.round(1080 * scale);
const nFrames = data.meta.n_frames;
const f0 = a.t0 ? Math.max(0, Math.floor(Number(a.t0) * FPS)) : 0;
const f1 = a.t1 ? Math.min(nFrames, Math.ceil(Number(a.t1) * FPS)) : nFrames;
const workers = Number(a.workers || Math.max(1, Math.min(8, os.cpus().length - 4)));
const ranges = planChunks(f0, f1, 1, workers);
const work = path.join(path.dirname(out), `.${path.basename(out, '.mp4')}_chunks`);
fs.mkdirSync(work, {recursive: true});
for (const f of fs.readdirSync(work)) fs.unlinkSync(path.join(work, f));

const encoders = ranges.map((_, i) => encoder(path.join(work, `chunk_${String(i).padStart(3, '0')}.mp4`), w, h, FPS, draft));
const next = ranges.map(([r0]) => r0);
const sock = await frameSocket(async (chunk, n, bytes) => {
  if (n !== next[chunk]) throw new Error(`chunk ${chunk}: frame ${n} arrived, expected ${next[chunk]}`);
  if (bytes.length !== w * h * 4) throw new Error(`frame ${n}: ${bytes.length} bytes, expected ${w * h * 4}`);
  next[chunk] = n + 1;
  await encoders[chunk].write(bytes);
});
const {server, url} = await serve();
const final = !draft && !a.t0 && !a.t1 && !a.proof;
const total = f1 - f0;
console.error(`[render] ${total} frames (${f0}..${f1 - 1}) in ${ranges.length} chunks, ${draft ? 'draft' : 'final'} ` +
  `${w}x${h} @ ${FPS} fps, lyrics: ${a.lyrics ? (a.lyrics === 'placeholder' ? 'placeholder' : 'from the LRC file') : 'off'}`);
const wall = performance.now();
const lacking = new Set();
const b = await browser();
let ok = false;
try {
  const timer = setInterval(() => {
    const done = next.reduce((s, v, i) => s + (v - ranges[i][0]), 0);
    const el = (performance.now() - wall) / 1000;
    console.error(`[render] ${done}/${total} frames, ${(done / el).toFixed(1)} fps, ${el.toFixed(0)} s`);
  }, 15000);
  await Promise.all(ranges.map(async ([r0, r1], i) => {
    const p = await page(b, url, {lyrics: lyricsUrl(a.lyrics), proof: a.proof || null, quiet: i > 0});
    // a slice or a draft may be made while another part is broken; the whole film may not
    if (final && p.bcProblems.length) throw new Error(`the film has problems:\n${p.bcProblems.join('\n')}`);
    await p.evaluate((job) => window.bc.chunk(job), {f0: r0, f1: r1, step: 1, scale, chunk: i, port: sock.port});
    if (p.bcErrors.length) throw new Error(p.bcErrors.join('\n'));
    // pictures the frames asked for and bx/art does not have (drawn as hatched boxes)
    for (const msg of await p.evaluate(() => window.bc.problems())) if (!p.bcProblems.includes(msg)) lacking.add(msg);
    await p.close();
    await encoders[i].end();
  }));
  clearInterval(timer);
  ok = true;
} finally {
  await b.close();
  await server.close();
  await sock.close();
  if (!ok) for (const e of encoders) e.proc.kill();
}
for (const msg of lacking) console.error(`[art] ${msg}`);
if (final && lacking.size) throw new Error(`the film asks for ${lacking.size} pictures that bx/art does not have`);
const list = path.join(work, 'list.txt');
fs.writeFileSync(list, ranges.map((_, i) => `file 'chunk_${String(i).padStart(3, '0')}.mp4'\n`).join(''));
const video = path.join(work, 'video.mp4');
ffmpeg(['-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', '-movflags', '+faststart', video]);
checkContainer(video, total, false);
let info;
if (a.audio) {
  const audio = path.join(ROOT, data.meta.audio);
  const tmp = path.join(path.dirname(out), `.${path.basename(out, '.mp4')}.muxing.mp4`);
  ffmpeg(['-i', video, '-ss', (f0 / FPS).toFixed(6), '-i', audio, '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy',
    '-c:a', 'aac', '-b:a', '320k', '-af', 'apad', '-t', (total / FPS).toFixed(6), '-movflags', '+faststart', tmp]);
  info = checkContainer(tmp, total, true);
  fs.renameSync(tmp, out);
} else {
  fs.renameSync(video, out);
  info = checkContainer(out, total, false);
}
for (const f of fs.readdirSync(work)) fs.unlinkSync(path.join(work, f));
fs.rmdirSync(work);
console.log(JSON.stringify({out, frames: total, ...info, wall_s: Number(((performance.now() - wall) / 1000).toFixed(1)),
  chunks: ranges.length, size_mb: Number((fs.statSync(out).size / 1e6).toFixed(2))}, null, 1));
