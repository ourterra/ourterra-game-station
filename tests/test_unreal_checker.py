"""The Unreal checker must find planted problems and stay quiet on a clean project."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from support import remove_tree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECKER = os.path.join(ROOT, "plugins", "cgs-unreal", "scripts", "check_project.py")

GITIGNORE = "Binaries/\nIntermediate/\nSaved/\nDerivedDataCache/\n"
ATTRIBUTES = "*.uasset filter=lfs diff=lfs merge=lfs -text\n*.umap filter=lfs diff=lfs merge=lfs -text\n"


def write(root, path, data=b""):
    full = os.path.join(root, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "wb") as handle:
        handle.write(data.encode() if isinstance(data, str) else data)


def run(root):
    result = subprocess.run([sys.executable, CHECKER, root, "--json"], capture_output=True, text=True)
    report = json.loads(result.stdout) if result.stdout.startswith("{") else None
    return result.returncode, report


class UnrealChecker(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(remove_tree, self.root)
        write(self.root, "Game.uproject", json.dumps({"FileVersion": 3, "EngineAssociation": "5.7"}))
        write(self.root, "Content/Maps/Level.umap", b"\xc1\x83\x2a\x9e")
        write(self.root, "Content/Props/SM_Crate.uasset", b"\xc1\x83\x2a\x9e" + b"\0" * 20000)
        write(self.root, "Content/__ExternalActors__/Level/0/AB/XYZ123.uasset", b"\0")

    def test_clean_project_passes(self):
        code, report = run(self.root)
        self.assertEqual(code, 0, report)
        self.assertEqual(report["warnings"], [])
        self.assertEqual(report["engine"], "5.7")

    def test_asset_problems(self):
        write(self.root, "Content/Props/OldName.uasset", b"\xc1\x83\x2a\x9e...ObjectRedirector...")
        write(self.root, "Content/Props/my crate.uasset", b"\0" * 9000)
        write(self.root, "Content/Props/T_Bark.uasset", b"version https://git-lfs.github.com/spec/v1\noid x\n")
        code, report = run(self.root)
        self.assertEqual(code, 1)
        self.assertIn("LFS pointer", "\n".join(report["errors"]))
        warnings = "\n".join(report["warnings"])
        self.assertIn("redirector", warnings)
        self.assertIn("without a type prefix", warnings)
        self.assertIn("spaces", warnings)

    def test_descriptor_problems(self):
        write(self.root, "Game.uproject", json.dumps({
            "Modules": [{"Name": "Game", "Type": "Runtime"}],
            "Plugins": [{"Name": "ModelContextProtocol", "Enabled": True}]}))
        code, report = run(self.root)
        self.assertEqual(code, 1)
        self.assertIn("module Game has no", "\n".join(report["errors"]))
        self.assertIn("no authentication", "\n".join(report["notes"]))
        write(self.root, "Source/Game/Game.Build.cs", "// rules")
        self.assertEqual(run(self.root)[0], 0)

    @unittest.skipUnless(shutil.which("git"), "git not installed")
    def test_git_setup(self):
        subprocess.run(["git", "init", "-q", self.root], check=True)
        write(self.root, "Saved/Logs/Game.log", "x")
        subprocess.run(["git", "-C", self.root, "add", "Saved"], check=True)
        code, report = run(self.root)
        self.assertEqual(code, 1)
        self.assertIn("tracked by Git", "\n".join(report["errors"]))
        warnings = "\n".join(report["warnings"])
        self.assertIn("does not ignore Binaries/", warnings)
        self.assertIn("*.uasset to Git LFS", warnings)
        subprocess.run(["git", "-C", self.root, "rm", "-q", "-r", "--cached", "Saved"], check=True)
        write(self.root, ".gitignore", GITIGNORE)
        write(self.root, ".gitattributes", ATTRIBUTES)
        code, report = run(self.root)
        self.assertEqual(code, 0, report)
        self.assertEqual(report["warnings"], [])

    def test_not_a_project(self):
        empty = tempfile.mkdtemp()
        self.addCleanup(remove_tree, empty)
        self.assertEqual(run(empty)[0], 2)


if __name__ == "__main__":
    unittest.main()
