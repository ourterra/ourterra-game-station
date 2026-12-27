#!/usr/bin/env python3
"""Check asset files against assets/ledger.csv and optionally write CREDITS.md.

The audit checks records, not ownership. Exit code 1 means there are errors.
"""
import argparse
import csv
import fnmatch
import os
import re
import sys

ASSET_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".tga", ".bmp", ".gif", ".svg", ".psd", ".exr", ".hdr",
                    ".ktx2", ".cube", ".wav", ".ogg", ".mp3", ".flac", ".m4a", ".glb", ".gltf", ".fbx", ".obj",
                    ".blend", ".ttf", ".otf", ".woff", ".woff2", ".mp4", ".webm", ".uasset", ".umap", ".efkefc"}
SKIP_DIRS = {".git", ".godot", ".claude", "node_modules", "Library", "Temp", "Obj", "Binaries", "Intermediate",
             "Saved", "DerivedDataCache", "build", "builds", "dist", "export", "playtest-results", "addons",
             "Plugins", "Packages"}
FIELDS = ["path", "source", "author", "license", "url", "notes"]
NON_REDISTRIBUTABLE = re.compile(r"(?i)\b(nc|nd|non-?commercial|no-?deriv\w*|personal use|editorial)\b")
RISKY_SOURCES = re.compile(r"(?i)(mixamo|unity asset store|\bfab\b|marketplace|turbosquid|cgtrader)")
UNKNOWN = {"", "unknown", "?", "n/a", "tbd", "none"}


def read_ledger(path):
    with open(path, encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = [field for field in FIELDS[:4] if field not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"ledger is missing column(s): {', '.join(missing)}")
        return [{key: (value or "").strip() for key, value in row.items() if key} for row in reader
                if any((value or "").strip() for value in row.values() if isinstance(value, str))]


def asset_files(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            if os.path.splitext(name)[1].lower() in ASSET_EXTENSIONS:
                yield os.path.relpath(os.path.join(dirpath, name), root).replace(os.sep, "/")


def matches(pattern, path):
    pattern = pattern.replace("\\", "/").removeprefix("./")
    if pattern.endswith("/"):
        return path.startswith(pattern)
    return path == pattern or ("*" in pattern and fnmatch.fnmatchcase(path, pattern))


def audit(root, rows):
    errors, warnings, used = [], [], set()
    for path in asset_files(root):
        hits = [index for index, row in enumerate(rows) if matches(row["path"], path)]
        if not hits:
            errors.append(f"{path}: no ledger row")
        used.update(hits)
    for index, row in enumerate(rows):
        label = row["path"] or f"row {index + 2}"
        if row["license"].lower() in UNKNOWN:
            errors.append(f"{label}: license is missing or unknown")
        elif NON_REDISTRIBUTABLE.search(row["license"]):
            errors.append(f"{label}: license '{row['license']}' restricts redistribution or commercial use")
        if row["source"].lower() in UNKNOWN:
            errors.append(f"{label}: source is missing")
        if RISKY_SOURCES.search(row["source"] + " " + row.get("url", "")):
            warnings.append(f"{label}: '{row['source']}' assets often may not be redistributed as raw files")
        if row["license"].upper().startswith("CC-BY") and not row.get("author"):
            warnings.append(f"{label}: CC-BY needs an author for attribution")
        if index not in used:
            warnings.append(f"{label}: ledger row matches no file")
    return errors, warnings


def credits(rows):
    lines = ["# Credits", "", "Generated from assets/ledger.csv.", ""]
    by_license = {}
    for row in rows:
        by_license.setdefault(row["license"] or "unknown license", []).append(row)
    for name in sorted(by_license):
        lines.append(f"## {name}")
        lines.append("")
        for row in sorted(by_license[name], key=lambda item: item["path"]):
            author = row.get("author") or "unknown author"
            url = f" ({row['url']})" if row.get("url") else ""
            lines.append(f"- `{row['path']}`: {author}, {row['source'] or 'unknown source'}{url}")
        lines.append("")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", default=".")
    parser.add_argument("--ledger", default=None, help="default: <root>/assets/ledger.csv")
    parser.add_argument("--write-credits", action="store_true")
    args = parser.parse_args(argv)
    ledger = args.ledger or os.path.join(args.root, "assets", "ledger.csv")
    try:
        rows = read_ledger(ledger)
    except FileNotFoundError:
        print(f"ERROR: no ledger at {ledger}. Create it with the header: {','.join(FIELDS)}")
        return 1
    except (ValueError, csv.Error, UnicodeDecodeError) as error:
        print(f"ERROR: {ledger}: {error}")
        return 1
    errors, warnings = audit(args.root, rows)
    for message in errors:
        print(f"ERROR: {message}")
    for message in warnings:
        print(f"WARNING: {message}")
    print(f"{len(rows)} ledger row(s), {len(errors)} error(s), {len(warnings)} warning(s)")
    if args.write_credits:
        with open(os.path.join(args.root, "CREDITS.md"), "w", encoding="utf-8", newline="\n") as handle:
            handle.write(credits(rows))
        print("Wrote CREDITS.md")
    return 1 if errors else 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # Windows pipes default to a legacy code page
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
