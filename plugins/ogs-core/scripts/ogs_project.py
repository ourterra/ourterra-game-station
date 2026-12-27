"""Shared project detection used by the station scripts and hooks."""
import json
import os
import re

WEB_LIBRARIES = ("three", "phaser", "pixi.js", "@babylonjs/core")
PYGAME = re.compile(r"""^\s*["']?pygame(?:-ce)?\b""", re.M | re.I)
BEVY = re.compile(r"""^\s*bevy\s*(?:=|\.)|^\[(?:workspace\.)?dependencies\.bevy\]""", re.M)
EBITENGINE = re.compile(r"""^\s*(?:require\s+)?github\.com/hajimehoshi/ebiten/v2\s+v([0-9][0-9.]*)""", re.M)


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

    key is one of godot, unity, unreal, defold, roblox, love, bevy, pygame, ebitengine, web.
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
    if os.path.isfile(os.path.join(root, "game.project")):
        return "defold", "", "Defold"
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
    if is_roblox_place(root):
        return "roblox", "", "Roblox (Rojo)"
    return detect_code_engine(root)


def is_roblox_place(root):
    """A Rojo project that describes a whole place; model and library projects do not count."""
    try:
        data = json.loads(read_text(os.path.join(root, "default.project.json")))
        return data["tree"]["$className"] == "DataModel"
    except (json.JSONDecodeError, KeyError, TypeError):
        return False


def detect_code_engine(root):
    """Engines without a project file of their own: recognised by their code and dependencies."""
    main_lua = os.path.join(root, "main.lua")
    conf_lua = os.path.join(root, "conf.lua")
    if os.path.isfile(main_lua) and re.search(r"\blove\.", read_text(main_lua) + read_text(conf_lua)):
        match = re.search(r"""\bt\.version\s*=\s*["'](\d+\.\d+)""", read_text(conf_lua))
        version = match.group(1) if match else ""
        return "love", version, "LÖVE " + (version or "(version unknown)")
    cargo = read_text(os.path.join(root, "Cargo.toml"))
    if BEVY.search(cargo):
        match = re.search(r"""bevy\s*=\s*(?:\{[^}]*?version\s*=\s*)?["']([0-9][0-9.]*)""", cargo)
        version = match.group(1) if match else ""
        return "bevy", version, "Bevy " + (version or "(version unknown)")
    declared = read_text(os.path.join(root, "requirements.txt")) + "\n" + "\n".join(
        re.findall(r"""["'](pygame(?:-ce)?[^"']*)["']""", read_text(os.path.join(root, "pyproject.toml")), re.I))
    if PYGAME.search(declared) or re.search(r"(?m)^\s*(?:import|from)\s+pygame\b",
                                            read_text(os.path.join(root, "main.py"))):
        match = re.search(r"""pygame(?:-ce)?\s*(?:==|>=|~=)\s*([0-9][0-9.]*)""", declared, re.I)
        version = match.group(1) if match else ""
        return "pygame", version, "pygame " + (version or "(version unknown)")
    ebitengine = EBITENGINE.search(read_text(os.path.join(root, "go.mod")))
    if ebitengine:
        return "ebitengine", ebitengine.group(1), "Ebitengine " + ebitengine.group(1)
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
