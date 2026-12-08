import {Node, NodeProps} from '@motion-canvas/2d';
import {drawAt} from '../film/frame';

export interface StageProps extends NodeProps {
  /** The recording's time in seconds (the scene tweens it linearly from 0). */
  clock: () => number;
}

/** The whole film as one Motion Canvas node: its draw() hands the context to the film's frame
 *  function, so the editor shows exactly what tools/render.mjs encodes. */
export class Stage extends Node {
  private readonly clock: () => number;

  public constructor(props: StageProps) {
    super(props);
    this.clock = props.clock;
  }

  protected override draw(context: CanvasRenderingContext2D): void {
    context.save();
    context.translate(-960, -540);
    const t = this.clock();
    drawAt(context, t, Math.round(t * 30));
    context.restore();
    this.drawChildren(context);
  }
}
