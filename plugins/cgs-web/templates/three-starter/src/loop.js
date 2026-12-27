/**
 * Fixed-timestep loop: physics runs at STEP, rendering once per frame.
 * The delta is clamped so a background tab does not produce a huge jump.
 */
export const STEP = 1 / 60;

export function createLoop(renderer, update, render) {
  let previous = null;
  let accumulator = 0;

  function frame(time) {
    const seconds = time / 1000;
    const delta = previous === null ? 0 : Math.min(seconds - previous, 0.25);
    previous = seconds;
    accumulator += delta;
    while (accumulator >= STEP) {
      update(STEP);
      accumulator -= STEP;
    }
    render(accumulator / STEP);
  }

  function start() {
    previous = null;
    renderer.setAnimationLoop(frame);
  }

  function stop() {
    renderer.setAnimationLoop(null);
  }

  document.addEventListener('visibilitychange', () => (document.hidden ? stop() : start()));
  return { start, stop };
}
