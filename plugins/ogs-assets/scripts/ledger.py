"""Append generated files to assets/ledger.csv so license checks know their origin."""
import csv
import os

FIELDS = ["path", "source", "author", "license", "url", "notes"]


def find_project_root(start):
    """Nearest folder upwards that has assets/ledger.csv."""
    folder = os.path.abspath(start)
    while True:
        if os.path.isfile(os.path.join(folder, "assets", "ledger.csv")):
            return folder
        parent = os.path.dirname(folder)
        if parent == folder:
            return None
        folder = parent


def record(files, source, notes="", license_name="own (generated)"):
    """Add or replace ledger rows for files (paths). Silently does nothing without a ledger."""
    if not files:
        return None
    root = find_project_root(os.path.dirname(os.path.abspath(files[0])))
    if root is None:
        return None
    ledger = os.path.join(root, "assets", "ledger.csv")
    with open(ledger, encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    paths = [os.path.relpath(os.path.abspath(f), root).replace(os.sep, "/") for f in files]
    rows = [row for row in rows if row.get("path") not in paths]
    for path in paths:
        rows.append({"path": path, "source": source, "author": "this project", "license": license_name,
                     "url": "", "notes": notes})
    with open(ledger, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return ledger
