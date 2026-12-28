# Firefly Garden (Godot 4.8 starter)

A small complete 3D game to build on: run, jump, collect fireflies for 60 seconds, avoid or squash
the slimes. It uses no asset files: models are simple shapes, plants are placed by code and every
sound is synthesized, so nothing has a licence to track until you add your own art.

## Run

Open the folder in Godot 4.8 and press F5, or:

```bash
godot --headless --path . --import
godot --path .
```

| | Keyboard and mouse | Gamepad | Touch |
|---|---|---|---|
| Move | WASD or arrows | left stick | left half of the screen |
| Look | mouse | right stick | drag on the right half |
| Jump | Space | A | button |
| Pause | Esc or P | Start | button |

## Where things are

| File | What it does |
|---|---|
| `scripts/rules.gd` | score, combo, hearts, time: plain code without nodes |
| `scripts/main.gd` | title, round, pause, results; connects the other parts |
| `scripts/player.gd`, `player_model.gd` | movement with forgiving jumps; the body and its motion |
| `scripts/camera_rig.gd` | third-person camera on a spring arm, screen shake |
| `scripts/slime.gd`, `firefly.gd` | the opponent and the thing to collect |
| `scripts/world.gd`, `scenes/world.tscn` | plants and free spots; ground, stones and light |
| `scripts/menu.gd`, `hud.gd`, `touch_controls.gd` | interface for mouse, keyboard, gamepad and touch |
| `scripts/autoload/settings.gd` | volume, camera, graphics, full screen: `user://settings.cfg` |
| `scripts/autoload/save_game.gd` | best score and totals: versioned JSON with a backup |
| `scripts/autoload/sound.gd` | all sounds and the music, on the buses `SFX` and `Music` |
| `scripts/autoload/perf_overlay.gd` | measures frame times on the device and saves a report |
| `tests/run_tests.gd` | tests the rules, settings and saves, then plays the game |

## Test

```bash
godot --headless --fixed-fps 60 --path . --script res://tests/run_tests.gd
```

## Measure on a phone or another computer

Export a release build, start it and tap four times quickly in the top left corner (F3 on a keyboard,
or "Show measurements" in the settings). Press "Record", play the busiest part, then copy or save the
report. The editor and debug builds are slower than what players get.

## Make it yours

1. Change the name in Project Settings > Application > Config, and the file names in
   `export_presets.cfg`.
2. Change the numbers first: `rules.gd`, and the exported values of the player, slime and world.
3. Replace the children of `Model` in `scenes/player.tscn` with your own rigged model and drive its
   `AnimationTree` from `show_motion()`.
4. Sounds: see the note at the top of `sound.gd`.
5. The project uses the Compatibility renderer, so it runs in browsers, on phones and on old
   computers. For desktop only, switch to Forward+ and add effects with the `ogs-graphics` skills.

Checked with Godot 4.8: the tests on Linux, Windows and macOS; screenshots and the web export in Chrome
at phone size with touch on Linux; the web export on one iPhone, at 60 frames per second, the limit there,
for 20 seconds. Not checked: desktop, Android and iOS exports, a real gamepad.
