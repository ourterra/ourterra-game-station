"""Props for gen_meshes.py, built from three shapes: bevelled boards, turned bodies and bent tubes.

Units are metres, Y is up, the pivot is on the ground. Texture coordinates are metres / 2, because the
surfaces of built_surfaces.py cover 2 m; wood grain runs along v. Vertex colours hold contact shadows and
the lighter, worn edges.
"""
import math

import numpy as np

UP = np.array([0.0, 1.0, 0.0])


def unit(vector):
    vector = np.asarray(vector, np.float64)
    return vector / max(np.linalg.norm(vector), 1e-9)


def ground_shade(height, tone=1.0):
    """Darker close to the ground."""
    return tone * (0.62 + 0.38 * min(1.0, max(0.0, height / 0.35)))


def board(part, rng, start, end, side, width, thickness, bevel=0.006, tone=None):
    """A beam from start to end. "side" points along its width. Bevelled edges share the normals of the
    faces they join, so they catch the light without extra vertices."""
    start, end = np.asarray(start, np.float64), np.asarray(end, np.float64)
    length = np.linalg.norm(end - start)
    along = (end - start) / length
    across = unit(np.asarray(side, np.float64) - along * np.dot(side, along))
    out = np.cross(along, across)
    half = np.array([length, width, thickness]) / 2
    axes, middle = (along, across, out), (start + end) / 2
    shift = rng.random(2)
    tone = rng.uniform(0.8, 1.0) if tone is None else tone
    ids = {}
    for main in range(3):
        for corner in range(8):
            sign = [1 if corner >> i & 1 else -1 for i in range(3)]
            local = [sign[i] * (half[i] - (0 if i == main else bevel)) for i in range(3)]
            position = middle + sum(axes[i] * local[i] for i in range(3))
            uv = (local[1] if main != 1 else local[2]) / 2 + shift[0], (local[0] if main != 0 else local[2]) / 2 + shift[1]
            ids[main, corner] = part.add(position, axes[main] * sign[main], uv, (ground_shade(position[1], tone),) * 3)
    for main in range(3):
        first, second = [i for i in range(3) if i != main]
        for sign in (0, 1):
            base = sign << main
            quad(part, *(ids[main, base | (a << first) | (b << second)] for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))))
    if bevel <= 0:
        return
    for edge in range(3):  # the edges that run along this axis join the two other faces
        a, b = [i for i in range(3) if i != edge]
        for sa in (0, 1):
            for sb in (0, 1):
                base = (sa << a) | (sb << b)
                quad(part, ids[a, base], ids[a, base | 1 << edge], ids[b, base | 1 << edge], ids[b, base])
    for corner in range(8):
        part.triangle(ids[0, corner], ids[1, corner], ids[2, corner])


def quad(part, a, b, c, d):
    part.triangle(a, b, c)
    part.triangle(a, c, d)


def turned(part, outline, segments, tone=1.0, base=(0.0, 0.0, 0.0), shades=None):
    """Turn an outline of (radius, height) around the upright axis. Its points share smooth normals:
    call it once per smooth piece, so that edges between the pieces stay sharp."""
    outline = np.asarray(outline, np.float64)
    steps = np.gradient(outline, axis=0)
    ids, travelled = [], 0.0
    for row, (radius, height) in enumerate(outline):
        travelled += np.linalg.norm(outline[row] - outline[row - 1]) if row else 0.0
        outward = unit((steps[row][1], -steps[row][0]))
        for column in range(segments + 1):
            angle = math.tau * column / segments
            ring = np.array([math.cos(angle), 0.0, math.sin(angle)])
            normal = ring * outward[0] + UP * outward[1]
            u = angle * float(np.max(outline[:, 0])) / 2
            shade = ground_shade(base[1] + height, tone) * (shades[row] if shades else 1.0)
            ids.append(part.add(np.asarray(base) + ring * radius + UP * height, normal, (u, travelled / 2), (shade,) * 3))
    part.grid(ids, segments + 1)


def tube(part, path, radius, segments, tone=1.0):
    """A round tube along a list of points."""
    path = [np.asarray(point, np.float64) for point in path]
    ids, travelled = [], 0.0
    side = unit(np.cross(path[1] - path[0], (0.31, 0.77, 0.56)))
    for index, point in enumerate(path):
        way = unit(path[min(index + 1, len(path) - 1)] - path[max(index - 1, 0)])
        side = unit(side - way * np.dot(side, way))  # carried along, so the tube does not twist
        other = np.cross(way, side)
        travelled += np.linalg.norm(point - path[index - 1]) if index else 0.0
        for column in range(segments + 1):
            angle = math.tau * column / segments
            normal = side * math.cos(angle) + other * math.sin(angle)
            position = point + normal * radius
            ids.append(part.add(position, normal, (angle * radius / 2, travelled / 2), (ground_shade(position[1], tone),) * 3))
    part.grid(ids, segments + 1)


def flange(part, center, way, radius, inner, thickness, segments, bolts, tone=0.95):
    """The end of a pipe: a ring with bolts and a dark hole. "way" points out of the pipe."""
    way = unit(way)
    side = unit(np.cross(way, UP if abs(way[1]) < 0.9 else (1.0, 0.0, 0.0)))
    other = np.cross(way, side)
    center = np.asarray(center, np.float64)

    def surface(*rows):
        """Rows of (distance along the way, radius, normal along, normal outwards, shade)."""
        ids = []
        for along, r, facing, outwards, shade in rows:
            for column in range(segments + 1):
                angle = math.tau * column / segments
                out = side * math.cos(angle) + other * math.sin(angle)
                position = center + way * along + out * r
                ids.append(part.add(position, way * facing + out * outwards, (angle * radius / 2, (r + along) / 2),
                                    (ground_shade(position[1], tone) * shade,) * 3))
        part.grid(ids, segments + 1)

    half = thickness / 2
    surface((-half, radius, 0, 1, 1), (half, radius, 0, 1, 1))
    surface((half, radius, 1, 0, 1), (half, inner, 1, 0, 1))
    surface((-half, inner, -1, 0, 0.7), (-half, radius, -1, 0, 1))
    surface((half, inner, 0, -1, 0.5), (half - 0.25, inner, 0, -1, 0.04))
    surface((half - 0.25, inner, 1, 0, 0.04), (half - 0.25, 0, 1, 0, 0.02))
    for index in range(bolts):
        angle = math.tau * (index + 0.5) / bolts
        out = side * math.cos(angle) + other * math.sin(angle)
        for face in (1, -1):
            rivet(part, center + out * (radius + inner) / 2 + way * half * face, way * face, 0.013, tone)


def rivet(part, center, way, radius, tone=1.0):
    way = unit(way)
    side = unit(np.cross(way, (0.3, 0.5, 0.8)))
    other = np.cross(way, side)
    shade = (ground_shade(center[1], tone),) * 3
    top = part.add(center + way * radius * 0.7, way, (0.1, 0.1), shade)
    ring = []
    for column in range(6):
        angle = math.tau * column / 6
        out = side * math.cos(angle) + other * math.sin(angle)
        uv = 0.1 + math.cos(angle) * radius / 2, 0.1 + math.sin(angle) * radius / 2
        ring.append(part.add(center + out * radius, unit(out + way * 0.6), uv, shade))
    for column in range(6):
        part.triangle(top, ring[column], ring[(column + 1) % 6])


def barrel(rng, lod, new_part):
    wood, iron = new_part("wood"), new_part("iron")
    height, end, belly = 0.92, 0.285, 0.36 * rng.uniform(0.97, 1.03)

    def radius(y):
        return belly - (belly - end) * (2 * y / height - 1) ** 2

    staves, rows = (14, 8) if lod == 0 else (10, 4)
    for index in range(staves):
        first, last = math.tau * index / staves, math.tau * (index + 1) / staves
        tone, shift = rng.uniform(0.75, 1.0), rng.random()
        gap = 0.012 if lod == 0 else 0.0
        columns = [(first, -0.004, 0.45), (first + gap, 0, 1), (last - gap, 0, 1), (last, -0.004, 0.45)] if lod == 0 else [(first, 0, 1), (last, 0, 1)]
        ids = []
        for row in range(rows):
            y = height * row / (rows - 1)
            slope = 4 * (belly - end) * (2 * y / height - 1) / height
            for angle, inset, shade in columns:
                ring = np.array([math.cos(angle), 0.0, math.sin(angle)])
                ids.append(wood.add(ring * (radius(y) + inset) + UP * y, unit(ring + UP * slope),
                                    (shift + angle * belly / 2, shift + y / 2), (ground_shade(y, tone) * shade,) * 3))
        wood.grid(ids, len(columns))
    for y, facing in ((height - 0.035, 1), (0.0, -1)):  # the lid lies a little lower than the rim
        ids = [wood.add(UP * y, UP * facing, (0.2, 0.2), (0.7,) * 3)]
        for column in range(staves * 2 + 1):
            angle = math.tau * column / (staves * 2)
            ring = np.array([math.cos(angle), 0.0, math.sin(angle)]) * (radius(y) - 0.012)
            ids.append(wood.add(ring + UP * y, UP * facing, (0.2 + ring[0] / 2, 0.2 + ring[2] / 2), (0.42,) * 3))
        for column in range(1, staves * 2 + 1):
            wood.triangle(ids[0], ids[column], ids[column + 1])
    if lod == 0:  # the inside of the rim
        turned(wood, [(radius(height) - 0.012, height - 0.035), (radius(height) - 0.012, height)][::-1], staves * 2, 0.6)
        turned(wood, [(radius(height), height), (radius(height) - 0.012, height)], staves * 2)
    for y in (0.05, 0.25, height - 0.25, height - 0.05):
        low, high = y - 0.019, y + 0.019
        out = 0.004
        segments = staves * 2 if lod == 0 else staves
        turned(iron, [(radius(low) + out, low), (radius(high) + out, high)], segments)
        if lod == 0:
            turned(iron, [(radius(high) + out, high), (radius(high) - 0.004, high)], segments)
            turned(iron, [(radius(low) - 0.004, low), (radius(low) + out, low)], segments)
            angle = rng.uniform(0, math.tau)
            for step in (-0.05, 0.05):
                ring = np.array([math.cos(angle + step), 0.0, math.sin(angle + step)])
                rivet(iron, ring * (radius(y) + out) + UP * y, ring, 0.008)
    return [wood, iron]


def crate(rng, lod, new_part):
    wood, iron = new_part("wood"), new_part("iron")
    half = np.array([rng.uniform(0.75, 1.05), rng.uniform(0.6, 0.85), rng.uniform(0.7, 0.85)]) / 2
    frame, thick, count = 0.09, 0.022, 5 if lod == 0 else 1
    bevel = 0.004 if lod == 0 else 0.0
    for facing, along, across in ((0, 2, 1), (1, 0, 2), (2, 0, 1)):  # axis of the side, of its boards, and across them
        a, b = np.eye(3)[along], np.eye(3)[across]
        wide = half[along] - (thick if facing == 0 else 0)  # the lid covers the walls, two walls cover the others
        high = half[across] - (thick if facing != 1 else 0)
        for sign in (1, -1):
            out = np.eye(3)[facing] * sign
            back = UP * half[1] + out * (half[facing] - thick * 1.5)
            front = back + out * thick
            for index in range(count):
                middle = back + b * ((index + 0.5) * 2 * high / count - high)
                board(wood, rng, middle - a * (wide - thick), middle + a * (wide - thick), b, 2 * high / count - 0.006, thick, bevel)
            for edge in (1, -1):
                rail, post = front + b * edge * (high - frame / 2), front + a * edge * (wide - frame / 2)
                board(wood, rng, rail - a * wide, rail + a * wide, b, frame, thick, bevel)
                board(wood, rng, post - b * (high - frame), post + b * (high - frame), a, frame, thick, bevel)
                if lod == 0:
                    for end in (1, -1):
                        rivet(iron, rail + a * end * (wide - frame / 2) + out * thick / 2, out, 0.007, 0.8)
            if facing != 1:
                reach = a * (wide - frame) + b * (high - frame)
                board(wood, rng, front - reach, front + reach, np.cross(out, reach), frame * 0.9, thick * 0.9, bevel)
    return [wood, iron] if lod == 0 else [wood]


def pipe(rng, lod, new_part, variant=1):
    metal = new_part("metal")
    radius, segments = 0.11, 20 if lod == 0 else 10
    height = 0.24
    if variant % 2:  # a straight piece of 2 m, an elbow for even variants
        path = [(-1.0, height, 0.0), (1.0, height, 0.0)]
    else:
        bend, steps = 0.36, 8 if lod == 0 else 4
        path = [(-0.75, height, 0.0)]
        path += [(math.sin(t) * bend, height, bend - math.cos(t) * bend) for t in np.linspace(0, math.pi / 2, steps + 1)]
        path += [(bend, height, bend + 0.75)]
    tube(metal, path, radius, segments)
    for end, before in ((path[0], path[1]), (path[-1], path[-2])):
        way = unit(np.subtract(end, before))
        flange(metal, end - way * 0.012, way, radius + 0.055, radius * 0.86, 0.024, segments, 8 if lod == 0 else 0)
    if lod == 0:
        for side in (0.35, -0.35) if variant % 2 else (-0.4,):  # feet that carry it
            board(metal, rng, (side - 0.03, 0.012, 0), (side + 0.03, 0.012, 0), (0, 0, 1), 0.3, 0.024, 0.003)
            board(metal, rng, (side, 0.02, 0), (side, height - radius * 0.7, 0), (0, 0, 1), 0.14, 0.014, 0.002)
    return [metal]


def lamp(rng, lod, new_part):
    metal, glass = new_part("metal"), new_part("glass")
    segments = 16 if lod == 0 else 8
    for outline in ([(0.17, 0.0), (0.17, 0.05)], [(0.17, 0.05), (0.13, 0.08), (0.115, 0.13), (0.112, 0.42)],
                    [(0.13, 0.42), (0.14, 0.445), (0.13, 0.47)], [(0.13, 0.47), (0.07, 0.52), (0.058, 0.62)],
                    [(0.052, 0.62), (0.042, 2.75)], [(0.042, 2.75), (0.065, 2.79), (0.06, 2.83), (0.035, 2.87)],
                    [(0.035, 2.87), (0.12, 2.95)], [(0.12, 2.95), (0.135, 2.965), (0.135, 2.99)]):
        turned(metal, outline, segments)
    turned(glass, [(0.115, 2.99), (0.165, 3.33)], 6)
    for index in range(6):
        angle = math.tau * index / 6
        ring = np.array([math.cos(angle), 0.0, math.sin(angle)])
        board(metal, rng, ring * 0.118 + UP * 2.98, ring * 0.17 + UP * 3.34, np.cross(UP, ring), 0.018, 0.018, 0.0, 0.95)
    for outline in ([(0.19, 3.33), (0.2, 3.35)], [(0.2, 3.35), (0.13, 3.44), (0.05, 3.5)], [(0.05, 3.5), (0.035, 3.52), (0.03, 3.56), (0.0, 3.6)]):
        turned(metal, outline, segments)
    turned(metal, [(0.0, 3.33), (0.19, 3.33)], segments, 0.6)
    if lod == 0:
        for sign in (1, -1):
            tube(metal, [(0, 2.62, 0), (sign * 0.16, 2.62, 0), (sign * 0.21, 2.6, 0)], 0.012, 8)
    return [metal, glass]


def fence(rng, lod, new_part):
    wood = new_part("wood")
    bevel = 0.005 if lod == 0 else 0.0
    board(wood, rng, (0.0, -0.1, 0.0), (0.0, 1.18, 0.0), (1, 0, 0), 0.09, 0.09, bevel * 1.6)  # the next piece brings the other post
    for y in (0.32, 0.86):
        board(wood, rng, (0.045, y, 0.0), (1.955, y, 0.0), UP, 0.09, 0.035, bevel)
    for index in range(12):
        x = 0.045 + (index + 0.5) * 1.91 / 12
        top = 1.05 + rng.uniform(-0.012, 0.012)
        lean = rng.uniform(-0.006, 0.006)
        board(wood, rng, (x, 0.06, 0.028), (x + lean, top, 0.028), (1, 0, 0), 0.105, 0.02, bevel)
        if lod == 0:  # a pointed top sheds the rain
            tip = wood.add((x + lean, top + 0.05, 0.028), (0, 1, 0), (0.1, 0.1), (1.0,) * 3)
            for face, normal in ((0.038, (0, 0.25, 1)), (0.018, (0, 0.25, -1))):
                left = wood.add((x + lean - 0.0525, top - 0.004, face), unit(normal), (0.07, 0.15), (0.95,) * 3)
                right = wood.add((x + lean + 0.0525, top - 0.004, face), unit(normal), (0.13, 0.15), (0.95,) * 3)
                wood.triangle(tip, left, right)
            for side in (-1, 1):
                ids = [wood.add((x + lean + side * 0.0525, top - 0.004, z), unit((side, 1, 0)), (0.1, 0.15), (0.95,) * 3) for z in (0.018, 0.038)]
                wood.triangle(tip, *ids)
    return [wood]


def bench(rng, lod, new_part):
    wood, iron = new_part("wood"), new_part("iron")
    bevel = 0.006 if lod == 0 else 0.0
    for index in range(4):  # seat
        z = 0.06 + index * 0.115
        board(wood, rng, (-0.8, 0.45 + 0.006 * index, z), (0.8, 0.45 + 0.006 * index, z), (0, 0.05, 1), 0.1, 0.034, bevel)
    for index in range(3):  # back
        y, z = 0.58 + index * 0.13, 0.0 - index * 0.035
        board(wood, rng, (-0.8, y, z), (0.8, y, z), (0, 1, -0.27), 0.11, 0.028, bevel)
    for x in (-0.62, 0.62):
        board(iron, rng, (x, 0.0, 0.42), (x, 0.43, 0.4), (1, 0, 0), 0.05, 0.03, bevel / 2)
        board(iron, rng, (x, 0.0, -0.06), (x, 0.44, 0.03), (1, 0, 0), 0.05, 0.03, bevel / 2)
        board(iron, rng, (x, 0.42, 0.0), (x, 0.43, 0.45), (1, 0, 0), 0.05, 0.03, bevel / 2)
        board(iron, rng, (x, 0.44, 0.01), (x, 0.92, -0.115), (1, 0, 0), 0.05, 0.024, bevel / 2)
        if lod == 0:
            for index in range(4):
                rivet(iron, np.array([x, 0.468 + 0.006 * index, 0.06 + index * 0.115]), UP, 0.009)
    return [wood, iron]


PROPS = {"barrel": barrel, "crate": crate, "pipe": pipe, "lamp": lamp, "fence": fence, "bench": bench}
