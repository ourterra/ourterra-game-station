#!/usr/bin/env python3
"""Check which skill Claude picks for each query in triggers.json.

Each query starts one short Claude Code session in an empty folder, in plan mode, with
station plugins loaded from this repository. The run stops at the first station Skill
call or at the end of the answer. This uses your account and costs usage, so it asks
first (--yes skips the question).

A session gets the plugins a real project would have: the general ones plus one engine
(the engine of the expected skill, otherwise --engine). Loading all plugins at once
(--all) overfills the skill listing and measures something no user would install.
Your own settings are left out (--my-settings keeps them), so other installed plugins
do not compete.

    python3 evals/run_triggers.py --limit 5        (macOS, Linux)
    py -3 evals\\run_triggers.py --limit 5          (Windows)
"""
import argparse
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GENERAL = ["ogs-core", "ogs-team", "ogs-graphics", "ogs-systems", "ogs-assets"]
ENGINES = ["ogs-godot", "ogs-web", "ogs-unity", "ogs-unreal", "ogs-pygame", "ogs-love", "ogs-defold", "ogs-bevy",
           "ogs-roblox", "ogs-ebitengine"]


def profile(expect, engine, everything=False):
    """The plugins one session loads."""
    if everything:
        return GENERAL + ENGINES
    plugin = str(expect or "").split(":")[0]
    return GENERAL + [plugin if plugin in ENGINES else engine]


def first_skill(lines):
    """Return (skill, finished): the first ogs skill Claude calls, or None at the end."""
    for line in lines:
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get("type") == "assistant":
            for block in event.get("message", {}).get("content", []):
                if block.get("type") == "tool_use" and block.get("name") == "Skill":
                    skill = str(block.get("input", {}).get("skill", ""))
                    if skill.startswith("ogs-"):
                        return skill, True
        elif event.get("type") == "result":
            if event.get("is_error"):
                raise RuntimeError(str(event.get("result", "the session failed")))
            return None, True
    return None, False


def stop(process):
    """Kill the session together with everything it started."""
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(process.pid)], capture_output=True)
    else:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except OSError:
            pass
    process.kill()


def ask(claude, query, plugins, model, timeout, my_settings):
    # The query goes through stdin: Windows .cmd launchers mangle quotes and % in arguments.
    command = [claude, "-p", "--output-format", "stream-json", "--verbose", "--permission-mode", "plan",
               "--no-session-persistence", "--strict-mcp-config"]
    if not my_settings:
        command += ["--setting-sources", "project,local"]
    for name in plugins:
        command += ["--plugin-dir", os.path.join(ROOT, "plugins", name)]
    if model:
        command += ["--model", model]
    folder = tempfile.mkdtemp(prefix="ogs-trigger-")
    try:
        process = subprocess.Popen(command, cwd=folder, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                   stderr=subprocess.DEVNULL, text=True, encoding="utf-8", errors="replace",
                                   start_new_session=True)
        timer = threading.Timer(timeout, stop, [process])
        timer.start()
        try:
            try:
                process.stdin.write(query)
                process.stdin.close()
            except OSError:
                pass  # the program ended early; its output says why
            skill, finished = first_skill(process.stdout)
        finally:
            timer.cancel()
            stop(process)
            process.stdout.close()
            process.wait()
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    if not finished:
        raise RuntimeError("no result within %d seconds" % timeout)
    return skill


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--file", default=os.path.join(HERE, "triggers.json"))
    parser.add_argument("--only", help="only queries whose expected skill contains this text")
    parser.add_argument("--limit", type=int, help="run at most this many queries")
    parser.add_argument("--model", help="model to use, as for claude --model")
    parser.add_argument("--engine", default="ogs-godot", choices=ENGINES,
                        help="engine plugin for queries that are not about an engine")
    parser.add_argument("--all", action="store_true", help="load every plugin in every session")
    parser.add_argument("--my-settings", action="store_true", help="keep your user settings and plugins")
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
            got = ask(options.claude, item["query"], profile(item["expect"], options.engine, options.all),
                      options.model, options.timeout, options.my_settings)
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
