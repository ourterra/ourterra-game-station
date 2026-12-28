import Phaser from 'phaser';
import { installPerf } from './perf.js';

const WIDTH = 960;
const HEIGHT = 540;

class Play extends Phaser.Scene {
  constructor() {
    super('Play');
  }

  preload() {
    // Textures are drawn at runtime, so the starter needs no asset files.
    const g = this.make.graphics();
    g.fillStyle(0xffa14a).fillRoundedRect(0, 0, 36, 44, 8).generateTexture('hero', 36, 44).clear();
    g.fillStyle(0x4b5d52).fillRect(0, 0, 160, 24).generateTexture('ledge', 160, 24).clear();
    g.fillStyle(0xffe066).fillCircle(12, 12, 12).generateTexture('star', 24, 24).clear();
    g.destroy();
  }

  create() {
    this.score = 0;
    this.platforms = this.physics.add.staticGroup();
    for (const [x, y, scale] of [[480, 528, 6], [200, 400, 1], [520, 320, 1], [780, 210, 1], [160, 180, 1]]) {
      this.platforms.create(x, y, 'ledge').setScale(scale, 1).refreshBody();
    }

    this.hero = this.physics.add.sprite(80, 470, 'hero').setCollideWorldBounds(true);
    this.physics.add.collider(this.hero, this.platforms);

    this.stars = this.physics.add.group();
    for (const [x, y] of [[200, 360], [520, 280], [780, 170], [160, 140], [700, 480]]) {
      this.stars.create(x, y, 'star').body.setAllowGravity(false);
    }
    this.physics.add.overlap(this.hero, this.stars, (_hero, star) => {
      star.disableBody(true, true);
      this.score += 1;
      this.label.setText(`Stars: ${this.score}`);
      if (this.stars.countActive() === 0) {
        this.stars.getChildren().forEach((s) => s.enableBody(true, s.x, s.y, true, true));
      }
    });

    this.label = this.add.text(16, 12, 'Stars: 0', { fontFamily: 'system-ui', fontSize: '22px', color: '#e8f1ff' });
    this.cursors = this.input.keyboard.createCursorKeys();
    this.input.addPointer(2);

    window.__game = {
      state: () => ({ score: this.score, x: Math.round(this.hero.x), y: Math.round(this.hero.y) }),
    };
  }

  /** Touch: left third moves left, right third moves right, a second finger or the middle jumps. */
  touch() {
    const state = { left: false, right: false, jump: false };
    for (const pointer of this.input.manager.pointers) {
      if (!pointer.isDown) continue;
      if (pointer.x < WIDTH / 3) state.left = true;
      else if (pointer.x > (WIDTH * 2) / 3) state.right = true;
      else state.jump = true;
    }
    return state;
  }

  update() {
    const touch = this.touch();
    const left = this.cursors.left.isDown || touch.left;
    const right = this.cursors.right.isDown || touch.right;
    const jump = this.cursors.up.isDown || this.cursors.space.isDown || touch.jump;
    this.hero.setVelocityX(left ? -240 : right ? 240 : 0);
    if (jump && this.hero.body.blocked.down) this.hero.setVelocityY(-520);
  }
}

new Phaser.Game({
  type: Phaser.AUTO,
  parent: 'game',
  width: WIDTH,
  height: HEIGHT,
  backgroundColor: '#10161f',
  physics: { default: 'arcade', arcade: { gravity: { x: 0, y: 1200 } } },
  scale: { mode: Phaser.Scale.FIT, autoCenter: Phaser.Scale.CENTER_BOTH },
  callbacks: { postBoot: (game) => installPerf({ canvas: game.canvas, name: document.title }) }, // F3, or ?perf
  scene: [Play],
});
