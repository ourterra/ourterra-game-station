/** One direction from keyboard, gamepad and a held finger or mouse button. */
const KEYS = {
  ArrowLeft: [-1, 0], KeyA: [-1, 0],
  ArrowRight: [1, 0], KeyD: [1, 0],
  ArrowUp: [0, -1], KeyW: [0, -1],
  ArrowDown: [0, 1], KeyS: [0, 1],
};
const RESTART = new Set(['Enter', 'KeyR']);

export function createInput(app, world) {
  const held = new Set();
  let pointer = null; // { id, x, y } in world coordinates
  let restart = false;
  let padA = false;

  window.addEventListener('keydown', (event) => {
    if (event.code in KEYS) {
      held.add(event.code);
      event.preventDefault();
    }
    if (RESTART.has(event.code) && !event.repeat) restart = true;
  });
  window.addEventListener('keyup', (event) => held.delete(event.code));
  window.addEventListener('blur', () => {
    held.clear();
    pointer = null;
  });

  const point = (event) => ({ id: event.pointerId, ...world.toLocal(event.global) });
  app.stage.eventMode = 'static';
  app.stage.hitArea = app.screen;
  app.stage.on('pointerdown', (event) => {
    pointer = point(event);
    restart = true;
  });
  app.stage.on('pointermove', (event) => {
    if (pointer && event.pointerId === pointer.id) pointer = point(event);
  });
  const release = (event) => {
    if (pointer && event.pointerId === pointer.id) pointer = null;
  };
  app.stage.on('pointerup', release);
  app.stage.on('pointerupoutside', release);
  app.stage.on('pointercancel', release);

  const pads = () => [...(navigator.getGamepads?.() ?? [])].filter((pad) => pad?.mapping === 'standard');

  return {
    direction(from) {
      let x = 0;
      let y = 0;
      for (const code of held) {
        x += KEYS[code][0];
        y += KEYS[code][1];
      }
      for (const pad of pads()) {
        const [px, py] = pad.axes;
        if (px * px + py * py > 0.04) {
          x += px;
          y += py;
        }
      }
      if (pointer) {
        const dx = pointer.x - from.x;
        const dy = pointer.y - from.y;
        const distance = Math.hypot(dx, dy);
        if (distance > 8) {
          x = dx / distance;
          y = dy / distance;
        }
      }
      return [x, y];
    },

    /** True once per press of Enter, R, the A button, or a tap. */
    takeRestart() {
      const down = pads().some((pad) => pad.buttons[0]?.pressed);
      const pressed = restart || (down && !padA);
      padA = down;
      restart = false;
      return pressed;
    },
  };
}
