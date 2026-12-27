---
name: build
description: Build a Unity game from the command line for desktop, web, Android or iOS.
argument-hint: "<platform>"
disable-model-invocation: true
---

# Unity builds

Arguments: $ARGUMENTS

Scenes come from Build Settings (Build Profiles). Add this script once, in an editor folder:

```csharp
// Assets/_Project/Editor/BuildScript.cs
using System;
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

public static class BuildScript
{
    public static void Build()
    {
        var target = (BuildTarget)Enum.Parse(typeof(BuildTarget), Argument("-cgsTarget", "WebGL"));
        var output = Argument("-cgsOutput", "Builds/web");
        if (target == BuildTarget.Android)
        {
            EditorUserBuildSettings.buildAppBundle = output.EndsWith(".aab");
            // Signing secrets come from the environment, never from the repository.
            PlayerSettings.Android.keystorePass = Environment.GetEnvironmentVariable("ANDROID_KEYSTORE_PASS");
            PlayerSettings.Android.keyaliasPass = Environment.GetEnvironmentVariable("ANDROID_KEY_PASS");
        }
        var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
        {
            scenes = EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).ToArray(),
            locationPathName = output,
            target = target,
            targetGroup = BuildPipeline.GetBuildTargetGroup(target),
        });
        Debug.Log($"Build {report.summary.result}: {report.summary.totalErrors} errors");
        if (report.summary.result != BuildResult.Succeeded) EditorApplication.Exit(1);
    }

    private static string Argument(string name, string fallback)
    {
        var args = Environment.GetCommandLineArgs();
        var index = Array.IndexOf(args, name);
        return index >= 0 && index + 1 < args.Length ? args[index + 1] : fallback;
    }
}
```

| Platform | `-buildTarget` | `-cgsTarget` | `-cgsOutput` |
|---|---|---|---|
| Web | `WebGL` | `WebGL` | `Builds/web` |
| Windows | `Win64` | `StandaloneWindows64` | `Builds/windows/Game.exe` |
| macOS | `OSXUniversal` | `StandaloneOSX` | `Builds/mac/Game.app` |
| Linux | `Linux64` | `StandaloneLinux64` | `Builds/linux/Game.x86_64` |
| Android | `Android` | `Android` | `Builds/android/game.aab` |
| iOS | `iOS` | `iOS` | `Builds/ios` (an Xcode project) |

```bash
"$UNITY" -batchmode -quit -projectPath . -buildTarget WebGL \
  -executeMethod BuildScript.Build -cgsTarget WebGL -cgsOutput Builds/web -logFile build.log
```

The platform module must be installed through Unity Hub. iOS and macOS signing need a Mac.
Store requirements: `/cgs-core:release`.
