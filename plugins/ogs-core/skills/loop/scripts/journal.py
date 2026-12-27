#!/usr/bin/env python3
"""Keep the journal of a build-play-improve loop so it survives across sessions."""
import argparse
import datetime
import json
import os
import sys
import tempfile

DEFAULT_PATH = os.path.join("production", "loop", "journal.json")


def now():
    return datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()


def load(path):
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
    except FileNotFoundError:
        sys.exit(f"No journal at {path}. Start one with: journal.py init --goal ... --budget N")
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        sys.exit(f"Journal {path} is damaged: {error}")
    if not isinstance(data, dict) or "passes" not in data or "budget" not in data:
        sys.exit(f"Journal {path} has an unknown format")
    return data


def save(path, data):
    """Write atomically so an interrupted run cannot leave half a file."""
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    handle, temporary = tempfile.mkstemp(dir=directory, suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as out:
            json.dump(data, out, indent=2, ensure_ascii=False)
            out.write("\n")
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.remove(temporary)


def show(data):
    used = len(data["passes"])
    kept = sum(1 for item in data["passes"] if item["result"] == "keep")
    print(f"Goal: {data['goal']}")
    print(f"Passes used: {used} of {data['budget']} ({kept} kept, {used - kept} reverted)")
    for number, item in enumerate(data["passes"][-5:], start=max(1, used - 4)):
        print(f"  {number}. [{item['result']}] {item['change']} | evidence: {item['evidence']}")
    if data["passes"] and data["passes"][-1].get("next"):
        print(f"Next idea: {data['passes'][-1]['next']}")
    reverted = 0
    for item in reversed(data["passes"]):
        if item["result"] != "revert":
            break
        reverted += 1
    if used >= data["budget"]:
        print("STOP: budget used up.")
    elif reverted >= 2:
        print("STOP: two passes in a row brought nothing. Review before continuing.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--journal", default=DEFAULT_PATH)
    commands = parser.add_subparsers(dest="command", required=True)
    start = commands.add_parser("init")
    start.add_argument("--goal", required=True)
    start.add_argument("--budget", type=int, default=8)
    start.add_argument("--force", action="store_true", help="replace an existing journal")
    add = commands.add_parser("add")
    add.add_argument("--change", required=True)
    add.add_argument("--result", required=True, choices=["keep", "revert"])
    add.add_argument("--evidence", required=True)
    add.add_argument("--next", default="")
    commands.add_parser("status")
    args = parser.parse_args(argv)

    if args.command == "init":
        if args.budget < 1:
            parser.error("--budget must be at least 1")
        if os.path.exists(args.journal) and not args.force:
            sys.exit(f"{args.journal} already exists. Use 'status' to resume, or --force to replace it.")
        data = {"goal": args.goal, "budget": args.budget, "started": now(), "passes": []}
        save(args.journal, data)
        show(data)
        return 0

    data = load(args.journal)
    if args.command == "add":
        if len(data["passes"]) >= data["budget"]:
            sys.exit("Budget is used up. Ask the person before adding passes.")
        data["passes"].append({"time": now(), "change": args.change, "result": args.result,
                               "evidence": args.evidence, "next": args.next})
        save(args.journal, data)
    show(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
