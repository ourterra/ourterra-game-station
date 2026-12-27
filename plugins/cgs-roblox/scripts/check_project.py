#!/usr/bin/env python3
"""Check a Roblox game kept as a Rojo project.

With the tools of rokit.toml installed (`rokit install`): Rojo builds the place, luau-lsp
type-checks every script against the Roblox API, and Lune runs the tests in tests/.
The game itself is not run: that needs Roblox Studio (Windows or macOS).

Exit codes: 0 no errors, 1 errors found, 2 not a Rojo place project.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

SKIP_DIRS = {".git", ".claude", "build", "dist", "node_modules", "Packages", "ServerPackages", "DevPackages"}
DEFINITIONS = "globalTypes.d.luau"
DEFINITIONS_URL = ("https://raw.githubusercontent.com/JohnnyMorganz/luau-lsp/"
                   "1.71.0/scripts/globalTypes.None.d.luau")
STRICT_DEFAULT = re.compile(r'"languageMode"\s*:\s*"strict"')
FINDING = re.compile(r"^(?P<path>.+?)(?: \[[^\]]*\])?\((?P<line>\d+),(?P<col>\d+)\): (?P<kind>\w+): (?P<message>.*)$")


def read_project(path):
    """Return (data, error). Only place projects (a DataModel tree) are games."""
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
    except OSError:
        return None, f"no {os.path.basename(path)}"
    except ValueError as error:
        return None, f"{os.path.basename(path)} is not valid JSON: {error}"
    tree = data.get("tree") if isinstance(data, dict) else None
    if not isinstance(tree, dict) or tree.get("$className") != "DataModel":
        return None, f"{os.path.basename(path)} is not a place project (tree.$className is not DataModel)"
    return data, None


def mapped_paths(node):
    """Every $path in the project tree, as (path, optional)."""
    if not isinstance(node, dict):
        return
    for key, value in node.items():
        if key == "$path":
            if isinstance(value, dict):
                yield str(value.get("optional", "")), True
            else:
                yield str(value), False
        elif not key.startswith("$"):
            yield from mapped_paths(value)


def luau_files(root, top):
    for folder, dirs, files in os.walk(os.path.join(root, top)):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
        for name in sorted(files):
            if name.endswith((".luau", ".lua")) and name != DEFINITIONS:
                yield os.path.relpath(os.path.join(folder, name), root).replace(os.sep, "/")


def check_layout(root, project, errors, warnings):
    mapped = []
    for path, optional in mapped_paths(project["tree"]):
        clean = os.path.normpath(path).replace(os.sep, "/")
        mapped.append(clean)
        if not optional and not os.path.exists(os.path.join(root, clean)):
            errors.append(f"the project maps {clean}, which does not exist")
    for name in luau_files(root, "src"):
        if not any(name == path or name.startswith(path.rstrip("/") + "/") for path in mapped):
            warnings.append(f"{name} is not part of the game: no $path in the project covers it")


def lenient_scripts(root, names):
    """Scripts outside strict mode, where wrong API names are not reported."""
    try:
        with open(os.path.join(root, ".luaurc"), encoding="utf-8") as handle:
            strict_by_default = bool(STRICT_DEFAULT.search(handle.read()))
    except OSError:
        strict_by_default = False
    lenient = []
    for name in names:
        with open(os.path.join(root, name), encoding="utf-8", errors="replace") as handle:
            head = handle.read(2000)
        if re.search(r"^--!(?:nonstrict|nocheck)\b", head, re.M):
            lenient.append(name)
        elif not strict_by_default and not re.search(r"^--!strict\b", head, re.M):
            lenient.append(name)
    return lenient


def find_tool(name, explicit=None):
    if explicit:
        return explicit if os.path.isfile(explicit) else None
    exe = name + (".exe" if os.name == "nt" else "")
    candidates = [shutil.which(name), os.path.join(os.path.expanduser("~"), ".rokit", "bin", exe)]
    return next((c for c in candidates if c and os.path.isfile(c)), None)


def run(command, cwd, timeout):
    """Return (exit code or None, output)."""
    try:
        result = subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=timeout,
                                errors="replace")
    except subprocess.TimeoutExpired:
        return None, f"timed out after {timeout} s"
    except OSError as error:
        return None, str(error)
    return result.returncode, (result.stdout + result.stderr).strip()


def tail(text, lines=4):
    return " | ".join(line.strip() for line in text.splitlines()[-lines:])


def build(rojo, root, project_file, folder, timeout):
    place = os.path.join(folder, "place.rbxlx")
    code, output = run([rojo, "build", project_file, "--output", place], root, timeout)
    if code != 0 or not os.path.isfile(place):
        return [f"rojo build failed: {tail(output)}"], []
    return [], ["rojo built the place"]


def parse_findings(root, output):
    """Split analyzer output into errors (types, syntax) and warnings (lint)."""
    errors, warnings = [], []
    real = os.path.realpath(root)
    for line in output.splitlines():
        match = FINDING.match(line.strip())
        if not match:
            continue
        path = match["path"]
        if os.path.isabs(path):
            path = os.path.relpath(os.path.realpath(path), real)
        entry = f"{path.replace(os.sep, '/')}:{match['line']}: {match['kind']}: {match['message']}"
        (errors if match["kind"] in ("TypeError", "SyntaxError") else warnings).append(entry)
    return errors, warnings


def typecheck(lsp, rojo, root, project_file, definitions, folder, timeout):
    """Return (errors, warnings, info, reason it could not run)."""
    sourcemap = os.path.join(folder, "sourcemap.json")
    code, output = run([rojo, "sourcemap", "--absolute", project_file, "--output", sourcemap], root, timeout)
    if code != 0:
        return [], [], [], f"types: rojo sourcemap failed: {tail(output)}"
    targets = [name for name in ("src", "tests") if os.path.isdir(os.path.join(root, name))]
    if not targets:
        return [], [], [], "types: no src/ or tests/ folder"
    command = [lsp, "analyze", f"--sourcemap={sourcemap}", f"--definitions=@roblox={definitions}",
               f"--ignore={DEFINITIONS}", *targets]
    code, output = run(command, root, timeout)
    errors, warnings = parse_findings(root, output)
    if code != 0 and not errors and not warnings:
        return [], [], [], f"types: luau-lsp failed: {tail(output)}"
    count = sum(1 for top in targets for _ in luau_files(root, top))
    info = [] if errors else [f"types: {count} script(s) checked against the Roblox API"]
    return errors, warnings, info, None


def run_tests(lune, root, timeout):
    """Return (errors, info, reason it could not run)."""
    folder = os.path.join(root, "tests")
    tests = sorted(n for n in os.listdir(folder) if n.endswith((".luau", ".lua"))) if os.path.isdir(folder) else []
    if not tests:
        return [], [], "no tests in tests/"
    if not lune:
        return [], [], "tests: lune is not installed (rokit install)"
    errors = []
    for name in tests:
        code, output = run([lune, "run", "tests/" + os.path.splitext(name)[0]], root, timeout)
        if code != 0:
            errors.append(f"tests/{name} failed: {tail(output)}")
    return errors, [f"{len(tests)} test file(s) run"], None


def check(root, project_file="default.project.json", definitions=None, tools=None, timeout=300):
    errors, warnings, not_checked, info = [], [], [], []
    project, problem = read_project(os.path.join(root, project_file))
    if problem:
        return {"errors": [problem], "warnings": [], "not_checked": [], "info": []}
    check_layout(root, project, errors, warnings)
    lenient = lenient_scripts(root, list(luau_files(root, "src")))
    if lenient:
        shown = ", ".join(lenient[:3]) + (", ..." if len(lenient) > 3 else "")
        warnings.append(f"{len(lenient)} script(s) are not in strict mode, so wrong API names in them pass "
                        f"({shown}); set languageMode to strict in .luaurc")
    tools = tools or {}
    rojo, lsp, lune = (find_tool(name, tools.get(name)) for name in ("rojo", "luau-lsp", "lune"))
    definitions = os.path.abspath(definitions or os.path.join(root, DEFINITIONS))

    with tempfile.TemporaryDirectory() as folder:
        if not rojo:
            not_checked.append("build: rojo is not installed (rokit install)")
        else:
            build_errors, build_info = build(rojo, root, project_file, folder, timeout)
            errors += build_errors
            info += build_info

        if not lsp or not rojo:
            missing = "luau-lsp" if not lsp else "rojo"
            not_checked.append(f"types: {missing} is not installed (rokit install)")
        elif not os.path.isfile(definitions):
            not_checked.append(f"types: {os.path.basename(definitions)} is missing; download it once with: "
                               f"curl -L -o {DEFINITIONS} {DEFINITIONS_URL}")
        else:
            type_errors, lint, note, reason = typecheck(lsp, rojo, root, project_file, definitions, folder, timeout)
            errors += type_errors
            warnings += lint
            info += note
            not_checked += [reason] if reason else []

    test_errors, note, reason = run_tests(lune, root, timeout)
    errors += test_errors
    info += note
    not_checked += [reason] if reason else []
    not_checked.append("run: play it in Roblox Studio (Windows or macOS)")
    return {"errors": errors, "warnings": warnings, "not_checked": not_checked, "info": info}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--target", default=".", help="folder with default.project.json")
    parser.add_argument("--project", default="default.project.json", help="Rojo project file inside the folder")
    parser.add_argument("--definitions", help=f"Roblox type definitions (default: {DEFINITIONS} in the project)")
    parser.add_argument("--rojo", help="path to rojo")
    parser.add_argument("--luau-lsp", dest="luau_lsp", help="path to luau-lsp")
    parser.add_argument("--lune", help="path to lune")
    parser.add_argument("--timeout", type=int, default=300)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    root = os.path.abspath(args.target)
    problem = read_project(os.path.join(root, args.project))[1]
    if problem:
        print(f"ERROR: {problem} in {root}")
        return 2
    tools = {"rojo": args.rojo, "luau-lsp": args.luau_lsp, "lune": args.lune}
    report = check(root, args.project, args.definitions, tools, args.timeout)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for line in report["info"]:
            print(line)
        for kind, label in (("errors", "ERROR"), ("warnings", "WARNING"), ("not_checked", "NOT CHECKED")):
            for message in report[kind]:
                print(f"{label}: {message}")
        print(f"{len(report['errors'])} error(s), {len(report['warnings'])} warning(s), "
              f"{len(report['not_checked'])} check(s) not run")
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # Windows pipes default to a legacy code page
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
