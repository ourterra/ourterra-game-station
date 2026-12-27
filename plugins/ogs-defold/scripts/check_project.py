#!/usr/bin/env python3
"""Check a Defold project.

Static checks always run: settings in game.project, references between resource files,
require() targets and, with luajit or luac, Lua syntax. With Defold's command line builder
(bob.jar) and a suitable Java, the project is also built for this computer.

Exit codes: 0 no errors, 1 errors found, 2 not a Defold project.
"""
import argparse
import configparser
import fnmatch
import json
import os
import platform
import re
import shutil
import subprocess
import sys

SKIP_DIRS = {".git", ".internal", ".claude", "build", "bundle", "node_modules"}
LUA_TYPES = {".lua", ".script", ".gui_script", ".render_script"}
RESOURCE_TYPES = {".collection", ".go", ".factory", ".collectionfactory", ".collectionproxy", ".sprite",
                  ".atlas", ".tilesource", ".tilemap", ".gui", ".label", ".particlefx", ".sound", ".model",
                  ".input_binding", ".render", ".material", ".buffer"}
# Quoted absolute project paths, also inside the escaped data strings of .collection files.
REFERENCE = re.compile(r'\\*"(/[^"\\\n]+\.[A-Za-z_][A-Za-z0-9_]*)\\*"')
REQUIRE = re.compile(r"""\brequire\s*\(?\s*["']([A-Za-z0-9_./-]+)["']""")


def read(path):
    with open(path, encoding="utf-8", errors="replace") as handle:
        return handle.read()


def files_with(root, extensions):
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
        for name in sorted(files):
            if os.path.splitext(name)[1] in extensions:
                yield os.path.join(folder, name)


def relative(root, path):
    return os.path.relpath(path, root).replace(os.sep, "/")


def project_settings(root):
    parser = configparser.ConfigParser(interpolation=None, strict=False, comment_prefixes=("#", ";"))
    try:
        parser.read_string(read(os.path.join(root, "game.project")))
    except configparser.Error as error:
        return None, str(error).splitlines()[0]
    return parser, None


def resource_path(root, reference):
    return os.path.join(root, *reference.lstrip("/").split("/"))


def check_settings(root, settings, errors, warnings):
    main = settings.get("bootstrap", "main_collection", fallback="").strip()
    if not main:
        errors.append("game.project: [bootstrap] main_collection is not set")
    elif not main.startswith("/builtins/"):
        source = main[:-1] if main.endswith("c") else main
        if not os.path.isfile(resource_path(root, source)):
            errors.append(f"game.project: main_collection {source} does not exist")
    binding = settings.get("input", "game_binding", fallback="").strip()
    if binding and not binding.startswith("/builtins/"):
        source = binding[:-1] if binding.endswith("c") else binding
        if not os.path.isfile(resource_path(root, source)):
            errors.append(f"game.project: input binding {source} does not exist")


def check_references(root, errors, warnings, has_dependencies):
    missing = errors if not has_dependencies else warnings
    for path in files_with(root, RESOURCE_TYPES):
        for target in sorted(set(REFERENCE.findall(read(path)))):
            if target.startswith("/builtins/") or os.path.isfile(resource_path(root, target)):
                continue
            missing.append(f"{relative(root, path)}: missing file {target}"
                           + (" (or it comes from a library dependency)" if has_dependencies else ""))
    for path in files_with(root, LUA_TYPES):
        for module in sorted(set(REQUIRE.findall(read(path)))):
            if module.startswith("builtins.") or module in ("socket", "bit") or module.startswith("socket."):
                continue
            candidate = os.path.join(root, *module.split(".")) + ".lua"
            if not os.path.isfile(candidate):
                missing.append(f"{relative(root, path)}: require(\"{module}\") has no file "
                               f"{relative(root, candidate)}")


def check_syntax(root, errors, not_checked):
    luajit, luac = shutil.which("luajit"), shutil.which("luac5.1") or shutil.which("luac")
    if not luajit and not luac:
        not_checked.append("Lua syntax: luajit or luac is not installed (the build step checks it too)")
        return
    for path in files_with(root, LUA_TYPES):
        command = [luajit, "-bl", path] if luajit else [luac, "-p", path]
        result = subprocess.run(command, capture_output=True, text=True, timeout=60, errors="replace")
        if result.returncode != 0:
            message = (result.stderr.strip().splitlines() or ["syntax error"])[0]
            errors.append(message.replace(root + os.sep, "").replace("luajit: ", "").replace("luac: ", ""))


def check_signing_files(root, warnings):
    ignore = os.path.join(root, ".gitignore")
    patterns = [line.strip().rstrip("/") for line in read(ignore).splitlines()] if os.path.isfile(ignore) else []
    for folder in ("build", ".internal"):
        if folder not in patterns:
            warnings.append(f".gitignore does not exclude {folder}/")
    for name in sorted(os.listdir(root)):
        if re.search(r"\.(keystore|jks|p12|p8|mobileprovision)(\.pass\.txt)?$|\.pass\.txt$", name):
            if not any(fnmatch.fnmatch(name, p.lstrip("/")) for p in patterns if p and not p.startswith("#")):
                warnings.append(f"{name} is signing material: add it to .gitignore and never commit it")


def java_version(java):
    try:
        result = subprocess.run([java, "-version"], capture_output=True, text=True, timeout=60, errors="replace")
    except (OSError, subprocess.TimeoutExpired):
        return None
    match = re.search(r'version "(\d+)', result.stderr + result.stdout)
    return int(match.group(1)) if match else None


def find_java(explicit=None):
    candidates = [explicit]
    if os.environ.get("JAVA_HOME"):
        candidates.append(os.path.join(os.environ["JAVA_HOME"], "bin", "java"))
    candidates.append(shutil.which("java"))
    return next((c for c in candidates if c and (os.path.isfile(c) or shutil.which(c))), None)


def host_platform():
    system, machine = platform.system(), platform.machine().lower()
    arm = machine in ("arm64", "aarch64")
    if system == "Darwin":
        return "arm64-macos" if arm else "x86_64-macos"
    if system == "Windows":
        return "x86_64-win32"
    return "arm64-linux" if arm else "x86_64-linux"


def build(root, bob, java, timeout):
    """Return (errors, note, reason it could not run). Builds into build/ogs-check."""
    version = java_version(java) if java else None
    if version is None:
        return [], None, "build: Java is not installed"
    output = os.path.join("build", "ogs-check")
    command = [java, "-jar", bob, "--root", root, "--output", output,
               "--platform", host_platform(), "build"]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=timeout, errors="replace",
                                cwd=root)
    except subprocess.TimeoutExpired:
        return [], None, f"build: bob did not finish within {timeout} s"
    finally:
        shutil.rmtree(os.path.join(root, output), ignore_errors=True)
    text = result.stdout + result.stderr
    if "UnsupportedClassVersionError" in text:
        return [], None, f"build: this bob.jar needs a newer Java than {version} (Defold 1.14 needs Java 25)"
    if result.returncode == 0:
        return [], f"built for {host_platform()} with bob", None
    lines = [line.strip() for line in text.splitlines() if line.startswith("ERROR")]
    if not lines:
        lines = [line.split("SEVERE", 1)[1].strip() for line in text.splitlines() if "SEVERE" in line][:2]
    cleaned = [re.sub(r"'com\.dynamo\.bob\.CompileExceptionError: ", "'", line)[:300] for line in lines]
    return [f"build failed: {line}" for line in dict.fromkeys(cleaned)][:20] or ["build failed"], None, None


def check(root, bob=None, java=None, timeout=900):
    errors, warnings, not_checked, info = [], [], [], []
    settings, problem = project_settings(root)
    if settings is None:
        errors.append(f"game.project could not be read: {problem}")
    else:
        dependencies = any(key.startswith("dependencies") for key in
                           (settings.options("project") if settings.has_section("project") else []))
        check_settings(root, settings, errors, warnings)
        check_references(root, errors, warnings, dependencies)
    check_syntax(root, errors, not_checked)
    check_signing_files(root, warnings)
    bob = bob or os.environ.get("BOB_JAR")
    if not bob:
        not_checked.append("build: set BOB_JAR to bob.jar from github.com/defold/defold/releases")
    elif not os.path.isfile(bob):
        not_checked.append(f"build: {bob} does not exist")
    else:
        build_errors, note, why = build(root, os.path.abspath(bob), find_java(java), timeout)
        errors += build_errors
        info += [note] if note else []
        not_checked += [why] if why else []
    return {"errors": errors, "warnings": warnings, "not_checked": not_checked, "info": info}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--target", default=".", help="folder with game.project")
    parser.add_argument("--bob", help="path to bob.jar (or BOB_JAR)")
    parser.add_argument("--java", help="Java to run bob with (or JAVA_HOME)")
    parser.add_argument("--timeout", type=int, default=900)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    root = os.path.abspath(args.target)
    if not os.path.isfile(os.path.join(root, "game.project")):
        print(f"ERROR: no game.project in {root}")
        return 2
    report = check(root, args.bob, args.java, args.timeout)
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
