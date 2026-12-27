# Art direction

Choose a style the team can finish, then keep it consistent. Write the decisions into
`design/art-bible.md` with `/ogs-core:art-bible`.

## Order of decisions

1. **Readability**: what must the player see first? Player, threats, goals, then everything else.
2. **Value**: check a screenshot in greyscale. If the player disappears, colour will not save it.
3. **Colour roles**: danger, reward, interactive and background get their own colours and are never reused for decoration.
4. **Shape**: round reads friendly, angular reads hostile, square reads solid. Give each role its silhouette.
5. **Camera**: angle and distance decide which details are visible at all. Fix it before making assets.
6. **Light and mood**: one key light direction per scene; time of day and weather tell the story.
7. **Motion**: anticipation, action, settle. Good timing matters more than frame count.

## Styles and what they cost

| Style | Good for | Cost driver | With this station |
|---|---|---|---|
| Flat vector shapes | arcade, puzzle, education | UI polish, animation | engine primitives, SVG |
| Pixel art | 2D action, RPG, farming | hand animation frames | fixed base resolution, nearest filtering (`ogs-systems:2d`) |
| Low-poly, flat shaded | 3D for small teams | composition and light | `ogs-assets` mesh generator, palette textures |
| Stylised PBR | 3D adventure | textures and rigging | `ogs-assets:textures`, `ogs-graphics:materials` |
| Realistic | high-end desktop 3D | every asset, every system | licensed libraries, `ogs-graphics` techniques, a strict budget |
| Text and type | narrative, interactive fiction | writing | typography and timing |

Mixed styles look accidental: match outline, texel density, saturation and lighting across
every asset source. A colour grade (`ogs-graphics:grading`) unifies a scene but does not
repair mismatched assets.

## Check before producing assets

- Block out one playable screen with final camera, lighting and three representative assets.
- Look at it on the smallest target screen and on a bright display.
- Test colour roles with a colour-blindness simulation.
- Count the time one asset took and multiply by the list. Cut the list, not the quality bar.
- Record every source and licence in `assets/ledger.csv`.
