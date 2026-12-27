# Idle and clicker

**Promise:** My numbers and world keep growing, even while I am away.  
**Study:** Cookie Clicker, AdVenture Capitalist  
**Common mixes:** tycoon, RPG, merge  
**Engine fit:** a web engine or plain HTML, Godot or Unity

## Core loop

- Moment: click or choose what to buy next.
- Session: spend earnings, unlock a new layer, leave.
- Long term: prestige resets that make the next run faster.

## Build in this order

1. Currency and generators with growing costs.
2. Offline progress calculated from elapsed time.
3. Upgrades that multiply specific generators.
4. Prestige layer with a permanent bonus.
5. Large number formatting.
6. Save system that survives updates.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Cost growth per purchase | 1.07 to 1.15 times | slows the curve steadily |
| First upgrade | within 30 s | early momentum |
| First prestige | after 1 to 3 hours | long enough to earn it |
| Offline cap | 8 to 24 h | returning feels rewarding |

## Design rules

- Always a next goal in sight.
- New layers change decisions, not only numbers.
- Time away is rewarded, never punished.
- Balance in a spreadsheet before coding.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Walls where nothing happens | cost growth outpaces income | simulate the curve |
| Meaningless clicking | manual clicks irrelevant | early value, then automation |
| Lost saves | schema changes | versioned save and export button |
| Overflow | plain floats at huge values | log-scale or big number type |

## Data model

- Generators: base cost, growth factor, output.
- Upgrades and their effects.
- Save: currencies, owned counts, last-seen time.

## Technical notes

- Compute production in closed form for offline time, not by looping.
- Do not trust the device clock for online rewards.
- Simulate hours of play in a script to tune.

## Tests to write first

- Offline earnings match the same time simulated online, up to the cap.
- Costs follow the growth formula.
- A changed device clock cannot create negative or unbounded rewards.

## First prototype

One generator, three upgrades, save and offline income.

**Done when:** A tester comes back the next day and buys something.

## Playtest

- Time between purchases.
- Where players stop returning.
- Whether prestige is understood.

## Art and audio

- Numbers and growth are visible in the world.
- Clear hierarchy of buttons.
- Gentle sounds; mute by default on some platforms.

## Accessibility

- Hold to buy and buy-max buttons.
- Screen reader friendly labels.
- Number format option.

## Cost and cut list

- Cheap art, long balancing.
- Cut first: multiple prestige layers.

## Station skills

`ogs-systems:ui`, `ogs-systems:saves`, `ogs-systems:patterns`, `ogs-core:balance`
