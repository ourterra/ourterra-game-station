"""The Godot checker's static rules must find planted problems and stay quiet on a clean project."""
import importlib.util
import os
import shutil
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECKER = os.path.join(ROOT, "plugins", "ogs-godot", "scripts", "check_project.py")

SPEC = importlib.util.spec_from_file_location("ogs_godot_check", CHECKER)
checker = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checker)

PROJECT = """[application]

run/main_scene="res://main.tscn"

[rendering]

textures/vram_compression/import_etc2_astc=true
"""
SCENE = """[gd_scene format=3]

[ext_resource type="Texture2D" path="res://sky.hdr" id="1"]

[sub_resource type="PanoramaSkyMaterial" id="2"]
panorama = ExtResource("1")

[sub_resource type="Environment" id="3"]
volumetric_fog_enabled = true

[node name="Main" type="Node3D"]
"""


def write(root, path, text=""):
    full = os.path.join(root, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as handle:
        handle.write(text)


class GodotCheckerTest(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, True)
        write(self.root, "project.godot", PROJECT)
        write(self.root, ".gitignore", ".godot/\n")
        write(self.root, "main.tscn", SCENE)
        write(self.root, "sky.hdr")

    def report(self):
        return checker.check(self.root, use_engine=False)

    def messages(self, kind):
        return "\n".join(self.report()[kind])

    def test_desktop_project_is_clean(self):
        report = self.report()
        self.assertEqual(report["errors"], [])
        self.assertEqual(report["warnings"], [])

    def test_web_export_warns_about_missing_effects_and_dark_sky(self):
        write(self.root, "export_presets.cfg", '[preset.0]\n\nname="Web"\nplatform="Web"\n')
        warnings = self.messages("warnings")
        self.assertIn("volumetric fog (main.tscn)", warnings)
        self.assertIn("HDR sky in main.tscn will look far too dark", warnings)

    def test_password_in_preset_is_an_error(self):
        write(self.root, "export_presets.cfg",
              '[preset.0]\n\nname="Android"\nplatform="Android"\nkeystore/release_password="hunter2"\n')
        self.assertIn("password", self.messages("errors"))

    def test_example_in_a_comment_is_not_a_reference(self):
        write(self.root, "sound.gd", 'extends Node\n## Use preload("res://jump.wav") for your own.\n')
        self.assertEqual(self.report()["errors"], [])
        write(self.root, "sound.gd", 'extends Node\nvar jump = preload("res://jump.wav")\n')
        self.assertIn("jump.wav", self.messages("errors"))

    def test_runtime_errors_name_the_file(self):
        output = ("SCRIPT ERROR: Invalid access to property 'x' on a base object of type 'Nil'.\n"
                  "          at: _process (res://player.gd:12)\n"
                  "WARNING: 3 ObjectDB instances were leaked at exit\n"
                  "ERROR: 2 resources still in use at exit\n"
                  "ERROR: Condition \"p_x\" is true.\n   at: set_x (scene/main/node.cpp:10)\n")
        self.assertEqual(checker.runtime_errors(output), [
            "player.gd:12: Invalid access to property 'x' on a base object of type 'Nil'.",
            'Condition "p_x" is true.'])

    def test_project_without_tests_is_reported(self):
        errors, reason, _ = checker.run_tests(self.root, "godot", 5)
        self.assertEqual(errors, [])
        self.assertIn("no tests/run_tests.gd", reason)

    def test_missing_file_is_an_error(self):
        os.remove(os.path.join(self.root, "sky.hdr"))
        self.assertIn("sky.hdr", self.messages("errors"))


if __name__ == "__main__":
    unittest.main()
