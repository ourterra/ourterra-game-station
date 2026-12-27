#!/usr/bin/env python3
"""Check which skill Claude picks for each query in triggers.json.

Each query starts one short Claude Code session with all station plugins loaded from
this repository, in an empty folder, in plan mode. The run stops at the first Skill
call or at the end of the answer. This uses your account and costs usage, so it asks
first (--yes skips the question).

    python3 evals/run_triggers.py --limit 5
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def plugin_args():
    plugins = os.path.join(ROOT, "plugins")
    args = []
    for name in sorted(os.listdir(plugins)):
        path = os.path.join(plugins, name)
        if os.path.isdir(os.path.join(path, ".claude-plugin")):
            args += ["--plugin-dir", path]
    return args


def first_skill(lines):
    """Return (skill, finished): the first cgs skill Claude calls, or None at the end."""
    for line in lines:
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get("type") == "assistant":
            for block in event.get("message", {}).get("content", []):
                if block.get("type") == "tool_use" and block.get("name") == "Skill":
                    skill = str(block.get("input", {}).get("skill", ""))
                    if skill.startswith("cgs-"):
                        return skill, True
        elif event.get("type") == "result":
            if event.get("is_error"):
                raise RuntimeError(str(event.get("result", "the session failed")))
            return None, True
    return None, False


def ask(claude, query, model, timeout):
    command = [claude, "-p", query, "--output-format", "stream-json", "--verbose",
               "--permission-mode", "plan", "--no-session-persistence"] + plugin_args()
    if model:
        command += ["--model", model]
    with tempfile.TemporaryDirectory() as folder:
        process = subprocess.Popen(command, cwd=folder, stdout=subprocess.PIPE,
                                   stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
        timer = threading.Timer(timeout, process.kill)
        timer.start()
        try:
            skill, finished = first_skill(process.stdout)
        finally:
            timer.cancel()
            process.kill()
            process.stdout.close()
            process.wait()
    if not finished:
        raise RuntimeError("no result within %d seconds" % timeout)
    return skill


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--file", default=os.path.join(HERE, "triggers.json"))
    parser.add_argument("--only", help="only queries whose expected skill contains this text")
    parser.add_argument("--limit", type=int, help="run at most this many queries")
    parser.add_argument("--model", help="model to use, as for claude --model")
    parser.add_argument("--timeout", type=int, default=180, help="seconds per query")
    parser.add_argument("--claude", default=shutil.which("claude") or "claude", help="Claude Code executable")
    parser.add_argument("--out", help="write the results as JSON to this file")
    parser.add_argument("--yes", action="store_true", help="do not ask before starting")
    options = parser.parse_args()

    with open(options.file, encoding="utf-8") as handle:
        queries = json.load(handle)["queries"]
    if options.only:
        queries = [q for q in queries if options.only in str(q["expect"])]
    if options.limit:
        queries = queries[:options.limit]
    if not queries:
        print("No queries match.")
        return 2
    if not options.yes:
        reply = input("This starts %d Claude sessions on your account. Continue? [y/N] " % len(queries))
        if reply.strip().lower() != "y":
            return 2

    results = []
    for item in queries:
        try:
            got = ask(options.claude, item["query"], options.model, options.timeout)
            status = "PASS" if got == item["expect"] else "FAIL"
        except (OSError, RuntimeError) as error:
            got, status = str(error), "ERROR"
        results.append(dict(item, got=got, status=status))
        print("%-5s %3d expect %-28s got %s" % (status, item["id"], item["expect"], got), flush=True)

    counts = {key: sum(r["status"] == key for r in results) for key in ("PASS", "FAIL", "ERROR")}
    print("passed %(PASS)d, failed %(FAIL)d, errors %(ERROR)d" % counts)
    if options.out:
        with open(options.out, "w", encoding="utf-8") as handle:
            json.dump(results, handle, indent=1, ensure_ascii=False)
    return 0 if counts["FAIL"] + counts["ERROR"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
