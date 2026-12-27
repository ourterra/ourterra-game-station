---
name: test
description: Run Unreal automation tests from the command line and read the report.
argument-hint: "[test filter]"
---

# Unreal tests

Arguments: $ARGUMENTS

1. Static check first: `cgs-unreal:check`.
2. Build the editor target first if C++ changed; tests run against the last build.
3. Run (`Engine/Binaries/<Win64|Mac|Linux>/UnrealEditor-Cmd` of the project's engine):

```bash
"$UE/Engine/Binaries/Linux/UnrealEditor-Cmd" "$PWD/Game.uproject" \
  -ExecCmds="Automation RunTest Game;Quit" -unattended -nopause -nullrhi -log \
  -ReportExportPath="$PWD/TestResults"
```

   `Game` is the test name prefix. Tests that render need a GPU: drop `-nullrhi`.
4. Read the JSON report in `TestResults` and the log. "No automation tests matched" is a
   failure, not a pass.

With the editor open, Epic's Unreal MCP plugin can run the same tests live.
