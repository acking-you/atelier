// Shared by still.mjs, render.mjs and pops.mjs: a Vite server for render.html, a WebSocket that
// receives raw frames from the pages' relay (src/relay.ts; a fetch upload of 8 MB frames runs at a
// quarter of its speed), headless Edge pages, ffmpeg helpers. Node 22+.
import {spawn, spawnSync} from 'node:child_process';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {createServer} from 'vite';
import {chromium} from 'playwright-core';
import {WebSocketServer} from 'ws';

export const BC = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
export const ROOT = path.resolve(BC, '..');
export const FFMPEG = process.env.FFMPEG || 'ffmpeg';
export const FPS = 30;

/** Start Vite on a free port for render.html. */
export async function serve() {
  const server = await createServer({
    configFile: path.join(BC, 'vite.config.ts'),
    root: BC,
    logLevel: 'error',
    server: {port: 0, strictPort: false, hmr: false},
  });
  await server.listen();
  const url = server.resolvedUrls.local[0];
  return {server, url};
}

/** A WebSocket the pages send their frames to. A page first sends {"chunk": i, "f0": n} as text, then
 *  one binary message per frame in order; each is handed to sink(chunk, n, bytes) and acknowledged
 *  once sink resolves (that is the backpressure). Errors reach the page as a text "error: ...". */
export async function frameSocket(sink) {
  const wss = new WebSocketServer({host: '127.0.0.1', port: 0, maxPayload: 64 << 20});
  await new Promise((resolve) => wss.on('listening', resolve));
  wss.on('connection', (ws) => {
    let chunk = -1;
    let n = 0;
    let queue = Promise.resolve();
    ws.on('message', (data, isBinary) => {
      if (!isBinary) {
        const h = JSON.parse(String(data));
        chunk = h.chunk;
        n = h.f0;
        return;
      }
      const f = n++;
      queue = queue.then(() => sink(chunk, f, data)).then(() => ws.send('ok'), (e) => ws.send(`error: ${e.message}`));
    });
  });
  return {port: wss.address().port, close: () => new Promise((resolve) => wss.close(resolve))};
}

export async function browser() {
  // 2D canvas in software: on the GPU a frame's pixels depended on what the page had drawn before
  // (the subway doorway drawn cold and after 45 other frames differed by up to 85 levels), so chunks
  // and slices did not agree; in software every frame is the same in any order, about as fast
  return chromium.launch({
    channel: 'msedge',
    headless: true,
    args: ['--disable-accelerated-2d-canvas', '--disable-background-timer-throttling',
      '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'],
  });
}

/** A page with render.html loaded and window.bc ready. */
export async function page(b, url, opts = {}) {
  const p = await b.newPage({viewport: {width: 1920, height: 1080}});
  const errors = [];
  // a part that fails to load is reported by the page (bc.problems()); its failed request is noise
  const partRequest = (u) => /\/src\/acts\/[^/]+\.ts/.test(u);
  p.on('pageerror', (e) => errors.push(String(e)));
  p.on('console', (m) => {
    if (m.type() === 'error') errors.push(m.text());
  });
  p.on('requestfailed', (r) => {
    if (!partRequest(r.url())) errors.push(`request failed: ${r.url()}`);
  });
  p.on('response', (r) => {
    if (r.status() >= 400 && !r.url().endsWith('/favicon.ico') && !partRequest(r.url())) {
      errors.push(`HTTP ${r.status()}: ${r.url()}`);
    }
  });
  await p.goto(new URL('render.html', url).href);
  try {
    await p.waitForFunction(() => window.bc !== undefined, null, {timeout: 60000});
  } catch (e) {
    throw new Error(`render.html did not start:\n${errors.join('\n')}`);
  }
  await p.evaluate((o) => window.bc.ready(o), {lyrics: opts.lyrics ?? null, fonts: opts.fonts ?? [],
    proof: opts.proof ?? null});
  /** Parts that did not load or overlap (src/film/registry.ts): the other parts still draw. */
  p.bcProblems = await p.evaluate(() => window.bc.problems());
  if (!opts.quiet) for (const msg of p.bcProblems) console.error(`[parts] ${msg}`);
  // the console line of a failed request carries no URL; the response handler above names it
  p.bcErrors = {
    get length() {
      return errors.filter((e) => !e.startsWith('Failed to load resource')).length;
    },
    join(sep) {
      return errors.filter((e) => !e.startsWith('Failed to load resource')).join(sep);
    },
  };
  return p;
}

/** The URL render.html fetches the LRC from (Vite serves files outside its root under /@fs/). */
export function lyricsUrl(arg) {
  if (!arg) return null;
  if (arg === 'placeholder') return 'placeholder';
  return '/@fs' + path.resolve(arg);
}

export function args(argv, spec) {
  const out = {};
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (!a.startsWith('--')) continue;
    const k = a.slice(2);
    if (spec[k] === 'flag') out[k] = true;
    else if (spec[k] === 'opt') {
      const v = argv[i + 1];
      if (v === undefined || v.startsWith('--')) out[k] = '';
      else {
        out[k] = v;
        i++;
      }
    } else {
      out[k] = argv[++i];
    }
  }
  return out;
}

// ---- ffmpeg -------------------------------------------------------------------------------------
export function encoderArgs(draft, fps) {
  const color = ['-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv'];
  const vf = ['-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,' +
    'setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv'];
  if (draft) {
    return [...vf, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'veryfast', '-crf', '23',
      '-g', String(fps * 2), '-x264-params', 'open-gop=0', ...color];
  }
  return [...vf, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'slow', '-crf', '16',
    '-x264-params', 'aq-mode=3:keyint=60:min-keyint=60:scenecut=0:open-gop=0', '-bf', '2', ...color];
}

/** Frame ranges [a, b) on GOP boundaries (so the concat is a clean stream copy), dealt out evenly. */
export function planChunks(f0, f1, step, workers) {
  const gop = 60;
  const gops = Math.max(1, Math.ceil((f1 - f0) / gop));
  const n = Math.max(1, Math.min(workers, gops));
  const out = [];
  let a = f0;
  for (let i = 0; i < n; i++) {
    const size = (Math.floor(gops / n) + (i < gops % n ? 1 : 0)) * gop;
    const b = Math.min(f1, a + size);
    if (a < b) out.push([a, b]);
    a = b;
  }
  return out;
}

export function ffmpeg(argv) {
  const r = spawnSync(FFMPEG, ['-hide_banner', '-loglevel', 'error', '-y', ...argv], {encoding: 'utf8'});
  if (r.status !== 0) throw new Error(`ffmpeg failed: ${r.stderr}`);
}

export function encoder(out, w, h, fps, draft) {
  const p = spawn(FFMPEG, ['-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba',
    '-s', `${w}x${h}`, '-r', String(fps), '-i', '-', '-an', ...encoderArgs(draft, fps), out],
  {stdio: ['pipe', 'inherit', 'inherit']});
  const done = new Promise((resolve, reject) => p.on('close', (code) => (code === 0 ? resolve() : reject(new Error(`ffmpeg exit ${code}`)))));
  return {
    proc: p,
    done: done.then(() => undefined),
    write(buf) {
      return new Promise((resolve, reject) => {
        if (p.stdin.write(buf)) resolve();
        else p.stdin.once('drain', resolve);
      });
    },
    end() {
      p.stdin.end();
      return done;
    },
  };
}

/** Facts of a finished file: video frames (packets), start, duration, streams. */
export function probe(file) {
  const r = spawnSync('ffprobe', ['-v', 'error', '-count_packets', '-show_entries',
    'format=start_time,duration:stream=codec_type,codec_name,width,height,r_frame_rate,nb_read_packets,start_time',
    '-of', 'json', file], {encoding: 'utf8'});
  if (r.status !== 0) throw new Error(`ffprobe failed: ${r.stderr}`);
  return JSON.parse(r.stdout);
}

/** Raise unless the file holds exactly `frames` video frames, starts at zero and has audio if asked. */
export function checkContainer(file, frames, wantAudio) {
  const info = probe(file);
  const v = info.streams.find((s) => s.codec_type === 'video');
  const a = info.streams.find((s) => s.codec_type === 'audio');
  const got = Number(v?.nb_read_packets);
  const starts = [info.format.start_time, v?.start_time, a?.start_time].filter((x) => x !== undefined).map(Number);
  const start = Math.max(...starts.map(Math.abs));
  if (start > 1e-6) throw new Error(`${file}: starts at ${start} s, expected 0`);
  if (got !== frames) throw new Error(`${file}: ${got} video frames, expected ${frames}`);
  if (wantAudio && !a) throw new Error(`${file}: no audio stream`);
  return {frames: got, start, duration: Number(info.format.duration), video: v && `${v.codec_name} ${v.width}x${v.height} ${v.r_frame_rate}`,
    audio: a ? a.codec_name : null};
}
