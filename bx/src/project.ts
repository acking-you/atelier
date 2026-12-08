import {makeProject} from '@motion-canvas/core';
import audio from '../../reference/buchongfeng/buchongfeng.mp3';
import film from './mc/film?scene';

export default makeProject({
  scenes: [film],
  audio,
});
