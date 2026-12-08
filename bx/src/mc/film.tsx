import {makeScene2D} from '@motion-canvas/2d';
import {createSignal, linear} from '@motion-canvas/core';
import {loaded} from '../film/registry';
import {DURATION} from '../kit/timeline';
import {Stage} from './Stage';

/** One scene, one clock: every picture is a function of the recording's time. */
export default makeScene2D(function* (view) {
  yield loaded; // the parts load as separate modules (film/registry)
  const time = createSignal(0);
  view.add(<Stage clock={() => time()} />);
  yield* time(DURATION, DURATION, linear);
});
