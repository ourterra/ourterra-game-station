"""The Unity checker must find planted problems and stay quiet on a clean project."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import uuid

from support import remove_tree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECKER = os.path.join(ROOT, "plugins", "ogs-unity", "scripts", "check_project.py")

MOVER = "using UnityEngine;\npublic class Mover : MonoBehaviour { }\n"


def write(root, path, text="", meta=True, guid=None):
    full = os.path.join(root, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as handle:
        handle.write(text)
    if meta:
        with open(full + ".meta", "w", encoding="utf-8") as handle:
            handle.write(f"fileFormatVersion: 2\nguid: {guid or uuid.uuid4().hex}\n")
    folder = os.path.dirname(full)
    assets = os.path.join(root, "Assets")
    while meta and folder != assets and folder.startswith(assets):
        if not os.path.exists(folder + ".meta"):
            with open(folder + ".meta", "w", encoding="utf-8") as handle:
                handle.write(f"fileFormatVersion: 2\nguid: {uuid.uuid4().hex}\nfolderAsset: yes\n")
        folder = os.path.dirname(folder)


def make_project(root):
    write(root, "ProjectSettings/ProjectVersion.txt", "m_EditorVersion: 6000.3.1f1\n", meta=False)
    write(root, "ProjectSettings/EditorSettings.asset", "  m_SerializationMode: 2\n", meta=False)
    write(root, "ProjectSettings/VersionControlSettings.asset", "  m_Mode: Visible Meta Files\n", meta=False)
    write(root, "Assets/Scripts/Mover.cs", MOVER)
    write(root, "Assets/Scripts/Guarded.cs",
          "#if UNITY_EDITOR\nusing UnityEditor;\n#endif\nclass Helper { }\n")
    write(root, "Assets/Scripts/Editor/Tool.cs", "using UnityEditor;\nclass Tool : Editor { }\n")
    write(root, "Assets/Scenes/Main.unity", "%YAML 1.1\n")


def run(root, *extra):
    result = subprocess.run([sys.executable, CHECKER, root, "--json", *extra],
                            capture_output=True, text=True)
    report = json.loads(result.stdout) if result.stdout.startswith("{") else None
    return result.returncode, report


class UnityChecker(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(remove_tree, self.root)
        make_project(self.root)

    def test_clean_project_passes(self):
        code, report = run(self.root)
        self.assertEqual(code, 0, report)
        self.assertEqual(report["errors"], [])
        self.assertEqual(report["warnings"], [])
        self.assertEqual(report["unity_version"], "6000.3.1f1")

    def test_ignored_and_folder_plugin_contents_need_no_meta(self):
        write(self.root, "Assets/Samples~/readme.txt", meta=False)
        write(self.root, "Assets/.hidden", meta=False)
        write(self.root, "Assets/Plugins/Native.bundle/Contents/binary", meta=False)
        with open(os.path.join(self.root, "Assets/Plugins/Native.bundle.meta"), "w") as handle:
            handle.write(f"guid: {uuid.uuid4().hex}\n")
        with open(os.path.join(self.root, "Assets/Plugins.meta"), "w") as handle:
            handle.write(f"guid: {uuid.uuid4().hex}\n")
        code, report = run(self.root)
        self.assertEqual(code, 0, report)

    def test_meta_problems(self):
        write(self.root, "Assets/Art/nometa.png", "x", meta=False)
        write(self.root, "Assets/Art2/gone.mat.meta", "guid: " + "a" * 32, meta=False)
        write(self.root, "Assets/A.txt", guid="b" * 32)
        write(self.root, "Assets/B.txt", guid="b" * 32)
        code, report = run(self.root)
        self.assertEqual(code, 1)
        text = "\n".join(report["errors"] + report["warnings"])
        self.assertIn("missing .meta: Assets/Art/nometa.png", text)
        self.assertIn("orphan .meta", text)
        self.assertIn("duplicate GUID " + "b" * 32, text)

    def test_editor_code_in_runtime_assembly(self):
        write(self.root, "Assets/Scripts/Bad.cs", "using UnityEditor;\nclass Bad { }\n")
        # An Editor folder inside an assembly definition does not make code editor-only.
        write(self.root, "Assets/Game/Game.asmdef", '{"name": "Game"}')
        write(self.root, "Assets/Game/Editor/Trap.cs", "using UnityEditor;\nclass Trap { }\n")
        write(self.root, "Assets/Tools/Tools.asmdef", '{"name": "Tools", "includePlatforms": ["Editor"]}')
        write(self.root, "Assets/Tools/Fine.cs", "using UnityEditor;\nclass Fine { }\n")
        code, report = run(self.root)
        self.assertEqual(code, 1)
        errors = "\n".join(report["errors"])
        self.assertIn("Assets/Scripts/Bad.cs:1", errors)
        self.assertIn("Assets/Game/Editor/Trap.cs:1", errors)
        self.assertNotIn("Fine.cs", errors)
        self.assertNotIn("Guarded.cs", errors)

    def test_settings_and_class_name_warnings(self):
        write(self.root, "ProjectSettings/EditorSettings.asset", "  m_SerializationMode: 0\n", meta=False)
        write(self.root, "Assets/Scripts/Wrong.cs", "public class Other : MonoBehaviour { }\n")
        write(self.root, "Assets/Prefabs/Old.prefab", "\x00\x01binary")
        code, report = run(self.root)
        self.assertEqual(code, 0, report)
        warnings = "\n".join(report["warnings"])
        self.assertIn("Force Text", warnings)
        self.assertIn("Wrong.cs", warnings)
        self.assertIn("binary serialised", warnings)

    @unittest.skipUnless(shutil.which("git"), "git not installed")
    def test_git_problems(self):
        subprocess.run(["git", "init", "-q", self.root], check=True)
        write(self.root, "Library/cache.bin", "x", meta=False)
        with open(os.path.join(self.root, "Assets", "big.psd"), "wb") as handle:
            handle.write(b"0" * (2 * 1024 * 1024))
        with open(os.path.join(self.root, "Assets", "big.psd.meta"), "w") as handle:
            handle.write(f"guid: {uuid.uuid4().hex}\n")
        subprocess.run(["git", "-C", self.root, "add", "Library/cache.bin"], check=True)
        code, report = run(self.root, "--large-mb", "1")
        self.assertEqual(code, 1)
        self.assertIn("generated file(s) are tracked", "\n".join(report["errors"]))
        warnings = "\n".join(report["warnings"])
        self.assertIn(".gitignore does not ignore Library/", warnings)
        self.assertIn("Assets/big.psd is 2 MB", warnings)

    def test_not_a_project(self):
        empty = tempfile.mkdtemp()
        self.addCleanup(remove_tree, empty)
        code, _ = run(empty)
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
