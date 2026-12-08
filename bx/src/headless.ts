/**
 * The page tools/render.mjs and tools/still.mjs drive (render.html). It exposes window.bc:
 *
 *   await bc.ready({lyrics})                    lyrics: null, 'placeholder' or the LRC file's URL
 *   bc.still(t, scale) -> PNG data URL          one frame at time t
 *   bc.sheet(times, cols, tileW) -> JPEG URL    a contact sheet, each tile labelled with its time
 *   await bc.chunk({f0, f1, step, scale, chunk, port}) frames f0..f1 sent raw (RGBA) over the render
 *                                               tool's WebSocket on 127.0.0.1:port, through the
 *                                               SharedWorker in relay.ts (why: see there)
 *   bc.problems() -> string[]                   parts that did not load or overlap (film/registry)
 *
 * With ready({proof: 'name'}) every call draws src/proofs/<name>.ts instead of the film: a kit piece
 * on its own (model sheets, motion tests), at the same times and through the same finish.
 */
import {drawAt, drawFrame} from './film/frame';
import type {Frame} from './kit/frame';
import {Lyrics} from './film/text';
import {sectionAt} from './kit/timeline';
import {cuts, loaded, parts, problems} from './film/registry';
import {H, W} from './kit/core';
import {artProblems, settle, trim} from './kit/art';

const canvas = document.getElementById('c') as HTMLCanvasElement;
let lyrics: Lyrics | null = null;
let proof: ((F: Frame) => void) | null = null;
const proofs = import.meta.glob('./proofs/*.ts') as Record<string, () => Promise<{draw: (F: Frame) => void}>>;

function context(scale: number): CanvasRenderingContext2D {
  const w = Math.round(W * scale);
  const h = Math.round(H * scale);
  if (canvas.width !== w || canvas.height !== h) {
    canvas.width = w;
    canvas.height = h;
  }
  const ctx = canvas.getContext('2d', {alpha: false}) as CanvasRenderingContext2D;
  ctx.setTransform(scale, 0, 0, scale, 0, 0);
  ctx.imageSmoothingQuality = 'high';
  return ctx;
}

async function ready(opts: {lyrics?: string | null; fonts?: string[]; proof?: string | null}): Promise<boolean> {
  await loaded;
  if (opts.proof) {
    const load = proofs[`./proofs/${opts.proof}.ts`];
    if (!load) throw new Error(`no proof src/proofs/${opts.proof}.ts (have: ${Object.keys(proofs).join(', ')})`);
    proof = (await load()).draw;
  } else {
    proof = null;
  }
  if (opts.lyrics === 'placeholder') lyrics = new Lyrics(null);
  else if (opts.lyrics) lyrics = new Lyrics(await (await fetch(opts.lyrics)).text());
  else lyrics = null;
  for (const f of opts.fonts ?? []) await document.fonts.load(f, '长大是一件无人生还的事情');
  await document.fonts.ready;
  return true;
}

/** Draw until the frame has every picture it asks for (kit/art.ts loads them on first use). */
async function drawSettled(draw: () => void): Promise<void> {
  for (let i = 0; i < 8; i++) {
    draw();
    const more = settle();
    if (!more) return;
    await more;
  }
  draw();
}

async function still(t: number, scale = 0.5, debug = false, format: 'png' | 'jpeg' = 'png', clean = false):
  Promise<string> {
  const ctx = context(scale);
  await drawSettled(() => drawAt(ctx, t, Math.round(t * 30), {lyrics, debug, proof, clean}));
  return format === 'jpeg' ? canvas.toDataURL('image/jpeg', 0.9) : canvas.toDataURL('image/png');
}

async function sheet(times: number[], cols = 4, tileW = 480): Promise<string> {
  const scale = tileW / W;
  const tileH = Math.round(H * scale);
  const rows = Math.ceil(times.length / cols);
  const out = document.createElement('canvas');
  out.width = cols * tileW;
  out.height = rows * tileH;
  const oc = out.getContext('2d')!;
  for (let i = 0; i < times.length; i++) {
    const t = times[i];
    const ctx = context(scale);
    await drawSettled(() => drawAt(ctx, t, Math.round(t * 30), {lyrics, proof}));
    const x = (i % cols) * tileW;
    const y = Math.floor(i / cols) * tileH;
    oc.drawImage(canvas, x, y);
    oc.fillStyle = 'rgba(0,0,0,0.75)';
    oc.fillRect(x, y, 128, 18);
    oc.fillStyle = '#fff';
    oc.font = '12px Menlo, monospace';
    oc.fillText(`${t.toFixed(2)} ${proof ? '' : sectionAt(t).id}`, x + 4, y + 13);
  }
  return out.toDataURL('image/jpeg', 0.88);
}

async function chunk(job: {f0: number; f1: number; step: number; scale: number; chunk: number; port: number}):
  Promise<number> {
  const ctx = context(job.scale);
  // the pages share one relay (Vite only takes static worker options); each connection has its socket
  const relay = new SharedWorker(new URL('./relay.ts', import.meta.url), {type: 'module'});
  const port = relay.port;
  await new Promise<void>((resolve, reject) => {
    relay.onerror = () => reject(new Error('the frame relay did not start'));
    port.onmessage = (e) => (e.data === 'open' ? resolve() : reject(new Error(String(e.data))));
    port.postMessage({open: `ws://127.0.0.1:${job.port}`});
  });
  port.postMessage({text: JSON.stringify({chunk: job.chunk, f0: job.f0})});
  let acks = 0;
  let failure: string | null = null;
  const waiters: Array<() => void> = [];
  port.onmessage = (e) => {
    if (e.data !== 'ok') failure = String(e.data);
    acks++;
    waiters.shift()?.();
  };
  // every ack wakes one waiter; wait on until k have come (or a failure, after which none may)
  const acked = async (k: number) => {
    while (acks < k && !failure) await new Promise<void>((r) => waiters.push(r));
  };
  let n = 0;
  for (let f = job.f0; f < job.f1; f += job.step) {
    await drawSettled(() => drawFrame(ctx, f, {lyrics, proof}));
    if (n % 30 === 0) trim(f);
    const px = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
    await acked(n - 1); // at most two frames in flight
    if (failure) throw new Error(failure);
    port.postMessage({frame: px.buffer}, [px.buffer]);
    n++;
  }
  await acked(n); // the tool ends the chunk's encoder when this returns: every frame must be written
  port.postMessage({close: true});
  if (failure) throw new Error(failure);
  return n;
}

(window as unknown as {bc: unknown}).bc = {
  ready, still, sheet, chunk, cuts, problems: () => [...problems(), ...artProblems()],
  parts: () => parts().map((p) => ({name: p.name, t0: p.t0, t1: p.t1})),
};
