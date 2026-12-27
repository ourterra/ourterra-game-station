"""The trigger evaluation runner, checked against a fake Claude Code that prints events."""
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNNER = os.path.join(ROOT, "evals", "run_triggers.py")

FAKE = '''import json, os, sys
query = sys.stdin.read()
with open(os.environ["FAKE_LOG"], "a", encoding="utf-8") as log:
    plugins = [os.path.basename(sys.argv[i + 1]) for i, a in enumerate(sys.argv) if a == "--plugin-dir"]
    log.write(json.dumps({"query": query, "plugins": plugins, "argv": sys.argv[1:]}) + "\\n")
def emit(event):
    print(json.dumps(event), flush=True)
emit({"type": "system", "subtype": "init"})
if "rain" in query:
    emit({"type": "assistant", "message": {"content": [
        {"type": "tool_use", "name": "Skill", "input": {"skill": "cgs-graphics:weather"}}]}})
if "broken" in query:
    emit({"type": "result", "is_error": True, "result": "Not logged in"})
else:
    emit({"type": "result", "is_error": False, "result": "done"})
'''


def fake_claude(folder):
    """An executable the runner can start on any system."""
    script = os.path.join(folder, "fake_claude.py")
    if os.name == "nt":
        with open(script, "w", encoding="utf-8") as handle:
            handle.write(FAKE)
        launcher = os.path.join(folder, "claude.cmd")
        with open(launcher, "w", encoding="utf-8") as handle:
            handle.write('@"%s" "%s" %%*\n' % (sys.executable, script))
        return launcher
    launcher = os.path.join(folder, "claude")
    with open(launcher, "w", encoding="utf-8") as handle:
        handle.write("#!%s\n%s" % (sys.executable, FAKE))
    os.chmod(launcher, os.stat(launcher).st_mode | stat.S_IXUSR)
    return launcher


class TriggerRunnerTest(unittest.TestCase):
    def test_pass_fail_error_and_profiles(self):
        with tempfile.TemporaryDirectory() as folder:
            fake = fake_claude(folder)
            log = os.path.join(folder, "log.jsonl")
            cases = os.path.join(folder, "cases.json")
            with open(cases, "w", encoding="utf-8") as handle:
                json.dump({"queries": [
                    {"id": 1, "query": "make it rain 100% 'now'", "expect": "cgs-graphics:weather"},
                    {"id": 2, "query": "capital of France", "expect": None},
                    {"id": 3, "query": "add fog", "expect": "cgs-graphics:fog"},
                    {"id": 4, "query": "broken session", "expect": "cgs-bevy:test"},
                ]}, handle)
            out = os.path.join(folder, "out.json")
            run = subprocess.run([sys.executable, RUNNER, "--file", cases, "--claude", fake,
                                  "--yes", "--out", out], capture_output=True, text=True, timeout=120,
                                 env=dict(os.environ, FAKE_LOG=log))
            self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
            with open(out, encoding="utf-8") as handle:
                statuses = [r["status"] for r in json.load(handle)]
            self.assertEqual(statuses, ["PASS", "PASS", "FAIL", "ERROR"], run.stdout)
            with open(log, encoding="utf-8") as handle:
                calls = [json.loads(line) for line in handle]
            self.assertEqual(calls[0]["query"], "make it rain 100% 'now'")
            self.assertIn("--strict-mcp-config", calls[0]["argv"])
            self.assertEqual(calls[0]["plugins"][-1], "cgs-godot")
            self.assertEqual(calls[3]["plugins"][-1], "cgs-bevy")
            self.assertNotIn("cgs-godot", calls[3]["plugins"])

    def test_every_listed_skill_has_a_query(self):
        with open(os.path.join(ROOT, "evals", "triggers.json"), encoding="utf-8") as handle:
            expected = {q["expect"] for q in json.load(handle)["queries"] if q["expect"]}
        listed = set()
        plugins = os.path.join(ROOT, "plugins")
        for plugin in os.listdir(plugins):
            skills = os.path.join(plugins, plugin, "skills")
            for name in os.listdir(skills) if os.path.isdir(skills) else []:
                with open(os.path.join(skills, name, "SKILL.md"), encoding="utf-8") as handle:
                    head = handle.read().split("---")[1]
                if "disable-model-invocation: true" not in head:
                    listed.add("%s:%s" % (plugin, name))
        self.assertEqual(listed - expected, set(), "skills without a trigger query")
        self.assertEqual(expected - listed, set(), "queries for unknown skills")


if __name__ == "__main__":
    unittest.main()
