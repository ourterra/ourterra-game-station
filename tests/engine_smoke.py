#!/usr/bin/env python3
"""Run each engine's checker with the real tools on a copy of its starter.

Unlike the unit tests, nothing may be skipped here: a check that did not run is a failure,
except the gaps listed in EXPECTED_GAPS.

    python3 tests/engine_smoke.py godot pygame love defold bevy roblox ebitengine web

Godot needs a 4.8 binary (GODOT_BIN), numpy and Pillow, and is checked on its starter and on the forest and
street demos with freshly generated assets; pygame runs on this Python (3.11+ with pygame-ce); LÖVE needs
love or LOVE_BIN (plus xvfb-run on Linux without a screen) and luajit; Defold needs BOB_JAR and Java 25;
Bevy needs the Rust version in its Cargo.toml; Roblox needs rojo, luau-lsp and lune on PATH
(ROBLOX_DEFINITIONS may name the type file); Ebitengine needs Go and network access to fetch modules;
Ebitengine and web need Node, with Playwright found through PLAYWRIGHT_PATH for the browser playtests; web
also builds and plays the three.js forest with fresh assets.
"""
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAYTEST = os.path.join(ROOT, "plugins", "ogs-web", "scripts", "playtest.mjs")
DEFINITIONS = os.environ.get("ROBLOX_DEFINITIONS")
# engine: (extra checker arguments, Lua unit tests of the starter)
ENGINES = {
    "godot": (["--run", "240", "--test"], None),
    "pygame": (["--python", sys.executable], None),
    "love": ([], "tests/test_rules.lua"),
    "defold": ([], "tests/test_rules.lua"),
    "bevy": (["--test", "--timeout", "5400"], None),  # the first build compiles the whole engine
    "roblox": (["--definitions", DEFINITIONS] if DEFINITIONS else [], None),
    "ebitengine": (["--timeout", "1800"], None),
}
# Parts that need software a test machine cannot run.
EXPECTED_GAPS = {"roblox": ("run: play it in Roblox Studio",)}
# web projects: (plugin, template, extra playtest arguments)
WEB_PROJECTS = [("ogs-web", "phaser-starter", []), ("ogs-web", "three-starter", []), ("ogs-web", "pixi-starter", []),
                # heavy without a graphics card, so only the lighter version for phones
                ("ogs-graphics", "three-forest", ["--viewports", "phone", "--load-timeout", "240"])]
# more projects for an engine's checker: (plugin, template, extra checker arguments)
MORE_PROJECTS = {"godot": [("ogs-graphics", "godot-forest", ["--run", "60"]),
                           ("ogs-assets", "godot-street", ["--run", "60"])]}
# the generators run at small sizes here
SMALL = {"gen_textures.py": ["--size", "128"], "gen_meshes.py": ["--texture-size", "128"],
         "gen_flipbooks.py": ["--frame", "64"], "gen_sky.py": ["--width", "256"]}
# The Godot editor shows these by default. Here they are errors, so a new game starts with an empty warning list.
GODOT_WARNINGS = """unassigned_variable unassigned_variable_op_assign unused_variable unused_local_constant
    unused_private_class_variable unused_parameter unused_signal shadowed_variable shadowed_variable_base_class
    shadowed_global_identifier unreachable_code unreachable_pattern standalone_expression standalone_ternary
    incompatible_ternary integer_division narrowing_conversion static_called_on_instance redundant_await
    int_as_enum_without_cast int_as_enum_without_match enum_variable_without_default confusable_identifier
    confusable_local_declaration confusable_local_usage confusable_capture_reassignment""".split()


def shell(command, cwd, timeout=900):
    """Run a command and return a list with one problem if it fails."""
    command = [shutil.which(command[0]) or command[0], *command[1:]]
    try:
        result = subprocess.run(command, cwd=cwd, capture_output=True, text=True, errors="replace", timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as error:
        return [f"{' '.join(command[:3])}: {error}"]
    name = " ".join(os.path.basename(part) for part in command[:3])
    print(f"  {name}: exit {result.returncode}")
    if result.returncode != 0:
        return [f"{name}: {(result.stdout + result.stderr).strip()[-1500:]}"]
    for line in result.stdout.splitlines():
        if line.startswith(("desktop:", "phone:")):
            print(f"    {line}")
    return []


def playtest(folder, dist, *more):
    return shell(["node", PLAYTEST, "--dir", dist, "--keys", "ArrowRight:900", "--expect-change", *more,
                  "--out", os.path.join(folder, "playtest")], folder)


def web(folder):
    """Build every web starter and the forest demo, and play them in a browser."""
    problems = []
    for plugin, name, more_args in WEB_PROJECTS:
        target = copy_template(plugin, name, folder)
        steps = [["npm", "install", "--no-audit", "--no-fund"], ["npm", "run", "build"]]
        if os.path.isdir(os.path.join(target, "tests")):
            steps.append(["npm", "test"])
        found = make_assets(target)
        for step in steps:
            found = found or shell(step, target)
        found = found or playtest(target, "dist", "--measure", "1", *more_args)
        problems += [f"{name}: {problem}" for problem in found]
    return problems


def copy_template(plugin, name, folder):
    """Copy a template; in a Godot project the editor's warnings become errors."""
    target = os.path.join(folder, name)
    shutil.copytree(os.path.join(ROOT, "plugins", plugin, "templates", name), target,
                    ignore=shutil.ignore_patterns("__pycache__", "target", ".godot", "node_modules", "dist"))
    settings = os.path.join(target, "project.godot")
    if os.path.isfile(settings):
        with open(settings, "a", encoding="utf-8") as handle:
            handle.write("\n[debug]\n\n" + "".join(f"gdscript/warnings/{warning}=2\n" for warning in GODOT_WARNINGS))
    return target


def make_assets(target):
    """Run the generator commands from a template's README, so they are tested as well."""
    problems, lines = [], []
    readme = os.path.join(target, "README.md")
    if os.path.isfile(readme):
        with open(readme, encoding="utf-8") as handle:
            lines = [line for line in handle if line.startswith('python3 "$ASSETS/')]
    for line in lines:
        name, *arguments = shlex.split(line.replace("$ASSETS/", ""))[1:]
        script = os.path.join(ROOT, "plugins", "ogs-assets", "scripts", name)
        problems += shell([sys.executable, script, *arguments, *SMALL.get(name, [])], target)
    return problems


def run_checker(engine, plugin, target, args):
    """Run an engine's checker on a project and return its complaints."""
    command = [sys.executable, os.path.join(plugin, "scripts", "check_project.py"), "--target", target, "--json", *args]
    result = subprocess.run(command, capture_output=True, text=True, errors="replace", timeout=4 * 3600)
    try:
        report = json.loads(result.stdout)
    except ValueError:
        return [f"the checker printed no report: {result.stdout}{result.stderr}"]
    for line in report.get("info", []):
        print(f"  {line}")
    gaps = EXPECTED_GAPS.get(engine, ())
    problems = [f"ERROR {line}" for line in report["errors"]]
    problems += [f"WARNING {line}" for line in report["warnings"]]
    return problems + [f"NOT CHECKED {line}" for line in report["not_checked"] if not line.startswith(gaps)]


def smoke(engine, folder):
    """Return the list of problems for one engine."""
    if engine == "web":
        return web(folder)
    args, lua_tests = ENGINES[engine]
    plugin = os.path.join(ROOT, "plugins", f"ogs-{engine}")
    target = copy_template(f"ogs-{engine}", f"{engine}-starter", folder)
    if engine == "ebitengine":
        problems = shell(["go", "mod", "tidy"], target, timeout=1800)
        if problems:
            return problems
    problems = run_checker(engine, plugin, target, args)
    for owner, name, more_args in MORE_PROJECTS.get(engine, []):
        project = copy_template(owner, name, folder)
        found = make_assets(project) or run_checker(engine, plugin, project, more_args)
        problems += [f"{name}: {line}" for line in found]
    if lua_tests:
        problems += shell(["luajit", lua_tests], target, timeout=600)
    if engine == "ebitengine" and not problems:
        build = os.path.join(plugin, "scripts", "build_web.py")
        problems = shell([sys.executable, build, "--target", target], target, timeout=1800)
        problems = problems or playtest(target, os.path.join("dist", "web"))
    return problems


def main(names):
    known = (*ENGINES, "web")
    unknown = [name for name in names if name not in known]
    if unknown or not names:
        print(f"usage: engine_smoke.py {' '.join(known)}")
        return 2
    failed = 0
    # on Windows a build tool may still hold a file: a failed cleanup must not fail the checks
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        for engine in names:
            print(f"== {engine}", flush=True)
            problems = smoke(engine, folder)
            for problem in problems:
                print(f"  {problem}")
            print(f"  {'FAILED' if problems else 'OK'}", flush=True)
            failed += bool(problems)
    return 1 if failed else 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # Windows pipes default to a legacy code page
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
