"""The safety hooks, run the way Claude Code runs them: JSON on stdin, exit code 2 blocks."""
import json
import os
import shutil
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(ROOT, "plugins", "ogs-core", "hooks")


def find_bash():
    """On Windows use Git's bash, as Claude Code does: the bash on PATH may be WSL's."""
    if os.name != "nt":
        return shutil.which("bash")
    git = shutil.which("git")
    folder = os.path.dirname(os.path.dirname(git)) if git else ""
    for base in (folder, os.path.dirname(folder)):
        candidate = os.path.join(base, "bin", "bash.exe")
        if base and os.path.isfile(candidate):
            return candidate
    return None


BASH = find_bash()


def run_hook(name, payload, env=None):
    result = subprocess.run([BASH, os.path.join(HOOKS, "run.sh").replace(os.sep, "/"), name],
                            input=json.dumps(payload), capture_output=True, text=True, timeout=60,
                            env=env)
    return result.returncode, result.stdout, result.stderr


def run_hook_utf8(name, payload, env):
    """As Claude Code sends it: raw UTF-8 bytes, not \\u escapes."""
    result = subprocess.run([BASH, os.path.join(HOOKS, "run.sh").replace(os.sep, "/"), name],
                            input=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                            capture_output=True, timeout=60, env=env)
    return result.returncode, result.stdout.decode("utf-8", "replace"), result.stderr.decode("utf-8", "replace")


@unittest.skipUnless(BASH, "bash not available")
class Hooks(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)

    def make(self, path, text=""):
        full = os.path.join(self.root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as handle:
            handle.write(text)
        return full

    def guard(self, path):
        code, _, err = run_hook("guard_edit", {"cwd": self.root, "tool_input": {"file_path": path}})
        return code, err

    def test_hooks_work_where_pipes_use_a_legacy_code_page(self):
        # Windows with a Russian locale reads pipes as cp1251, while Claude Code writes UTF-8.
        folder = os.path.join(self.root, "Игра")
        self.make("Игра/main.lua", "function love.draw() end\n")
        self.make("Игра/conf.lua", 'function love.conf(t) t.version = "11.5" end\n')
        env = dict(os.environ, PYTHONIOENCODING="cp1251")
        secret = os.path.join(folder, ".env")
        code, _, err = run_hook_utf8("guard_edit", {"cwd": folder, "tool_input": {"file_path": secret}}, env)
        self.assertEqual(code, 2, err)
        _, out, err = run_hook_utf8("session_start", {"cwd": folder}, env)
        self.assertIn("LÖVE", out, err)

    def test_guard_blocks_secrets_binaries_and_engine_files(self):
        self.make("project.godot")
        for path in (".env", "release.keystore", "art/hero.png", ".godot/cache.cfg", "player.gd.uid"):
            code, err = self.guard(os.path.join(self.root, path))
            self.assertEqual(code, 2, path)
            self.assertIn("Blocked by Ourterra Game Station", err)

    def test_guard_blocks_unity_meta_and_unreal_intermediate(self):
        self.make("Unity/ProjectSettings/ProjectVersion.txt", "m_EditorVersion: 6000.3.1f1\n")
        self.assertEqual(self.guard(os.path.join(self.root, "Unity/Assets/A.cs.meta"))[0], 2)
        self.make("UE/Game.uproject", "{}")
        self.assertEqual(self.guard(os.path.join(self.root, "UE/Intermediate/x.txt"))[0], 2)

    def test_guard_blocks_defold_and_cargo_build_output_and_passwords(self):
        self.make("Defold/game.project", "[project]\ntitle = X\n")
        self.make("Rust/Cargo.toml", "[package]\nname = 'x'\n")
        for path in ("Defold/build/default/main.luac", "Defold/.internal/lib.zip", "Defold/bundle/js-web/index.html",
                     "Rust/target/debug/notes.rs", "keys/android.pass", "keys/release.pass.txt"):
            self.assertEqual(self.guard(os.path.join(self.root, path))[0], 2, path)
        for path in ("Defold/main/player.script", "Rust/src/main.rs", "docs/passwords.md"):
            self.assertEqual(self.guard(os.path.join(self.root, path))[0], 0, path)

    @unittest.skipUnless(shutil.which("luajit") or shutil.which("luac5.1") or shutil.which("luac"),
                         "no Lua compiler")
    def test_data_check_reports_broken_lua_and_defold_scripts(self):
        for name in ("main.lua", "player.script", "hud.gui_script"):
            broken = self.make(name, "function update(dt)\n  if dt then\nend\n")
            code, _, err = run_hook("check_data", {"tool_input": {"file_path": broken}})
            self.assertEqual(code, 2, name)
            self.assertIn("Lua syntax error", err)
        good = self.make("ok.lua", "local t = {}\nfunction t.f(a) return a + 1 end\nreturn t\n")
        self.assertEqual(run_hook("check_data", {"tool_input": {"file_path": good}})[0], 0)

    def test_guard_blocks_roblox_place_files_and_wasm(self):
        for path in ("build.rbxlx", "map.rbxl", "model.rbxm", "dist/web/game.wasm"):
            self.assertEqual(self.guard(os.path.join(self.root, path))[0], 2, path)
        for path in ("src/server/Main.server.luau", "default.project.json", "main.go"):
            self.assertEqual(self.guard(os.path.join(self.root, path))[0], 0, path)

    @unittest.skipUnless(shutil.which("gofmt"), "gofmt is not installed")
    def test_data_check_reports_broken_go(self):
        broken = self.make("bad.go", "package a\n\nfunc f( {\n")
        code, _, err = run_hook("check_data", {"tool_input": {"file_path": broken}})
        self.assertEqual(code, 2)
        self.assertIn("Go syntax error", err)
        good = self.make("good.go", "package a\n\nfunc f() {}\n")
        self.assertEqual(run_hook("check_data", {"tool_input": {"file_path": good}})[0], 0)

    @unittest.skipUnless(shutil.which("luau-compile"), "luau-compile is not installed")
    def test_data_check_reports_broken_luau(self):
        broken = self.make("bad.luau", "local x = (\n")
        code, _, err = run_hook("check_data", {"tool_input": {"file_path": broken}})
        self.assertEqual(code, 2)
        self.assertIn("Luau syntax error", err)

    def test_guard_allows_normal_source_and_examples(self):
        self.make("project.godot")
        for path in ("scripts/player.gd", ".env.example", "README.md", "Library/notes.md"):
            self.assertEqual(self.guard(os.path.join(self.root, path))[0], 0, path)

    def test_data_check_reports_broken_json_and_python(self):
        broken = self.make("data/items.json", "{\"a\": 1,}")
        code, _, err = run_hook("check_data", {"cwd": self.root, "tool_input": {"file_path": broken}})
        self.assertEqual(code, 2)
        self.assertIn("Invalid JSON", err)
        script = self.make("tool.py", "def f(:\n")
        self.assertEqual(run_hook("check_data", {"tool_input": {"file_path": script}})[0], 2)
        for name, text in (("ok.json", "{}"), ("tsconfig.json", "// comment\n{}")):
            path = self.make(name, text)
            self.assertEqual(run_hook("check_data", {"tool_input": {"file_path": path}})[0], 0, name)

    def test_hooks_survive_empty_input(self):
        for name in ("guard_edit", "check_data", "session_start"):
            self.assertEqual(run_hook(name, {})[0], 0, name)

    def test_session_snapshot_only_in_game_projects(self):
        code, out, _ = run_hook("session_start", {"cwd": self.root})
        self.assertEqual((code, out), (0, ""))
        self.make("project.godot", 'config_version=5\n[application]\nconfig/features=PackedStringArray("4.8")\n')
        self.make("production/plan.md", "Current milestone: Prototype\n")
        code, out, _ = run_hook("session_start", {"cwd": self.root})
        self.assertEqual(code, 0)
        self.assertIn("Godot", out)
        self.assertIn("Current milestone: Prototype", out)


if __name__ == "__main__":
    unittest.main()
