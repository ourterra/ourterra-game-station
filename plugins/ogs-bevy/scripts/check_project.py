#!/usr/bin/env python3
"""Check a Bevy project: settings in Cargo.toml, then `cargo check` on all targets.

The first run downloads and compiles the whole engine and can take many minutes.

Exit codes: 0 no errors, 1 errors found, 2 not a Bevy project.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys

LINUX_PACKAGES = ("sudo apt-get install g++ pkg-config libx11-dev libasound2-dev libudev-dev "
                  "libxkbcommon-x11-0 libwayland-dev libxkbcommon-dev")


def read(path):
    with open(path, encoding="utf-8", errors="replace") as handle:
        return handle.read()


def section(text, name):
    """Body of the TOML table [name], or an empty string."""
    match = re.search(r"^\[" + re.escape(name) + r"\]\s*\n(.*?)(?=^\[|\Z)", text, re.M | re.S)
    return match.group(1) if match else ""


def bevy_dependency(text):
    """The text that declares the bevy dependency, or None."""
    for table in ("dependencies", "workspace.dependencies"):
        line = re.search(r"^bevy\s*=.*?(?=^[\w\"-]+\s*=|\Z)", section(text, table), re.M | re.S)
        if line:
            return line.group(0)
        dotted = re.search(r"^bevy\.\w.*$", section(text, table), re.M)
        if dotted:
            return dotted.group(0)
    return section(text, "dependencies.bevy") or None


def version_tuple(text):
    return tuple(int(part) for part in text.split("."))


def rustc_version():
    rustc = os.environ.get("RUSTC") or shutil.which("rustc")
    if not rustc:
        return None
    try:
        out = subprocess.run([rustc, "--version"], capture_output=True, text=True, timeout=120,
                             errors="replace").stdout
    except (OSError, subprocess.TimeoutExpired):
        return None
    match = re.search(r"rustc (\d+\.\d+\.\d+)", out)
    return match.group(1) if match else None


def check_manifest(text, errors, warnings):
    dependency = bevy_dependency(text) or ""
    if re.search(r"[\"']dynamic_linking[\"']", dependency):
        warnings.append("Cargo.toml enables dynamic_linking for bevy: keep it out of the manifest and pass "
                        "--features bevy/dynamic_linking during development, or release builds will not start "
                        "on other computers")
    fast_dependencies = re.search(r"opt-level\s*=\s*[23s]", section(text, 'profile.dev.package."*"'))
    fast_game = re.search(r"opt-level\s*=\s*[123]", section(text, "profile.dev"))
    if not (fast_dependencies and fast_game):
        warnings.append('Cargo.toml: set opt-level = 1 in [profile.dev] and opt-level = 3 in '
                        '[profile.dev.package."*"], unoptimized Bevy debug builds are very slow')
    needed = re.search(r"^rust-version\s*=\s*\"([\d.]+)\"", section(text, "package"), re.M)
    return needed.group(1) if needed else None


def explain_failure(output):
    """Return (errors, not_checked) from the output of a failed cargo command."""
    library = re.search(r"system library `([^`]+)`", output)
    if library:
        return [], [f"build: the system library {library.group(1)} is missing. On Ubuntu: {LINUX_PACKAGES}"]
    if re.search(r"linker `?link\.exe`? not found", output):
        return [], ["build: no MSVC linker. Install the Visual Studio Build Tools with the "
                    "\"Desktop development with C++\" workload"]
    if re.search(r"xcrun: error|invalid active developer path", output):
        return [], ["build: Apple command line tools are missing. Run: xcode-select --install"]
    if re.search(r"can't find crate for `(core|std)`", output):
        return [], ["build: the compile target is not installed. Run: rustup target add wasm32-unknown-unknown"]
    if re.search(r"failed to (download|fetch|get)|Unable to update registry|network failure", output, re.I):
        return [], ["build: crates could not be downloaded (network)"]
    lines = [line.strip() for line in output.splitlines() if re.match(r"(.+:\d+:\d+: )?error(\[E\d+\])?:", line)]
    lines = [line for line in lines if not re.match(r"error: (could not compile|aborting)", line)] or lines
    if not lines:
        lines = output.strip().splitlines()[-5:]
    return [line[:300] for line in dict.fromkeys(lines)][:20], []


def cargo(command, root, timeout):
    """Return (errors, not_checked, output)."""
    try:
        result = subprocess.run(command, cwd=root, capture_output=True, text=True, timeout=timeout,
                                errors="replace")
    except subprocess.TimeoutExpired:
        return [], [f"build: cargo did not finish within {timeout} s (the first build is slow: raise --timeout)"], ""
    except OSError as error:
        return [], [f"build: cargo did not start: {error}"], ""
    output = result.stdout + result.stderr
    if result.returncode == 0:
        return [], [], output
    errors, not_checked = explain_failure(output)
    return errors, not_checked, output


def check(root, run_tests=False, web=False, compile_code=True, timeout=1800):
    errors, warnings, not_checked, info = [], [], [], []
    needed = check_manifest(read(os.path.join(root, "Cargo.toml")), errors, warnings)
    binary = shutil.which("cargo")
    installed = rustc_version()
    if installed:
        info.append(f"rustc {installed}")
    if not compile_code:
        not_checked.append("build: skipped with --no-build")
    elif not binary:
        not_checked.append("build: Rust is not installed (https://rustup.rs)")
    elif needed and installed and version_tuple(installed) < version_tuple(needed):
        not_checked.append(f"build: the project needs rustc {needed} or newer, installed {installed}. "
                           "Run: rustup update stable")
    else:
        commands = [("cargo check", [binary, "check", "--all-targets", "--message-format=short"])]
        if run_tests:
            commands.append(("cargo test", [binary, "test", "--message-format=short"]))
        if web:
            commands.append(("cargo check for wasm32", [binary, "check", "--target", "wasm32-unknown-unknown",
                                                        "--message-format=short"]))
        for name, command in commands:
            found, skipped, output = cargo(command, root, timeout)
            errors += found
            not_checked += skipped
            if found or skipped:
                break
            passed = sum(int(n) for n in re.findall(r"test result: ok\. (\d+) passed", output))
            count = len(re.findall(r"^\S+:\d+:\d+: warning", output, re.M))
            info.append(f"{name}: passed" + (f", {passed} test(s)" if name == "cargo test" else "")
                        + (f", {count} compiler warning(s)" if count else ""))
    if not run_tests:
        not_checked.append("tests: add --test to run cargo test")
    return {"errors": errors, "warnings": warnings, "not_checked": not_checked, "info": info}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--target", default=".", help="folder with Cargo.toml")
    parser.add_argument("--test", action="store_true", help="also run cargo test")
    parser.add_argument("--web", action="store_true", help="also check the wasm32 web target")
    parser.add_argument("--no-build", action="store_true", help="manifest checks only")
    parser.add_argument("--timeout", type=int, default=1800)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    root = os.path.abspath(args.target)
    manifest = os.path.join(root, "Cargo.toml")
    if not os.path.isfile(manifest) or bevy_dependency(read(manifest)) is None:
        print(f"ERROR: no Cargo.toml with a bevy dependency in {root}")
        return 2
    report = check(root, args.test, args.web, not args.no_build, args.timeout)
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
