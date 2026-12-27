---
name: conventions
description: LÖVE 11.5 and Lua 5.1 conventions and pitfalls. Use when writing or reviewing LÖVE code.
---

# LÖVE conventions

Project conventions win over these. Verified with LÖVE 11.5.

## Structure

- `conf.lua`: version, identity (save folder), window, unused modules off.
- `main.lua`: callbacks, input, drawing. `game/`: rules without `love.*`. `tests/test_*.lua`: run with `luajit`.
- `require("game.rules")` loads `game/rules.lua`; each module returns a table.

## Lua pitfalls

- Arrays start at 1; `#t` is unreliable on arrays with holes.
- `0` and `""` are true. Only `nil` and `false` are false.
- `a and b or c` fails when `b` is false or nil.
- Method calls need `:` (`round:step(dt)`); `.` drops `self`.
- Removing while iterating: walk backwards with `for i = #list, 1, -1 do`.

## Loop and input

- Fixed step for rules: accumulate `dt`, clamp it, step in a `while` loop.
- `love.keyboard.isDown` for held keys, `love.keypressed` for one-shot actions.
- Gamepads: `joystick:isGamepad()` and `getGamepadAxis("leftx")`, with a dead zone.
- On phones the first finger also arrives as mouse events; use `love.touchpressed` for more fingers.

## Graphics

- Colours are 0 to 1.
- `love.graphics.setColor` stays set: set it before every draw, or images come out tinted.
- Wrap camera and UI transforms in `love.graphics.push()` and `pop()`.
- `setDefaultFilter("nearest", "nearest")` before loading pixel art.
- Many copies of one image: `SpriteBatch`.

## Saving

`love.filesystem.write` goes to the save folder named by `t.identity`. Save data as your own text format; do not run `load` on files a player can edit.
