#!/usr/bin/env python3
"""Generate animated effect sheets (flipbooks): smoke, fire, explosion, dust, sparks.

Smoke, fire, explosion and dust are filmed in a small fluid simulation, so they roll and
curl. Each effect is one PNG (64 frames, 8 by 8, read like a page of text) and <name>.json:
columns, rows, frames, fps, loop, blend, size_m (width of a frame in metres) and pivot
(where the effect starts, from the lower left corner). Blend "mix" has alpha and covers what
is behind it; "add" is light on black without alpha. Fire repeats without a jump.
Needs numpy and Pillow.
"""
import argparse
import json
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ogs_noise as noise  # noqa: E402
from ledger import record  # noqa: E402
from ogs_surface import color, field, mix  # noqa: E402

COLUMNS = ROWS = 8
FRAMES = COLUMNS * ROWS


class Fluid:
    """Air in a square, one unit wide, that carries fields (smoke, heat). Row 0 is the ground."""

    def __init__(self, size, seed):
        self.size, self.time = size, 0.0
        axis = (np.arange(size, dtype=np.float32) + 0.5) / size
        self.x, self.y = np.meshgrid(axis, axis)
        self.u = np.zeros((size, size), np.float32)
        self.v = np.zeros((size, size), np.float32)
        ky, kx = np.meshgrid(np.fft.fftfreq(size), np.fft.rfftfreq(size), indexing="ij")
        kx[np.abs(kx) == 0.5] = ky[np.abs(ky) == 0.5] = 0
        square = kx * kx + ky * ky
        self.kx, self.ky, self.inverse = kx, ky, np.divide(1.0, square, out=np.zeros_like(square), where=square > 0)
        self.eddies = [field(size, period, seed + period, 3) for period in (4, 7)]
        edge = np.minimum(np.minimum(self.x, 1 - self.x), 1 - self.y)
        self.calm = noise.smoothstep(0.0, 0.08, edge).astype(np.float32)  # still air at the walls

    def slope(self, values):
        half = self.size / 2
        return ((np.roll(values, -1, 1) - np.roll(values, 1, 1)) * half,
                (np.roll(values, -1, 0) - np.roll(values, 1, 0)) * half)

    def push(self, dt, up=0.0, swirl=0.0, gusts=0.0, drag=0.0):
        """Forces: "up" lifts, "swirl" sharpens the eddies that exist, "gusts" stir up new ones."""
        self.u *= math.exp(-dt * drag)
        self.v = self.v * math.exp(-dt * drag) + dt * up
        if swirl:
            curl = self.slope(self.v)[0] - self.slope(self.u)[1]
            across, along = self.slope(np.abs(curl))
            scale = curl / (np.hypot(across, along) + 1e-3) * dt * swirl
            self.u += along * scale
            self.v -= across * scale
        if np.any(gusts):
            for index, eddy in enumerate(self.eddies):
                shift = (int(self.time * (30 + 17 * index) * self.size / 100), int(self.time * 11 * (1 - 2 * index) * self.size / 100))
                across, along = self.slope(np.roll(eddy, shift, (0, 1)))
                self.u += along * gusts * dt
                self.v -= across * gusts * dt

    def settle(self, spread=None):
        """Make the air incompressible, apart from "spread", which pushes it outwards (per second)."""
        self.u *= self.calm
        self.v *= self.calm
        u, v = np.fft.rfft2(self.u), np.fft.rfft2(self.v)
        excess = self.kx * u + self.ky * v
        if spread is not None:
            excess = excess + 1j * np.fft.rfft2(spread) / (2 * math.pi * self.size)
        excess = excess * self.inverse
        shape = self.u.shape
        self.u = np.fft.irfft2(u - self.kx * excess, shape).astype(np.float32)
        self.v = np.fft.irfft2(v - self.ky * excess, shape).astype(np.float32)

    def trace(self, dt):
        """Where the air of every cell was dt seconds ago: the cell and the position inside it."""
        limit = self.size - 1.001
        x = np.clip((self.x - self.u * dt) * self.size - 0.5, 0, limit)
        y = np.clip((self.y - self.v * dt) * self.size - 0.5, 0, limit)
        column, row = x.astype(np.int32), y.astype(np.int32)
        return row * self.size + column, x - column, y - row

    def corners(self, values, place):
        flat, (cell, _, _) = values.ravel(), place
        return flat.take(cell), flat.take(cell + 1), flat.take(cell + self.size), flat.take(cell + self.size + 1)

    def look_up(self, values, place):
        a, b, c, d = self.corners(values, place)
        _, x, y = place
        return (a * (1 - x) + b * x) * (1 - y) + (c * (1 - x) + d * x) * y

    def carry(self, dt, *fields):
        """Move the fields and the air itself. The fields are corrected once, which keeps them sharp."""
        before, after = self.trace(dt), self.trace(-dt)
        moved = []
        for values in fields:
            there = self.look_up(values, before)
            better = there + 0.5 * (values - self.look_up(there, after))
            corners = self.corners(values, before)
            moved.append(np.clip(better, np.minimum.reduce(corners), np.maximum.reduce(corners)))
        self.u, self.v = self.look_up(self.u, before), self.look_up(self.v, before)
        self.time += dt
        return moved


def blob(fluid, x, y, radius, stretch=1.0):
    """A soft disc: 1 in the middle, 0 outside."""
    distance = np.hypot((fluid.x - x) / stretch, fluid.y - y)
    return noise.smoothstep(radius, radius * 0.35, distance).astype(np.float32)


def soften(values, times=1):
    for _ in range(times):
        for axis in (0, 1):
            values = (np.roll(values, 1, axis) + 2 * values + np.roll(values, -1, axis)) / 4
    return values


def shade(fluid, density, dark, light, reach):
    """Smoke lit from the upper left: thick parts keep the light out, slopes that face it are brighter."""
    size = fluid.size
    above = np.cumsum(density[::-1], axis=0)[::-1] / size
    sun = np.exp(-reach * soften(above, 4))
    across, along = fluid.slope(soften(density, 6))
    relief = (across * 0.6 - along) / (np.hypot(across, along) + 12.0)
    return mix(dark, light, np.clip(0.15 + 0.8 * sun + 0.24 * relief, 0, 1))


def smoke(fluid, rng):
    """A puff that swells, rises a little and thins out."""
    grain = 0.75 + 0.5 * field(fluid.size, 6, int(rng.integers(1 << 30)), 4)
    puffs = [(0.5 + rng.uniform(-0.07, 0.07), 0.36 + rng.uniform(-0.05, 0.07), rng.uniform(0.07, 0.11)) for _ in range(7)]
    source = np.clip(sum(blob(fluid, *puff) for puff in puffs), 0, 1) * grain
    density = source * 1.6
    yield density,
    dt = 1 / 24 / 3
    for frame in range(1, FRAMES):
        for _ in range(3):
            body = np.clip(density, 0, 1)
            fluid.push(dt, up=0.2 * body, swirl=0.004, gusts=0.13 * body)
            fluid.settle(5.5 * body * math.exp(-fluid.time * 2.4))
            density, = fluid.carry(dt, density)
            density += source * dt * 6 * max(0.0, 1 - fluid.time * 2)
        density = mix(density, soften(density), 0.9 * frame / FRAMES)
        yield density,


def paint_smoke(fluid, age, density):
    thin = noise.smoothstep(0.25, 1.0, age)
    alpha = 1 - np.exp(-6.0 * np.clip(soften(density) - 0.25 * thin ** 2, 0, None) * (1 - 0.85 * thin))
    alpha = alpha * noise.smoothstep(0.0, 0.05, age + 0.03) * noise.smoothstep(1.0, 0.7, age)
    return shade(fluid, density, color((112, 114, 120)), color((242, 242, 240)), 6.0), alpha


def flame_color(heat):
    """From the dark red tip of a flame to its nearly white core."""
    stops = np.array([0.0, 0.18, 0.42, 0.7, 1.0], np.float32)
    ramp = np.array([(60, 8, 2), (190, 40, 8), (255, 122, 22), (255, 205, 90), (255, 246, 214)], np.float32) / 255
    return np.stack([np.interp(heat, stops, ramp[:, channel]) for channel in range(3)], axis=-1).astype(np.float32)


def fire(fluid, rng):
    """A steady flame. It burns a while before the film starts, and the end is blended into that part."""
    dt, warm_up, blend = 1 / 30 / 3, 45, 16
    heat = np.zeros_like(fluid.u)
    bed = noise.smoothstep(1.0, 0.55, np.hypot((fluid.x - 0.5) / 0.25, (fluid.y - 0.12) / 0.075))
    lumps = field(fluid.size, 7, int(rng.integers(1 << 30)), 3)
    film = []
    for frame in range(warm_up + blend + FRAMES):
        for _ in range(3):
            drift = int(fluid.time * 0.9 * fluid.size)
            glow = bed * np.clip(0.8 + 1.0 * np.roll(lumps, (drift, drift // 3), (0, 1)), 0, 1.3)
            fluid.push(dt, up=6.5 * heat, swirl=0.01, gusts=0.4 * heat, drag=2.2)
            fluid.settle(3.0 * glow)
            heat, = fluid.carry(dt, heat)
            heat = np.maximum(heat, glow)
            heat = np.clip(heat - dt * (0.75 + 0.9 * heat ** 2), 0, None)
        if frame >= warm_up:
            film.append(heat)
    before, film = film[:blend], film[blend:]
    for index in range(FRAMES):
        share = max(0, index - (FRAMES - 1 - blend)) / (blend + 1)
        yield film[index] * (1 - share) + (before[index - (FRAMES - blend)] if share else 0) * share,


def paint_fire(fluid, age, heat):
    heat = soften(heat)
    return flame_color(np.clip(heat * 0.85, 0, 1)), noise.smoothstep(0.04, 0.32, heat)


def explosion(fluid, rng):
    """A blast: a white-hot ball that tears open, cools to orange and leaves dark smoke."""
    dt = 1 / 30 / 4
    grain = 0.7 + 0.6 * field(fluid.size, 7, int(rng.integers(1 << 30)), 4)
    puffs = [(0.5 + rng.uniform(-0.06, 0.06), 0.4 + rng.uniform(-0.05, 0.05), rng.uniform(0.05, 0.09)) for _ in range(7)]
    soot = np.clip(sum(blob(fluid, *puff) for puff in puffs), 0, 1) * 1.8
    heat = np.clip(soot * grain, 0, 1.4)
    yield soot, heat
    for frame in range(1, FRAMES):
        for _ in range(4):
            body = np.clip(soot, 0, 1)
            fluid.push(dt, up=1.6 * heat + 0.1 * body, swirl=0.006, gusts=0.12 * body + 0.5 * heat, drag=1.6)
            fluid.settle(body * (15 * math.exp(-fluid.time * 9) + 1.6 * math.exp(-fluid.time * 1.6)))
            soot, heat = fluid.carry(dt, soot, heat)
            heat = np.clip(heat - dt * (0.35 + 1.5 * heat), 0, None)
        soot = mix(soot, soften(soot), 0.8 * frame / FRAMES)
        yield soot, heat


def paint_explosion(fluid, age, soot, heat):
    thin = noise.smoothstep(0.35, 1.0, age)
    alpha = 1 - np.exp(-7.0 * np.clip(soften(soot) - 0.2 * thin ** 2, 0, None) * (1 - 0.85 * thin))
    heat = soften(heat)
    rgb = shade(fluid, soot, color((34, 31, 32)), color((138, 130, 122)), 6.0)
    return mix(rgb, flame_color(np.clip(heat * 1.1, 0, 1)), noise.smoothstep(0.06, 0.34, heat)), alpha * noise.smoothstep(1.0, 0.72, age)


def dust(fluid, rng):
    """Dust thrown up where something hits the ground: low, wide, soon gone."""
    dt = 1 / 24 / 3
    grain = 0.7 + 0.6 * field(fluid.size, 6, int(rng.integers(1 << 30)), 4)
    puffs = [(0.5 + rng.uniform(-0.17, 0.17), 0.1 + rng.uniform(-0.02, 0.03), rng.uniform(0.045, 0.075)) for _ in range(9)]
    density = np.clip(sum(blob(fluid, *puff, 1.5) for puff in puffs), 0, 1) * grain * 1.7
    ground = noise.smoothstep(0.03, 0.1, fluid.y)
    fluid.u += (fluid.x - 0.5) * 3.4 * noise.smoothstep(0.3, 0.05, fluid.y) * noise.smoothstep(0.4, 0.2, np.abs(fluid.x - 0.5))
    yield density,
    for frame in range(1, FRAMES):
        for _ in range(3):
            body = np.clip(density, 0, 1)
            fluid.push(dt, up=0.12 * body, swirl=0.004, gusts=0.13 * body, drag=1.2)
            fluid.v *= np.where(fluid.v < 0, ground, 1)
            fluid.settle(3.4 * body * math.exp(-fluid.time * 2.6))
            density, = fluid.carry(dt, density)
        density = mix(density, soften(density), 0.9 * frame / FRAMES)
        yield density,


def paint_dust(fluid, age, density):
    thin = noise.smoothstep(0.1, 0.95, age)
    alpha = 1 - np.exp(-4.0 * np.clip(soften(density) - 0.2 * thin ** 2, 0, None) * (1 - 0.8 * thin))
    alpha = alpha * noise.smoothstep(0.0, 0.05, age + 0.03) * noise.smoothstep(1.0, 0.6, age)
    return shade(fluid, density, color((142, 124, 102)), color((226, 212, 188)), 5.0), alpha


def sparks(fluid, rng):
    """Glowing bits that fly off and fall. No air needed: every spark is a short bright line."""
    count, pull, slow = 70, 2.6, 2.2
    angle = math.pi / 2 + np.clip(rng.normal(0, 0.75, count), -1.9, 1.9)
    speed, life = rng.uniform(0.5, 2.3, count), rng.uniform(0.35, 1.0, count)

    def place(time):
        reach = (1 - np.exp(-slow * time)) / slow
        return (0.5 + np.cos(angle) * speed * reach, 0.4 + np.sin(angle) * speed * reach - pull * (time - reach) / slow)

    for frame in range(FRAMES):
        light, now = np.zeros_like(fluid.u), frame / 60
        (x0, y0), (x1, y1) = place(max(0.0, now - 0.035)), place(now + 0.004)
        for index in range(count):
            left = 1 - now / life[index]
            if left <= 0:
                continue
            line = np.array([x1[index] - x0[index], y1[index] - y0[index]])
            width = 0.004 + 0.004 * left
            low = np.minimum((x0[index], y0[index]), (x1[index], y1[index])) - 4 * width
            high = np.maximum((x0[index], y0[index]), (x1[index], y1[index])) + 4 * width
            (left_edge, bottom), (right, top) = (np.clip((edge * fluid.size).astype(int), 0, fluid.size) for edge in (low, high + 1 / fluid.size))
            if left_edge >= right or bottom >= top:
                continue
            part = np.s_[bottom:top, left_edge:right]
            x, y = fluid.x[part] - x0[index], fluid.y[part] - y0[index]
            along = np.clip((x * line[0] + y * line[1]) / max(line @ line, 1e-9), 0, 1)
            away = np.hypot(x - along * line[0], y - along * line[1])
            light[part] += np.exp(-(away / width) ** 2) * (0.25 + 0.75 * along) * min(1.0, 2.5 * left)
        yield light,


def paint_sparks(fluid, age, light):
    return flame_color(np.clip(0.35 + 0.65 * light, 0, 1)), np.clip(light, 0, 1)


# run: the film, paint: colour and alpha of a frame, layers: how many films lie behind each other
EFFECTS = {
    "smoke": dict(run=smoke, paint=paint_smoke, layers=2, fps=24, loop=False, blend="mix", size_m=2.0, pivot=(0.5, 0.36)),
    "fire": dict(run=fire, paint=paint_fire, layers=2, fps=30, loop=True, blend="add", size_m=1.5, pivot=(0.5, 0.08)),
    "explosion": dict(run=explosion, paint=paint_explosion, layers=2, fps=30, loop=False, blend="mix", size_m=4.0, pivot=(0.5, 0.4)),
    "dust": dict(run=dust, paint=paint_dust, layers=2, fps=24, loop=False, blend="mix", size_m=1.5, pivot=(0.5, 0.05)),
    "sparks": dict(run=sparks, paint=paint_sparks, layers=1, fps=60, loop=False, blend="add", size_m=1.5, pivot=(0.5, 0.4)),
}


def shrink(picture, step):
    """Average step by step pixels. Where there is alpha, colours count as much as they show."""
    size = len(picture) // step
    shape = (size, step, size, step, -1)
    if picture.shape[2] == 3:
        return picture.reshape(shape).mean((1, 3))
    weight = picture[..., 3:] + 1e-4
    rgb = (picture[..., :3] * weight).reshape(shape).mean((1, 3)) / weight.reshape(shape).mean((1, 3))
    return np.concatenate([rgb, picture[..., 3:].reshape(shape).mean((1, 3))], axis=2)


def lay_over(below, above, blend):
    """Put one layer on another. Light adds up, everything else covers what lies behind it."""
    (low, low_alpha), (top, top_alpha) = below, above
    if blend == "add":
        light = 1 - (1 - low * low_alpha[..., None]) * (1 - top * top_alpha[..., None])
        alpha = np.maximum(low_alpha, top_alpha)
        return np.clip(light / np.maximum(alpha, 0.02)[..., None], 0, 1), alpha
    behind = low_alpha * (1 - top_alpha)
    alpha = top_alpha + behind
    rgb = (top * top_alpha[..., None] + low * behind[..., None]) / np.maximum(alpha, 1e-3)[..., None]
    return np.where(alpha[..., None] > 1e-3, rgb, top), alpha


def sheet(name, frame_size, seed, grid=256):
    """All frames of one effect on one page of bytes. "grid" is the size of the simulation.

    "mix" effects get alpha. "add" effects are light on black without alpha, which looks the same
    in every engine, whatever it does with alpha when it adds."""
    effect = EFFECTS[name]
    fluids = [Fluid(grid, seed * 10 + layer) for layer in range(effect["layers"])]
    films = [effect["run"](fluid, np.random.default_rng([seed, layer])) for layer, fluid in enumerate(fluids)]
    side = np.minimum(np.minimum(fluids[0].x, 1 - fluids[0].x), np.minimum(fluids[0].y, 1 - fluids[0].y))
    border = noise.smoothstep(1.5 / frame_size, 0.1, side)  # no cut edges, and no neighbour shines in
    page = np.zeros((ROWS * frame_size, COLUMNS * frame_size, 3 if effect["blend"] == "add" else 4), np.uint8)
    for index, states in enumerate(zip(*films)):
        layers = [effect["paint"](fluid, index / (FRAMES - 1), *state) for fluid, state in zip(fluids, states)]
        rgb, alpha = layers[0]
        for layer in layers[1:]:
            rgb, alpha = lay_over((rgb, alpha), layer, effect["blend"])
        alpha = (np.clip(alpha, 0, 1) * border)[..., None]
        picture = rgb * alpha ** (1 / 2.2) if effect["blend"] == "add" else np.concatenate([rgb, alpha], axis=2)
        picture = np.clip(picture, 0, 1)[::-1]
        if grid > frame_size:
            picture = shrink(picture, grid // frame_size)
        row, column = divmod(index, COLUMNS)
        page[row * frame_size:(row + 1) * frame_size, column * frame_size:(column + 1) * frame_size] = np.rint(picture * 255)
    return page


def generate(name, frame_size, seed, out):
    os.makedirs(out, exist_ok=True)
    effect, files = EFFECTS[name], [os.path.join(out, f"{name}{ending}") for ending in (".png", ".json")]
    Image.fromarray(sheet(name, frame_size, seed)).save(files[0])
    facts = {"image": f"{name}.png", "columns": COLUMNS, "rows": ROWS, "frames": FRAMES, "frame_size": frame_size,
             **{key: effect[key] for key in ("fps", "loop", "blend", "size_m", "pivot")}}
    with open(files[1], "w", encoding="utf-8", newline="\n") as handle:
        json.dump(facts, handle, indent=2)
        handle.write("\n")
    return files


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("effects", nargs="+", choices=[*EFFECTS, "all"])
    parser.add_argument("--out", default="assets/effects")
    parser.add_argument("--frame", type=int, choices=(64, 128, 256), default=128, help="size of one frame in pixels; the sheet is 8 times as large")
    parser.add_argument("--seed", type=int, default=1)
    args = parser.parse_args(argv)
    written = []
    for name in EFFECTS if "all" in args.effects else args.effects:
        files = generate(name, args.frame, args.seed, args.out)
        effect = EFFECTS[name]
        record(files, "generated: ogs-assets gen_flipbooks.py", f"effect={name} seed={args.seed}")
        print(f"{name}: {FRAMES} frames at {effect['fps']} per second, {'repeats' if effect['loop'] else 'plays once'}, "
              f"blend {effect['blend']}, sheet {args.frame * COLUMNS} px")
        written += files
    print(f"{len(written)} file(s) in {args.out}")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # Windows pipes default to a legacy code page
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
