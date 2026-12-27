/** One movement vector from keyboard, gamepad and touch/mouse drag (virtual stick). */
const KEYS = {
  ArrowLeft: [-1, 0], KeyA: [-1, 0],
  ArrowRight: [1, 0], KeyD: [1, 0],
  ArrowUp: [0, -1], KeyW: [0, -1],
  ArrowDown: [0, 1], KeyS: [0, 1],
};
const STICK_RADIUS = 60;

export function createInput(target) {
  const held = new Set();
  let drag = null;

  window.addEventListener('keydown', (event) => {
    if (event.code in KEYS) {
      held.add(event.code);
      event.preventDefault();
    }
  });
  window.addEventListener('keyup', (event) => held.delete(event.code));
  window.addEventListener('blur', () => held.clear());

  target.addEventListener('pointerdown', (event) => {
    drag = { id: event.pointerId, x: event.clientX, y: event.clientY, dx: 0, dy: 0 };
    target.setPointerCapture(event.pointerId);
  });
  target.addEventListener('pointermove', (event) => {
    if (drag && event.pointerId === drag.id) {
      drag.dx = event.clientX - drag.x;
      drag.dy = event.clientY - drag.y;
    }
  });
  const release = (event) => {
    if (drag && event.pointerId === drag.id) drag = null;
  };
  target.addEventListener('pointerup', release);
  target.addEventListener('pointercancel', release);

  return {
    axis() {
      let x = 0;
      let y = 0;
      for (const code of held) {
        x += KEYS[code][0];
        y += KEYS[code][1];
      }
      const pad = navigator.getGamepads?.().find(Boolean);
      if (pad) {
        if (Math.abs(pad.axes[0]) > 0.2) x += pad.axes[0];
        if (Math.abs(pad.axes[1]) > 0.2) y += pad.axes[1];
      }
      if (drag) {
        x += drag.dx / STICK_RADIUS;
        y += drag.dy / STICK_RADIUS;
      }
      const length = Math.hypot(x, y);
      return length > 1 ? { x: x / length, y: y / length } : { x, y };
    },
  };
}
