#!/usr/bin/env python3
"""Generate low-poly plants, rocks and props as GLB, built for instancing.

Nature: spruce, pine, rock, fern, grass. Props: barrel, crate, pipe (straight and
elbow), lamp, fence (a 2 m piece), bench. Each writes <kind>_<n>.glb (and
<kind>_<n>_lod1.glb, except for fern and grass). Units are metres, Y is up, the pivot
is at the base. Materials point to shared PNGs in --textures (missing ones are
generated); --embed packs them into each GLB. Foliage is double-sided with an
alpha-mask material and vertex colours for depth. Needs numpy and Pillow.
"""
import argparse
import json
import math
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ogs_noise as noise  # noqa: E402
import gen_textures  # noqa: E402
from ledger import record  # noqa: E402
from props import PROPS  # noqa: E402

MATERIALS = {
    "bark": dict(texture="bark", factor=(1, 1, 1), roughness=0.92, maps=True),
    "needles": dict(texture="needles", factor=(1, 1, 1), roughness=0.85, mask=True),
    "fern": dict(texture="fern", factor=(1, 1, 1), roughness=0.8, mask=True),
    "grass": dict(texture="grass", factor=(1, 1, 1), roughness=0.8, mask=True),
    "rock": dict(texture="rock", factor=(1, 1, 1), roughness=0.9, maps=True),
    "wood": dict(texture="wood", factor=(1, 1, 1), roughness=0.85, maps=True),
    "metal": dict(texture="metal", factor=(1, 1, 1), roughness=0.5, maps=True),
    "iron": dict(texture="iron", factor=(1, 1, 1), roughness=0.6, maps=True),
    "glass": dict(factor=(0.45, 0.4, 0.3), roughness=0.2, glow=(1.0, 0.72, 0.36)),
}


class Part:
    """Geometry that shares one material."""

    def __init__(self, material):
        self.material = material
        self.positions, self.normals, self.uvs, self.colors, self.indices = [], [], [], [], []

    def add(self, position, normal, uv, color=(1.0, 1.0, 1.0)):
        self.positions.append(position)
        self.normals.append(normal)
        self.uvs.append(uv)
        self.colors.append(color)
        return len(self.positions) - 1

    def triangle(self, a, b, c):
        self.indices += [a, b, c]

    def grid(self, ids, columns):
        """Triangulate rows of `columns` vertices (row after row), counter-clockwise."""
        rows = len(ids) // columns
        for row in range(rows - 1):
            for column in range(columns - 1):
                a = ids[row * columns + column]
                b = ids[row * columns + column + 1]
                c = ids[(row + 1) * columns + column + 1]
                d = ids[(row + 1) * columns + column]
                self.triangle(a, b, c)
                self.triangle(a, c, d)

    @property
    def triangles(self):
        return len(self.indices) // 3

    def face_outwards(self):
        """Turn every triangle whose winding does not match its vertex normals."""
        index = np.array(self.indices, np.int64).reshape(-1, 3)
        corners = np.array(self.positions, np.float64)[index]
        facing = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
        wrong = np.einsum("ij,ij->i", facing, np.array(self.normals, np.float64)[index].sum(axis=1)) < 0
        index[wrong] = index[wrong][:, ::-1]
        self.indices = index.ravel().tolist()


def unit(v):
    v = np.asarray(v, np.float64)
    return v / max(np.linalg.norm(v), 1e-9)


def trunk(part, height, radius, segments, rings, rng, lean=0.015):
    """Tapered, slightly bent cylinder with a root flare; returns the axis function."""
    bend = rng.uniform(-lean, lean, size=2) * height

    def axis(t):
        return np.array([bend[0] * t * t, height * t, bend[1] * t * t])

    ids = []
    around = 2.0  # bark repeats around the trunk
    for ring in range(rings + 1):
        t = ring / rings
        r = radius * (1 - 0.88 * t) * (1.45 if ring == 0 else 1.0)
        centre = axis(t)
        for segment in range(segments + 1):
            angle = 2 * math.pi * segment / segments
            direction = np.array([math.cos(angle), 0.0, math.sin(angle)])
            v = -height * t / (2 * math.pi * radius / around)
            shade = 0.75 + 0.25 * min(1.0, t * 6)
            ids.append(part.add(centre + direction * r, unit(direction + np.array([0, 0.08, 0])),
                                (around * segment / segments, v), (shade,) * 3))
    columns = segments + 1
    for ring in range(rings):
        for segment in range(segments):
            a = ids[ring * columns + segment]
            b = ids[ring * columns + segment + 1]
            c = ids[(ring + 1) * columns + segment + 1]
            d = ids[(ring + 1) * columns + segment]
            # Seen from outside, angle grows clockwise, so reverse the order.
            part.triangle(a, c, b)
            part.triangle(a, d, c)
    return axis


def branch_card(part, root, yaw, length, width, pitch, droop, centre, shade, segments=2):
    """A bent textured card: v=1 at the trunk, v=0 at the tip."""
    out = np.array([math.cos(yaw), 0.0, math.sin(yaw)])
    side = np.array([-math.sin(yaw), 0.0, math.cos(yaw)])
    ids = []
    point = np.array(root, np.float64)
    angle = pitch
    for i in range(segments + 1):
        t = i / segments
        forward = out * math.cos(angle) + np.array([0.0, math.sin(angle), 0.0])
        for u, offset in ((0.0, -0.5), (1.0, 0.5)):
            vertex = point + side * offset * width
            normal = unit(vertex - centre)
            normal = unit(normal * 0.8 + np.array([0.0, 0.75, 0.0]))
            tint = shade * (0.55 + 0.45 * t)
            ids.append(part.add(vertex, normal, (u, 1.0 - t), (tint, tint, tint)))
        point = point + forward * (length / segments)
        angle -= droop / segments
    for i in range(segments):
        a, b, c, d = ids[2 * i], ids[2 * i + 1], ids[2 * i + 3], ids[2 * i + 2]
        part.triangle(a, b, c)
        part.triangle(a, c, d)


def conifer(rng, lod, kind):
    pine = kind == "pine"
    height = rng.uniform(11.0, 14.0) if pine else rng.uniform(8.0, 12.5)
    bark, foliage = Part("bark"), Part("needles")
    axis = trunk(bark, height, rng.uniform(0.2, 0.27) if pine else rng.uniform(0.17, 0.24),
                 8 if lod == 0 else 5, 6 if lod == 0 else 2, rng)
    start = height * (0.52 if pine else 0.14)
    reach = rng.uniform(2.5, 3.1) if pine else rng.uniform(2.0, 2.6)
    spacing = (0.52 if pine else 0.40) * (1 if lod == 0 else 2.4)
    per_whorl = (5 if pine else 6) if lod == 0 else 4
    y = start
    turn = rng.uniform(0, math.tau)
    while y < height - 0.35:
        t = (y - start) / (height - start)
        length = reach * (1 - t) ** (0.55 if pine else 0.8) + 0.3
        if pine:
            length *= 0.75 + 0.25 * math.sin(math.pi * min(1.0, t * 1.4 + 0.2))
        for k in range(per_whorl):
            yaw = turn + math.tau * k / per_whorl + rng.uniform(-0.3, 0.3)
            here = axis(y / height) + np.array([0.0, rng.uniform(-0.12, 0.12), 0.0])
            pitch = (-0.38 + 0.75 * t) + rng.uniform(-0.12, 0.12)
            branch_card(foliage, here, yaw, length * rng.uniform(0.85, 1.12),
                        length * (0.72 if lod == 0 else 1.1), pitch, rng.uniform(0.18, 0.4),
                        axis(y / height) - np.array([0.0, 0.8, 0.0]), rng.uniform(0.8, 1.1),
                        segments=2 if lod == 0 else 1)
        turn += 0.83
        y += spacing * rng.uniform(0.85, 1.15) * (1 - 0.35 * t)
    tip = axis(1.0)
    for k in range(3):
        branch_card(foliage, tip - np.array([0.0, 0.9, 0.0]), k * math.pi / 3, 1.25, 0.55, math.pi / 2, 0.0,
                    tip - np.array([0.0, 2.0, 0.0]), 1.05, segments=1)
    return [bark, foliage]


def icosphere(subdivisions):
    t = (1 + 5 ** 0.5) / 2
    vertices = [unit(v) for v in ((-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t),
                                  (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1))]
    faces = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2),
             (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5),
             (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    cache = {}

    def middle(a, b):
        key = (min(a, b), max(a, b))
        if key not in cache:
            vertices.append(unit(vertices[a] + vertices[b]))
            cache[key] = len(vertices) - 1
        return cache[key]

    for _ in range(subdivisions):
        refined = []
        for a, b, c in faces:
            ab, bc, ca = middle(a, b), middle(b, c), middle(c, a)
            refined += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        faces = refined
    return np.array(vertices), faces


def rock(rng, lod, seed):
    directions, faces = icosphere(3 if lod == 0 else 2)
    d = directions.astype(np.float32)
    offset = (seed * 7.3) % 50
    lumps = noise.fbm3(d[:, 0] * 1.4 + offset, d[:, 1] * 1.4, d[:, 2] * 1.4, seed, octaves=5, gain=0.55) - 0.5
    facets = noise.fbm3(d[:, 0] * 3.3, d[:, 1] * 3.3 + offset, d[:, 2] * 3.3, seed + 9, octaves=3) - 0.5
    radius = 1.0 + 0.9 * lumps + 0.3 * facets
    scale = np.array([rng.uniform(0.75, 1.25), rng.uniform(0.5, 0.75), rng.uniform(0.75, 1.15)])
    positions = directions * radius[:, None] * scale * 0.7
    positions[:, 1] = np.maximum(positions[:, 1], -0.16) + 0.14
    normals = np.zeros_like(positions)
    for a, b, c in faces:
        n = np.cross(positions[b] - positions[a], positions[c] - positions[a])
        for index in (a, b, c):
            normals[index] += n
    part = Part("rock")
    for face in faces:
        corners = positions[list(face)]
        flat = np.cross(corners[1] - corners[0], corners[2] - corners[0])
        main = int(np.argmax(np.abs(flat)))  # box projection per face
        first, second = [i for i in range(3) if i != main]
        ids = []
        for index in face:
            p = positions[index]
            shade = 0.6 + 0.4 * min(1.0, max(0.0, p[1] / 0.45))
            ids.append(part.add(p, unit(normals[index]), (p[first] * 0.7, -p[second] * 0.7), (shade,) * 3))
        part.triangle(*ids)
    return [part]


def fronds(rng, material, count, length_range, width, pitch_range, droop_range, segments):
    part = Part(material)
    for k in range(count):
        yaw = math.tau * k / count + rng.uniform(-0.35, 0.35)
        length = rng.uniform(*length_range)
        branch_card(part, (0.0, 0.02, 0.0), yaw, length, length * width, rng.uniform(*pitch_range),
                    rng.uniform(*droop_range), np.array([0.0, -0.6, 0.0]), rng.uniform(0.85, 1.15), segments)
    return [part]


def prop(kind, seed, lod, variant):
    parts = []

    def new_part(material):
        parts.append(Part(material))
        return parts[-1]

    rng = np.random.default_rng([seed, sorted(PROPS).index(kind)])
    built = PROPS[kind](rng, lod, new_part, variant) if kind == "pipe" else PROPS[kind](rng, lod, new_part)
    for part in built:
        part.face_outwards()
    return built


def build(kind, seed, lod, variant=1):
    if kind in PROPS:
        return prop(kind, seed, lod, variant)
    rng = np.random.default_rng(seed * 101 + {"spruce": 1, "pine": 2, "rock": 3, "fern": 4, "grass": 5}[kind])
    if kind in ("spruce", "pine"):
        return conifer(rng, lod, kind)
    if kind == "rock":
        return rock(rng, lod, seed)
    if kind == "fern":
        return fronds(rng, "fern", 9, (0.65, 1.05), 0.62, (0.75, 1.15), (1.2, 1.7), 4)
    return fronds(rng, "grass", 4, (0.35, 0.6), 1.0, (1.45, 1.57), (0.05, 0.2), 1)


def texture_files(material):
    spec = MATERIALS[material]
    if "texture" not in spec:
        return {}
    kinds = ["albedo", "normal", "orm"] if spec.get("maps") else ["albedo"]
    return {kind: f"{spec['texture']}_{kind}.png" for kind in kinds}


def ensure_textures(materials, folder, size, seed):
    created = []
    for material in materials:
        if all(os.path.isfile(os.path.join(folder, name)) for name in texture_files(material).values()):
            continue  # already there, or a material without pictures
        created += gen_textures.generate(MATERIALS[material]["texture"], size, seed, folder)
    return created


def write_glb(path, parts, texture_dir=None, embed=False):
    blob = bytearray()
    views, accessors, images, textures, materials, primitives = [], [], [], [], [], []
    image_index = {}

    def view(data, target=None):
        while len(blob) % 4:
            blob.append(0)
        entry = {"buffer": 0, "byteOffset": len(blob), "byteLength": len(data)}
        if target:
            entry["target"] = target
        blob.extend(data)
        views.append(entry)
        return len(views) - 1

    def accessor(array, kind, component, target, bounds=False):
        entry = {"bufferView": view(array.tobytes(), target), "componentType": component,
                 "count": len(array), "type": kind}
        if bounds:
            entry["min"] = [float(v) for v in array.min(axis=0)]
            entry["max"] = [float(v) for v in array.max(axis=0)]
        accessors.append(entry)
        return len(accessors) - 1

    def texture(name):
        if name not in image_index:
            source = os.path.join(texture_dir, name)
            if embed:
                with open(source, "rb") as handle:
                    images.append({"bufferView": view(handle.read()), "mimeType": "image/png", "name": name[:-4]})
            else:
                relative = os.path.relpath(source, os.path.dirname(os.path.abspath(path)))
                images.append({"uri": relative.replace(os.sep, "/"), "name": name[:-4]})
            textures.append({"source": len(images) - 1, "sampler": 0})
            image_index[name] = len(textures) - 1
        return {"index": image_index[name]}

    for part in parts:
        spec = MATERIALS[part.material]
        pbr = {"baseColorFactor": [*spec["factor"], 1.0], "metallicFactor": 0.0, "roughnessFactor": spec["roughness"]}
        material = {"name": part.material, "pbrMetallicRoughness": pbr}
        if "glow" in spec:
            material["emissiveFactor"] = list(spec["glow"])
        if texture_dir and "texture" in spec:
            names = texture_files(part.material)
            pbr["baseColorTexture"] = texture(names["albedo"])
            if "normal" in names:
                material["normalTexture"] = texture(names["normal"])
                orm = texture(names["orm"])
                material["occlusionTexture"] = orm
                pbr["metallicRoughnessTexture"] = orm
                pbr["roughnessFactor"] = 1.0
                pbr["metallicFactor"] = 1.0  # the blue channel of the ORM map holds the metal, mostly zero
        if spec.get("mask"):
            material.update(alphaMode="MASK", alphaCutoff=0.35, doubleSided=True)
        materials.append(material)
        count = len(part.positions)
        index_type, component = (np.uint16, 5123) if count < 65535 else (np.uint32, 5125)
        primitives.append({
            "attributes": {
                "POSITION": accessor(np.array(part.positions, np.float32), "VEC3", 5126, 34962, bounds=True),
                "NORMAL": accessor(np.array(part.normals, np.float32), "VEC3", 5126, 34962),
                "TEXCOORD_0": accessor(np.array(part.uvs, np.float32), "VEC2", 5126, 34962),
                "COLOR_0": accessor(np.clip(np.array(part.colors, np.float32), 0, 1), "VEC3", 5126, 34962),
            },
            "indices": accessor(np.array(part.indices, index_type), "SCALAR", component, 34963),
            "material": len(materials) - 1,
        })

    name = os.path.splitext(os.path.basename(path))[0]
    document = {
        "asset": {"version": "2.0", "generator": "ourterra-game-station gen_meshes.py"},
        "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": name}],
        "meshes": [{"name": name, "primitives": primitives}], "materials": materials,
        "accessors": accessors, "bufferViews": views,
    }
    if textures:
        document.update(textures=textures, images=images,
                        samplers=[{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}])
    while len(blob) % 4:
        blob.append(0)
    document["buffers"] = [{"byteLength": len(blob)}]
    head = json.dumps(document, separators=(",", ":")).encode()
    head += b" " * (-len(head) % 4)
    with open(path, "wb") as handle:
        handle.write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(head) + 8 + len(blob)))
        handle.write(struct.pack("<I4s", len(head), b"JSON") + head)
        handle.write(struct.pack("<I4s", len(blob), b"BIN\x00") + bytes(blob))


def main(argv=None):
    groups = {"nature": ["spruce", "pine", "rock", "fern", "grass"], "props": list(PROPS)}
    kinds = [kind for group in groups.values() for kind in group]
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("kinds", nargs="+", choices=[*kinds, *groups, "all"])
    parser.add_argument("--out", default="assets/models")
    parser.add_argument("--textures", help="shared texture folder (default: ../textures next to --out)")
    parser.add_argument("--no-textures", action="store_true", help="materials without images")
    parser.add_argument("--embed", action="store_true", help="store images inside each GLB")
    parser.add_argument("--variants", type=int, default=2)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--texture-size", type=int, default=512)
    args = parser.parse_args(argv)
    selected = kinds if "all" in args.kinds else [k for name in args.kinds for k in groups.get(name, [name])]
    os.makedirs(args.out, exist_ok=True)
    texture_dir = None
    if not args.no_textures:
        texture_dir = args.textures or os.path.join(os.path.dirname(os.path.abspath(args.out)), "textures")
    written = []
    for kind in selected:
        for variant in range(1, args.variants + 1):
            lods = (0,) if kind in ("fern", "grass") else (0, 1)
            for lod in lods:
                parts = build(kind, args.seed + variant - 1, lod, variant)
                if texture_dir:
                    created = ensure_textures([p.material for p in parts], texture_dir, args.texture_size, args.seed)
                    if created:
                        record(created, "generated: ogs-assets gen_textures.py", f"for meshes, seed={args.seed}")
                name = f"{kind}_{variant}" + ("_lod1" if lod else "")
                path = os.path.join(args.out, name + ".glb")
                write_glb(path, parts, texture_dir, args.embed)
                written.append(path)
                print(f"{name}: {sum(p.triangles for p in parts)} triangles")
    record(written, "generated: ogs-assets gen_meshes.py", f"seed={args.seed}")
    print(f"Wrote {len(written)} model(s) to {args.out}")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # Windows pipes default to a legacy code page
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
