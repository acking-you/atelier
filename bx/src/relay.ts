/**
 * The SharedWorker between the headless page and the render tool's frame socket (headless.ts,
 * chunk). Playwright watches every WebSocket a page or its dedicated workers open and copies each
 * message to Node over CDP, as base64: 11 MB for every 1080p frame. In the first whole-film render
 * the last frame was drawn at 690 s and the file was done at 1040 s, Node reading that copy all the
 * while. Playwright does not attach to shared workers, so the frames go through one. Each
 * connection gets its own socket:
 *
 *   page -> relay   {open: url} | {text: string} | {frame: ArrayBuffer, transferred} | {close: true}
 *   relay -> page   'open', then the socket's replies ('ok' or 'error: ...'), or 'error: ...' when
 *                   the socket fails or closes early
 */
export {};

type Msg = {open?: string; text?: string; frame?: ArrayBuffer; close?: boolean};

self.addEventListener('connect', (e) => {
  const port = (e as MessageEvent).ports[0];
  let ws: WebSocket | null = null;
  let closing = false;
  port.onmessage = (m: MessageEvent<Msg>) => {
    const d = m.data;
    if (d.open) {
      ws = new WebSocket(d.open);
      ws.binaryType = 'arraybuffer';
      ws.onopen = () => port.postMessage('open');
      ws.onmessage = (x) => port.postMessage(x.data);
      ws.onerror = () => port.postMessage('error: the frame socket failed');
      ws.onclose = () => {
        if (!closing) port.postMessage('error: the frame socket closed');
      };
    } else if (d.text !== undefined) {
      ws?.send(d.text);
    } else if (d.frame) {
      ws?.send(d.frame);
    } else if (d.close) {
      closing = true;
      ws?.close();
    }
  };
});
