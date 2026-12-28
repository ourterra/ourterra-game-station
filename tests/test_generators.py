"""The asset generators at small sizes: do surfaces tile, are models valid, do effects play cleanly?"""
import contextlib
import csv
import io
import json
import os
import struct
import sys
import tempfile
import unittest
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "plugins", "ogs-assets", "scripts"))

try:
    import numpy as np
    from PIL import Image

    import gen_audio
    import gen_flipbooks
    import gen_lut
    import gen_meshes
    import gen_sky
    import gen_textures
except ImportError:
    np = None

COMPONENTS = {5123: "<u2", 5125: "<u4", 5126: "<f4"}
WIDTHS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}


def run(tool, *arguments):
    """Run a generator and return what it printed."""
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        code = tool.main(list(arguments))
    if code:
        raise AssertionError(f"exit {code}: {output.getvalue()}")
    return output.getvalue()


def picture(path):
    with Image.open(path) as image:
        return np.asarray(image).astype(np.float32) / 255


def read_glb(path):
    """The JSON part of a GLB and its first mesh as a list of arrays."""
    with open(path, "rb") as handle:
        data = handle.read()
    magic, version, length = struct.unpack_from("<4sII", data)
    if (magic, version, length) != (b"glTF", 2, len(data)):
        raise AssertionError(f"bad header in {path}")
    size, kind = struct.unpack_from("<I4s", data, 12)
    document = json.loads(data[20:20 + size])
    blob_size, blob_kind = struct.unpack_from("<I4s", data, 20 + size)
    blob = data[28 + size:]
    if (kind, blob_kind, blob_size) != (b"JSON", b"BIN\0", len(blob)):
        raise AssertionError(f"bad chunks in {path}")

    def array(index):
        accessor = document["accessors"][index]
        view = document["bufferViews"][accessor["bufferView"]]
        values = np.frombuffer(blob, COMPONENTS[accessor["componentType"]], accessor["count"] * WIDTHS[accessor["type"]],
                               view["byteOffset"])
        return values.reshape(accessor["count"], -1).astype(np.float64)

    parts = [{"index": array(primitive["indices"]).astype(int).reshape(-1, 3),
              **{name: array(index) for name, index in primitive["attributes"].items()}}
             for primitive in document["meshes"][0]["primitives"]]
    return document, parts


@unittest.skipIf(np is None, "numpy and Pillow not installed")
class Generators(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.out = folder.name

    def path(self, *names):
        return os.path.join(self.out, *names)

    def test_surfaces_tile_and_stay_in_range(self):
        size = 128
        for name, surface in gen_textures.MATERIALS.items():
            with self.subTest(name):
                maps = surface(size, 1)
                albedo, height = maps["albedo"], maps["height"]
                for key, values in maps.items():
                    if key != "depth":
                        self.assertTrue(np.isfinite(values).all(), key)
                self.assertEqual((albedo.shape, height.shape), ((size, size, 3), (size, size)))
                self.assertGreaterEqual(height.min(), 0)
                self.assertLessEqual(height.max(), 1)
                self.assertGreater(height.std(), 0.005, "flat surface")
                self.assertGreater(albedo.mean(), 0.08, "nearly black")
                self.assertLess(albedo.mean(), 0.85, "nearly white")
                for axis in (0, 1):  # the step over the edge is no larger than the steps inside
                    steps = np.abs(np.diff(height, axis=axis, append=np.take(height, [0], axis=axis)))
                    steps = steps.mean(axis=1 - axis)
                    self.assertLessEqual(steps[-1], steps[:-1].max() * 1.05 + 1e-4, f"seam on axis {axis}")

    def test_only_metals_are_metallic(self):
        run(gen_textures, "metal", "brick", "--size", "128", "--out", self.out)
        self.assertGreater(picture(self.path("metal_orm.png"))[..., 2].max(), 0.5)
        self.assertEqual(picture(self.path("brick_orm.png"))[..., 2].max(), 0)

    def test_color_paints_the_surface(self):
        for name in gen_textures.PAINTED:
            run(gen_textures, name, "--size", "64", "--color", "#3050c0", "--out", self.path("blue"))
            run(gen_textures, name, "--size", "64", "--color", "#c03020", "--out", self.path("red"))
            blue, red = (picture(self.path(tone, f"{name}_albedo.png"))[..., :3].mean((0, 1)) for tone in ("blue", "red"))
            self.assertGreater(blue[2], blue[0], name)
            self.assertGreater(red[0], red[2], name)
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            gen_textures.main(["brick", "--color", "#3050c0", "--out", self.out])

    def test_groups_and_ledger(self):
        os.makedirs(self.path("assets"))
        with open(self.path("assets", "ledger.csv"), "w", encoding="utf-8") as handle:
            handle.write("path,source,author,license,url,notes\n")
        run(gen_textures, "buildings", "--size", "64", "--out", self.path("assets", "textures"))
        names = os.listdir(self.path("assets", "textures"))
        self.assertIn("slate_normal.png", names)
        self.assertNotIn("bark_normal.png", names)
        with open(self.path("assets", "ledger.csv"), encoding="utf-8", newline="") as handle:
            self.assertEqual(sorted(row["path"] for row in csv.DictReader(handle)),
                             sorted(f"assets/textures/{name}" for name in names))

    def test_models_are_valid(self):
        run(gen_meshes, "all", "--variants", "2", "--texture-size", "64", "--out", self.path("models"))
        names = sorted(os.listdir(self.path("models")))
        self.assertEqual(len(names), len(gen_meshes.PROPS) * 4 + 3 * 4 + 2 * 2)
        for name in names:
            with self.subTest(name):
                document, parts = read_glb(self.path("models", name))
                for image in document.get("images", []):
                    self.assertTrue(os.path.isfile(self.path("models", image["uri"])), image["uri"])
                low = min(part["POSITION"][:, 1].min() for part in parts)
                self.assertTrue(-0.3 < low < 0.1, f"starts at {low:.2f} m: the pivot is not at the ground")
                for part in parts:
                    self.assertTrue(all(np.isfinite(values).all() for values in part.values()))
                    self.assertLess(part["index"].max(), len(part["POSITION"]))
                    np.testing.assert_allclose(np.linalg.norm(part["NORMAL"], axis=1), 1, atol=1e-3)
                    corners = part["POSITION"][part["index"]]
                    area = np.linalg.norm(np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0]), axis=1)
                    self.assertLess((area < 1e-9).mean(), 0.15, "empty triangles")

    def test_props_face_outwards_and_carry_surfaces_at_scale(self):
        for kind in gen_meshes.PROPS:
            for lod in (0, 1):
                for part in gen_meshes.build(kind, 3, lod, 2):
                    index = np.array(part.indices).reshape(-1, 3)
                    place, normal, uv = (np.array(values, np.float64) for values in (part.positions, part.normals, part.uvs))
                    corners = place[index]
                    facing = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
                    self.assertGreaterEqual(np.einsum("ij,ij->i", facing, normal[index].sum(1)).min(), -1e-9, kind)
                    if part.material == "glass":
                        continue
                    flat = uv[index]
                    first, second = flat[:, 1] - flat[:, 0], flat[:, 2] - flat[:, 0]
                    painted = np.abs(first[:, 0] * second[:, 1] - first[:, 1] * second[:, 0])
                    area = np.linalg.norm(facing, axis=1)
                    order = np.argsort(painted / np.maximum(area, 1e-12))
                    middle = order[np.searchsorted(np.cumsum(area[order]), area.sum() / 2)]
                    # a picture covers 2 m x 2 m, so 1 m2 takes a quarter of it
                    self.assertAlmostEqual(painted[middle] / area[middle], 0.25, delta=0.07, msg=f"{kind} {part.material}")

    def test_far_versions_are_lighter(self):
        for kind in ("spruce", "pine", "rock", *gen_meshes.PROPS):
            near, far = (sum(part.triangles for part in gen_meshes.build(kind, 1, lod)) for lod in (0, 1))
            self.assertLess(far, near * 0.6, kind)

    def test_effects_play_cleanly(self):
        size = 32
        for name, effect in gen_flipbooks.EFFECTS.items():
            with self.subTest(name):
                page = gen_flipbooks.sheet(name, size, 1, grid=64).astype(np.float32) / 255
                channels = {"mix": 4, "add": 3}[effect["blend"]]  # added light needs no alpha
                self.assertEqual(page.shape, (size * 8, size * 8, channels))
                frames = page.reshape(8, size, 8, size, channels).swapaxes(1, 2).reshape(64, size, size, channels)
                seen = frames[..., 3] if channels == 4 else frames.max(axis=3)
                rim = np.ones((size, size), bool)
                rim[1:-1, 1:-1] = False
                self.assertEqual(seen[:, rim].max(), 0, "a frame touches its edge")
                cover = seen.mean((1, 2))
                self.assertGreater(cover.max(), 0.005, "nothing to see")
                light = frames[..., :3] * seen[..., None]
                steps = np.abs(light - np.roll(light, -1, axis=0)).mean((1, 2, 3))
                if effect["loop"]:
                    self.assertLess(steps[-1], steps[:-1].max() * 1.2, "jumps when it starts again")
                else:
                    self.assertLess(cover[-1], 0.01, "does not fade out")

    def test_effect_files(self):
        run(gen_flipbooks, "sparks", "--frame", "64", "--out", self.out)
        with open(self.path("sparks.json"), encoding="utf-8") as handle:
            facts = json.load(handle)
        with Image.open(self.path(facts["image"])) as image:
            self.assertEqual((image.mode, image.size), ("RGB", (facts["columns"] * facts["frame_size"], facts["rows"] * facts["frame_size"])))
        self.assertEqual((facts["frames"], facts["blend"]), (facts["columns"] * facts["rows"], "add"))
        self.assertTrue(all(0 <= part <= 1 for part in facts["pivot"]))

    def test_sky_color_tables_and_sounds(self):
        run(gen_sky, "--width", "256", "--out", self.path("sky"))
        run(gen_lut, "all", "--out", self.path("lut"))
        run(gen_audio, "coin", "jump", "hit", "--out", self.path("audio"))
        sky = [name for name in os.listdir(self.path("sky")) if name.endswith(".hdr")]
        with open(self.path("sky", sky[0]), "rb") as handle:
            self.assertTrue(handle.read(10).startswith(b"#?RADIANCE"))
        self.assertTrue(any(name.endswith(".cube") for name in os.listdir(self.path("lut"))))
        for name in os.listdir(self.path("audio")):
            with contextlib.closing(wave.open(self.path("audio", name))) as sound:
                samples = np.frombuffer(sound.readframes(sound.getnframes()), "<i2")
            self.assertGreater(np.abs(samples).max(), 3000, f"{name} is silent")


if __name__ == "__main__":
    unittest.main()
