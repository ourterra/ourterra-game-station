#!/usr/bin/env python3
"""Package a LÖVE game: a .love file, and from it a Windows folder or a macOS app.

    python3 package.py --target . --name MyGame
    python3 package.py --name MyGame --windows "C:\\Program Files\\LOVE"
    python3 package.py --name MyGame --macos /Applications/love.app --bundle-id com.example.mygame
    python3 package.py --fit-web dist/web

The Windows and macOS steps need the official LÖVE download for that system; they copy it
and add the game. Nothing is signed for distribution. --fit-web changes the page love.js
wrote so that the game fits phone screens.
"""
import argparse
import os
import plistlib
import shutil
import subprocess
import sys
import zipfile

SKIP_DIRS = {".git", ".claude", ".vscode", ".idea", "tests", "dist", "build", "__pycache__", "node_modules"}
SKIP_FILES = {".DS_Store", ".gitignore", ".gitattributes"}
FIT_MARK = "/* cgs: fit the game to any screen */"
# The love.js page shows an 800x600 canvas at full size; phones would cut it off.
FIT_STYLE = """<style>
      %s
      canvas { touch-action: none; }
      @media (max-width: 900px), (max-height: 700px) {
        h1, footer { display: none; }
        canvas { display: block; margin: 0 auto;
                 width: auto !important; height: auto !important;
                 max-width: 100vw !important; max-height: 100vh !important; }
      }
    </style>
  """ % FIT_MARK


def fit_web(folder):
    """Add the style that scales the game to the screen to a love.js page."""
    path = os.path.join(folder, "index.html")
    if not os.path.isfile(path):
        raise SystemExit(f"ERROR: no index.html in {folder}; run love.js first")
    with open(path, encoding="utf-8") as handle:
        page = handle.read()
    if FIT_MARK in page:
        return path
    if "</head>" not in page:
        raise SystemExit(f"ERROR: {path} has no </head>; is it a love.js page?")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(page.replace("</head>", FIT_STYLE + "</head>", 1))
    return path


def make_love(root, output, out_dir):
    """Zip the project so that main.lua sits at the top of the archive."""
    count = 0
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for folder, dirs, files in os.walk(root):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS
                             and os.path.abspath(os.path.join(folder, d)) != out_dir)
            for name in sorted(files):
                if name in SKIP_FILES or name.endswith(".love"):
                    continue
                path = os.path.join(folder, name)
                archive.write(path, os.path.relpath(path, root).replace(os.sep, "/"))
                count += 1
    return count


def windows_build(love_dir, love_file, out_dir, name):
    """Append the .love file to love.exe and copy the libraries it needs."""
    exe = os.path.join(love_dir, "love.exe")
    if not os.path.isfile(exe):
        raise SystemExit(f"ERROR: no love.exe in {love_dir}")
    folder = os.path.join(out_dir, f"{name}-windows")
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, f"{name}.exe"), "wb") as target:
        for part in (exe, love_file):
            with open(part, "rb") as source:
                shutil.copyfileobj(source, target)
    for entry in sorted(os.listdir(love_dir)):
        if entry.lower().endswith(".dll") or entry.lower() == "license.txt":
            shutil.copy2(os.path.join(love_dir, entry), folder)
    return folder


def macos_build(love_app, love_file, out_dir, name, bundle_id):
    """Copy love.app, put the game inside and give the app its own identity."""
    plist_path = os.path.join(love_app, "Contents", "Info.plist")
    if not os.path.isfile(plist_path):
        raise SystemExit(f"ERROR: {love_app} is not a macOS app")
    app = os.path.join(out_dir, f"{name}.app")
    if os.path.exists(app):
        raise SystemExit(f"ERROR: {app} already exists; move it away first")
    shutil.copytree(love_app, app, symlinks=True)
    shutil.copy2(love_file, os.path.join(app, "Contents", "Resources", "game.love"))
    target = os.path.join(app, "Contents", "Info.plist")
    with open(target, "rb") as handle:
        info = plistlib.load(handle)
    info["CFBundleName"] = name
    info["CFBundleIdentifier"] = bundle_id
    info.pop("UTExportedTypeDeclarations", None)  # keeps .love files opening in LÖVE, not in the game
    info.pop("CFBundleDocumentTypes", None)
    with open(target, "wb") as handle:
        plistlib.dump(info, handle)
    signed = False
    if sys.platform == "darwin" and shutil.which("codesign"):
        # Changing the bundle breaks its signature; an ad-hoc one lets it start on this Mac.
        signed = subprocess.run(["codesign", "--force", "--deep", "--sign", "-", app]).returncode == 0
    return app, signed


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--target", default=".", help="folder with main.lua")
    parser.add_argument("--out", help="output folder (default: dist in the project)")
    parser.add_argument("--name", default="game", help="name of the game, without spaces")
    parser.add_argument("--windows", metavar="LOVE_DIR", help="folder of the Windows LÖVE download")
    parser.add_argument("--macos", metavar="LOVE_APP", help="love.app from the macOS LÖVE download")
    parser.add_argument("--bundle-id", help="macOS bundle identifier, for example com.yourname.game")
    parser.add_argument("--fit-web", metavar="WEB_DIR", help="folder love.js wrote; scale its page")
    args = parser.parse_args(argv)
    if args.fit_web:
        print(f"Web: {fit_web(args.fit_web)} now fits small screens")
        return 0
    root = os.path.abspath(args.target)
    if not os.path.isfile(os.path.join(root, "main.lua")):
        print(f"ERROR: no main.lua in {root}")
        return 2
    if args.macos and not args.bundle_id:
        parser.error("--macos needs --bundle-id")
    out_dir = os.path.abspath(args.out or os.path.join(root, "dist"))
    os.makedirs(out_dir, exist_ok=True)
    love_file = os.path.join(out_dir, f"{args.name}.love")
    count = make_love(root, love_file, out_dir)
    print(f"{love_file}: {count} file(s)")
    if args.windows:
        folder = windows_build(args.windows, love_file, out_dir, args.name)
        print(f"Windows: zip and ship the whole folder {folder}")
    if args.macos:
        app, signed = macos_build(args.macos, love_file, out_dir, args.name, args.bundle_id)
        print(f"macOS: {app}" + (" (ad-hoc signed)" if signed else " (not signed: sign it on a Mac)"))
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # Windows pipes default to a legacy code page
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
