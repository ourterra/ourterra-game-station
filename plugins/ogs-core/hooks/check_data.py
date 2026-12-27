"""After an edit, check that JSON, Python, GDScript, Lua, Luau and Go files still parse (exit 2 reports)."""
import json
import os
import shutil
import subprocess
import sys

MAX_BYTES = 5 * 1024 * 1024
LUA_FILES = (".lua", ".script", ".gui_script", ".render_script")
JSON_WITH_COMMENTS = ("tsconfig", "jsconfig", "devcontainer")


def is_jsonc(path):
    name = os.path.basename(path).lower()
    folder = os.path.basename(os.path.dirname(path)).lower()
    if folder in (".vscode", ".devcontainer"):
        return True
    return any(name.startswith(prefix) for prefix in JSON_WITH_COMMENTS) or name.endswith(".code-workspace")


def problem_with(path):
    if not os.path.isfile(path) or os.path.getsize(path) > MAX_BYTES:
        return None
    lower = path.lower()
    if lower.endswith(".json") and not is_jsonc(path):
        try:
            with open(path, encoding="utf-8-sig") as handle:
                json.load(handle)
        except (json.JSONDecodeError, UnicodeDecodeError) as error:
            return f"Invalid JSON: {error}"
    elif lower.endswith(".py"):
        try:
            with open(path, "rb") as handle:
                compile(handle.read(), path, "exec")
        except (SyntaxError, ValueError) as error:
            return f"Python syntax error: {error}"
    elif lower.endswith(".gd"):
        parser = shutil.which("gdparse")
        if parser:
            try:
                result = subprocess.run([parser, path], capture_output=True, text=True, timeout=40, errors="replace")
            except (OSError, subprocess.TimeoutExpired):
                return None
            if result.returncode != 0:
                return "GDScript parse error (gdparse):\n" + (result.stderr or result.stdout)[-1500:]
    elif lower.endswith(LUA_FILES):
        return lua_problem(path)
    elif lower.endswith(".luau"):
        return compiler_problem(["luau-compile", "--null", path], "Luau syntax error")
    elif lower.endswith(".go"):
        return compiler_problem(["gofmt", "-e", "-l", path], "Go syntax error")
    return None


def compiler_problem(command, label):
    """Run a compiler front end if it is installed; no tool means no check."""
    tool = shutil.which(command[0])
    if not tool:
        return None
    try:
        result = subprocess.run([tool, *command[1:]], capture_output=True, text=True, timeout=40, errors="replace")
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0:
        return label + ":\n" + (result.stderr or result.stdout).strip()[:600]
    return None


def lua_problem(path):
    """LOVE and Defold run LuaJIT or Lua 5.1: use that compiler when it is installed."""
    luajit, luac = shutil.which("luajit"), shutil.which("luac5.1") or shutil.which("luac")
    if not luajit and not luac:
        return None
    command = [luajit, "-bl", path] if luajit else [luac, "-p", path]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=40, errors="replace")
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0:
        return "Lua syntax error:\n" + result.stderr.strip()[:600]
    return None


def main():
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, UnicodeDecodeError, ValueError):
        return 0
    path = (data.get("tool_input") or {}).get("file_path")
    if not isinstance(path, str) or not path:
        return 0
    if not os.path.isabs(path):
        path = os.path.join(data.get("cwd") or os.getcwd(), path)
    problem = problem_with(path)
    if problem:
        print(f"{path}: {problem}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    for stream in (sys.stdin, sys.stdout, sys.stderr):  # Claude Code speaks UTF-8; Windows pipes may not
        stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        sys.exit(main())
    except Exception as error:  # a checker bug must not disturb the session
        print(f"Ourterra Game Station data check skipped: {error}", file=sys.stderr)
        sys.exit(0)
