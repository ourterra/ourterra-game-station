import assert from 'node:assert/strict';
import { test } from 'node:test';
import { createRound } from '../src/rules.js';

const STEP = 1 / 60;
const run = (round, seconds, dx, dy) => {
  for (let i = 0; i < seconds / STEP; i += 1) round.update(STEP, dx, dy);
};
/** Steer at the nearest gem for some seconds. */
const collect = (round, seconds) => {
  for (let i = 0; i < seconds / STEP; i += 1) {
    const { x, y } = round.player;
    const gem = [...round.gems].sort((a, b) => Math.hypot(a.x - x, a.y - y) - Math.hypot(b.x - x, b.y - y))[0];
    const length = Math.hypot(gem.x - x, gem.y - y) || 1;
    round.update(STEP, (gem.x - x) / length, (gem.y - y) / length);
  }
};

test('time ends the round and restart resets it', () => {
  const round = createRound({ roundSeconds: 3 });
  collect(round, 2);
  assert.ok(round.score > 0);
  collect(round, 2);
  assert.ok(round.finished);
  const score = round.score;
  collect(round, 1);
  assert.equal(round.score, score);
  round.restart();
  assert.equal(round.score, 0);
  assert.equal(round.gems.length, 5);
});

test('the same seed gives the same round', () => {
  const first = createRound({ seed: 3 });
  const second = createRound({ seed: 3 });
  collect(first, 5);
  collect(second, 5);
  assert.equal(first.score, second.score);
  assert.deepEqual(first.gems, second.gems);
});

test('the player stays inside the arena', () => {
  const round = createRound();
  run(round, 10, 5, 5);
  assert.deepEqual(round.player, { x: 960 - 16, y: 540 - 16 });
});
