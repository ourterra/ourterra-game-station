"""Checks that make a harmful change harder to overlook in a review.

They do not replace reading a pull request: a change can also edit these tests.
"""
import os
import re
import subprocess
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKFLOWS = os.path.join(ROOT, ".github", "workflows")
THIS_FILE = "tests/test_security.py"

# Characters that a reader cannot see: zero-width, text direction, tag characters.
HIDDEN = re.compile("[\u00ad\u180e\u200b-\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\ufeff\U000e0000-\U000e007f]")
# Claude Code runs !`command` in a skill before Claude reads the text.
INLINE_COMMAND = re.compile(r"(^|[^A-Za-z0-9`])!`[^`]+`", re.M)
PIPED_INTO_SHELL = re.compile(r"(curl|wget|iwr|Invoke-WebRequest)[^\n|]*\|\s*(sudo\s+)?(ba|z|da)?sh\b|\biex\b", re.I)
BINARY = (".png", ".jpg")


def tracked_files():
    output = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True).stdout.decode("utf-8")
    return [name for name in output.split("\0") if name and os.path.isfile(os.path.join(ROOT, name))]


def read(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as handle:
        return handle.read()


class Files(unittest.TestCase):
    def setUp(self):
        self.names = tracked_files()
        if not self.names:
            self.skipTest("not a Git checkout")

    def test_only_pictures_are_binary(self):
        for name in self.names:
            with self.subTest(file=name), open(os.path.join(ROOT, name), "rb") as handle:
                self.assertEqual(b"\0" in handle.read(), name.endswith(BINARY))

    def test_nothing_hidden_in_text(self):
        for name in self.names:
            if name.endswith(BINARY) or name == THIS_FILE:
                continue
            text = read(name)
            with self.subTest(file=name):
                self.assertIsNone(HIDDEN.search(text), "hidden character")
                self.assertIsNone(PIPED_INTO_SHELL.search(text), "download piped into a shell")
                if name.endswith(".md"):
                    self.assertIsNone(INLINE_COMMAND.search(text), "command that runs when the skill loads")


class Workflows(unittest.TestCase):
    def test_rights_and_sources(self):
        for name in sorted(os.listdir(WORKFLOWS)):
            with open(os.path.join(WORKFLOWS, name), encoding="utf-8") as handle:
                text = handle.read()
            with self.subTest(workflow=name):
                self.assertEqual(re.findall(r"^ *permissions:.*(?:\n +.*)?", text, re.M), ["permissions:\n  contents: read"])
                self.assertNotIn("pull_request_target", text)
                self.assertNotIn("workflow_run", text)
                self.assertNotIn("secrets.", text)
                for source in re.findall(r"uses:\s*(\S+)", text):
                    self.assertRegex(source, r"^actions/[a-z-]+@[0-9a-f]{40}$")
                self.assertEqual(text.count("actions/checkout@"), text.count("persist-credentials: false"))


if __name__ == "__main__":
    unittest.main()
