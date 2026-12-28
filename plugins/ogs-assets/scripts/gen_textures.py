#!/usr/bin/env python3
"""Generate tileable PBR texture sets and alpha foliage cards.

Nature: bark, mud, leather, rock, moss. Buildings: brick, stone, plaster, slate, cobble,
planks (painted boards), wood (bare), metal (painted, rusty), iron. Each writes <name>_albedo.png (sRGB),
<name>_normal.png (OpenGL, +Y up: Godot, Unity, three.js, glTF), <name>_orm.png
(R=AO, G=roughness, B=metallic), <name>_height.png and, for mud, <name>_wetness.png.
A building surface covers 2 m x 2 m: a wall 6 m long repeats it three times.
Cards (needles, fern, grass): <name>_albedo.png with alpha, drawn bottom (attachment)
to top (tip). Needs numpy and Pillow.
"""
import argparse
import os
import re
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ogs_noise as noise  # noqa: E402
from built_surfaces import BUILT, PAINTED  # noqa: E402
from ledger import record  # noqa: E402
from ogs_surface import color, mix, occlusion  # noqa: E402


def bark(size, seed):
    # Few cells vertically and many horizontally give long upright plates.
    x, y = noise.grid(size, size, 9, 3)
    wx = x + 0.55 * noise.fbm(x, y, 9, 3, seed + 1, octaves=5)
    wy = y + 0.2 * noise.fbm(x, y, 9, 3, seed + 2)
    f1, f2, cell = noise.worley(wx, wy, 9, 3, seed + 3)
    edge = f2 - f1
    crack = 1 - noise.smoothstep(0.015, 0.13, edge)
    plate = noise.smoothstep(0.0, 0.4, edge)
    # Smaller flakes break up the large plates.
    sx, sy = noise.grid(size, size, 22, 14)
    s1, s2, flake = noise.worley(sx + 0.5 * noise.fbm(sx, sy, 22, 14, seed + 8, octaves=4), sy, 22, 14, seed + 9)
    flake_edge = 1 - noise.smoothstep(0.02, 0.2, s2 - s1)
    fx, fy = noise.grid(size, size, 64, 8)
    fibres = noise.fbm(fx + 0.4 * noise.fbm(fx, fy, 64, 8, seed + 4), fy, 64, 8, seed + 5, octaves=3)
    dx, dy = noise.grid(size, size, 32, 32)
    fine = noise.fbm(dx, dy, 32, 32, seed + 6)
    height = 0.55 * plate + 0.18 * fibres + 0.14 * fine + 0.08 * flake - 0.08 * flake_edge - 0.1 * crack + 0.22
    height = np.clip(height, 0, 1)

    plates = mix(color((88, 72, 60)), color((112, 94, 78)), 0.6 * cell + 0.4 * flake + 0.5 * fine)
    albedo = mix(color((52, 40, 31)), plates, noise.smoothstep(0.18, 0.62, height))
    albedo = albedo * (1 + 0.22 * fibres[..., None]) * (1 - 0.12 * flake_edge[..., None])
    lx, ly = noise.grid(size, size, 4, 4)
    moss = noise.smoothstep(0.14, 0.45, noise.fbm(lx, ly, 4, 4, seed + 7, octaves=5) + 0.25 * fine) * (1 - crack)
    moss_color = mix(color((56, 68, 28)), color((92, 104, 48)), fine + 0.5)
    albedo = mix(albedo, moss_color, moss * 0.75)
    roughness = np.clip(0.86 + 0.08 * fine + 0.08 * moss, 0, 1)
    return dict(albedo=albedo, height=height, roughness=roughness,
                ao=occlusion(height, size, 3.0) * (1 - 0.25 * crack), depth=0.035)


def mud(size, seed):
    x, y = noise.grid(size, size, 4, 4)
    lumps = noise.fbm(x, y, 4, 4, seed + 1, octaves=6, gain=0.55)
    dx, dy = noise.grid(size, size, 48, 48)
    fine = noise.fbm(dx, dy, 48, 48, seed + 2, octaves=3)
    px, py = noise.grid(size, size, 22, 22)
    f1, _, cell = noise.worley(px, py, 22, 22, seed + 3)
    pebble_mask = (cell > 0.74).astype(np.float32)
    pebble = np.sqrt(np.clip(1 - (f1 / (0.18 + 0.2 * np.clip(cell - 0.74, 0, 1))) ** 2, 0, 1)) * pebble_mask

    ground = 0.5 + 0.42 * lumps + 0.05 * fine
    level = float(np.quantile(ground, 0.33))
    puddle = noise.smoothstep(level + 0.012, level - 0.012, ground)
    damp = noise.smoothstep(level + 0.14, level, ground)
    height = np.maximum(ground, level) + 0.07 * pebble * (1 - 0.6 * puddle)
    height = np.clip(height, 0, 1)

    soil = mix(color((74, 52, 33)), color((104, 78, 52)), lumps * 1.2 + 0.5)
    soil = soil * (1 + 0.12 * fine[..., None])
    albedo = mix(soil, soil * 0.62, damp)
    albedo = mix(albedo, color((38, 30, 22)), puddle)
    stone = mix(color((78, 68, 56)), color((104, 94, 80)), cell * 2.5 - 1.6)
    albedo = mix(albedo, stone * mix(1.0, 0.6, damp)[..., None], noise.smoothstep(0.0, 0.3, pebble) * (1 - puddle))
    roughness = mix(np.clip(0.82 + 0.1 * fine, 0, 1), 0.34, damp)
    roughness = mix(roughness, 0.45, noise.smoothstep(0.0, 0.3, pebble) * (1 - puddle))
    roughness = mix(roughness, 0.035, puddle)
    return dict(albedo=albedo, height=height, roughness=roughness, ao=occlusion(height, size, 4.0),
                wetness=np.clip(np.maximum(puddle, damp * 0.6), 0, 1), depth=0.04)


def leather(size, seed):
    x, y = noise.grid(size, size, 42, 42)
    wx = x + 0.35 * noise.fbm(x, y, 42, 42, seed + 1, octaves=2)
    wy = y + 0.35 * noise.fbm(x, y, 42, 42, seed + 2, octaves=2)
    f1, f2, cell = noise.worley(wx, wy, 42, 42, seed + 3)
    grain = noise.smoothstep(0.0, 0.2, f2 - f1)
    lx, ly = noise.grid(size, size, 5, 5)
    warp = noise.fbm(lx, ly, 5, 5, seed + 4, octaves=4)
    # Stretched noise makes long folds instead of closed loops.
    cx, cy = noise.grid(size, size, 3, 9)
    ridge = 1 - np.abs(noise.perlin(cx + 0.35 * warp, cy + 0.6 * warp, 3, 9, seed + 5))
    crease = noise.smoothstep(0.91, 0.995, ridge) * noise.smoothstep(0.0, 0.35, noise.fbm(lx, ly, 5, 5, seed + 6))
    wear = noise.smoothstep(0.02, 0.4, noise.fbm(lx, ly, 5, 5, seed + 7, octaves=6))
    sx, sy = noise.grid(size, size, 6, 96)
    scuff = noise.smoothstep(0.45, 0.7, noise.perlin(sx + 0.3 * warp, sy, 6, 96, seed + 8)) * wear
    dx, dy = noise.grid(size, size, 160, 160)
    pores = noise.perlin(dx, dy, 160, 160, seed + 9)

    height = 0.55 + 0.22 * grain * (1 - 0.55 * wear) - 0.3 * crease + 0.035 * pores - 0.03 * scuff
    height = np.clip(height, 0, 1)
    base = mix(color((96, 50, 26)), color((126, 70, 36)), cell * 0.7 + warp)
    albedo = mix(color((52, 26, 14)), base, grain * 0.75 + 0.25)
    albedo = mix(albedo, color((168, 112, 68)), wear * (0.35 + 0.45 * grain))
    albedo = mix(albedo, color((196, 150, 108)), scuff * 0.6)
    albedo = mix(albedo, color((40, 20, 10)), crease * 0.8)
    roughness = mix(np.full_like(height, 0.56), 0.36, wear * grain)
    roughness = mix(roughness, 0.74, np.maximum(crease, 1 - grain) * 0.7)
    roughness = mix(roughness, 0.68, scuff)
    return dict(albedo=albedo, height=height, roughness=roughness, ao=occlusion(height, size, 3.0), depth=0.018)


def rock(size, seed):
    x, y = noise.grid(size, size, 5, 5)
    warp = noise.fbm(x, y, 5, 5, seed + 1)
    ridged = 1 - np.abs(noise.fbm(x + 0.5 * warp, y - 0.4 * warp, 5, 5, seed + 2, octaves=6, gain=0.55)) * 2
    f1, f2, cell = noise.worley(x * 2 + 0.6 * warp, y * 2 + 0.6 * warp, 10, 10, seed + 3)
    facet = noise.smoothstep(0.0, 0.35, f2 - f1)
    dx, dy = noise.grid(size, size, 64, 64)
    fine = noise.fbm(dx, dy, 64, 64, seed + 4, octaves=3)
    height = np.clip(0.3 + 0.35 * ridged + 0.2 * facet + 0.08 * fine + 0.1 * cell, 0, 1)
    albedo = mix(color((86, 84, 80)), color((142, 138, 128)), ridged * 0.7 + cell * 0.4)
    albedo = albedo * (1 + 0.18 * fine[..., None])
    lichen = noise.smoothstep(0.2, 0.45, noise.fbm(x, y, 5, 5, seed + 5, octaves=5) + 0.3 * fine)
    albedo = mix(albedo, color((126, 134, 92)), lichen * 0.7)
    roughness = np.clip(0.78 + 0.1 * fine + 0.1 * lichen, 0, 1)
    return dict(albedo=albedo, height=height, roughness=roughness, ao=occlusion(height, size, 3.0), depth=0.05)


def moss(size, seed):
    x, y = noise.grid(size, size, 6, 6)
    patches = noise.fbm(x, y, 6, 6, seed + 1, octaves=5)
    cx, cy = noise.grid(size, size, 40, 40)
    # Warped cells give cushions of uneven shape instead of a grid of dots.
    wx = cx + 0.8 * noise.fbm(cx, cy, 40, 40, seed + 4, octaves=3)
    wy = cy + 0.8 * noise.fbm(cx, cy, 40, 40, seed + 5, octaves=3)
    f1, _, cell = noise.worley(wx, wy, 40, 40, seed + 2)
    tuft = np.clip(1 - f1 * 1.1, 0, 1)
    dx, dy = noise.grid(size, size, 128, 128)
    fine = noise.perlin(dx, dy, 128, 128, seed + 3)
    gx, gy = noise.grid(size, size, 96, 96)
    grain = noise.fbm(gx + 0.8 * fine, gy + 0.8 * fine, 96, 96, seed + 6, octaves=3)
    cover = noise.smoothstep(-0.2, 0.14, patches + 0.25 * grain)
    height = np.clip(0.35 + 0.18 * patches + cover * (0.22 * tuft + 0.2 * grain) + 0.05 * fine, 0, 1)
    soil = mix(color((52, 40, 27)), color((88, 70, 46)), patches + 0.5 + 0.4 * fine)
    green = mix(color((38, 54, 20)), color((104, 120, 50)), np.clip(0.4 * tuft + grain + 0.3 * cell + 0.15, 0, 1))
    albedo = mix(soil, green, cover)
    litter = (cell > 0.9).astype(np.float32) * noise.smoothstep(0.45, 0.2, f1)
    albedo = mix(albedo, color((118, 86, 44)), litter * 0.7)
    roughness = np.clip(0.92 + 0.06 * fine, 0, 1)
    return dict(albedo=albedo, height=height, roughness=roughness, ao=occlusion(height, size, 3.5), depth=0.03)


def stroke(canvas, alpha, start, end, width0, width1, rgb):
    """Composite one anti-aliased tapered line (premultiplied) onto canvas/alpha."""
    size = alpha.shape[0]
    pad = max(width0, width1) / 2 + 1
    left, right = int(max(min(start[0], end[0]) - pad, 0)), int(min(max(start[0], end[0]) + pad + 1, size))
    top, bottom = int(max(min(start[1], end[1]) - pad, 0)), int(min(max(start[1], end[1]) + pad + 1, size))
    if right <= left or bottom <= top:
        return
    yy, xx = np.mgrid[top:bottom, left:right].astype(np.float32) + 0.5
    dx, dy = end[0] - start[0], end[1] - start[1]
    t = np.clip(((xx - start[0]) * dx + (yy - start[1]) * dy) / max(dx * dx + dy * dy, 1e-6), 0, 1)
    distance = np.hypot(xx - start[0] - t * dx, yy - start[1] - t * dy)
    cover = np.clip((width0 + (width1 - width0) * t) / 2 - distance + 0.5, 0, 1)[..., None]
    canvas[top:bottom, left:right] = rgb * cover + canvas[top:bottom, left:right] * (1 - cover)
    alpha[top:bottom, left:right] = cover[..., 0] + alpha[top:bottom, left:right] * (1 - cover[..., 0])


def finish_card(canvas, alpha):
    """Un-premultiply and bleed the average colour into transparent pixels (no dark mip fringes)."""
    average = canvas.sum(axis=(0, 1)) / max(float(alpha.sum()), 1.0)
    rgb = np.where(alpha[..., None] > 0.004, canvas / np.maximum(alpha[..., None], 0.004), average)
    return dict(albedo=rgb.astype(np.float32), alpha=alpha)


def blank_card(size):
    return np.zeros((size, size, 3), np.float32), np.zeros((size, size), np.float32)


def point(origin, angle, length):
    """Angle in radians measured from "up" (towards the tip), positive to the right."""
    return (origin[0] + np.sin(angle) * length, origin[1] - np.cos(angle) * length)


def needles(size, seed):
    rng = np.random.default_rng(seed)
    canvas, alpha = blank_card(size)
    n = float(size)
    wood = color((58, 40, 24))

    def twig(origin, angle, length, width):
        end = point(origin, angle, length)
        steps = max(2, int(length / (0.011 * n)))
        for i in range(steps):
            at = (i + 0.5) / steps
            base = (origin[0] + (end[0] - origin[0]) * at, origin[1] + (end[1] - origin[1]) * at)
            for side in (-1, 1):
                tone = rng.uniform(0, 1) * 0.55 + at * 0.45
                green = mix(color((22, 46, 26)), color((84, 112, 52)), tone)
                spread = side * rng.uniform(0.55, 1.15)
                stroke(canvas, alpha, base, point(base, angle + spread, rng.uniform(0.04, 0.066) * n * (1 - 0.3 * at)),
                       0.0105 * n, 0.004 * n, green)
        stroke(canvas, alpha, origin, end, width, width * 0.4, wood)

    base = (0.5 * n, 0.995 * n)
    for i in range(11):
        height = 0.04 + 0.078 * i
        origin = (0.5 * n + rng.uniform(-0.006, 0.006) * n, base[1] - height * n)
        for side in (-1, 1):
            length = ((1 - height) * 0.40 + 0.05) * n * rng.uniform(0.85, 1.1)
            twig((origin[0], origin[1] - rng.uniform(0, 0.03) * n), side * rng.uniform(0.82, 1.08), length, 0.009 * n)
    twig(base, 0.0, 0.93 * n, 0.022 * n)
    return finish_card(canvas, alpha)


def fern(size, seed):
    rng = np.random.default_rng(seed)
    canvas, alpha = blank_card(size)
    n = float(size)
    base_y = 0.995 * n
    pairs = 15
    for i in range(pairs):
        t = i / (pairs - 1)
        height = 0.07 + 0.84 * t
        origin = (0.5 * n, base_y - height * n)
        length = (0.43 * np.sin(np.pi * (0.24 + 0.7 * t)) + 0.015) * n
        for side in (-1, 1):
            angle = side * (1.38 - 0.55 * t + rng.uniform(-0.07, 0.07))
            tone = rng.uniform(0, 0.45) + 0.55 * t
            green = mix(color((36, 68, 26)), color((112, 144, 50)), tone)
            tip = point(origin, angle, length)
            # Each leaflet carries its own small lobes, which reads as a fern rather than a palm.
            lobes = max(3, int(length / (0.026 * n)))
            for k in range(lobes):
                at = (k + 0.6) / (lobes + 0.3)
                base = (origin[0] + (tip[0] - origin[0]) * at, origin[1] + (tip[1] - origin[1]) * at)
                reach = 0.046 * n * (1 - 0.75 * at) * (1 - 0.45 * t)
                for turn in (-1.05, 1.05):
                    stroke(canvas, alpha, base, point(base, angle + turn, reach), 0.022 * n * (1 - 0.6 * at),
                           0.006 * n, green * rng.uniform(0.92, 1.08))
            stroke(canvas, alpha, origin, tip, 0.008 * n, 0.003 * n, green * 0.7)
    stroke(canvas, alpha, (0.5 * n, base_y), (0.5 * n, 0.03 * n), 0.022 * n, 0.004 * n, color((78, 92, 36)))
    return finish_card(canvas, alpha)


def grass(size, seed):
    rng = np.random.default_rng(seed)
    canvas, alpha = blank_card(size)
    n = float(size)
    for _ in range(70):
        start = (rng.uniform(0.38, 0.62) * n, 0.998 * n)
        angle = (start[0] / n - 0.5) * 1.8 + rng.uniform(-0.22, 0.22)
        bend = rng.uniform(-0.12, 0.12) + angle * 0.22
        length = rng.uniform(0.35, 0.82) * n
        width = rng.uniform(0.012, 0.022) * n
        green = mix(color((40, 66, 26)), color((150, 150, 72)), rng.uniform(0, 1) ** 1.6)
        here = start
        for segment in range(5):
            there = point(here, angle + bend * segment * 0.5, length / 5)
            stroke(canvas, alpha, here, there, width * (1 - segment / 5.2), width * (1 - (segment + 1) / 5.2),
                   green * (0.55 + 0.45 * min(1.0, (segment + 1) / 3)))
            here = there
    return finish_card(canvas, alpha)


MATERIALS = {"bark": bark, "mud": mud, "leather": leather, "rock": rock, "moss": moss, **BUILT}
CARDS = {"needles": needles, "fern": fern, "grass": grass}
GROUPS = {"nature": ["bark", "mud", "leather", "rock", "moss", *CARDS], "buildings": list(BUILT)}


def normal_map(height, depth, directx=False):
    size_y, size_x = height.shape
    dh_dx = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) * size_x / 2.0
    dh_drow = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) * size_y / 2.0
    nx = -dh_dx * depth
    ny = dh_drow * depth
    if directx:
        ny = -ny
    nz = np.ones_like(height)
    length = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([nx / length, ny / length, nz / length], axis=-1) * 0.5 + 0.5


def save(path, data):
    array = (np.clip(data, 0, 1) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(array).save(path)
    return path


def generate(name, size, seed, out, directx=False, unity=False, paint=None):
    os.makedirs(out, exist_ok=True)

    def target(kind):
        return os.path.join(out, f"{name}_{kind}.png")

    if name in CARDS:
        card = CARDS[name](size, seed)
        return [save(target("albedo"), np.dstack([card["albedo"], card["alpha"]]))]
    maps = MATERIALS[name](size, seed, paint) if name in PAINTED else MATERIALS[name](size, seed)

    metallic = maps.get("metallic", np.zeros_like(maps["height"]))
    files = [
        save(target("albedo"), maps["albedo"]),
        save(target("normal"), normal_map(maps["height"], maps["depth"], directx)),
        save(target("orm"), np.stack([maps["ao"], maps["roughness"], metallic], axis=-1)),
        save(target("height"), maps["height"]),
    ]
    if "wetness" in maps:
        files.append(save(target("wetness"), maps["wetness"]))
    if unity:
        # URP Lit: metallic in RGB, smoothness in alpha.
        rgba = np.dstack([metallic, metallic, metallic, 1 - maps["roughness"]])
        files.append(save(target("metallic_smoothness"), rgba))
        files.append(save(target("ao"), maps["ao"]))
    return files


def hex_color(text):
    if not re.fullmatch(r"#?[0-9a-fA-F]{6}", text):
        raise argparse.ArgumentTypeError(f"{text!r} is not a color like #40706f")
    return tuple(bytes.fromhex(text.lstrip("#")))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("materials", nargs="+", choices=[*sorted(MATERIALS), *sorted(CARDS), *GROUPS, "all"])
    parser.add_argument("--out", default="assets/textures")
    parser.add_argument("--size", type=int, default=1024)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--color", type=hex_color, help=f"main color of {', '.join(PAINTED)}, for example #a8503c")
    parser.add_argument("--directx", action="store_true", help="flip the normal green channel (Unreal)")
    parser.add_argument("--unity", action="store_true", help="also write metallic-smoothness and AO maps")
    args = parser.parse_args(argv)
    if not 64 <= args.size <= 4096 or args.size & (args.size - 1):
        parser.error("--size must be a power of two between 64 and 4096")
    names = [name for wish in args.materials for name in GROUPS.get(wish, [wish])]
    names = sorted(MATERIALS) + sorted(CARDS) if "all" in names else names
    if args.color and not set(names) & set(PAINTED):
        parser.error(f"--color works for {', '.join(PAINTED)}")
    written = []
    for name in names:
        files = generate(name, args.size, args.seed, args.out, args.directx, args.unity, args.color)
        record(files, "generated: ogs-assets gen_textures.py", f"material={name} seed={args.seed}")
        written += files
        print(f"{name}: " + ", ".join(os.path.basename(f) for f in files))
    print(f"{len(written)} file(s) in {args.out}")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # Windows pipes default to a legacy code page
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
