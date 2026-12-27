#!/usr/bin/env python3
"""Build the browser version of an Ebitengine game into dist/web.

    python3 build_web.py --target . [--out dist/web]

Writes game.wasm, copies wasm_exec.js from the installed Go and web/index.html from the
project. Serve the folder over HTTP; opening index.html from disk does not work.
"""
import argparse
import os
import shutil
import subprocess
import sys


def find_go(explicit=None):
    if explicit:
        return explicit if os.path.isfile(explicit) else None
    candidates = [shutil.which("go"), "/usr/local/go/bin/go", "/opt/homebrew/bin/go",
                  r"C:\Program Files\Go\bin\go.exe"]
    return next((c for c in candidates if c and os.path.isfile(c)), None)


def wasm_exec(go, root):
    """Path of wasm_exec.js in the Go installation (lib/wasm since Go 1.24)."""
    result = subprocess.run([go, "env", "GOROOT"], cwd=root, capture_output=True, text=True, check=True,
                            errors="replace")
    goroot = result.stdout.strip()
    for parts in (("lib", "wasm"), ("misc", "wasm")):
        path = os.path.join(goroot, *parts, "wasm_exec.js")
        if os.path.isfile(path):
            return path
    return None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--target", default=".", help="folder with go.mod")
    parser.add_argument("--out", default=os.path.join("dist", "web"))
    parser.add_argument("--go", help="path to the go command")
    args = parser.parse_args(argv)
    root = os.path.abspath(args.target)
    out = args.out if os.path.isabs(args.out) else os.path.join(root, args.out)
    page = os.path.join(root, "web", "index.html")
    if not os.path.isfile(page):
        print(f"ERROR: no web/index.html in {root}; copy it from the starter")
        return 2
    go = find_go(args.go)
    if not go:
        print("ERROR: Go is not installed (https://go.dev/dl/)")
        return 1
    os.makedirs(out, exist_ok=True)
    env = dict(os.environ, GOOS="js", GOARCH="wasm", CGO_ENABLED="0")
    game = os.path.join(out, "game.wasm")
    build = subprocess.run([go, "build", "-trimpath", "-ldflags=-s -w", "-o", game, "."], cwd=root, env=env)
    if build.returncode != 0:
        return 1
    script = wasm_exec(go, root)
    if not script:
        print("ERROR: wasm_exec.js not found in the Go installation")
        return 1
    shutil.copyfile(script, os.path.join(out, "wasm_exec.js"))
    shutil.copyfile(page, os.path.join(out, "index.html"))
    print(f"browser build in {args.out}: game.wasm {os.path.getsize(game) / 1_000_000:.1f} MB")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # Windows pipes default to a legacy code page
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
