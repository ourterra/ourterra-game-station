"""Surfaces that people build with. Each covers 2 m x 2 m of wall, roof or ground.

Used by gen_textures.py. Every function returns albedo, height, roughness, ao, depth and, for metal,
metallic. "paint" is the main colour as three numbers from 0 to 255.
"""
import numpy as np

import ogs_noise as noise
from ogs_surface import Blocks, color, field, mix, occlusion


def brick(size, seed):
    """Running bond: 24 courses of 25 cm bricks with 1 cm joints, 12 courses to the metre."""
    wobble = field(size, 24, seed + 1, 3)
    blocks = Blocks(size, seed, rows=24, columns=8, warp_x=wobble * 0.0009, warp_y=field(size, 20, seed + 2, 3) * 0.0009)
    fine = field(size, 128, seed + 3, 3)
    grain = field(size, 48, seed + 4, 4)
    chips = np.clip(field(size, 40, seed + 5, 3) - 0.25, 0, None) * 0.012
    edge = blocks.inside(0.0035) - chips
    face = noise.smoothstep(0.0022, 0.0052, edge)
    tilt = (blocks.tone - 0.5) * (blocks.u - 0.5) * 0.18 + (blocks.mood - 0.5) * 0.14
    mortar = 0.3 + 0.05 * fine + 0.04 * grain
    height = np.clip(mix(mortar, 0.74 + tilt + 0.05 * grain + 0.05 * fine, face), 0, 1)

    red = mix(color((133, 62, 44)), color((178, 96, 66)), blocks.tone + 0.3 * grain)
    red = mix(red, color((94, 48, 42)), noise.smoothstep(0.82, 0.95, blocks.mood) * 0.8)
    red = mix(red, color((196, 128, 90)), noise.smoothstep(0.18, 0.05, blocks.mood) * 0.6)
    red = red * (1 + 0.16 * fine[..., None] + 0.1 * grain[..., None])
    grey = color((158, 149, 134)) * (1 + 0.1 * fine[..., None] + 0.1 * grain[..., None])
    albedo = mix(grey, red, face)
    bloom = noise.smoothstep(0.2, 0.6, field(size, 5, seed + 6, 5) + 0.2 * fine)
    albedo = mix(albedo, color((190, 176, 160)), bloom * 0.28)
    soot = noise.smoothstep(0.1, 0.6, field(size, 3, seed + 7, 5))
    albedo = albedo * (1 - 0.22 * soot[..., None])
    roughness = np.clip(0.88 + 0.06 * fine - 0.05 * face, 0, 1)
    return dict(albedo=albedo, height=height, roughness=roughness, ao=occlusion(height, size, 1.6), depth=0.011)


def stone(size, seed):
    """Cut stone: 6 courses of blocks of different length with narrow joints and dressed faces."""
    blocks = Blocks(size, seed, rows=6, columns=3, vary=0.32, warp_x=field(size, 10, seed + 1, 3) * 0.0012,
                    warp_y=field(size, 10, seed + 2, 3) * 0.0012)
    fine = field(size, 96, seed + 3, 4)
    broad = field(size, 7, seed + 4, 5)
    strokes = field(size, 26, seed + 5, 3, stretch=3)
    edge = blocks.inside(0.006) - np.clip(field(size, 30, seed + 6, 3) - 0.2, 0, None) * 0.012
    face = noise.smoothstep(0.0018, 0.009, edge)
    relief = 0.05 * strokes + 0.05 * fine + 0.05 * broad + (blocks.mood - 0.5) * 0.1
    height = np.clip(mix(0.22 + 0.04 * fine, 0.72 + relief, face), 0, 1)

    sand = mix(color((150, 134, 108)), color((186, 168, 136)), blocks.tone + 0.35 * broad)
    sand = mix(sand, color((138, 132, 122)), noise.smoothstep(0.6, 0.9, blocks.mood) * 0.7)
    sand = sand * (1 + 0.14 * fine[..., None] + 0.08 * strokes[..., None])
    albedo = mix(color((112, 104, 90)), sand, face)
    dirt = noise.smoothstep(0.1, 0.55, broad + 0.4 * field(size, 14, seed + 7, 4))
    albedo = mix(albedo, albedo * color((168, 158, 140)), dirt * 0.8)
    roughness = np.clip(0.84 + 0.08 * fine, 0, 1)
    return dict(albedo=albedo, height=height, roughness=roughness, ao=occlusion(height, size, 1.8), depth=0.014)


def plaster(size, seed, paint=None):
    """Lime plaster: soft waves of the trowel, fine sand, hairline cracks and rain marks."""
    base = color(paint or (206, 184, 146))
    broad = field(size, 4, seed + 1, 5)
    waves = field(size, 12, seed + 2, 3, stretch=1)
    sand = field(size, 190, seed + 3, 2)
    warp = field(size, 8, seed + 4, 4)
    x, y = noise.grid(size, size, 5, 5)
    near, second, _ = noise.worley(x + 0.6 * warp, y + 0.6 * waves, 5, 5, seed + 5)
    crack = noise.smoothstep(0.022, 0.004, second - near) * noise.smoothstep(0.05, 0.4, field(size, 3, seed + 6, 4))
    height = np.clip(0.6 + 0.16 * broad + 0.12 * waves + 0.045 * sand - 0.35 * crack, 0, 1)

    stains = noise.smoothstep(-0.05, 0.55, field(size, 3, seed + 7, 6))
    runs = noise.smoothstep(0.1, 0.6, _vertical(size, 34, 3, seed + 8))
    albedo = base * (1 + 0.05 * sand[..., None] + 0.1 * broad[..., None])
    albedo = mix(albedo, base * color((196, 184, 166)), stains * 0.6)
    albedo = mix(albedo, base * color((158, 146, 128)), runs * stains * 0.5)
    albedo = mix(albedo, base * 0.5, crack * 0.75)
    roughness = np.clip(0.9 + 0.05 * sand, 0, 1)
    return dict(albedo=albedo, height=height, roughness=roughness, ao=occlusion(height, size, 1.2), depth=0.012)


def slate(size, seed):
    """Roof slates: 10 overlapping courses of 25 cm slates; "down" on the texture is down the roof."""
    blocks = Blocks(size, seed, rows=10, columns=8, vary=0.05, warp_x=field(size, 40, seed + 1, 3) * 0.0008,
                    warp_y=field(size, 36, seed + 2, 3) * 0.0016)
    fine = field(size, 90, seed + 3, 4)
    layers = field(size, 9, seed + 4, 5, stretch=4)
    # The gaps stand upright; each slate rises towards its lower edge and lies on the course below.
    side = np.minimum(blocks.u, 1 - blocks.u) * blocks.width
    gap = noise.smoothstep(0.0009, 0.0036, side)
    corner = noise.smoothstep(0.0, 0.004, blocks.inside(0.016))
    lying = 0.3 + 0.42 * blocks.v + (blocks.tone - 0.5) * 0.12 + (blocks.mood - 0.5) * (blocks.u - 0.5) * 0.12
    height = lying + 0.05 * layers + 0.03 * fine
    lower = (1 - corner) * noise.smoothstep(0.5, 0.8, blocks.v)
    height = np.clip(mix(0.16, height, gap) * (1 - 0.5 * lower), 0, 1)

    grey = mix(color((62, 70, 80)), color((98, 106, 116)), blocks.tone + 0.35 * layers)
    grey = mix(grey, color((88, 78, 92)), noise.smoothstep(0.7, 0.95, blocks.mood) * 0.6)
    grey = mix(grey, color((80, 92, 84)), noise.smoothstep(0.25, 0.05, blocks.mood) * 0.6)
    albedo = grey * (1 + 0.16 * fine[..., None])
    shade = noise.smoothstep(0.16, 0.0, blocks.v)  # the course above lies over this part
    albedo = albedo * (1 - 0.45 * shade[..., None]) * (0.35 + 0.65 * gap[..., None]) * (1 - 0.4 * lower[..., None])
    lichen = noise.smoothstep(0.38, 0.52, field(size, 9, seed + 5, 5) + 0.25 * fine)
    albedo = mix(albedo, color((134, 138, 106)), lichen * 0.6)
    roughness = np.clip(0.6 + 0.1 * fine + 0.25 * lichen, 0, 1)
    ao = occlusion(height, size, 1.4) * (1 - 0.45 * shade)
    return dict(albedo=albedo, height=height, roughness=roughness, ao=ao, depth=0.022)


def cobble(size, seed):
    """Cobblestone street: 14 courses of worn setts with sand and a little moss in the joints."""
    blocks = Blocks(size, seed, rows=14, columns=13, vary=0.3, warp_x=field(size, 9, seed + 1, 4) * 0.008,
                    warp_y=field(size, 8, seed + 2, 4) * 0.009)
    fine = field(size, 110, seed + 3, 3)
    broad = field(size, 5, seed + 4, 4)
    edge = blocks.inside(0.02) - 0.004 * field(size, 34, seed + 5, 3)
    dome = np.sqrt(np.clip(edge / 0.03, 0, 1))
    top = 0.36 + 0.4 * dome + 0.12 * (blocks.tone - 0.5) + 0.05 * fine
    joint = 0.3 + 0.05 * field(size, 60, seed + 6, 3)
    face = noise.smoothstep(0.001, 0.009, edge)
    height = np.clip(mix(joint, top, face), 0, 1)

    grey = mix(color((92, 90, 88)), color((142, 138, 132)), blocks.tone + 0.3 * broad)
    grey = mix(grey, color((120, 98, 84)), noise.smoothstep(0.78, 0.95, blocks.mood) * 0.7)
    grey = grey * (0.82 + 0.26 * dome[..., None] + 0.14 * fine[..., None])
    earth = mix(color((70, 60, 48)), color((104, 92, 74)), field(size, 60, seed + 6, 3) + 0.5)
    moss = noise.smoothstep(0.05, 0.4, broad + 0.3 * fine)
    earth = mix(earth, color((62, 74, 36)), moss * 0.8)
    albedo = mix(earth, grey, face)
    roughness = np.clip(mix(0.95, 0.66 - 0.14 * dome + 0.08 * fine, face), 0, 1)
    return dict(albedo=albedo, height=height, roughness=roughness, ao=occlusion(height, size, 2.0), depth=0.03)


def planks(size, seed, paint=None):
    """Painted boards: 12 upright planks; the paint has come off along edges and grain."""
    base = color(paint or (64, 112, 116))
    boards = Blocks(size, seed, rows=1, columns=12, shift=0, vary=0.12)
    lean = boards.tone * 7.0
    x, y = noise.grid(size, size, 72, 3)
    grain = noise.fbm(x + 0.9 * field(size, 6, seed + 1, 3) + np.floor(lean), y, 72, 3, seed + 2, octaves=4)
    fine = field(size, 120, seed + 3, 2)
    broad = field(size, 5, seed + 4, 5)
    side = np.minimum(boards.u, 1 - boards.u) * boards.width
    board = noise.smoothstep(0.0012, 0.0045, side)
    worn = noise.smoothstep(0.2, 0.34, broad * 0.75 + 0.55 * grain + 0.3 * noise.smoothstep(0.014, 0.002, side)
                            + (boards.mood - 0.5) * 0.35)
    layer = 1 - worn
    height = 0.56 + 0.07 * grain * (0.4 + worn) + (boards.tone - 0.5) * 0.12 + 0.07 * layer + 0.015 * fine
    height = np.clip(mix(0.12, height, board), 0, 1)

    wood = mix(color((104, 84, 64)), color((156, 134, 106)), grain * 0.9 + 0.5)
    wood = mix(wood, color((122, 118, 112)), 0.35)
    coat = base * (0.9 + 0.2 * boards.mood[..., None] + 0.1 * broad[..., None] + 0.07 * grain[..., None])
    coat = mix(coat, base * color((170, 160, 148)), noise.smoothstep(0.0, 0.6, field(size, 3, seed + 5, 6)) * 0.5)
    albedo = mix(wood, coat, layer) * (0.25 + 0.75 * board[..., None])
    rim = np.clip(1 - np.abs(worn - 0.5) * 2, 0, 1)
    albedo = albedo * (1 - 0.18 * rim[..., None])
    roughness = np.clip(mix(0.86, 0.52 + 0.1 * broad, layer) + 0.04 * fine, 0, 1)
    return dict(albedo=albedo, height=height, roughness=roughness, ao=occlusion(height, size, 1.6), depth=0.012)


def wood(size, seed):
    """Bare weathered timber without joints, for things made of single boards; the grain runs down."""
    bend = field(size, 4, seed + 1, 4)
    x, y = noise.grid(size, size, 40, 2)
    knots_x, knots_y = noise.grid(size, size, 7, 2)
    near, _, which = noise.worley(knots_x, knots_y, 7, 2, seed + 2)
    knot = noise.smoothstep(0.5, 0.0, np.hypot(near, 0)) * (which > 0.55)
    rings = noise.fbm(x + 1.5 * bend + 2.2 * knot, y, 40, 2, seed + 3, octaves=5, gain=0.6)
    fx, fy = noise.grid(size, size, 170, 5)
    fibre = noise.fbm(fx + 1.2 * bend, fy, 170, 5, seed + 4, octaves=2)
    split = noise.smoothstep(0.5, 0.66, noise.perlin(x * 2 + 2.0 * bend, y, 80, 2, seed + 5)) * noise.smoothstep(0.0, 0.4, bend)
    height = np.clip(0.62 + 0.12 * rings + 0.09 * fibre - 0.3 * split - 0.08 * knot, 0, 1)
    tone = mix(color((98, 74, 52)), color((158, 126, 90)), rings * 0.9 + 0.5)
    tone = mix(tone, color((134, 126, 114)), noise.smoothstep(-0.2, 0.5, field(size, 3, seed + 6, 5)) * 0.55)
    albedo = tone * (1 + 0.16 * fibre[..., None])
    albedo = mix(albedo, color((66, 44, 30)), knot * 0.75)
    albedo = mix(albedo, color((46, 34, 26)), split * 0.85)
    roughness = np.clip(0.82 + 0.08 * fibre, 0, 1)
    return dict(albedo=albedo, height=height, roughness=roughness, ao=occlusion(height, size, 1.6), depth=0.008)


def metal(size, seed, paint=None, sound=0.0):
    """Painted sheet steel: rust eats the paint from flaws outwards, bare metal shows in scratches.
    A higher "sound" keeps more of the paint."""
    base = color(paint or (72, 92, 84))
    broad = field(size, 4, seed + 1, 6, gain=0.55)
    fine = field(size, 100, seed + 2, 4)
    pits = field(size, 34, seed + 3, 4)
    amount = broad + 0.35 * pits + 0.12 * fine - sound
    rust = noise.smoothstep(0.12, 0.2, amount)
    deep = noise.smoothstep(0.24, 0.6, amount)
    blister = noise.smoothstep(0.02, 0.12, amount) * (1 - rust)
    x, y = noise.grid(size, size, 90, 5)
    lines = noise.perlin(x + 0.7 * field(size, 5, seed + 4, 2), y, 90, 5, seed + 5)
    scratch = noise.smoothstep(0.56, 0.72, lines) * noise.smoothstep(0.1, 0.4, field(size, 4, seed + 6, 4)) * (1 - rust)
    runs = noise.smoothstep(0.05, 0.5, _vertical(size, 40, 3, seed + 7)) * noise.smoothstep(-0.25, 0.1, broad) * (1 - rust)
    height = 0.6 + 0.07 * blister - 0.05 * scratch + 0.02 * field(size, 6, seed + 8, 3)
    height = np.clip(height + rust * (0.02 + 0.13 * pits + 0.09 * fine) - 0.12 * deep, 0, 1)

    coat = base * (1 + 0.08 * broad[..., None] + 0.05 * fine[..., None])
    coat = mix(coat, color((128, 78, 44)), runs * 0.55)
    orange = mix(color((104, 52, 28)), color((166, 92, 42)), pits + 0.45 + 0.5 * fine)
    orange = mix(orange, color((62, 38, 30)), deep * 0.75)
    albedo = mix(coat, orange, rust)
    albedo = mix(albedo, color((168, 168, 166)), scratch)
    roughness = np.clip(mix(0.44 + 0.08 * fine + 0.2 * runs, 0.9, rust), 0, 1)
    roughness = mix(roughness, 0.36, scratch)
    return dict(albedo=albedo, height=height, roughness=roughness, ao=occlusion(height, size, 1.5), depth=0.012,
                metallic=np.clip(scratch, 0, 1))


def iron(size, seed):
    """Dark cast or wrought iron with a few rusty spots, for hoops, legs and fittings."""
    return metal(size, seed, (56, 54, 55), sound=0.16)


def _vertical(size, columns, rows, seed):
    """Noise drawn out downwards, for rain and rust marks."""
    x, y = noise.grid(size, size, columns, rows)
    return noise.fbm(x, y, columns, rows, seed, octaves=3)


BUILT = {"brick": brick, "stone": stone, "plaster": plaster, "slate": slate, "cobble": cobble,
         "planks": planks, "wood": wood, "metal": metal, "iron": iron}
PAINTED = ("plaster", "planks", "metal")
