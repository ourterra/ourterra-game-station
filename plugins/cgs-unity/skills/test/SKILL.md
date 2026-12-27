---
name: test
description: Run Unity Edit mode and Play mode tests headless and read the results.
argument-hint: "[EditMode|PlayMode]"
---

# Unity tests

Arguments: $ARGUMENTS

1. Static check first: `cgs-unity:check`.
2. The editor binary for the project's version:
   macOS `/Applications/Unity/Hub/Editor/<version>/Unity.app/Contents/MacOS/Unity`,
   Windows `C:\Program Files\Unity\Hub\Editor\<version>\Editor\Unity.exe`,
   Linux `~/Unity/Hub/Editor/<version>/Editor/Unity`.
3. The same project cannot be open in the editor at the same time. If it is open, run tests in
   the Test Runner window or through the official Unity plugin instead.
4. Run, without `-quit` (it is not supported while tests run):

```bash
"$UNITY" -batchmode -projectPath . -runTests -testPlatform EditMode \
  -testResults "$PWD/TestResults/editmode.xml" -logFile "$PWD/TestResults/editmode.log"
```

   `-testPlatform PlayMode` for Play mode. Add `-nographics` only if no test renders.
5. Read the XML (NUnit format): report passed, failed and skipped with the failing test names.
   No XML means the run did not happen; look for `error CS` in the log.

Tests live in an assembly definition that references the Test Framework
(`Tests/EditMode`, `Tests/PlayMode`). Add one if the project has none.
