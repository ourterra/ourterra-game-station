---
name: build
description: Cook and package an Unreal game from the command line with BuildCookRun.
argument-hint: "<platform>"
disable-model-invocation: true
---

# Unreal builds

Arguments: $ARGUMENTS

```bash
"$UE/Engine/Build/BatchFiles/RunUAT.sh" BuildCookRun -project="$PWD/Game.uproject" \
  -platform=Mac -clientconfig=Development -build -cook -stage -pak \
  -archive -archivedirectory="$PWD/Builds"
```

- Windows: `RunUAT.bat`, `-platform=Win64`. Linux: `-platform=Linux`.
- Android: `-platform=Android`; the Android SDK and NDK versions must match the engine version
  (`Turnkey` sets them up). iOS: `-platform=IOS` on a Mac with Xcode and a signing profile.
- Release builds: `-clientconfig=Shipping`. Keep signing passwords out of the project files.
- The first cook takes long; report the exit code and the first real error from the log, not
  the last line.

Store requirements: `/cgs-core:release`.
