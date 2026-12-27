"""pygame, LÖVE, Defold, Bevy, Roblox, Ebitengine and PixiJS: detection, checkers on starters and broken copies."""
import fnmatch
import importlib.util
import json
import os
import plistlib
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGINS = os.path.join(ROOT, "plugins")
sys.path.insert(0, os.path.join(PLUGINS, "ogs-core", "scripts"))

from ogs_project import detect_engine  # noqa: E402


def starter(engine):
    return os.path.join(PLUGINS, f"ogs-{engine}", "templates", f"{engine}-starter")


def script(engine, name="check_project.py"):
    return os.path.join(PLUGINS, f"ogs-{engine}", "scripts", name)


def run(path, *args, env=None):
    result = subprocess.run([sys.executable, path, *args], capture_output=True, text=True, timeout=600,
                            errors="replace", env=env)
    return result.returncode, result.stdout + result.stderr


def check(engine, folder, *args, env=None):
    code, output = run(script(engine), "--target", folder, "--json", *args, env=env)
    return code, json.loads(output) if code != 2 else output


def write(root, path, text):
    full = os.path.join(root, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as handle:
        handle.write(text)


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


class Scratch(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder, True)

    def copy(self, engine):
        target = os.path.join(self.folder, engine)
        shutil.copytree(starter(engine), target, ignore=shutil.ignore_patterns("__pycache__"))
        return target


class Detection(Scratch):
    def test_every_starter_is_recognised(self):
        for engine in ("pygame", "love", "defold", "bevy", "roblox", "ebitengine"):
            with self.subTest(engine=engine):
                found = detect_engine(starter(engine))
                self.assertIsNotNone(found)
                self.assertEqual(found[0], engine)
        pixi = detect_engine(os.path.join(PLUGINS, "ogs-web", "templates", "pixi-starter"))
        self.assertEqual((pixi[0], pixi[2]), ("web", "Web (pixi.js)"))

    def test_similar_projects_are_not_taken_for_games(self):
        for name, text in (("main.lua", 'print("hello")\n'), ("Cargo.toml", '[dependencies]\nserde = "1"\n'),
                           ("requirements.txt", "flask\n"), ("go.mod", "module x\n\nrequire github.com/spf13/cobra v1.9.1\n"),
                           ("default.project.json", '{"name": "lib", "tree": {"$path": "src"}}')):
            with self.subTest(file=name):
                folder = os.path.join(self.folder, name.replace(".", "_"))
                write(folder, name, text)
                self.assertIsNone(detect_engine(folder))

    def test_init_adds_the_engine_ignore_lines(self):
        init = os.path.join(PLUGINS, "ogs-core", "scripts", "init_project.py")
        for engine, line in (("pygame", ".venv/"), ("love", "*.love"), ("defold", "*.pass.txt"), ("bevy", "target/"),
                             ("roblox", "build.rbxlx"), ("ebitengine", "dist/")):
            with self.subTest(engine=engine):
                target = os.path.join(self.folder, engine)
                os.makedirs(target)
                code, output = run(init, "--engine", engine, "--target", target, "--apply")
                self.assertEqual(code, 0, output)
                self.assertIn(line, read(os.path.join(target, ".gitignore")).splitlines())

    # A pattern without a slash matches at any depth, so it would also hide game assets.
    def test_starters_do_not_ignore_art_and_sound(self):
        for engine in ("pygame", "love", "defold", "bevy"):
            lines = [line.strip() for line in read(os.path.join(starter(engine), ".gitignore")).splitlines()]
            anywhere = [line for line in lines if line and not line.startswith(("#", "!")) and "/" not in line]
            for name in ("shot.png", "player.png", "theme.ogg"):
                with self.subTest(engine=engine, file=name):
                    self.assertEqual([p for p in anywhere if fnmatch.fnmatch(name, p)], [])


class Pygame(Scratch):
    def test_starter_has_no_static_errors(self):
        code, report = check("pygame", self.copy("pygame"), "--no-run", "--platform", "web")
        self.assertEqual((code, report["errors"], report["warnings"]), (0, [], []))

    def test_reports_syntax_conflicting_packages_and_blocking_web_loop(self):
        folder = self.copy("pygame")
        write(folder, "game/broken.py", "def f(:\n")
        write(folder, "requirements.txt", "pygame\npygame-ce\n")
        write(folder, "main.py", "import pygame\nwhile True:\n    pass\n")
        code, report = check("pygame", folder, "--no-run", "--platform", "web")
        text = "\n".join(report["errors"])
        self.assertEqual(code, 1)
        for expected in ("game/broken.py:1", "both pygame and pygame-ce", "await asyncio.sleep(0)"):
            self.assertIn(expected, text)

    def test_warns_when_the_web_build_would_pack_the_environment(self):
        folder = self.copy("pygame")
        os.remove(os.path.join(folder, "pygbag.ini"))
        write(folder, ".venv/keep.txt", "")
        write(folder, "assets/jump.wav", "")
        _, report = check("pygame", folder, "--no-run", "--platform", "web")
        self.assertEqual(len(report["warnings"]), 2, report["warnings"])

    @unittest.skipUnless(importlib.util.find_spec("pygame"), "pygame is not installed")
    def test_starter_runs_and_a_crash_is_reported(self):
        folder = self.copy("pygame")
        code, report = check("pygame", folder, "--python", sys.executable, "--seconds", "3")
        self.assertEqual(code, 0, report)
        write(folder, "main.py", "import pygame\nraise RuntimeError('boom')\n")
        code, report = check("pygame", folder, "--python", sys.executable)
        self.assertEqual(code, 1)
        self.assertIn("boom", "\n".join(report["errors"]))


class Love(Scratch):
    def test_not_a_love_project(self):
        self.assertEqual(check("love", self.folder)[0], 2)

    @unittest.skipUnless(shutil.which("luajit"), "luajit is not installed")
    def test_syntax_error_without_love(self):
        folder = self.copy("love")
        write(folder, "game/broken.lua", "local x = {\n")
        code, report = check("love", folder, "--no-love")
        self.assertEqual(code, 1)
        self.assertIn("broken.lua", report["errors"][0])

    @unittest.skipUnless(shutil.which("love") and (os.name == "nt" or sys.platform == "darwin"
                         or os.environ.get("DISPLAY") or shutil.which("xvfb-run")),
                         "LÖVE or a display is missing")
    def test_starter_runs_and_a_runtime_error_is_reported(self):
        folder = self.copy("love")
        code, report = check("love", folder)
        self.assertEqual(code, 0, report)
        write(folder, "main.lua", read(os.path.join(folder, "main.lua"))
              + "\nfunction love.update() local value = nothing.field end\n")
        code, report = check("love", folder)
        self.assertEqual(code, 1)
        self.assertIn("nothing", "\n".join(report["errors"]))

    def test_missing_opengl_is_not_reported_as_a_hang(self):
        # LÖVE then waits in a message box: a Windows machine without a graphics driver.
        folder = self.copy("love")
        write(folder, "__main__.py", "import sys, time\n"
              "print('drivers which support OpenGL 2.1', file=sys.stderr, flush=True)\n"
              "time.sleep(60)\n")  # python <folder> stands in for love <folder>
        spec = importlib.util.spec_from_file_location("ogs_love_check", script("love"))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with mock.patch.dict(os.environ, {"DISPLAY": ":0"}):  # no xvfb: the stand-in needs no screen
            result = module.run_game(sys.executable, folder, 10, 5)
        self.assertEqual(result, ([], None, module.NO_OPENGL))

    def test_output_survives_a_legacy_code_page(self):
        folder = os.path.join(self.folder, "Игра")  # not printable in cp1252 (Western Windows)
        os.mkdir(folder)
        code, output = run(script("love"), "--target", folder, env=dict(os.environ, PYTHONIOENCODING="cp1252"))
        self.assertEqual(code, 2, output)
        self.assertNotIn("Traceback", output)

    def test_packaging(self):
        folder = self.copy("love")
        windows = os.path.join(self.folder, "windows")
        write(windows, "love.exe", "EXE")
        write(windows, "SDL2.dll", "")
        write(windows, "license.txt", "zlib")
        app = os.path.join(self.folder, "love.app")
        os.makedirs(os.path.join(app, "Contents", "Resources"))
        with open(os.path.join(app, "Contents", "Info.plist"), "wb") as handle:
            plistlib.dump({"CFBundleIdentifier": "org.love2d.love", "UTExportedTypeDeclarations": []}, handle)
        code, output = run(script("love", "package.py"), "--target", folder, "--name", "Demo",
                           "--windows", windows, "--macos", app, "--bundle-id", "com.example.demo")
        self.assertEqual(code, 0, output)
        dist = os.path.join(folder, "dist")
        with zipfile.ZipFile(os.path.join(dist, "Demo.love")) as archive:
            names = archive.namelist()
        self.assertIn("main.lua", names)
        self.assertFalse([n for n in names if n.startswith(("tests/", "dist/"))])
        with open(os.path.join(dist, "Demo-windows", "Demo.exe"), "rb") as handle:
            self.assertTrue(handle.read().startswith(b"EXEPK"))
        self.assertTrue(os.path.isfile(os.path.join(dist, "Demo-windows", "SDL2.dll")))
        with open(os.path.join(dist, "Demo.app", "Contents", "Info.plist"), "rb") as handle:
            info = plistlib.load(handle)
        self.assertEqual(info["CFBundleIdentifier"], "com.example.demo")
        self.assertNotIn("UTExportedTypeDeclarations", info)

    def test_web_page_is_fitted_to_small_screens_once(self):
        web = os.path.join(self.folder, "web")
        write(web, "index.html", "<html><head><title>g</title></head><body></body></html>")
        for _ in range(2):
            code, output = run(script("love", "package.py"), "--fit-web", web)
            self.assertEqual(code, 0, output)
        page = read(os.path.join(web, "index.html"))
        self.assertEqual(page.count("ogs: fit the game"), 1)
        self.assertLess(page.index("ogs: fit the game"), page.index("</head>"))
        code, output = run(script("love", "package.py"), "--fit-web", self.folder)
        self.assertNotEqual(code, 0)
        self.assertIn("run love.js first", output)


class Defold(Scratch):
    def test_starter_has_no_static_errors(self):
        env = dict(os.environ)
        env.pop("BOB_JAR", None)
        code, report = check("defold", self.copy("defold"), env=env)
        self.assertEqual((code, report["errors"], report["warnings"]), (0, [], []))

    def test_reports_missing_references_and_unignored_keys(self):
        folder = self.copy("defold")
        os.remove(os.path.join(folder, "main", "square.factory"))
        os.remove(os.path.join(folder, "main", "rules.lua"))
        write(folder, ".gitignore", "build/\n.internal/\n")
        write(folder, "release.keystore", "x")
        env = dict(os.environ)
        env.pop("BOB_JAR", None)
        code, report = check("defold", folder, env=env)
        self.assertEqual(code, 1)
        errors = "\n".join(report["errors"])
        self.assertIn("/main/square.factory", errors)
        self.assertIn('require("main.rules")', errors)
        self.assertIn("release.keystore", "\n".join(report["warnings"]))


class Bevy(Scratch):
    def test_starter_manifest_is_clean(self):
        code, report = check("bevy", self.copy("bevy"), "--no-build")
        self.assertEqual((code, report["errors"], report["warnings"]), (0, [], []))

    def test_warns_about_slow_and_non_portable_settings(self):
        write(self.folder, "Cargo.toml", '[package]\nname = "g"\nversion = "0.1.0"\n\n[dependencies]\n'
              'bevy = { version = "0.20", features = ["dynamic_linking"] }\n')
        _, report = check("bevy", self.folder, "--no-build")
        self.assertEqual(len(report["warnings"]), 2, report["warnings"])

    def test_not_a_bevy_project(self):
        write(self.folder, "Cargo.toml", '[package]\nname = "g"\n\n[dependencies]\nserde = "1"\n')
        self.assertEqual(check("bevy", self.folder, "--no-build")[0], 2)


NO_TOOLS = ("--rojo", "missing", "--luau-lsp", "missing", "--lune", "missing")
ROBLOX_TOOLS = all(shutil.which(name) for name in ("rojo", "luau-lsp", "lune"))


class Roblox(Scratch):
    def test_starter_layout_is_clean_and_missing_tools_are_reported(self):
        code, report = check("roblox", self.copy("roblox"), *NO_TOOLS)
        self.assertEqual((code, report["errors"], report["warnings"]), (0, [], []))
        text = "\n".join(report["not_checked"])
        for expected in ("rojo is not installed", "lune is not installed", "Roblox Studio"):
            self.assertIn(expected, text)

    def test_missing_folder_and_unmapped_script_are_reported(self):
        folder = self.copy("roblox")
        shutil.rmtree(os.path.join(folder, "src", "client"))
        write(folder, "src/tools/Extra.luau", "return {}\n")
        code, report = check("roblox", folder, *NO_TOOLS)
        self.assertEqual(code, 1)
        self.assertIn("src/client", "\n".join(report["errors"]))
        self.assertIn("src/tools/Extra.luau", "\n".join(report["warnings"]))

    def test_scripts_outside_strict_mode_are_warned_about(self):
        folder = self.copy("roblox")
        os.remove(os.path.join(folder, ".luaurc"))
        write(folder, "src/server/Loose.server.luau", "print('hi')\n")
        _, report = check("roblox", folder, *NO_TOOLS)
        self.assertIn("src/server/Loose.server.luau", "\n".join(report["warnings"]))

    def test_not_a_place_project(self):
        write(self.folder, "default.project.json", '{"name": "lib", "tree": {"$path": "src"}}')
        self.assertEqual(check("roblox", self.folder, *NO_TOOLS)[0], 2)

    @unittest.skipUnless(ROBLOX_TOOLS, "rojo, luau-lsp or lune is not installed")
    def test_starter_passes_and_an_invented_api_call_fails(self):
        folder = self.copy("roblox")
        definitions = os.environ.get("ROBLOX_DEFINITIONS")
        args = ("--definitions", definitions) if definitions else ()
        code, report = check("roblox", folder, *args)
        self.assertEqual((code, report["errors"]), (0, []), report)
        if definitions:
            write(folder, "src/server/Bad.server.luau", "game:GetService('Players'):GetPlayerFromCharater(nil)\n")
            code, report = check("roblox", folder, *args)
            self.assertEqual(code, 1, report)
            self.assertIn("GetPlayerFromCharater", "\n".join(report["errors"]))


def go_command():
    return shutil.which("go") or ("/usr/local/go/bin/go" if os.path.isfile("/usr/local/go/bin/go") else None)


class Ebitengine(Scratch):
    def test_not_an_ebitengine_project(self):
        write(self.folder, "go.mod", "module x\n")
        self.assertEqual(check("ebitengine", self.folder)[0], 2)
        code, output = run(script("ebitengine", "build_web.py"), "--target", self.folder)
        self.assertEqual(code, 2, output)

    def test_missing_go_is_reported_not_passed(self):
        code, report = check("ebitengine", self.copy("ebitengine"), "--go", "missing")
        self.assertEqual((code, report["errors"]), (0, []))
        self.assertIn("Go is not installed", "\n".join(report["not_checked"]))

    @unittest.skipUnless(go_command(), "Go is not installed")
    def test_rules_pass_without_downloading_anything(self):
        folder = self.copy("ebitengine")
        env = dict(os.environ, GOPROXY="off", GOFLAGS="", GOTOOLCHAIN="local")
        result = subprocess.run([go_command(), "test", "./game"], cwd=folder, capture_output=True, text=True,
                                timeout=600, env=env)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


class Pixi(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node is not installed")
    def test_rules(self):
        folder = os.path.join(PLUGINS, "ogs-web", "templates", "pixi-starter")
        result = subprocess.run([shutil.which("node"), "--test", "tests/rules.test.js"], cwd=folder,
                                capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
