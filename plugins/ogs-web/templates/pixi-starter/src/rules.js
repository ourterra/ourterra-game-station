/** Game rules only: no PixiJS here, so `npm test` can check them in Node. */
export const CONFIG = {
  width: 960,
  height: 540,
  playerSpeed: 300,
  playerSize: 32,
  gemSize: 20,
  gemCount: 5,
  roundSeconds: 45,
  seed: 7,
};

export function createRound(overrides = {}) {
  const config = { ...CONFIG, ...overrides };
  // Park-Miller: the same seed gives the same round everywhere.
  let state = config.seed % 2147483647;
  if (state <= 0) state += 2147483646;
  const random = () => ((state = (state * 48271) % 2147483647) - 1) / 2147483646;

  const round = {
    config,
    score: 0,
    timeLeft: 0,
    player: { x: 0, y: 0 },
    gems: [],

    restart() {
      this.score = 0;
      this.timeLeft = config.roundSeconds;
      this.player = { x: config.width / 2, y: config.height / 2 };
      this.gems = Array.from({ length: config.gemCount }, () => this.freeSpot());
    },

    get finished() {
      return this.timeLeft <= 0;
    },

    freeSpot() {
      const margin = config.gemSize;
      let spot = { x: 0, y: 0 };
      for (let attempt = 0; attempt < 16; attempt += 1) {
        spot = {
          x: margin + random() * (config.width - 2 * margin),
          y: margin + random() * (config.height - 2 * margin),
        };
        if (Math.hypot(spot.x - this.player.x, spot.y - this.player.y) > config.playerSize * 4) break;
      }
      return spot;
    },

    /** Advance by `step` seconds toward (dx, dy), a direction of length 0..1. */
    update(step, dx = 0, dy = 0) {
      if (this.finished) return;
      const length = Math.hypot(dx, dy);
      if (length > 1) {
        dx /= length;
        dy /= length;
      }
      const half = config.playerSize / 2;
      const clamp = (value, max) => Math.min(Math.max(value, half), max - half);
      this.player.x = clamp(this.player.x + dx * config.playerSpeed * step, config.width);
      this.player.y = clamp(this.player.y + dy * config.playerSpeed * step, config.height);
      const reach = (config.playerSize + config.gemSize) / 2;
      this.gems.forEach((gem, index) => {
        if (Math.abs(gem.x - this.player.x) < reach && Math.abs(gem.y - this.player.y) < reach) {
          this.score += 1;
          this.gems[index] = this.freeSpot();
        }
      });
      this.timeLeft = Math.max(0, this.timeLeft - step);
    },
  };
  round.restart();
  return round;
}
