"""The safety hooks, run the way Claude Code runs them: JSON on stdin, exit code 2 blocks."""
import json
import os
import shutil
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(ROOT, "plugins", "cgs-core", "hooks")
BASH = shutil.which("bash")


def run_hook(name, payload, env=None):
    result = subprocess.run([BASH, os.path.join(HOOKS, "run.sh").replace(os.sep, "/"), name],
                            input=json.dumps(payload), capture_output=True, text=True, timeout=60,
                            env=env)
    return result.returncode, result.stdout, result.stderr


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

    def test_guard_blocks_secrets_binaries_and_engine_files(self):
        self.make("project.godot")
        for path in (".env", "release.keystore", "art/hero.png", ".godot/cache.cfg", "player.gd.uid"):
            code, err = self.guard(os.path.join(self.root, path))
            self.assertEqual(code, 2, path)
            self.assertIn("Blocked by Game Station", err)

    def test_guard_blocks_unity_meta_and_unreal_intermediate(self):
        self.make("Unity/ProjectSettings/ProjectVersion.txt", "m_EditorVersion: 6000.3.1f1\n")
        self.assertEqual(self.guard(os.path.join(self.root, "Unity/Assets/A.cs.meta"))[0], 2)
        self.make("UE/Game.uproject", "{}")
        self.assertEqual(self.guard(os.path.join(self.root, "UE/Intermediate/x.txt"))[0], 2)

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
