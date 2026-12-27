# Performance budget

Change these numbers to fit the game. They are starting points, not engine limits.

| Target | Desktop (mid-range PC or Apple silicon Mac) | Phone (iPhone 12 or a mid-range Android) | Browser on a laptop |
|---|---|---|---|
| Frame rate | 60 fps (16.6 ms) | 30 fps (33 ms) | 60 fps |
| Draw calls per frame | 2000 | 500 | 500 |
| Triangles on screen | 2,000,000 | 300,000 | 500,000 |
| Texture memory | 2 GB | 300 MB | 300 MB |
| Shadow-casting lights | 8 | 1-2 | 1-2 |
| Initial download | store limits | 200 MB | 30 MB compressed |
| Load time to menu | 5 s | 8 s | 10 s on 20 Mbit/s |

## Quality tiers
- **Low**: phone and weak browsers.
- **Medium**: current phones, older laptops.
- **High**: desktop GPUs.

Measure on the weakest target early. Record measurements here with date, device and build.

| Date | Device | Build | Scene | Frame time | Notes |
|---|---|---|---|---|---|
