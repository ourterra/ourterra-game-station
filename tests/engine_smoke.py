#!/usr/bin/env python3
"""Run the checker of each code engine with the real engine on a copy of its starter.

Unlike the unit tests, nothing may be skipped here: a check that did not run is a failure.

    python3 tests/engine_smoke.py pygame love defold bevy

pygame runs on this Python (3.11+ with pygame-ce); LÖVE needs love (plus xvfb-run without a
screen); Defold needs BOB_JAR and Java 25; Bevy needs the Rust version in its Cargo.toml.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# engine: (extra checker arguments, Lua unit tests of the starter)
ENGINES = {
    "pygame": (["--python", sys.executable], None),
    "love": ([], "tests/test_rules.lua"),
    "defold": ([], "tests/test_rules.lua"),
    "bevy": (["--test", "--timeout", "5400"], None),  # the first build compiles the whole engine
}


def smoke(engine, folder):
    """Return the list of problems for one engine."""
    args, lua_tests = ENGINES[engine]
    plugin = os.path.join(ROOT, "plugins", f"cgs-{engine}")
    target = os.path.join(folder, engine)
    shutil.copytree(os.path.join(plugin, "templates", f"{engine}-starter"), target,
                    ignore=shutil.ignore_patterns("__pycache__", "target"))
    command = [sys.executable, os.path.join(plugin, "scripts", "check_project.py"), "--target", target, "--json", *args]
    result = subprocess.run(command, capture_output=True, text=True, errors="replace", timeout=4 * 3600)
    try:
        report = json.loads(result.stdout)
    except ValueError:
        return [f"the checker printed no report: {result.stdout}{result.stderr}"]
    for line in report.get("info", []):
        print(f"  {line}")
    problems = [f"ERROR {line}" for line in report["errors"]]
    problems += [f"WARNING {line}" for line in report["warnings"]]
    problems += [f"NOT CHECKED {line}" for line in report["not_checked"]]
    if lua_tests:
        run = subprocess.run(["luajit", lua_tests], cwd=target, capture_output=True, text=True, timeout=600)
        print(f"  {lua_tests}: exit {run.returncode}")
        if run.returncode != 0:
            problems.append(f"{lua_tests}: {run.stdout}{run.stderr}")
    return problems


def main(names):
    unknown = [name for name in names if name not in ENGINES]
    if unknown or not names:
        print(f"usage: engine_smoke.py {' '.join(ENGINES)}")
        return 2
    failed = 0
    with tempfile.TemporaryDirectory() as folder:
        for engine in names:
            print(f"== {engine}", flush=True)
            problems = smoke(engine, folder)
            for problem in problems:
                print(f"  {problem}")
            print(f"  {'FAILED' if problems else 'OK'}", flush=True)
            failed += bool(problems)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
