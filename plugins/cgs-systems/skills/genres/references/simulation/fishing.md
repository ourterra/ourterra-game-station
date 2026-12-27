# Fishing

**Promise:** A calm wait, then a tense fight with a big catch.  
**Study:** Dredge, Sea of Stars fishing  
**Common mixes:** exploration, collection, management, horror  
**Engine fit:** Godot, Defold, Unity or a web engine

## Core loop

- Moment: cast, wait, hook, reel.
- Session: fill the hold or find a species.
- Long term: better gear, new waters, a journal.

## Build in this order

1. Casting with aim and power.
2. Bite logic by place, time, bait.
3. Tension mini-game for reeling.
4. Species data and journal.
5. Selling and upgrades.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Wait for a bite | 3 to 15 s | calm but not empty |
| Fight length | 5 to 30 s by size | bigger fish feel bigger |
| Species | 15 to 30 | collection goals |

## Design rules

- Waiting has something to watch or choose.
- Failure is gentle.
- Each water has a rare target.
- Species information is true or clearly fictional.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Repetitive reeling | one pattern | species-specific behaviour |
| Empty waiting | nothing happens | visual cues and lure control |
| Random rarity frustration | pure chance | pity counter or bait choice |
| Unclear tension | only numbers | rod bend and sound |

## Data model

- Species: water, depth, time, bait, strength.
- Gear stats.
- Journal.

## Technical notes

- Data-driven bite tables with seeded randomness.
- Cheap water shader; see the graphics module.
- Save journal progress often.

## Tests to write first

- Every species can be caught under some condition.
- Bite rates over many casts match the tables.
- The line breaks only above its limit.

## First prototype

One pond, three species, casting and tension.

**Done when:** A player tries a different bait to catch something new.

## Playtest

- Time without bites.
- Fight losses.
- Journal viewing.

## Art and audio

- Water that reflects weather and time.
- Splash, reel and line tension sounds.
- Charming fish illustrations.

## Accessibility

- Auto-reel option.
- Visual bite alert in addition to sound.
- Larger targets.

## Cost and cut list

- Cheap to moderate.
- Cut first: waters and gear.

## Station skills

`cgs-systems:feel`, `cgs-systems:audio`, `cgs-systems:ui`, `cgs-systems:saves`, `cgs-graphics:water`
