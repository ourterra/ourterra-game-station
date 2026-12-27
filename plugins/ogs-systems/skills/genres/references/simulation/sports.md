# Sports

**Promise:** A fair contest with a clutch moment.  
**Study:** Rocket League, EA Sports FC  
**Common mixes:** arcade, party, management  
**Engine fit:** Unity, Unreal, Godot or Roblox

## Core loop

- Moment: position, pass or strike.
- Session: a short match.
- Long term: skill growth, teams and tournaments.

## Build in this order

1. Ball and player physics tuned for fun.
2. Controls for one player first, team AI next.
3. Rules, scoring, referee states.
4. Local versus, then online.
5. Camera that shows the play.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Match length | 3 to 5 min | replayable |
| Ball predictability | consistent bounce | skill matters |
| Input delay | as low as possible | competitive feel |

## Design rules

- Simple to start, deep to master.
- The ball is always visible.
- Teammate AI helps without stealing control.
- Original teams and names, not real leagues without a licence.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Ball feels random | unstable collisions | tuned bounce and spin |
| Dumb teammates | everyone chases the ball | roles and positions |
| Online unfair | latency advantage | prediction and server authority |
| Licensing risk | real players and clubs | fictional ones |

## Data model

- Match: score, clock, possession, positions.
- Team roles and formations.

## Technical notes

- Fixed step for ball physics.
- Prediction of ball trajectory for AI and camera.
- Rollback or server authority for online.

## Tests to write first

- A goal counts once per crossing.
- The clock stops and restarts by the rules.
- The ball cannot leave the arena through walls.

## First prototype

Two players, one ball, two goals.

**Done when:** A comeback makes someone shout.

## Playtest

- Goals per match.
- Control mistakes.
- Camera complaints.

## Art and audio

- Distinct team colours and patterns.
- Crowd that reacts.
- Ball trail at speed.

## Accessibility

- Aim and movement assists.
- Camera options.
- Colour-independent team marks.

## Cost and cut list

- Moderate for arcade sports, very high for full simulation.
- Cut first: team modes and tournaments.

## Station skills

`ogs-systems:physics`, `ogs-systems:input`, `ogs-systems:multiplayer`, `ogs-systems:ai`, `ogs-systems:animation`
