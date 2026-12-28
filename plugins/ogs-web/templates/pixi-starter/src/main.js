import { Application, Container, Graphics, Sprite, Text } from 'pixi.js';
import { createInput } from './input.js';
import { installPerf } from './perf.js';
import { createRound } from './rules.js';

const STEP = 1 / 60;

async function main() {
  const app = new Application();
  await app.init({
    resizeTo: window,
    background: '#0b0f14',
    antialias: true,
    autoDensity: true,
    resolution: Math.min(window.devicePixelRatio, 2),
  });
  document.getElementById('game').appendChild(app.canvas);

  const round = createRound();
  const { width, height, gemSize, playerSize } = round.config;

  // The arena keeps its size; this container is scaled and centred on any screen.
  const world = new Container();
  app.stage.addChild(world);
  const layout = () => {
    const scale = Math.min(app.screen.width / width, app.screen.height / height);
    world.scale.set(scale);
    world.position.set((app.screen.width - width * scale) / 2, (app.screen.height - height * scale) / 2);
  };
  app.renderer.on('resize', layout);
  layout();

  // Shapes are drawn once into textures, so the starter needs no image files.
  const texture = (size, colour, radius) =>
    app.renderer.generateTexture(new Graphics().roundRect(0, 0, size, size, radius).fill(colour));
  const gemTexture = texture(gemSize, 0xffcc40, 4);
  const heroTexture = texture(playerSize, 0x59bfff, 8);

  world.addChild(new Graphics().rect(0, 0, width, height).fill(0x161d29));
  const gems = round.gems.map(() => {
    const sprite = new Sprite(gemTexture);
    sprite.anchor.set(0.5);
    return world.addChild(sprite);
  });
  const hero = new Sprite(heroTexture);
  hero.anchor.set(0.5);
  world.addChild(hero);
  const label = new Text({ text: '', style: { fill: '#e8f1ff', fontFamily: 'system-ui', fontSize: 22 } });
  label.anchor.set(0.5, 0);
  label.position.set(width / 2, 12);
  world.addChild(label);

  const input = createInput(app, world);
  let lag = 0;
  app.ticker.add((ticker) => {
    lag = Math.min(lag + ticker.deltaMS / 1000, 0.25);
    if (input.takeRestart() && round.finished) round.restart();
    while (lag >= STEP) {
      round.update(STEP, ...input.direction(round.player));
      lag -= STEP;
    }
    round.gems.forEach((gem, index) => gems[index].position.set(gem.x, gem.y));
    hero.position.set(round.player.x, round.player.y);
    const text = round.finished
      ? `Time! You got ${round.score} gems. Enter, tap or A to play again.`
      : `Gems ${round.score}   Time ${Math.ceil(round.timeLeft)}`;
    if (label.text !== text) label.text = text;
  });

  installPerf({ canvas: app.canvas, name: document.title }); // F3, or ?perf in the address

  // Read by the automated playtest (ogs-web/scripts/playtest.mjs). Harmless in production.
  window.__game = {
    state: () => ({ score: round.score, x: Math.round(round.player.x), y: Math.round(round.player.y) }),
  };
}

main().catch((error) => {
  console.error(error);
  document.body.textContent = `The game could not start: ${error.message}`;
});
