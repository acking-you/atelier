/**
 * Part 3 helpers, the journey (127.527 to 147.527): drawn animation, clips of
 * art/shots/p5_road.json (key frames in art/spec/p5_road.json, road_*). As built:
 *
 *   A 127.527  station   road_sta (127.527 to 131.97, tail 0.1; road_sta_a to road_sta_b, locked off):
 *                        out of the white (code: the white clears by 128.38), the county station in
 *                        late-summer gold; Grandma large in the foreground from behind her shoulder,
 *                        waving with her right arm; the Student inside the last carriage, framed by
 *                        his window, waving back with one hand; the train pulls out to the right
 *                        along its rails until its end has passed (131.3); her hand to her chest.
 *   B 131.97   window    road_win (131.97 to 137.29, tail 0.1; road_win_a to road_win_b, locked off
 *                        inside the carriage): the country slides past right to left; the Boy runs
 *                        left along a ridge holding his hat on and leaves the window (135.6); the
 *                        Student leans in (133.1), his hand on the glass (133.8); a cutting slope.
 *   C 137.29   tunnel    road_tun_1 (137.29 to 140.39; road_tun_a to road_tun_m) then road_tun_2
 *                        (140.39 to 147.527, tail 0.1; road_tun_m to road_tun_b), locked off: the
 *                        Boy's face in the black glass gives way to his own (138.65); his hand on
 *                        the glass (140.3); his head bowed (144.75); the far end's light. Code draws
 *                        the tunnel lamps on the beats (a streak in the black glass, their light
 *                        sweeping over the carriage) and the white (146.75 to 147.527).
 */
import type {Frame} from '../kit/frame';
import {clamp, lerp, smooth} from '../kit/core';
import {BEAT0, BEAT_S} from '../kit/timeline';
import {clipShot} from '../kit/art';

const A_T0 = 127.527;
const stationClip = clipShot('road_sta');

export function station(F: Frame): void {
  F.post.fadeCol = [1, 0.98, 0.95];
  F.post.fade = 1 - smooth(clamp((F.t - A_T0) / 0.85));
  stationClip(F);
}

export const windowSeat = clipShot('road_win');

// ---- C, 137.29 - 147.527: the tunnel ----------------------------------------------------------------
/** The far end's light begins. */
const C_OUT = 146.75;
/** The black glass in road_tun_a (film px), and the height the lamps streak past at. */
const GLASS = {x0: 40, y0: 180, x1: 1260, y1: 660};
const STREAK_Y = 292;
const tunnelClip = clipShot('road_tun_1', 'road_tun_2');

export function tunnel(F: Frame): void {
  const t = F.t;
  const out = smooth(clamp((t - C_OUT) / (147.527 - C_OUT)));
  const beat = (t - BEAT0) / BEAT_S;
  const u = beat - Math.floor(beat);
  const lampK = Math.exp(-u * 3.0);
  tunnelClip(F);
  F.screen(() => {
    const c = F.ctx;
    c.save();
    c.globalCompositeOperation = 'screen';
    // a tunnel lamp streaking past outside the black glass on every beat, right to left
    c.save();
    c.beginPath();
    c.rect(GLASS.x0, GLASS.y0, GLASS.x1 - GLASS.x0, GLASS.y1 - GLASS.y0);
    c.clip();
    c.translate(lerp(GLASS.x1 + 140, GLASS.x0 - 140, u), STREAK_Y);
    c.scale(4, 1);
    const g = c.createRadialGradient(0, 0, 2, 0, 0, 60);
    g.addColorStop(0, `rgba(255,220,160,${(0.7 * (1 - out)).toFixed(3)})`);
    g.addColorStop(0.4, `rgba(255,200,130,${(0.25 * (1 - out)).toFixed(3)})`);
    g.addColorStop(1, 'rgba(255,214,150,0)');
    c.fillStyle = g;
    c.fillRect(-70, -70, 140, 140);
    c.restore();
    // its light sweeping over the carriage, right to left, on the beat
    const x = lerp(2300, -500, u);
    const s = c.createLinearGradient(x - 420, 0, x + 420, 0);
    s.addColorStop(0, 'rgba(255,207,134,0)');
    s.addColorStop(0.5, `rgba(255,207,134,${(0.16 * (1 - out) * lampK).toFixed(3)})`);
    s.addColorStop(1, 'rgba(255,207,134,0)');
    c.fillStyle = s;
    c.fillRect(0, 0, 1920, 1080);
    c.restore();
  });
  // the far end of the tunnel: the light floods in and the frame goes white on the bar
  if (out > 0) {
    F.post.fadeCol = [1, 0.98, 0.95];
    F.post.fade = Math.pow(clamp((t - C_OUT) / (147.527 - C_OUT)), 1.4);
    F.post.bright = 1 + out * 0.5;
  }
}
