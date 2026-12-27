#!/usr/bin/env python3
"""Check a LÖVE project.

With LÖVE installed: every Lua file is compiled by LÖVE's own LuaJIT, then a copy of the
game runs for a few seconds and the first error is reported. Without LÖVE, syntax is
checked with luajit or luac when available.

Exit codes: 0 no errors, 1 errors found, 2 not a LÖVE project.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SKIP_DIRS = {".git", ".claude", "build", "dist", "node_modules"}


def read(path):
    with open(path, encoding="utf-8", errors="replace") as handle:
        return handle.read()


def lua_files(root):
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
        for name in sorted(files):
            if name.endswith(".lua"):
                yield os.path.join(folder, name)


def relative(root, path):
    return os.path.relpath(path, root).replace(os.sep, "/")


def find_love(explicit=None):
    candidates = [explicit, os.environ.get("LOVE_BIN"),
                  shutil.which("lovec"), shutil.which("love"),
                  "/Applications/love.app/Contents/MacOS/love",
                  os.path.expanduser("~/Applications/love.app/Contents/MacOS/love"),
                  r"C:\Program Files\LOVE\lovec.exe", r"C:\Program Files\LOVE\love.exe"]
    return next((c for c in candidates if c and os.path.isfile(c)), None)


def love_version(binary):
    try:
        out = subprocess.run([binary, "--version"], capture_output=True, text=True, timeout=30,
                             errors="replace").stdout
    except (OSError, subprocess.TimeoutExpired):
        return None
    match = re.search(r"LOVE (\d+\.\d+)", out)
    return match.group(1) if match else None


def check_conf(root, version, warnings):
    path = os.path.join(root, "conf.lua")
    if not os.path.isfile(path):
        warnings.append("no conf.lua: add one with t.version, t.identity and the window size")
        return
    match = re.search(r"\bt\.version\s*=\s*[\"'](\d+\.\d+)", read(path))
    if not match:
        warnings.append("conf.lua does not set t.version")
    elif version and match.group(1) != version:
        warnings.append(f"conf.lua targets LÖVE {match.group(1)} but the installed version is {version}")


def syntax_with_love(binary, root, files, timeout):
    """Return (errors, reason it could not run)."""
    with tempfile.TemporaryDirectory() as folder:
        listing = os.path.join(folder, "files.txt")
        with open(listing, "w", encoding="utf-8") as handle:
            handle.write("".join(path + "\n" for path in files))
        try:
            result = subprocess.run([binary, os.path.join(HERE, "syntax_check"), listing], capture_output=True,
                                    text=True, timeout=timeout, errors="replace")
        except (OSError, subprocess.TimeoutExpired) as error:
            return [], f"LÖVE did not run the syntax check: {error}"
    if "CGS_SYNTAX_DONE:" not in result.stdout:
        return [], "LÖVE did not run the syntax check: " + (result.stderr or result.stdout).strip()[-300:]
    errors = [line[len("CGS_SYNTAX:"):] for line in result.stdout.splitlines() if line.startswith("CGS_SYNTAX:")]
    return [e.replace(root + os.sep, "") for e in errors], None


def syntax_without_love(root, files, timeout):
    luajit, luac = shutil.which("luajit"), shutil.which("luac5.1") or shutil.which("luac")
    if not luajit and not luac:
        return [], "syntax: neither LÖVE, luajit nor luac is installed"
    errors = []
    for path in files:
        command = [luajit, "-bl", path] if luajit else [luac, "-p", path]
        result = subprocess.run(command, capture_output=True, text=True, timeout=timeout, errors="replace")
        if result.returncode != 0:
            message = (result.stderr.strip().splitlines() or ["syntax error"])[0]
            errors.append(message.replace(root + os.sep, "").split(": ", 1)[-1] if message.startswith(("luajit", "luac"))
                          else message.replace(root + os.sep, ""))
    return errors, None


NO_OPENGL = "run: this computer has no OpenGL 2.1 (a virtual machine, or no graphics driver)"


def lacks_opengl(*outputs):
    """True if LOVE said it cannot create its window. After a timeout the output may still be bytes."""
    return any("support OpenGL 2.1" in (part.decode("utf-8", "replace") if isinstance(part, bytes) else part or "")
               for part in outputs)


def run_game(binary, root, frames, timeout):
    """Return (errors, note, reason it could not run)."""
    command = [binary]
    if sys.platform.startswith("linux") and not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        xvfb = shutil.which("xvfb-run")
        if not xvfb:
            return [], None, "run: no display and no xvfb-run"
        command = [xvfb, "-a", "-s", "-screen 0 1280x800x24", binary]
    with tempfile.TemporaryDirectory() as folder:
        copy = os.path.join(folder, "game")
        shutil.copytree(root, copy, ignore=shutil.ignore_patterns(*SKIP_DIRS))
        os.replace(os.path.join(copy, "main.lua"), os.path.join(copy, "cgs_game_main.lua"))
        shutil.copy(os.path.join(HERE, "run_wrapper", "main.lua"), os.path.join(copy, "main.lua"))
        env = dict(os.environ, CGS_FRAMES=str(frames), SDL_AUDIODRIVER="dummy")
        try:
            result = subprocess.run(command + [copy], capture_output=True, text=True, timeout=timeout, env=env,
                                    errors="replace")
        except subprocess.TimeoutExpired as error:
            if lacks_opengl(error.stdout, error.stderr):
                return [], None, NO_OPENGL
            return [f"the game did not finish {frames} frames within {timeout} s (hang, or waiting for input)"], None, None
        except OSError as error:
            return [], None, f"run: LÖVE did not start: {error}"
    lines = result.stdout.splitlines()
    for index, line in enumerate(lines):
        if line.startswith("CGS_ERROR:"):
            detail = " | ".join(part.strip() for part in lines[index:index + 4])
            return [detail.replace("CGS_ERROR:", "runtime error: ")], None, None
    if any(line.startswith("CGS_RAN:") for line in lines):
        return [], f"the game ran {frames} frames without an error (looks not checked)", None
    if result.returncode == 0:
        return [], "the game quit on its own without an error", None
    if lacks_opengl(result.stdout, result.stderr):
        return [], None, NO_OPENGL
    tail = (result.stderr or result.stdout).strip().splitlines()[-4:]
    return [f"LÖVE stopped with exit code {result.returncode}: " + " | ".join(tail)], None, None


def run_tests(root, timeout):
    luajit = shutil.which("luajit")
    folder = os.path.join(root, "tests")
    tests = sorted(n for n in os.listdir(folder) if n.startswith("test") and n.endswith(".lua")) \
        if os.path.isdir(folder) else []
    if not tests:
        return [], None, "no tests/test_*.lua files"
    if not luajit:
        return [], None, "tests: luajit is not installed"
    errors = []
    for name in tests:
        result = subprocess.run([luajit, os.path.join("tests", name)], cwd=root, capture_output=True, text=True,
                                timeout=timeout, errors="replace")
        if result.returncode != 0:
            tail = (result.stderr or result.stdout).strip().splitlines()[-4:]
            errors.append(f"tests/{name} failed: " + " | ".join(tail))
    return errors, f"{len(tests)} test file(s) run", None


def check(root, love=None, frames=180, timeout=120, use_love=True):
    errors, warnings, not_checked, info = [], [], [], []
    files = list(lua_files(root))
    binary = find_love(love) if use_love else None
    version = love_version(binary) if binary else None
    if binary:
        info.append(f"LÖVE {version or '(version unknown)'}")
    check_conf(root, version, warnings)
    if binary:
        syntax_errors, reason = syntax_with_love(binary, root, files, timeout)
    else:
        syntax_errors, reason = syntax_without_love(root, files, timeout)
    errors += syntax_errors
    if reason:
        not_checked.append(reason)
    elif not syntax_errors:
        info.append(f"syntax: {len(files)} Lua file(s) compile")

    if not use_love:
        not_checked.append("run: skipped with --no-love")
    elif not binary:
        not_checked.append("run: LÖVE is not installed (https://love2d.org) or set LOVE_BIN")
    elif syntax_errors:
        not_checked.append("run: fix the syntax errors first")
    else:
        run_errors, note, why = run_game(binary, root, frames, timeout)
        errors += run_errors
        info += [note] if note else []
        not_checked += [why] if why else []

    test_errors, note, why = run_tests(root, timeout)
    errors += test_errors
    info += [note] if note else []
    not_checked += [why] if why else []
    return {"errors": errors, "warnings": warnings, "not_checked": not_checked, "info": info}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--target", default=".", help="folder with main.lua")
    parser.add_argument("--love", help="path to the LÖVE executable (lovec.exe on Windows)")
    parser.add_argument("--frames", type=int, default=180)
    parser.add_argument("--timeout", type=int, default=120)
    parser.add_argument("--no-love", action="store_true", help="static checks only")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    root = os.path.abspath(args.target)
    if not os.path.isfile(os.path.join(root, "main.lua")):
        print(f"ERROR: no main.lua in {root}")
        return 2
    report = check(root, args.love, args.frames, args.timeout, not args.no_love)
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
