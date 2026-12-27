#!/usr/bin/env python3
"""Check an Ebitengine project.

Runs go vet and go test, builds the game for this computer, Windows, macOS, Linux and the
browser, then lets it play itself for a few seconds with the starter's -autoplay and
-frames flags (in a virtual display on Linux without a screen).

Exit codes: 0 no errors, 1 errors found, 2 not an Ebitengine project.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

MODULE = "github.com/hajimehoshi/ebiten/v2"
TARGETS = (("windows", "amd64"), ("darwin", "arm64"), ("linux", "amd64"), ("js", "wasm"))
SKIP_DIRS = {".git", ".claude", "dist", "build", "vendor", "node_modules"}


def find_go(explicit=None):
    if explicit:
        return explicit if os.path.isfile(explicit) else None
    candidates = [shutil.which("go"), "/usr/local/go/bin/go", "/opt/homebrew/bin/go",
                  r"C:\Program Files\Go\bin\go.exe"]
    return next((c for c in candidates if c and os.path.isfile(c)), None)


def ebitengine_version(root):
    """The required Ebitengine version from go.mod, or None."""
    try:
        with open(os.path.join(root, "go.mod"), encoding="utf-8", errors="replace") as handle:
            text = handle.read()
    except OSError:
        return None
    match = re.search(r"^\s*(?:require\s+)?" + re.escape(MODULE) + r"\s+(v\S+)", text, re.M)
    return match.group(1) if match else None


def go_files(root):
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
        for name in sorted(files):
            if name.endswith(".go"):
                yield os.path.join(folder, name)


def has_flags(root):
    """True if the program declares the -autoplay and -frames flags."""
    text = ""
    for path in go_files(root):
        with open(path, encoding="utf-8", errors="replace") as handle:
            text += handle.read()
    return bool(re.search(r'flag\.\w+\(\s*(?:&\w+,\s*)?"autoplay"', text)) and \
        bool(re.search(r'flag\.\w+\(\s*(?:&\w+,\s*)?"frames"', text))


def run(command, root, timeout, env=None):
    """Return (ok, last lines of output, full output)."""
    try:
        result = subprocess.run(command, cwd=root, capture_output=True, text=True, errors="replace",
                                timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        return False, f"timed out after {timeout} s", ""
    except OSError as error:
        return False, str(error), ""
    output = result.stdout + result.stderr
    lines = [line for line in output.splitlines()
             if line.strip() and not line.startswith(("go: downloading", "go: finding", "# "))]
    return result.returncode == 0, " | ".join(lines[-8:]), output


def screen_command():
    """Prefix that gives the game a display, or None if there is none."""
    if not sys.platform.startswith("linux") or os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"):
        return []
    xvfb = shutil.which("xvfb-run")
    return [xvfb, "-a", "-s", "-screen 0 1280x800x24"] if xvfb else None


def check(root, go=None, frames=600, timeout=900, screenshot=None):
    errors, warnings, not_checked, info = [], [], [], []
    report = {"errors": errors, "warnings": warnings, "not_checked": not_checked, "info": info}
    version = ebitengine_version(root)
    info.append(f"Ebitengine {version} in go.mod")
    binary = find_go(go)
    if not binary:
        not_checked.extend(["vet, tests, builds and run: Go is not installed (https://go.dev/dl/)"])
        return report
    if not os.path.isfile(os.path.join(root, "go.sum")):
        warnings.append("no go.sum yet: run go mod tidy once and commit go.sum")

    ok, tail, _ = run([binary, "vet", "./..."], root, timeout)
    if not ok:
        hint = " (run go mod tidy once)" if "missing go.sum entry" in tail else ""
        errors.append(f"go vet failed{hint}: {tail}")
        not_checked.append("tests, builds and run: fix the go vet errors first")
        return report
    info.append("go vet: clean")

    ok, tail, output = run([binary, "test", "./..."], root, timeout)
    passed = len(re.findall(r"^ok\s", output, re.M))
    if not ok:
        errors.append(f"go test failed: {tail}")
    elif passed:
        info.append(f"go test: {passed} package(s) pass")
    else:
        not_checked.append("tests: no _test.go files")

    built = []
    with tempfile.TemporaryDirectory() as folder:
        for system, arch in TARGETS:
            env = dict(os.environ, GOOS=system, GOARCH=arch, CGO_ENABLED="0")
            ok, tail, _ = run([binary, "build", "-o", os.path.join(folder, f"{system}-{arch}"), "."],
                              root, timeout, env)
            if ok:
                built.append(f"{system}/{arch}")
            else:
                errors.append(f"build for {system}/{arch} failed: {tail}")
        if built:
            info.append("builds: " + ", ".join(built))

        if not has_flags(root):
            not_checked.append("run: the program has no -autoplay and -frames flags (see the starter's main.go)")
            return report
        prefix = screen_command()
        if prefix is None:
            not_checked.append("run: no display and no xvfb-run")
            return report
        game = os.path.join(folder, "game.exe" if os.name == "nt" else "game")
        ok, tail, _ = run([binary, "build", "-o", game, "."], root, timeout)
        if not ok:
            errors.append(f"build failed: {tail}")
            return report
        command = prefix + [game, "-autoplay", "-frames", str(frames)]
        if screenshot:
            command += ["-screenshot", os.path.abspath(screenshot)]
        ok, tail, output = run(command, root, max(60, frames // 30 + 60))
        if "panic:" in output:
            errors.append(f"the game crashed: {tail}")
        elif not ok:
            errors.append(f"the self-playing run failed: {tail}")
        else:
            info.append(f"run: played {frames} frames without an error (looks not checked)")
            if screenshot and os.path.isfile(os.path.abspath(screenshot)):
                info.append(f"screenshot: {screenshot}")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--target", default=".", help="folder with go.mod")
    parser.add_argument("--go", help="path to the go command")
    parser.add_argument("--frames", type=int, default=600)
    parser.add_argument("--screenshot", help="write the last frame of the run to this PNG file")
    parser.add_argument("--timeout", type=int, default=900, help="seconds per Go command")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    root = os.path.abspath(args.target)
    if not ebitengine_version(root):
        print(f"ERROR: no go.mod with {MODULE} in {root}")
        return 2
    report = check(root, args.go, args.frames, args.timeout, args.screenshot)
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
