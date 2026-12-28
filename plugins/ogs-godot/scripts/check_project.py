#!/usr/bin/env python3
"""Check a Godot 4 project without opening the editor.

Static checks always run. With a Godot 4.5+ binary it also imports the project and
loads every script, shader, scene and resource headless. Running the import writes
Godot's usual cache (.godot/, *.uid, *.import), as opening the editor would.
--run plays the main scene without a screen and reports its errors; --test runs
tests/run_tests.gd, which must print its failures and quit with 1 if there are any.

Exit codes: 0 no errors, 1 errors found, 2 not a Godot project.
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK_SCRIPT = os.path.join(HERE, "godot_check.gd")
TEST_SCRIPT = "tests/run_tests.gd"
SKIP_DIRS = {".godot", ".git", ".claude", "addons", "build", "builds", "export"}

# Effects missing from a renderer (Godot renderer feature tables, 4.8).
EFFECTS = {
    "volumetric fog": re.compile(r"^volumetric_fog_enabled\s*=\s*true", re.M),
    "SDFGI": re.compile(r"^sdfgi_enabled\s*=\s*true", re.M),
    "SSR": re.compile(r"^ssr_enabled\s*=\s*true", re.M),
    "SSIL": re.compile(r"^ssil_enabled\s*=\s*true", re.M),
    "SSAO": re.compile(r"^ssao_enabled\s*=\s*true", re.M),
    "VoxelGI": re.compile(r'type="VoxelGI"'),
}
UNSUPPORTED = {
    "gl_compatibility": ["volumetric fog", "SDFGI", "SSR", "SSIL", "VoxelGI", "TAA", "FSR2"],
    "mobile": ["volumetric fog", "SDFGI", "SSR", "SSIL", "SSAO", "VoxelGI", "TAA", "FSR2"],
    "forward_plus": [],
}


def read(path):
    with open(path, encoding="utf-8", errors="replace") as handle:
        return handle.read()


def project_settings(text):
    """Return {"section/key": raw value} for single-line settings in project.godot."""
    settings, section = {}, ""
    for line in text.splitlines():
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1]
        elif "=" in line and not line.startswith((" ", "\t", ";", '"', "}", "]")):
            key, value = line.split("=", 1)
            settings[f"{section}/{key.strip()}" if section else key.strip()] = value.strip()
    return settings


def walk(root, extensions, include_addons=False):
    skip = SKIP_DIRS - ({"addons"} if include_addons else set())
    for folder, dirs, files in os.walk(root):
        rel = os.path.relpath(folder, root)
        dirs[:] = [d for d in dirs if not d.startswith(".") and not (rel == "." and d in skip and d != "addons")
                   and not (d == "addons" and not include_addons)
                   and not os.path.exists(os.path.join(folder, d, ".gdignore"))]
        for name in files:
            if os.path.splitext(name)[1] in extensions:
                yield os.path.join(folder, name)


def res_to_path(root, res):
    return os.path.join(root, *res[len("res://"):].split("/"))


def uid_index(root):
    """Map uid://... to a project file, from scene headers and .uid sidecars."""
    index = {}
    for path in walk(root, {".tscn", ".tres", ".uid", ".import"}, include_addons=True):
        if path.endswith(".uid"):
            index[read(path).strip()] = path[: -len(".uid")]
        elif path.endswith(".import"):
            match = re.search(r'^uid="(uid://[a-z0-9]+)"', read(path), re.M)
            if match:
                index[match.group(1)] = path[: -len(".import")]
        else:
            with open(path, encoding="utf-8", errors="replace") as handle:
                match = re.search(r'uid="(uid://[a-z0-9]+)"', handle.readline())
            if match:
                index[match.group(1)] = path
    return index


def check_references(root, errors, warnings):
    uids = uid_index(root)
    ext = re.compile(r'^\[ext_resource[^\]]*?\bpath="(res://[^"]+)"', re.M)
    ext_uid = re.compile(r'\buid="(uid://[a-z0-9]+)"')
    literal = re.compile(r'\b(?:preload|load)\(\s*"(res://[^"%{}]+)"\s*\)')
    for path in walk(root, {".tscn", ".tres", ".gd"}):
        text = read(path)
        where = os.path.relpath(path, root).replace(os.sep, "/")
        if path.endswith(".gd"):
            code = re.sub(r"^\s*#.*$", "", text, flags=re.M)  # an example in a comment is not a reference
            for target in literal.findall(code):
                if not os.path.exists(res_to_path(root, target)):
                    errors.append(f"{where}: missing file {target}")
            continue
        for match in ext.finditer(text):
            target = match.group(1)
            if os.path.exists(res_to_path(root, target)):
                continue
            uid = ext_uid.search(match.group(0))
            if uid and uid.group(1) in uids:
                warnings.append(f"{where}: stale path {target} (Godot finds it by uid; re-save the scene)")
            else:
                errors.append(f"{where}: missing file {target}")


def check_settings(root, settings, errors, warnings):
    main_scene = settings.get("application/run/main_scene", "").strip('"')
    if not main_scene:
        warnings.append("no main scene set (Project Settings > Application > Run > Main Scene)")
    elif main_scene.startswith("res://") and not os.path.exists(res_to_path(root, main_scene)):
        errors.append(f"main scene {main_scene} does not exist")
    elif main_scene.startswith("uid://") and main_scene not in uid_index(root):
        warnings.append(f"main scene {main_scene} could not be resolved without the editor")

    ignore = os.path.join(root, ".gitignore")
    if not os.path.exists(ignore) or ".godot" not in read(ignore):
        warnings.append(".gitignore does not exclude .godot/")


def presets(root):
    path = os.path.join(root, "export_presets.cfg")
    if not os.path.exists(path):
        return [], ""
    text = read(path)
    return re.findall(r'^platform="([^"]+)"', text, re.M), text


def used_effects(root, settings):
    found = {}
    for path in walk(root, {".tscn", ".tres"}):
        text = read(path)
        for effect, pattern in EFFECTS.items():
            if pattern.search(text):
                found.setdefault(effect, os.path.relpath(path, root).replace(os.sep, "/"))
    if settings.get("rendering/anti_aliasing/quality/use_taa") == "true":
        found.setdefault("TAA", "project.godot")
    if settings.get("rendering/scaling_3d/mode") == "2":
        found.setdefault("FSR2", "project.godot")
    return found


def hdr_panorama(root):
    """First scene or resource that puts an HDR image on a PanoramaSkyMaterial."""
    for path in walk(root, {".tscn", ".tres"}):
        text = read(path)
        if 'type="PanoramaSkyMaterial"' in text and re.search(r'path="res://[^"]+\.(hdr|exr)"', text, re.I):
            return os.path.relpath(path, root).replace(os.sep, "/")
    return None


def check_platforms(root, settings, errors, warnings):
    platforms, preset_text = presets(root)
    if re.search(r'^[\w/]*password\w*="[^"]+"', preset_text, re.M):
        errors.append("export_presets.cfg contains a password; move secrets to environment variables")

    renderer = settings.get("rendering/renderer/rendering_method", '"forward_plus"').strip('"')
    targets = {"desktop": renderer}
    if any(p in ("Android", "iOS") for p in platforms):
        targets["mobile export"] = settings.get("rendering/renderer/rendering_method.mobile", '"mobile"').strip('"')
    if "Web" in platforms:
        targets["web export"] = settings.get("rendering/renderer/rendering_method.web",
                                             '"gl_compatibility"').strip('"')
    effects = used_effects(root, settings)
    for target, method in targets.items():
        missing = [f"{name} ({effects[name]})" for name in UNSUPPORTED.get(method, []) if name in effects]
        if missing:
            warnings.append(f"{target} uses the {method} renderer, which does not draw: {', '.join(missing)}")

    compatibility = [target for target, method in targets.items() if method == "gl_compatibility"]
    panorama = hdr_panorama(root) if compatibility else None
    if panorama:
        warnings.append(f"{', '.join(compatibility)}: the HDR sky in {panorama} will look far too dark with the "
                        "gl_compatibility renderer (Godot 4.8); use a sky shader that encodes to sRGB there, "
                        "as the ogs-graphics rainy-forest template does")

    if any(p in ("Android", "iOS", "macOS") for p in platforms) and \
            settings.get("rendering/textures/vram_compression/import_etc2_astc") != "true":
        warnings.append("enable Import ETC2 ASTC (Project Settings > Rendering > Textures) "
                        "for Android, iOS and universal macOS exports")


def find_godot(explicit):
    candidates = [explicit, os.environ.get("GODOT_BIN"), shutil.which("godot"), shutil.which("godot4")]
    candidates += sorted(glob.glob("/Applications/Godot*.app/Contents/MacOS/Godot"), reverse=True)
    for candidate in candidates:
        if candidate and os.path.isfile(candidate):
            return candidate
    return None


def run(command, timeout):
    return subprocess.run(command, capture_output=True, text=True, timeout=timeout, errors="replace")


def engine_check(root, binary, include_addons, timeout):
    """Return (errors, warnings, not_checked, summary)."""
    try:
        version = run([binary, "--version"], 60).stdout.strip()
    except (OSError, subprocess.TimeoutExpired) as error:
        return [], [], f"Godot did not start: {error}", ""
    match = re.match(r"(\d+)\.(\d+)", version)
    if not match or (int(match.group(1)), int(match.group(2))) < (4, 5):
        return [], [], f"the engine check needs Godot 4.5 or newer (found '{version}')", ""
    try:
        run([binary, "--headless", "--path", root, "--import"], timeout)
        command = [binary, "--headless", "--path", root, "--script", CHECK_SCRIPT]
        if include_addons:
            command += ["--", "--include-addons"]
        result = run(command, timeout)
    except subprocess.TimeoutExpired:
        return [], [], f"Godot did not finish within {timeout} s", ""
    line = next((l for l in result.stdout.splitlines() if l.startswith("OGS_CHECK:")), None)
    if line is None:
        tail = (result.stderr or result.stdout).strip().splitlines()[-5:]
        return ["the Godot check did not finish: " + " | ".join(tail)], [], None, ""
    report = json.loads(line[len("OGS_CHECK:"):])
    return flatten(report["failures"]), [], None, f"Godot {version}: loaded {report['checked']} files"


def runtime_errors(output):
    """The distinct errors in Godot's output, each with the project file it came from."""
    lines, found = output.splitlines(), {}
    for number, line in enumerate(lines):
        match = re.match(r"(?:SCRIPT |USER )?ERROR: (.+)", line.strip())
        if not match or " at exit" in match.group(1):  # leftovers while closing are not game errors
            continue
        place = re.search(r"res://[^)\s]+", " ".join(lines[number + 1:number + 3]))
        found[f"{place.group(0)[len('res://'):]}: {match.group(1)}" if place else match.group(1)] = None
    return list(found)


def play(root, binary, frames, timeout):
    """Run the main scene without a screen. Return (errors, not_checked, summary)."""
    command = [binary, "--headless", "--fixed-fps", "60", "--path", root, "--quit-after", str(frames)]
    try:
        result = run(command, timeout)
    except subprocess.TimeoutExpired:
        return [f"run: the game did not finish {frames} frames within {timeout} s"], None, ""
    errors = [f"run: {line}" for line in runtime_errors(result.stdout + "\n" + result.stderr)]
    if result.returncode != 0 and not errors:
        errors.append(f"run: the game ended with exit code {result.returncode}")
    return errors, None, "" if errors else f"run: {frames} frames of the main scene without errors"


def run_tests(root, binary, timeout):
    """Run the project's own test script. Return (errors, not_checked, summary)."""
    if not os.path.isfile(os.path.join(root, *TEST_SCRIPT.split("/"))):
        return [], f"tests: the project has no {TEST_SCRIPT}", ""
    command = [binary, "--headless", "--fixed-fps", "60", "--path", root, "--script", f"res://{TEST_SCRIPT}"]
    try:
        result = run(command, timeout)
    except subprocess.TimeoutExpired:
        return [f"tests: did not finish within {timeout} s"], None, ""
    output = result.stdout + "\n" + result.stderr
    failures = [f"tests: {line.strip()}" for line in output.splitlines() if line.strip().startswith("FAIL")]
    failures += [f"tests: {line}" for line in runtime_errors(output)]
    if result.returncode != 0 and not failures:
        failures.append(f"tests: exit code {result.returncode}: {output.strip()[-300:]}")
    summary = next((line.strip() for line in result.stdout.splitlines() if re.match(r"\d+ checks?\b", line)), "passed")
    return failures, None, "" if failures else f"tests: {summary}"


def flatten(failures):
    """One line per distinct problem; errors that name their own file keep that name only."""
    lines = {}
    for failure in failures:
        for message in failure["errors"]:
            text = message if message.startswith("res://") else f"{failure['path']}: {message}"
            lines[text.removeprefix("res://")] = None
    return list(lines)


def dotnet_check(root, timeout):
    projects = glob.glob(os.path.join(root, "*.csproj"))
    if not projects:
        return [], None
    if not shutil.which("dotnet"):
        return [], "C# files not built: the .NET SDK (dotnet) is not installed"
    try:
        result = run(["dotnet", "build", projects[0], "-nologo"], timeout)
    except subprocess.TimeoutExpired:
        return [], f"dotnet build did not finish within {timeout} s"
    if result.returncode == 0:
        return [], None
    lines = [l.strip() for l in result.stdout.splitlines() if ": error " in l]
    return sorted(set(lines))[:30] or ["dotnet build failed: " + result.stdout.strip()[-500:]], None


def check(root, binary=None, use_engine=True, include_addons=False, timeout=600, frames=0, tests=False):
    errors, warnings, not_checked, info = [], [], [], []
    settings = project_settings(read(os.path.join(root, "project.godot")))
    check_settings(root, settings, errors, warnings)
    check_references(root, errors, warnings)
    check_platforms(root, settings, errors, warnings)
    build_errors, build_note = dotnet_check(root, timeout)
    errors += build_errors
    if build_note:
        not_checked.append(build_note)
    if use_engine:
        binary = find_godot(binary)
        if not binary:
            not_checked.append("engine check: no Godot binary (set GODOT_BIN)")
        else:
            engine_errors, engine_warnings, reason, summary = engine_check(root, binary, include_addons, timeout)
            errors += engine_errors
            warnings += engine_warnings
            if reason:
                not_checked.append(f"engine check: {reason}")
            if summary:
                info.append(summary)
            steps = []
            if frames and not reason:
                steps.append(play(root, binary, frames, timeout))
            if tests and not reason:
                steps.append(run_tests(root, binary, timeout))
            for step_errors, step_reason, step_summary in steps:
                errors += step_errors
                not_checked += [step_reason] if step_reason else []
                info += [step_summary] if step_summary else []
    else:
        not_checked.append("engine check: skipped with --no-engine")
    return {"errors": errors, "warnings": warnings, "not_checked": not_checked, "info": info}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--target", default=".")
    parser.add_argument("--godot", help="path to the Godot binary")
    parser.add_argument("--no-engine", action="store_true")
    parser.add_argument("--include-addons", action="store_true")
    parser.add_argument("--run", type=int, default=0, metavar="FRAMES", help="play the main scene for so many frames")
    parser.add_argument("--test", action="store_true", help=f"run {TEST_SCRIPT}")
    parser.add_argument("--timeout", type=int, default=600)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    root = os.path.abspath(args.target)
    if not os.path.isfile(os.path.join(root, "project.godot")):
        print(f"ERROR: no project.godot in {root}")
        return 2
    report = check(root, args.godot, not args.no_engine, args.include_addons, args.timeout, args.run, args.test)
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
