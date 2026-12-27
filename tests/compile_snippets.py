#!/usr/bin/env python3
"""Compile every fenced code block in the plugins' Markdown files.

gdscript and gdshader: loaded in a scratch Godot project (needs GODOT_BIN).
csharp: built against Godot.NET.Sdk (needs dotnet and GODOT_NUPKGS). Blocks that use
Unity or NUnit namespaces are only parsed with the Roslyn compiler of the dotnet SDK.
python: compiled. js: `node --check`. json: parsed.
Blocks in other languages (text, ini, bash, ...) are not executed.
Exit code 1 when anything fails; missing tools are reported as SKIPPED, which fails with --strict.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FENCE = re.compile(r"^(?P<indent>[ \t]*)```(?P<lang>[\w#+-]*)[^\n]*\n(?P<body>.*?)^(?P=indent)```\s*$",
                   re.M | re.S)
LANGUAGES = {"gdscript": "gd", "gdshader": "gdshader", "csharp": "cs", "cs": "cs", "python": "py",
             "js": "mjs", "javascript": "mjs", "json": "json"}


def blocks(root=ROOT):
    """Yield (markdown_path, line_number, language, code)."""
    for folder, dirs, files in os.walk(os.path.join(root, "plugins")):
        dirs.sort()
        for name in sorted(files):
            if not name.endswith(".md"):
                continue
            path = os.path.join(folder, name)
            with open(path, encoding="utf-8") as handle:
                text = handle.read()
            for match in FENCE.finditer(text):
                language = match.group("lang").lower()
                if language not in LANGUAGES:
                    continue
                indent = match.group("indent")
                code = "".join(line[len(indent):] if line.startswith(indent) else line
                               for line in match.group("body").splitlines(keepends=True))
                line = text.count("\n", 0, match.start()) + 1
                yield os.path.relpath(path, root), line, LANGUAGES[language], code


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def slug(source, line):
    return re.sub(r"[^a-z0-9]+", "_", source.lower()).strip("_") + f"_L{line}"


def check_godot(items, workdir):
    binary = os.environ.get("GODOT_BIN") or shutil.which("godot")
    if not binary:
        return [], f"{len(items)} Godot block(s): no Godot binary (set GODOT_BIN)"
    project = os.path.join(workdir, "godot")
    write(os.path.join(project, "project.godot"), 'config_version=5\n\n[application]\n\nconfig/name="snippets"\n')
    origin = {}
    for source, line, extension, code in items:
        name = f"snippets/{slug(source, line)}.{extension}"
        origin[name] = f"{source}:{line}"
        write(os.path.join(project, name), code)
    checker = os.path.join(ROOT, "plugins", "ogs-godot", "scripts", "godot_check.gd")
    subprocess.run([binary, "--headless", "--path", project, "--import"], capture_output=True, timeout=900)
    result = subprocess.run([binary, "--headless", "--path", project, "--script", checker],
                            capture_output=True, text=True, timeout=900)
    marker = next((l for l in result.stdout.splitlines() if l.startswith("OGS_CHECK:")), None)
    if marker is None:
        return ["Godot snippet check did not finish:\n" + result.stderr[-2000:]], None
    report = json.loads(marker[len("OGS_CHECK:"):])
    if report["checked"] != len(items):
        return [f"Godot checked {report['checked']} files, expected {len(items)}"], None
    failures = []
    for failure in report["failures"]:
        key = failure["path"].removeprefix("res://")
        failures.append(f"{origin.get(key, key)}: " + " | ".join(failure["errors"]))
    return failures, None


def check_csharp(items, workdir):
    nupkgs = os.environ.get("GODOT_NUPKGS")
    if not shutil.which("dotnet") or not nupkgs:
        return [], f"{len(items)} C# block(s): needs dotnet and GODOT_NUPKGS"
    project = os.path.join(workdir, "csharp")
    version = re.search(r"Godot\.NET\.Sdk\.([\d.]+)\.nupkg", " ".join(os.listdir(nupkgs))).group(1)
    write(os.path.join(project, "Snippets.csproj"),
          f'<Project Sdk="Godot.NET.Sdk/{version}">\n  <PropertyGroup>\n'
          '    <TargetFramework>net10.0</TargetFramework>\n    <Nullable>enable</Nullable>\n'
          '    <TreatWarningsAsErrors>false</TreatWarningsAsErrors>\n  </PropertyGroup>\n</Project>\n')
    write(os.path.join(project, "NuGet.config"),
          '<configuration><packageSources><clear />'
          f'<add key="godot" value="{nupkgs}" /></packageSources></configuration>\n')
    for source, line, _, code in items:
        write(os.path.join(project, slug(source, line) + ".cs"), code)
    env = dict(os.environ, DOTNET_CLI_TELEMETRY_OPTOUT="1", DOTNET_NOLOGO="1")
    result = subprocess.run(["dotnet", "build", "-nologo"], cwd=project, capture_output=True, text=True,
                            timeout=900, env=env)
    if result.returncode == 0:
        return [], None
    return sorted({l.strip() for l in result.stdout.splitlines() if ": error " in l}) or [result.stdout[-2000:]], None


SYNTAX_ONLY = re.compile(r"^\s*using\s+(Unity\w*|NUnit)\b", re.M)
PARSER = """using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.CSharp;

var failed = 0;
foreach (var path in args)
{
    var options = new CSharpParseOptions(LanguageVersion.CSharp9);  // Unity 6 compiles C# 9
    var tree = CSharpSyntaxTree.ParseText(File.ReadAllText(path), options, path);
    foreach (var diagnostic in tree.GetDiagnostics())
    {
        if (diagnostic.Severity != DiagnosticSeverity.Error) continue;
        Console.WriteLine($"SYNTAX {diagnostic}");
        failed = 1;
    }
}
return failed;
"""


def roslyn_folder():
    listing = subprocess.run(["dotnet", "--list-sdks"], capture_output=True, text=True, timeout=60).stdout
    version, folder = listing.strip().splitlines()[-1].split(" [", 1)
    return os.path.join(folder.rstrip("]"), version, "Roslyn", "bincore")


def check_csharp_syntax(items, workdir):
    if not shutil.which("dotnet"):
        return [], f"{len(items)} Unity C# block(s): needs dotnet"
    project = os.path.join(workdir, "syntax")
    references = "".join(
        f'<Reference Include="{name}" HintPath="{os.path.join(roslyn_folder(), name)}.dll" />'
        for name in ("Microsoft.CodeAnalysis", "Microsoft.CodeAnalysis.CSharp"))
    write(os.path.join(project, "Parser.csproj"),
          '<Project Sdk="Microsoft.NET.Sdk">\n  <PropertyGroup><OutputType>Exe</OutputType>'
          '<TargetFramework>net10.0</TargetFramework><ImplicitUsings>enable</ImplicitUsings></PropertyGroup>\n'
          f'  <ItemGroup>{references}</ItemGroup>\n</Project>\n')
    write(os.path.join(project, "NuGet.config"), "<configuration><packageSources><clear /></packageSources></configuration>\n")
    write(os.path.join(project, "Program.cs"), PARSER)
    files, origin = [], {}
    for source, line, _, code in items:
        path = os.path.join(workdir, "unity", slug(source, line) + ".cs")
        write(path, code)
        files.append(path)
        origin[path] = f"{source}:{line}"
    env = dict(os.environ, DOTNET_CLI_TELEMETRY_OPTOUT="1", DOTNET_NOLOGO="1")
    result = subprocess.run(["dotnet", "run", "--project", project, "--", *files],
                            capture_output=True, text=True, timeout=900, env=env)
    if result.returncode == 0:
        return [], None
    errors = [l for l in result.stdout.splitlines() if l.startswith("SYNTAX ")]
    for path, where in origin.items():
        errors = [l.replace(path, where) for l in errors]
    return errors or [(result.stdout + result.stderr)[-2000:]], None


def check_others(items, workdir):
    failures, skipped = [], None
    node = shutil.which("node")
    for source, line, extension, code in items:
        where = f"{source}:{line}"
        if extension == "py":
            try:
                compile(code, where, "exec")
            except SyntaxError as error:
                failures.append(f"{where}: {error}")
        elif extension == "json":
            try:
                json.loads(code)
            except json.JSONDecodeError as error:
                failures.append(f"{where}: {error}")
        elif extension == "mjs":
            if not node:
                skipped = "JavaScript blocks: node is not installed"
                continue
            path = os.path.join(workdir, "js", slug(source, line) + ".mjs")
            write(path, code)
            result = subprocess.run([node, "--check", path], capture_output=True, text=True, timeout=60)
            if result.returncode != 0:
                message = next((l for l in result.stderr.splitlines() if "Error:" in l), result.stderr.strip())
                failures.append(f"{where}: {message}")
    return failures, skipped


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", default=ROOT)
    parser.add_argument("--keep", action="store_true", help="keep the scratch folder")
    parser.add_argument("--strict", action="store_true", help="fail when a group is skipped")
    args = parser.parse_args(argv)
    groups = {"godot": [], "cs": [], "unity": [], "other": []}
    for item in blocks(args.root):
        if item[2] in ("gd", "gdshader"):
            key = "godot"
        elif item[2] == "cs":
            key = "unity" if SYNTAX_ONLY.search(item[3]) else "cs"
        else:
            key = "other"
        groups[key].append(item)
    workdir = tempfile.mkdtemp(prefix="ogs-snippets-")
    failures, skipped = [], []
    try:
        for key, function in (("godot", check_godot), ("cs", check_csharp), ("unity", check_csharp_syntax),
                              ("other", check_others)):
            if groups[key]:
                found, note = function(groups[key], workdir)
                failures += found
                if note:
                    skipped.append(note)
    finally:
        if args.keep:
            print(f"Scratch folder: {workdir}")
        else:
            shutil.rmtree(workdir, ignore_errors=True)
    total = sum(len(v) for v in groups.values())
    for message in failures:
        print(f"FAIL {message}")
    for message in skipped:
        print(f"SKIPPED {message}")
    print(f"{total} code block(s): {len(groups['godot'])} Godot, {len(groups['cs'])} Godot C#, "
          f"{len(groups['unity'])} Unity C# (syntax only), {len(groups['other'])} other; "
          f"{len(failures)} failure(s), {len(skipped)} group(s) skipped")
    return 1 if failures or (args.strict and skipped) else 0


if __name__ == "__main__":
    sys.exit(main())
