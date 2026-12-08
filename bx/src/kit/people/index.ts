/**
 * The people kit: cartoon figures in the film's manga line style.
 *
 *   import {person, hero, BOY, FACES, gaitAt, dog} from '../kit/people';
 *
 * rig.ts (pose, views, kinematics), paint.ts (the pen: ink, cel shadow, rim, selfLight), head.ts and
 * face.ts (heads, hair, the cowlick, expressions, blinks), figure.ts (person()), wear.ts (hats,
 * backpacks, neckwear), motion.ts (walks and runs without foot slide), actions.ts (poses of time),
 * cast.ts (the characters), props.ts, animals.ts (大黄 and the cat), crowd.ts.
 */
export * from './rig';
export * from './face';
export {person} from './figure';
export type {Anchors, Outfit, PersonOpts, Spec} from './figure';
export * from './cast';
export * from './motion';
export * from './actions';
export * from './props';
export * from './animals';
export * from './crowd';
export {SUMMER} from './paint';
