#!/usr/bin/env python3
"""Check a pygame or pygame-ce project.

Static checks always run. When pygame can be imported by the chosen Python, the game is
also started with a dummy video and audio driver and must survive a few seconds, and the
tests in tests/ are run.

Exit codes: 0 no errors, 1 errors found, 2 not a pygame project.
"""
import argparse
import ast
import configparser
import json
import os
import re
import subprocess
import sys
import tempfile

SKIP_DIRS = {".git", ".claude", ".venv", "venv", "env", "__pycache__", "build", "dist", "node_modules"}
IMPORT = re.compile(r"^\s*(?:import\s+pygame\b|from\s+pygame\b)", re.M)


def read(path):
    with open(path, encoding="utf-8", errors="replace") as handle:
        return handle.read()


def python_files(root):
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
        for name in sorted(files):
            if name.endswith(".py"):
                yield os.path.join(folder, name)


def relative(root, path):
    return os.path.relpath(path, root).replace(os.sep, "/")


def declared_packages(root):
    """Lower-case names from requirements*.txt and pyproject.toml dependency lists."""
    names = set()
    for name in sorted(os.listdir(root)):
        if re.fullmatch(r"requirements[\w.-]*\.txt", name):
            for line in read(os.path.join(root, name)).splitlines():
                match = re.match(r"\s*([A-Za-z0-9_.-]+)", line.split("#")[0])
                if match:
                    names.add(match.group(1).lower().replace("_", "-"))
    pyproject = os.path.join(root, "pyproject.toml")
    if os.path.isfile(pyproject):
        for match in re.finditer(r"[\"']\s*(pygame(?:-ce)?)\b", read(pyproject), re.I):
            names.add(match.group(1).lower())
    return names


def project_python(root):
    """The project's virtual environment if there is one, else the Python running this script."""
    for candidate in (".venv/bin/python", "venv/bin/python", ".venv/Scripts/python.exe", "venv/Scripts/python.exe"):
        path = os.path.join(root, *candidate.split("/"))
        if os.path.isfile(path):
            return path
    return sys.executable


def installed(python):
    """Versions of pygame and pygame-ce as the chosen Python sees them."""
    code = ("import json, importlib.metadata as m\n"
            "out = {}\n"
            "for name in ('pygame', 'pygame-ce'):\n"
            "    try:\n"
            "        out[name] = m.version(name)\n"
            "    except m.PackageNotFoundError:\n"
            "        pass\n"
            "print(json.dumps(out))\n")
    try:
        result = subprocess.run([python, "-c", code], capture_output=True, text=True, timeout=60, errors="replace")
        return json.loads(result.stdout or "{}")
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return None


def python_version(python):
    """(major, minor) of the chosen Python, or None."""
    try:
        result = subprocess.run([python, "-c", "import sys; print(*sys.version_info[:2])"],
                                capture_output=True, text=True, timeout=60)
        major, minor = result.stdout.split()
        return int(major), int(minor)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return None


def web_ignored_dirs(root):
    """ignoreDirs from pygbag.ini, read the way pygbag reads it."""
    path = os.path.join(root, "pygbag.ini")
    if not os.path.isfile(path):
        return []
    parser = configparser.ConfigParser(inline_comment_prefixes=";")
    try:
        parser.read_string(read(path))
        return [str(v).rstrip("/") for v in ast.literal_eval(parser.get("DEPENDENCIES", "ignoredirs", fallback="[]"))]
    except (configparser.Error, ValueError, SyntaxError, TypeError):
        return []


def check_web_files(root, warnings):
    if os.path.isdir(os.path.join(root, ".venv")) and "/.venv" not in web_ignored_dirs(root):
        warnings.append('web build: pygbag would pack .venv into the game. Add "/.venv" to ignoreDirs '
                        "in pygbag.ini")
    unsuitable = []
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
        unsuitable += [relative(root, os.path.join(folder, n)) for n in sorted(files)
                       if n.lower().endswith((".wav", ".mp3", ".bmp", ".xm"))]
    if unsuitable:
        warnings.append(f"web build: {len(unsuitable)} file(s) are WAV, MP3, BMP or XM (first: {unsuitable[0]}); "
                        "pygbag expects OGG audio and PNG images")


def check_web(root, entry, errors, warnings):
    check_web_files(root, warnings)
    path = os.path.join(root, entry)
    if entry != "main.py":
        errors.append("web builds with pygbag need the entry point to be main.py in the project folder")
    if not os.path.isfile(path):
        errors.append(f"web build: {entry} does not exist")
        return
    text = read(path)
    if "asyncio.run(" not in text or not re.search(r"await\s+asyncio\.sleep\(\s*0\s*\)", text):
        errors.append(f"web build: {entry} needs an async main loop with `await asyncio.sleep(0)` each frame "
                      "and `asyncio.run(main())`; without it the browser tab freezes")
    for source in python_files(root):
        if relative(root, source).startswith("tests/"):
            continue
        if re.search(r"^\s*(?:import\s+threading|from\s+threading\s+import|import\s+multiprocessing)",
                     read(source), re.M):
            warnings.append(f"web build: {relative(root, source)} uses threads or processes, "
                            "which do not work in the browser")


def run_game(python, root, entry, seconds):
    """Return (error or None, note). Dummy drivers: nothing is drawn on a screen."""
    env = dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", PYTHONDONTWRITEBYTECODE="1")
    with tempfile.TemporaryFile() as output:
        try:
            process = subprocess.Popen([python, entry], cwd=root, env=env, stdout=output,
                                       stderr=subprocess.STDOUT)
        except OSError as error:
            return f"the game did not start: {error}", None
        try:
            code = process.wait(timeout=seconds)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
            return None, f"{entry} ran {seconds} s without an error (dummy display; looks not checked)"
        output.seek(0)
        tail = output.read().decode("utf-8", "replace").strip().splitlines()[-6:]
    if code != 0:
        return f"{entry} stopped with exit code {code}: " + " | ".join(tail), None
    return None, f"{entry} ran and exited cleanly"


def run_tests(python, root, timeout):
    folder = os.path.join(root, "tests")
    if not os.path.isdir(folder) or not any(n.startswith("test") and n.endswith(".py") for n in os.listdir(folder)):
        return None, "no tests/test_*.py files"
    env = dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", PYTHONDONTWRITEBYTECODE="1")
    try:
        result = subprocess.run([python, "-m", "unittest", "discover", "-s", "tests"], cwd=root, env=env,
                                capture_output=True, text=True, timeout=timeout, errors="replace")
    except subprocess.TimeoutExpired:
        return f"tests did not finish within {timeout} s", None
    lines = (result.stderr or result.stdout).strip().splitlines()
    if result.returncode != 0:
        return "tests failed: " + " | ".join(lines[-8:]), None
    ran = next((line for line in lines if line.startswith("Ran ")), "tests passed")
    return None, ran


def check(root, python=None, entry="main.py", target="desktop", seconds=5, timeout=300, use_run=True):
    errors, warnings, not_checked, info = [], [], [], []
    python = python or project_python(root)
    for path in python_files(root):
        try:
            compile(read(path), path, "exec")
        except (SyntaxError, ValueError) as error:
            line = getattr(error, "lineno", None)
            errors.append(f"{relative(root, path)}{f':{line}' if line else ''}: {getattr(error, 'msg', error)}")

    declared = declared_packages(root)
    if {"pygame", "pygame-ce"} <= declared:
        errors.append("requirements list both pygame and pygame-ce; they install the same `pygame` module "
                      "and overwrite each other. Keep one.")
    if not declared & {"pygame", "pygame-ce"}:
        warnings.append("pygame is not listed in requirements.txt or pyproject.toml")

    if target == "web":
        check_web(root, entry, errors, warnings)

    found = installed(python) if use_run else None
    if found and len(found) == 2:
        errors.append("both pygame and pygame-ce are installed in this Python; uninstall both, then install one")
    if not use_run:
        not_checked.append("run and tests: skipped with --no-run")
    elif not found:
        note = "run and tests: pygame is not installed for this Python (pip install -r requirements.txt)"
        version = python_version(python)
        if version and version < (3, 11):
            note += f"; this is Python {version[0]}.{version[1]} and the starter's pygame-ce 2.5.9 needs 3.11 or newer"
        not_checked.append(note)
    elif not errors:
        info.append("installed: " + ", ".join(f"{k} {v}" for k, v in sorted(found.items())))
        if os.path.isfile(os.path.join(root, entry)):
            error, note = run_game(python, root, entry, seconds)
            errors += [error] if error else []
            info += [note] if note else []
        else:
            not_checked.append(f"run: no {entry} (pass --entry)")
        error, note = run_tests(python, root, timeout)
        errors += [error] if error else []
        if note:
            (not_checked if note.startswith("no tests") else info).append(note)
    else:
        not_checked.append("run and tests: fix the errors above first")
    return {"errors": errors, "warnings": warnings, "not_checked": not_checked, "info": info}


def is_project(root):
    return any(IMPORT.search(read(path)) for path in python_files(root))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--target", default=".", help="project folder")
    parser.add_argument("--platform", choices=["desktop", "web"], default="desktop")
    parser.add_argument("--entry", default="main.py")
    parser.add_argument("--python", help="Python to run the game with (default: .venv or venv if present)")
    parser.add_argument("--seconds", type=int, default=5, help="how long the game must survive")
    parser.add_argument("--no-run", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    root = os.path.abspath(args.target)
    if not os.path.isdir(root) or not is_project(root):
        print(f"ERROR: no Python file imports pygame in {root}")
        return 2
    report = check(root, args.python, args.entry, args.platform, args.seconds, use_run=not args.no_run)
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
