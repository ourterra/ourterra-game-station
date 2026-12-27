#!/usr/bin/env python3
"""Check a Unity project without opening the editor.

Finds the problems that break a project for the next person who opens it: missing or
orphaned .meta files, duplicate GUIDs, editor-only code in runtime assemblies, generated
folders in Git, binary serialisation and large files outside Git LFS.
Read-only. Python 3.9+, standard library only.

Exit codes: 0 no errors, 1 errors found, 2 not a Unity project.
"""
import argparse
import fnmatch
import json
import os
import re
import shutil
import subprocess
import sys

GUID = re.compile(r"^guid:\s*([0-9a-f]{32})\s*$", re.M)
FOLDER_PLUGINS = (".bundle", ".framework", ".xcframework", ".androidlib", ".plugin")
GENERATED = ("Library", "Temp", "Obj", "Logs", "UserSettings", "Build", "Builds", "MemoryCaptures")
LARGE_BYTES = 10 * 1024 * 1024
UNITY_TYPES = re.compile(r"\bclass\s+(\w+)(?:\s*<[^>{]*>)?\s*:\s*(?:UnityEngine\.)?(?:MonoBehaviour|ScriptableObject)\b")


def ignored_by_unity(name):
    """Unity skips hidden files, names ending in ~, cvs folders and .tmp files."""
    return name.startswith(".") or name.endswith("~") or name.lower() == "cvs" or name.lower().endswith(".tmp")


def read(path, limit=None):
    with open(path, encoding="utf-8", errors="replace") as handle:
        return handle.read(limit) if limit else handle.read()


def relative(path, root):
    """Project-relative path with forward slashes, the way Unity writes asset paths."""
    return os.path.relpath(path, root).replace(os.sep, "/")


def asset_entries(root, top):
    """Yield (relative_path, is_dir) for everything under top that Unity imports."""
    for folder, dirs, files in os.walk(os.path.join(root, top)):
        dirs[:] = sorted(d for d in dirs if not ignored_by_unity(d))
        for name in dirs:
            yield relative(os.path.join(folder, name), root), True
        # A folder plugin is one asset: nothing inside it has its own .meta.
        dirs[:] = [d for d in dirs if not d.lower().endswith(FOLDER_PLUGINS)]
        for name in sorted(files):
            if not ignored_by_unity(name):
                yield relative(os.path.join(folder, name), root), False


def check_meta(root, report):
    guids = {}
    tops = ["Assets"]
    packages = os.path.join(root, "Packages")
    if os.path.isdir(packages):
        tops += [f"Packages/{d}" for d in sorted(os.listdir(packages))
                 if os.path.isdir(os.path.join(packages, d)) and not ignored_by_unity(d)]
    for top in tops:
        entries = list(asset_entries(root, top))
        names = {path for path, _ in entries}
        for path, is_dir in entries:
            if path.endswith(".meta") and not is_dir:
                target = path[:-5]
                if target not in names:
                    report["warnings"].append(f"orphan .meta (its asset is gone): {path}")
                    continue
                match = GUID.search(read(os.path.join(root, path), 4096))
                if match:
                    guids.setdefault(match.group(1), []).append(target)
            elif path + ".meta" not in names:
                report["errors"].append(f"missing .meta: {path}")
    for guid, owners in sorted(guids.items()):
        if len(owners) > 1:
            report["errors"].append(f"duplicate GUID {guid}: {', '.join(owners)}")


def assembly_is_editor_only(root, relative):
    """True or False from the closest .asmdef, None when no .asmdef covers the file."""
    folder = os.path.dirname(relative)
    while folder:
        full = os.path.join(root, folder)
        definitions = [n for n in sorted(os.listdir(full)) if n.endswith(".asmdef")]
        if definitions:
            try:
                data = json.loads(read(os.path.join(full, definitions[0])).lstrip("\ufeff"))
            except ValueError:
                return False
            return data.get("includePlatforms") == ["Editor"]
        folder = os.path.dirname(folder)
    return None


def unguarded_editor_using(text):
    """Line number of a `using UnityEditor` that is compiled into players, else None."""
    stack = []  # one bool per open #if: True when that branch only exists in the editor
    for number, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if stripped.startswith("#if"):
            stack.append(editor_only_condition(stripped[3:]))
        elif stripped.startswith("#elif") and stack:
            stack[-1] = editor_only_condition(stripped[5:])
        elif stripped.startswith("#else") and stack:
            stack[-1] = False
        elif stripped.startswith("#endif") and stack:
            stack.pop()
        elif re.match(r"using\s+(static\s+)?UnityEditor\b", stripped) and not any(stack):
            return number
    return None


def editor_only_condition(condition):
    condition = condition.split("//")[0]
    return bool(re.search(r"(?<![!\w])UNITY_EDITOR(?!\w)", condition)) and "||" not in condition


def check_scripts(root, report):
    for path, is_dir in asset_entries(root, "Assets"):
        if is_dir or not path.endswith(".cs"):
            continue
        text = read(os.path.join(root, path))
        editor_only = assembly_is_editor_only(root, path)
        if editor_only is None:
            editor_only = "Editor" in path.split("/")[1:-1]
        line = None if editor_only else unguarded_editor_using(text)
        if line:
            report["errors"].append(
                f"{path}:{line}: UnityEditor in a runtime assembly breaks player builds "
                "(move it to an editor assembly or wrap it in #if UNITY_EDITOR)")
        classes = UNITY_TYPES.findall(re.sub(r"//[^\n]*|/\*.*?\*/", "", text, flags=re.S))
        name = os.path.splitext(os.path.basename(path))[0].split(".")[0]
        if classes and name not in classes:
            report["warnings"].append(
                f"{path}: no MonoBehaviour or ScriptableObject named {name}; Unity cannot attach "
                f"{classes[0]} from this file")


def setting(root, file_name, key):
    path = os.path.join(root, "ProjectSettings", file_name)
    if not os.path.isfile(path):
        return None
    match = re.search(rf"^\s*{key}:\s*(.+?)\s*$", read(path), re.M)
    return match.group(1) if match else None


def check_settings(root, report):
    version = setting(root, "ProjectVersion.txt", "m_EditorVersion")
    report["unity_version"] = version
    mode = setting(root, "EditorSettings.asset", "m_SerializationMode")
    if mode is not None and mode != "2":
        report["warnings"].append("Asset Serialization is not Force Text: scenes cannot be merged or reviewed")
    control = setting(root, "VersionControlSettings.asset", "m_Mode")
    if control is not None and control != "Visible Meta Files":
        report["warnings"].append("Version Control Mode is not Visible Meta Files")
    for path, is_dir in asset_entries(root, "Assets"):
        if not is_dir and path.endswith((".unity", ".prefab")):
            if not read(os.path.join(root, path), 5).startswith("%YAML"):
                report["warnings"].append(f"binary serialised: {path}")


def git(root, *args):
    if not shutil.which("git"):
        return None
    result = subprocess.run(["git", "-C", root, *args], capture_output=True, text=True, errors="replace")
    return result if result.returncode in (0, 1) else None


def lfs_patterns(root):
    path = os.path.join(root, ".gitattributes")
    if not os.path.isfile(path):
        return []
    return [line.split()[0] for line in read(path).splitlines()
            if "filter=lfs" in line and not line.lstrip().startswith("#")]


def check_git(root, report, large_bytes):
    inside = git(root, "rev-parse", "--is-inside-work-tree")
    if inside is None or inside.returncode != 0:
        report["notes"].append("not a Git repository: Git checks skipped")
        return
    tracked = git(root, "ls-files", "--", *GENERATED)
    if tracked and tracked.stdout.strip():
        first = tracked.stdout.splitlines()
        report["errors"].append(f"{len(first)} generated file(s) are tracked by Git, for example {first[0]}")
    for folder in ("Library", "Temp", "Logs"):
        ignored = git(root, "check-ignore", "-q", f"{folder}/probe")
        if ignored is not None and ignored.returncode == 1:
            report["warnings"].append(f".gitignore does not ignore {folder}/")
    patterns = lfs_patterns(root)
    for path, is_dir in asset_entries(root, "Assets"):
        if is_dir or os.path.getsize(os.path.join(root, path)) < large_bytes:
            continue
        name = os.path.basename(path)
        if not any(fnmatch.fnmatch(name.lower(), p.lower()) or fnmatch.fnmatch(path, p) for p in patterns):
            size = os.path.getsize(os.path.join(root, path)) // (1024 * 1024)
            report["warnings"].append(f"{path} is {size} MB and not covered by Git LFS")


def check(root, large_bytes=LARGE_BYTES):
    report = {"errors": [], "warnings": [], "notes": [], "unity_version": None}
    check_meta(root, report)
    check_scripts(root, report)
    check_settings(root, report)
    check_git(root, report, large_bytes)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("project", nargs="?", default=".")
    parser.add_argument("--large-mb", type=float, default=10.0, help="report files above this size outside LFS")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    root = os.path.abspath(args.project)
    if not (os.path.isdir(os.path.join(root, "Assets")) and os.path.isdir(os.path.join(root, "ProjectSettings"))):
        print(f"Not a Unity project (no Assets/ and ProjectSettings/): {root}", file=sys.stderr)
        return 2
    report = check(root, int(args.large_mb * 1024 * 1024))
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Unity {report['unity_version'] or 'version unknown'}: {root}")
        for kind in ("errors", "warnings", "notes"):
            for message in report[kind]:
                print(f"  {kind[:-1].upper():7} {message}")
        print(f"{len(report['errors'])} error(s), {len(report['warnings'])} warning(s)")
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # Windows pipes default to a legacy code page
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
