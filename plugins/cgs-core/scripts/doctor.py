#!/usr/bin/env python3
"""Report installed game development tools for this project. Read-only."""
import argparse
import glob
import json
import os
import platform
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from cgs_project import clean, detect_engine  # noqa: E402


def version_of(command, *args):
    """Return the first output line of a version command, or None."""
    try:
        result = subprocess.run([command, *args], capture_output=True, text=True, timeout=30, errors="replace")
    except (OSError, subprocess.TimeoutExpired):
        return None
    output = (result.stdout or result.stderr).strip().splitlines()
    return clean(output[0], 100) if output and result.returncode == 0 else None


def first_existing(patterns):
    matches = []
    for pattern in patterns:
        matches += glob.glob(os.path.expanduser(pattern))
    return sorted(matches)


def godot_binaries():
    candidates = [os.environ.get("GODOT_BIN"), shutil.which("godot"), shutil.which("godot4")]
    candidates += first_existing(["/Applications/Godot*.app/Contents/MacOS/Godot",
                                  "~/Applications/Godot*.app/Contents/MacOS/Godot"])
    seen = []
    for candidate in candidates:
        if candidate and os.path.isfile(candidate) and candidate not in seen:
            seen.append(candidate)
    return seen


def unity_editors():
    found = first_existing(["/Applications/Unity/Hub/Editor/*",
                            "C:/Program Files/Unity/Hub/Editor/*",
                            "~/Unity/Hub/Editor/*"])
    if os.environ.get("UNITY_EDITOR"):
        found.insert(0, os.environ["UNITY_EDITOR"])
    return found


def unreal_engines():
    found = first_existing(["/Users/Shared/Epic Games/UE_*",
                            "C:/Program Files/Epic Games/UE_*",
                            "~/UnrealEngine*"])
    if os.environ.get("UE_ROOT"):
        found.insert(0, os.environ["UE_ROOT"])
    return found


def collect(target):
    engine = detect_engine(target)
    tools = {
        "git": version_of("git", "--version"),
        "git-lfs": version_of("git", "lfs", "version"),
        "node": version_of("node", "--version"),
        "npm": version_of("npm", "--version"),
        "ffmpeg": version_of("ffmpeg", "-version"),
        "blender": version_of("blender", "--version"),
        "cargo": version_of("cargo", "--version"),
        "rustc": version_of("rustc", "--version"),
        "java": version_of("java", "--version"),
        "go": version_of("go", "version") or version_of("/usr/local/go/bin/go", "version"),
        "rojo": version_of("rojo", "--version") or version_of(os.path.expanduser("~/.rokit/bin/rojo"), "--version"),
        "luajit": version_of("luajit", "-v"),
        "love": version_of("love", "--version") or version_of("/Applications/love.app/Contents/MacOS/love", "--version"),
        "pygame": version_of(sys.executable, "-c",
                             "import importlib.metadata as m; print(m.version('pygame-ce'))"),
        "gdtoolkit (gdparse)": version_of("gdparse", "--version"),
    }
    godot = [f"{path}: {version_of(path, '--version') or 'did not start'}" for path in godot_binaries()]
    return {
        "system": f"{platform.system()} {platform.release()} {platform.machine()}",
        "python": platform.python_version(),
        "project_engine": engine[2] if engine else None,
        "tools": tools,
        "godot": godot,
        "unity": unity_editors(),
        "unreal": unreal_engines(),
    }


def notes(report, target):
    result = []
    engine = detect_engine(target)
    if not engine:
        return result
    key, version, _ = engine
    if key == "godot":
        if not report["godot"]:
            result.append("No Godot binary found. Install it or set GODOT_BIN.")
        elif version and not any(f": {version}." in line for line in report["godot"]):
            result.append(f"The project targets Godot {version}; none of the found binaries reports that version.")
    if key == "unity" and version and not any(os.path.basename(p.rstrip("/")) == version for p in report["unity"]):
        result.append(f"Unity {version} from ProjectVersion.txt was not found in the Unity Hub folders.")
    if key == "unreal" and not report["unreal"]:
        result.append("No Unreal Engine installation found. Set UE_ROOT if it is in a custom folder.")
    tools = report["tools"]
    if key == "love" and not tools["love"]:
        result.append("LÖVE was not found. Install it from love2d.org or set LOVE_BIN for the checker.")
    if key == "bevy" and not tools["cargo"]:
        result.append("Rust is required for this Bevy project (https://rustup.rs).")
    if key == "defold" and not os.environ.get("BOB_JAR"):
        result.append("BOB_JAR is not set: command line builds need bob.jar and Java 25.")
    if key == "pygame" and not tools["pygame"]:
        result.append("pygame-ce is not installed for this Python; the project's virtual environment may have it.")
    if key == "roblox" and not tools["rojo"]:
        result.append("Rojo was not found. Install Rokit, then run `rokit install` in the project.")
    if key == "ebitengine" and not tools["go"]:
        result.append("Go 1.25 or newer is required for this Ebitengine project (https://go.dev/dl/).")
    if key == "web" and not report["tools"]["node"]:
        result.append("Node.js is required for this web project.")
    if key in ("unity", "unreal", "godot", "defold") and not report["tools"]["git-lfs"]:
        result.append("Git LFS is not installed; large binary assets will bloat the repository.")
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", default=".")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    report = collect(args.target)
    report["notes"] = notes(report, args.target)
    if args.json:
        print(json.dumps(report, indent=2))
        return 0
    print(f"System:  {report['system']}")
    print(f"Python:  {report['python']}")
    print(f"Project: {report['project_engine'] or 'no engine detected'}")
    print("Tools:")
    for name, value in report["tools"].items():
        print(f"  {name:20} {value or 'not found on PATH'}")
    for label in ("godot", "unity", "unreal"):
        entries = report[label]
        print(f"{label.capitalize()}: " + ("; ".join(entries) if entries else "not found in the usual places"))
    for note in report["notes"]:
        print(f"NOTE: {note}")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # Windows pipes default to a legacy code page
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
