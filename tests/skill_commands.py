#!/usr/bin/env python3
"""Run the bash blocks of a skill in the current folder, in order, the way Claude runs them.

Nobody sits at the keyboard, so a command that asks a question fails here as it does in Claude Code.
Usage: python tests/skill_commands.py <plugin folder> <skill name>
"""
import os
import re
import shutil
import subprocess
import sys


def blocks(text):
    return re.findall(r"^```bash\n(.*?)^```", text, re.M | re.S)


def main():
    plugin, skill = os.path.abspath(sys.argv[1]), sys.argv[2]
    with open(os.path.join(plugin, "skills", skill, "SKILL.md"), encoding="utf-8") as handle:
        commands = blocks(handle.read())
    if not commands:
        print(f"no bash blocks in {skill}")
        return 1
    environment = dict(os.environ, CLAUDE_PLUGIN_ROOT=plugin.replace(os.sep, "/"))
    for block in commands:
        for line in block.strip().splitlines():
            print(f"$ {line}", flush=True)
            # On Windows this must be Git Bash, not the bash of WSL in System32.
            code = subprocess.run([shutil.which("bash"), "-c", line], env=environment, stdin=subprocess.DEVNULL).returncode
            if code:
                print(f"failed with exit code {code}")
                return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
