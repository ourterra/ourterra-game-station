#!/usr/bin/env python3
"""Install Ourterra Game Station project files. Only adds; never overwrites.

Without --apply it prints what would happen and changes nothing.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ogs_project import detect_engine  # noqa: E402

TEMPLATES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "templates", "project")
ENGINES = ("godot", "unity", "unreal", "web", "defold", "love", "bevy", "pygame", "roblox", "ebitengine", "none")
ENGINE_NAMES = {"godot": "Godot 4", "unity": "Unity", "unreal": "Unreal Engine 5", "web": "Web",
                "defold": "Defold", "love": "LÖVE", "bevy": "Bevy", "pygame": "pygame", "roblox": "Roblox",
                "ebitengine": "Ebitengine", "none": "not decided"}
BLOCK_START = "# >>> Ourterra Game Station"
BLOCK_END = "# <<< Ourterra Game Station"
NOT_SET = "not set yet"


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def write(path, text):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def render_claude_md(target, engine):
    found = detect_engine(target)
    engine_label = found[2] if found and found[0] == engine else ENGINE_NAMES[engine]
    values = {
        "PROJECT_NAME": os.path.basename(os.path.abspath(target)) or "Game",
        "ENGINE": engine_label,
        "PLATFORMS": NOT_SET,
        "RUN_COMMAND": NOT_SET,
        "TEST_COMMAND": NOT_SET,
        "BUILD_COMMAND": NOT_SET,
    }
    text = read(os.path.join(TEMPLATES, "CLAUDE.template.md"))
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def file_plan(target, engine):
    """Yield (relative_path, content) for files that are created only if missing."""
    yield "CLAUDE.md", render_claude_md(target, engine)
    for name in sorted(os.listdir(os.path.join(TEMPLATES, "claude-rules"))):
        yield os.path.join(".claude", "rules", name), read(os.path.join(TEMPLATES, "claude-rules", name))
    for folder in ("design", "production", "assets"):
        base = os.path.join(TEMPLATES, folder)
        for dirpath, _, filenames in os.walk(base):
            for filename in sorted(filenames):
                source = os.path.join(dirpath, filename)
                yield os.path.relpath(source, TEMPLATES), read(source)


def missing_lines(existing, wanted):
    present = {line.strip() for line in existing.splitlines()}
    return [line for line in wanted if line.strip() and not line.startswith("#") and line.strip() not in present]


def merged_block(existing, wanted_lines):
    """Append missing lines in one marked block (re-running adds only new lines)."""
    additions = missing_lines(existing, wanted_lines)
    if not additions:
        return existing, 0
    if existing and not existing.endswith("\n"):
        existing += "\n"
    if BLOCK_END in existing:
        head, tail = existing.split(BLOCK_END, 1)
        return head + "\n".join(additions) + "\n" + BLOCK_END + tail, len(additions)
    separator = "\n" if existing else ""
    block = separator + BLOCK_START + "\n" + "\n".join(additions) + "\n" + BLOCK_END + "\n"
    return existing + block, len(additions)


def ignore_lines(engine):
    lines = read(os.path.join(TEMPLATES, "gitignore.common")).splitlines()
    if engine != "none":
        lines += read(os.path.join(TEMPLATES, f"gitignore.{engine}")).splitlines()
    return lines


def merge_settings(path):
    """Return (new_text, added_count, error)."""
    template = json.loads(read(os.path.join(TEMPLATES, "claude-settings.json")))
    if not os.path.exists(path):
        return json.dumps(template, indent=2) + "\n", len(template["permissions"]["deny"]), None
    try:
        current = json.loads(read(path))
        permissions = current.setdefault("permissions", {})
        deny = permissions.setdefault("deny", [])
        if not isinstance(deny, list):
            raise ValueError("permissions.deny is not a list")
    except (json.JSONDecodeError, ValueError, AttributeError, TypeError) as error:
        return None, 0, str(error)
    added = [rule for rule in template["permissions"]["deny"] if rule not in deny]
    deny.extend(added)
    return json.dumps(current, indent=2) + "\n", len(added), None


def run(target, engine, apply):
    actions = []
    for relative, content in file_plan(target, engine):
        path = os.path.join(target, relative)
        if os.path.exists(path):
            actions.append(("SKIP", relative, "exists"))
            continue
        actions.append(("CREATE", relative, ""))
        if apply:
            write(path, content)

    for relative, wanted in ((".gitignore", ignore_lines(engine)),
                             (".gitattributes", read(os.path.join(TEMPLATES, "gitattributes")).splitlines())):
        path = os.path.join(target, relative)
        exists = os.path.exists(path)
        text, count = merged_block(read(path) if exists else "", wanted)
        if count == 0:
            actions.append(("SKIP", relative, "nothing to add"))
            continue
        actions.append(("APPEND" if exists else "CREATE", relative, f"+{count} lines"))
        if apply:
            write(path, text)

    relative = os.path.join(".claude", "settings.json")
    path = os.path.join(target, relative)
    exists = os.path.exists(path)
    text, count, error = merge_settings(path)
    if error:
        actions.append(("SKIP", relative, f"not changed, cannot parse: {error}"))
    elif count == 0:
        actions.append(("SKIP", relative, "deny rules already present"))
    else:
        actions.append(("MERGE" if exists else "CREATE", relative, f"+{count} deny rules"))
        if apply:
            write(path, text)
    return actions


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--engine", required=True, choices=ENGINES)
    parser.add_argument("--target", default=".")
    parser.add_argument("--apply", action="store_true", help="write the files (default is a preview)")
    args = parser.parse_args(argv)
    if not os.path.isdir(args.target):
        parser.error(f"{args.target} is not a folder")

    actions = run(args.target, args.engine, args.apply)
    for action, path, note in actions:
        print(f"{action:7} {path.replace(os.sep, '/')}" + (f"  ({note})" if note else ""))
    changed = sum(1 for action, _, _ in actions if action != "SKIP")
    if args.apply:
        print(f"\nDone: {changed} file(s) written.")
    else:
        print(f"\nPreview only: {changed} file(s) would change. Run again with --apply.")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # Windows pipes default to a legacy code page
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
