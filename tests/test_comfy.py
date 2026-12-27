"""The ComfyUI client against a small stand-in server, plus the tiling helpers.

The workflow graphs themselves were validated once against ComfyUI 0.50.0; this test only
checks that every link in them points to an existing node, not node names or inputs.
"""
import contextlib
import csv
import io
import json
import os
import shutil
import struct
import sys
import tempfile
import threading
import unittest
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest import mock
from urllib.parse import parse_qs, urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "plugins", "cgs-assets", "scripts"))

import comfy  # noqa: E402

try:
    import numpy as np
    from PIL import Image
except ImportError:
    np = None


def png_bytes(size=32):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    rows = b"".join(b"\x00" + bytes((x * 7 + y * 3) % 256 for x in range(size) for _ in range(3))
                    for y in range(size))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


def all_models():
    folders = {}
    for preset in comfy.PRESETS.values():
        for folder, name, _ in preset["files"]:
            folders.setdefault(folder, set()).add(name)
    return {folder: sorted(names) for folder, names in folders.items()}


class Stub(BaseHTTPRequestHandler):
    models = {}
    mode = "ok"
    graphs = []
    polls = {}

    def log_message(self, *args):
        pass

    def reply(self, payload, status=200, raw=False):
        body = payload if raw else json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlparse(self.path)
        path = url.path
        if path == "/api/system_stats":
            self.reply({"system": {"comfyui_version": "test"}, "devices": [{"name": "stub", "type": "cpu",
                                                                             "vram_total": 2 ** 30}]})
        elif path.startswith("/api/models/"):
            folder = path.rsplit("/", 1)[-1]
            self.reply(self.models.get(folder, []))
        elif path.startswith("/api/history/"):
            prompt_id = path.rsplit("/", 1)[-1]
            self.polls[prompt_id] = self.polls.get(prompt_id, 0) + 1
            if self.mode == "lost" or self.polls[prompt_id] < 2:
                self.reply({})
            elif self.mode == "error":
                self.reply({prompt_id: {"status": {"status_str": "error", "messages": [
                    ["execution_error", {"exception_message": "out of memory"}]]}, "outputs": {}}})
            else:
                graph = self.graphs[-1]
                if "SaveImage" in [n["class_type"] for n in graph.values()]:
                    count = graph["latent"]["inputs"]["batch_size"]
                    output = {"images": [{"filename": f"image_{i}.png", "subfolder": "cgs", "type": "output"}
                                         for i in range(count)]}
                else:
                    output = {"audio": [{"filename": "a.flac", "subfolder": "cgs", "type": "output"}]}
                self.reply({prompt_id: {"status": {"status_str": "success", "completed": True},
                                        "outputs": {"save": output}}})
        elif path == "/api/queue":
            waiting = [] if self.mode == "lost" else [[0, pid] for pid in self.polls]
            self.reply({"queue_running": waiting, "queue_pending": []})
        elif path == "/api/view":
            name = parse_qs(url.query)["filename"][0]
            self.reply(png_bytes() if name.endswith(".png") else b"fLaC-test", raw=True)
        else:
            self.reply({}, 404)

    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path == "/api/prompt":
            if self.mode == "invalid":
                self.reply({"error": {"message": "Prompt outputs failed validation", "details": ""},
                            "node_errors": {"sample": {"class_type": "KSampler", "errors": [
                                {"message": "Value not in list", "details": "sampler_name"}]}}}, 400)
                return
            self.graphs.append(data["prompt"])
            self.reply({"prompt_id": f"job-{len(self.graphs)}", "node_errors": {}})
        else:
            self.reply({})


class ComfyClient(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Stub)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.server.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        Stub.models, Stub.mode, Stub.graphs, Stub.polls = all_models(), "ok", [], {}
        self.project = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.project)
        os.makedirs(os.path.join(self.project, "assets"))
        self.ledger = os.path.join(self.project, "assets", "ledger.csv")
        with open(self.ledger, "w", encoding="utf-8") as handle:
            handle.write("path,source,author,license,url,notes\n")
        patcher = mock.patch.object(comfy.time, "sleep")
        patcher.start()
        self.addCleanup(patcher.stop)

    def run_client(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = comfy.main(list(args))
        return code, out.getvalue(), err.getvalue()

    def target(self, name):
        return os.path.join(self.project, "assets", name)

    def rows(self):
        with open(self.ledger, encoding="utf-8") as handle:
            return list(csv.DictReader(handle))

    def test_check_lists_ready_and_missing_models(self):
        code, out, _ = self.run_client("check", "--url", self.url)
        self.assertEqual(code, 0)
        self.assertIn("Ready: flux2-klein, z-image-turbo, ace-step, sa3-sfx", out)
        Stub.models = {}
        code, out, _ = self.run_client("check", "--url", self.url)
        self.assertEqual(code, 2)
        self.assertIn("MISSING models/diffusion_models/flux-2-klein-4b.safetensors", out)

    def test_models_in_subfolders_are_used_with_their_path(self):
        Stub.models["checkpoints"] = ["audio\\stable_audio_3_small_sfx.safetensors"]
        code, _, err = self.run_client("sfx", "click", "--url", self.url, "--out", self.target("c.flac"))
        self.assertEqual(code, 0, err)
        self.assertEqual(Stub.graphs[-1]["checkpoint"]["inputs"]["ckpt_name"],
                         "audio\\stable_audio_3_small_sfx.safetensors")

    def test_image_is_saved_and_recorded_with_its_license(self):
        code, out, err = self.run_client("image", "a barn", "--url", self.url, "--out", self.target("barn.png"),
                                         "--count", "2", "--seed", "5")
        self.assertEqual(code, 0, err)
        self.assertTrue(os.path.isfile(self.target("barn.png")))
        self.assertTrue(os.path.isfile(self.target("barn_2.png")))
        row = self.rows()[0]
        self.assertEqual(row["license"], "AI output; model license: Apache-2.0")
        self.assertIn("a barn", row["notes"])
        self.assertIn("seed 5", row["notes"])

    def test_existing_files_are_not_replaced_without_overwrite(self):
        with open(self.target("barn.png"), "wb") as handle:
            handle.write(b"mine")
        code, _, err = self.run_client("image", "a barn", "--url", self.url, "--out", self.target("barn.png"))
        self.assertEqual(code, 2)
        self.assertIn("Refusing to overwrite", err)
        self.assertEqual(Stub.graphs, [])
        with open(self.target("barn.png"), "rb") as handle:
            self.assertEqual(handle.read(), b"mine")

    def test_music_and_missing_model_message(self):
        code, _, err = self.run_client("music", "calm", "--url", self.url, "--out", self.target("m.flac"))
        self.assertEqual(code, 0, err)
        self.assertEqual(Stub.graphs[-1]["positive"]["inputs"]["lyrics"], "[instrumental]")
        Stub.models = {}
        code, _, err = self.run_client("music", "calm", "--url", self.url, "--out", self.target("n.flac"))
        self.assertEqual(code, 2)
        self.assertIn("ace_step_1.5_turbo_aio.safetensors", err)
        self.assertIn("License: MIT", err)

    def test_server_problems_are_reported(self):
        for mode, text in (("invalid", "KSampler: Value not in list"), ("error", "out of memory"),
                           ("lost", "no longer knows this job")):
            Stub.mode, Stub.polls = mode, {}
            code, _, err = self.run_client("sfx", "click", "--url", self.url, "--out", self.target(mode + ".flac"))
            self.assertEqual(code, 1, mode)
            self.assertIn(text, err)
        code, _, err = self.run_client("check", "--url", "http://127.0.0.1:1")
        self.assertEqual(code, 2)
        self.assertIn("No ComfyUI server answered", err)

    def test_bad_values_are_refused_before_connecting(self):
        for args in (["image", "x", "--out", self.target("x.jpg")],
                     ["image", "x", "--out", self.target("x.png"), "--width", "1000"],
                     ["sfx", "x", "--out", self.target("x.flac"), "--seconds", "600"]):
            code, _, err = self.run_client(*args, "--url", "http://127.0.0.1:1")
            self.assertEqual(code, 2, args)
            self.assertNotIn("No ComfyUI server", err)

    def test_every_link_points_to_a_node(self):
        for preset in comfy.PRESETS:
            code, out, _ = self.run_client("workflow", preset, "test")
            self.assertEqual(code, 0)
            graph = json.loads(out)
            for name, item in graph.items():
                for value in item["inputs"].values():
                    if isinstance(value, list):
                        self.assertIn(value[0], graph, f"{preset}: {name}")


@unittest.skipIf(np is None, "numpy and Pillow not installed")
class Tiling(unittest.TestCase):
    def picture(self):
        rng = np.random.default_rng(3)
        coarse = Image.fromarray((rng.random((24, 24, 3)) * 255).astype(np.uint8))
        smooth = np.asarray(coarse.resize((256, 256), Image.Resampling.BICUBIC), dtype=np.float32)
        light = np.linspace(0.7, 1.3, 256, dtype=np.float32)[None, :, None]
        return np.clip(smooth * light, 0, 255)

    def seam(self, image):
        inside = np.abs(np.diff(image, axis=1)).mean() + np.abs(np.diff(image, axis=0)).mean()
        border = np.abs(image[:, 0] - image[:, -1]).mean() + np.abs(image[0] - image[-1]).mean()
        return float(border / inside)

    def test_opposite_edges_match_afterwards(self):
        source = self.picture()
        result = comfy.make_tileable(source)
        self.assertEqual(result.shape, source.shape)
        self.assertGreater(self.seam(source), 3.0)
        self.assertLess(self.seam(result), 1.5)

    def test_paths_are_connected_and_close_on_themselves(self):
        cost = np.random.default_rng(1).random((200, 40))
        path = comfy.cheapest_path(cost)
        self.assertLessEqual(int(np.abs(np.diff(path)).max()), 1)
        self.assertLessEqual(abs(int(path[0]) - int(path[-1])), 1)
        self.assertTrue(0 <= path.min() and path.max() < 40)

    def test_pbr_run_writes_the_map_set(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder)
        path = os.path.join(folder, "stone.png")
        Image.fromarray(self.picture().astype(np.uint8)).save(path)
        files = comfy.process_texture(path, True, False)
        names = sorted(os.path.basename(f) for f in files)
        self.assertEqual(names, ["stone_albedo.png", "stone_height.png", "stone_normal.png", "stone_original.png",
                                 "stone_orm.png"])
        self.assertEqual(sorted(comfy.image_targets(path, 1, True, True)), sorted(files))


if __name__ == "__main__":
    unittest.main()
