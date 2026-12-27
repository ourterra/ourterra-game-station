"""Shared project detection used by the station scripts and hooks."""
import json
import os
import re

WEB_LIBRARIES = ("three", "phaser", "pixi.js", "@babylonjs/core")


def read_text(path, limit=200000):
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            return handle.read(limit)
    except OSError:
        return ""


def clean(text, limit=120):
    """Project files are data: drop control characters and keep values short."""
    return "".join(ch for ch in str(text) if ch.isprintable()).strip()[:limit]


def detect_engine(root):
    """Return (key, version, label) for the engine in root, or None.

    key is one of godot, unity, unreal, web.
    """
    godot = os.path.join(root, "project.godot")
    if os.path.isfile(godot):
        match = re.search(r'config/features=PackedStringArray\("([0-9.]+)"', read_text(godot))
        version = match.group(1) if match else ""
        return "godot", version, "Godot " + (version or "(version unknown)")
    unity = os.path.join(root, "ProjectSettings", "ProjectVersion.txt")
    if os.path.isfile(unity):
        match = re.search(r"m_EditorVersion:\s*(\S+)", read_text(unity))
        version = clean(match.group(1), 40) if match else ""
        return "unity", version, "Unity " + (version or "(version unknown)")
    try:
        names = sorted(os.listdir(root))
    except OSError:
        return None
    for name in names:
        if name.endswith(".uproject"):
            try:
                data = json.loads(read_text(os.path.join(root, name)))
                version = clean(data.get("EngineAssociation", ""), 40)
            except (json.JSONDecodeError, AttributeError):
                version = ""
            return "unreal", version, "Unreal Engine " + (version or "(version unknown)")
    package = os.path.join(root, "package.json")
    if os.path.isfile(package):
        try:
            data = json.loads(read_text(package))
            deps = {**(data.get("dependencies") or {}), **(data.get("devDependencies") or {})}
        except (json.JSONDecodeError, TypeError, AttributeError):
            return None
        found = [name for name in WEB_LIBRARIES if name in deps]
        if found:
            version = clean(deps[found[0]], 20)
            return "web", version, "Web (" + ", ".join(found) + ")"
    return None
