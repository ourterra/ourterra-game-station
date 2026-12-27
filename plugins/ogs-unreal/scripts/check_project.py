#!/usr/bin/env python3
"""Check an Unreal Engine project without opening the editor.

Finds generated folders in Git, binary assets outside Git LFS, LFS content that was never
downloaded, leftover redirectors, risky asset names and paths, and a C++ project whose
sources are missing. Read-only. Python 3.9+, standard library only.

Exit codes: 0 no errors, 1 errors found, 2 not an Unreal project.
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys

GENERATED = ("Binaries", "Intermediate", "Saved", "DerivedDataCache")
PREFIXES = re.compile(r"^(?:[A-Z]{1,4}|Wbp|Bp)_")
LFS_POINTER = b"version https://git-lfs.github.com/spec"
MAX_RELATIVE_PATH = 170


def read_bytes(path, limit=None):
    with open(path, "rb") as handle:
        return handle.read(limit) if limit else handle.read()


def assets(root):
    """Yield paths of .uasset and .umap files, relative to the project, sorted."""
    plugins = os.path.join(root, "Plugins")
    names = sorted(os.listdir(plugins)) if os.path.isdir(plugins) else []
    for top in ["Content", *(os.path.join("Plugins", name, "Content") for name in names)]:
        for folder, dirs, files in os.walk(os.path.join(root, top)):
            dirs.sort()
            # One File Per Actor files have generated names and belong to their level.
            dirs[:] = [d for d in dirs if d not in ("__ExternalActors__", "__ExternalObjects__", "Developers", "Collections")]
            for name in sorted(files):
                if name.lower().endswith((".uasset", ".umap")):
                    yield os.path.relpath(os.path.join(folder, name), root)


def check_descriptor(root, path, report):
    try:
        data = json.loads(read_bytes(path).decode("utf-8-sig"))
    except (ValueError, UnicodeDecodeError) as error:
        report["errors"].append(f"{os.path.basename(path)} is not valid JSON: {error}")
        return
    report["engine"] = data.get("EngineAssociation") or None
    for module in data.get("Modules", []):
        name = module.get("Name", "")
        if name and not glob.glob(os.path.join(glob.escape(root), "Source", "**", f"{glob.escape(name)}.Build.cs"),
                                  recursive=True):
            report["errors"].append(f"module {name} has no Source/**/{name}.Build.cs")
    enabled = [p.get("Name") for p in data.get("Plugins", []) if p.get("Enabled")]
    if "ModelContextProtocol" in enabled:
        report["notes"].append(
            "Unreal MCP is enabled: the server has no authentication, keep it on this machine only")


def check_assets(root, report):
    unprefixed, spaced, long_paths, redirectors = [], [], [], []
    for path in assets(root):
        full = os.path.join(root, path)
        posix = path.replace(os.sep, "/")
        name = os.path.splitext(os.path.basename(path))[0]
        head = read_bytes(full, 8192)
        if head.startswith(LFS_POINTER):
            report["errors"].append(f"{posix} is an LFS pointer: run `git lfs pull`")
            continue
        if os.path.getsize(full) <= 8192 and b"ObjectRedirector" in head:
            redirectors.append(posix)
            continue
        if path.lower().endswith(".uasset") and not PREFIXES.match(name):
            unprefixed.append(posix)
        if " " in posix or not posix.isascii():
            spaced.append(posix)
        if len(posix) > MAX_RELATIVE_PATH:
            long_paths.append(posix)
    for items, message in ((redirectors, "redirector(s) left after moves: use Fix Up Redirectors"),
                           (unprefixed, "asset(s) without a type prefix such as BP_, M_, SM_, T_"),
                           (spaced, "asset path(s) with spaces or non-ASCII characters"),
                           (long_paths, f"asset path(s) over {MAX_RELATIVE_PATH} characters: cooking on Windows may fail")):
        if items:
            examples = ", ".join(items[:3])
            report["warnings"].append(f"{len(items)} {message}, for example {examples}")


def git(root, *args):
    if not shutil.which("git"):
        return None
    result = subprocess.run(["git", "-C", root, *args], capture_output=True, text=True, errors="replace")
    return result if result.returncode in (0, 1) else None


def check_git(root, report):
    inside = git(root, "rev-parse", "--is-inside-work-tree")
    if inside is None or inside.returncode != 0:
        report["notes"].append("not a Git repository: Git checks skipped")
        return
    tracked = git(root, "ls-files", "--", *GENERATED)
    if tracked and tracked.stdout.strip():
        lines = tracked.stdout.splitlines()
        report["errors"].append(f"{len(lines)} generated file(s) are tracked by Git, for example {lines[0]}")
    for folder in GENERATED:
        ignored = git(root, "check-ignore", "-q", f"{folder}/probe")
        if ignored is not None and ignored.returncode == 1:
            report["warnings"].append(f".gitignore does not ignore {folder}/")
    for extension in ("uasset", "umap"):
        attribute = git(root, "check-attr", "filter", "--", f"Content/probe.{extension}")
        if attribute and not attribute.stdout.strip().endswith(": lfs"):
            report["warnings"].append(f".gitattributes does not send *.{extension} to Git LFS")


def check(root, descriptor):
    report = {"errors": [], "warnings": [], "notes": [], "engine": None}
    check_descriptor(root, descriptor, report)
    check_assets(root, report)
    check_git(root, report)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("project", nargs="?", default=".")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    root = os.path.abspath(args.project)
    descriptors = sorted(glob.glob(os.path.join(glob.escape(root), "*.uproject")))
    if not descriptors:
        print(f"Not an Unreal project (no .uproject): {root}", file=sys.stderr)
        return 2
    report = check(root, descriptors[0])
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Unreal {report['engine'] or 'version unknown'}: {os.path.basename(descriptors[0])}")
        for kind in ("errors", "warnings", "notes"):
            for message in report[kind]:
                print(f"  {kind[:-1].upper():7} {message}")
        print(f"{len(report['errors'])} error(s), {len(report['warnings'])} warning(s)")
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # Windows pipes default to a legacy code page
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
