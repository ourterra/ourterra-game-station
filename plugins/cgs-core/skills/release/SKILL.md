---
name: release
description: "Release or publish: web, iOS, Android, macOS, Windows, Steam, itch.io."
argument-hint: '[platform] [version]'
---

# Release

Target: $ARGUMENTS

Read [store and platform requirements](references/stores.md) for the target first, then check the linked official page: the rules change often.

1. Preconditions: milestone passed, no open S1 or S2 bugs, license audit clean (`/cgs-core:licenses`), privacy answers ready (`/cgs-core:privacy`), version bumped.
2. Build with the engine plugin's export or build skill. Record the exact command in `production/release.md`.
3. Per platform:
   - **Web**: compressed size and load time, HTTPS, correct MIME types (`application/wasm`), cache and service worker update behavior.
   - **iOS / iPadOS**: Mac with Xcode, signing, privacy manifest, icons, test on a device or TestFlight.
   - **Android**: signed AAB, target API level, permissions, test on a device.
   - **macOS**: signing and notarization outside the store.
   - **Windows**: test the zip or installer on a clean machine.
4. Smoke test the built artifact, not the editor.
5. Tag, write release notes (`/cgs-core:changelog`), keep the previous build for rollback.

## Hotfix or day-one patch

1. Reproduce on the released build and record the version players have.
2. Branch from the release tag, fix only that problem, add a regression test.
3. Check that existing save files still load.
4. Bump the patch version, build, smoke test, write patch notes; keep the previous build to roll back to.
5. Stores may review updates; plan for the delay and merge the fix back to the main branch.

Upload, publish or submit only after the person approves that specific action. Never ask for store passwords or signing keys in chat; the person enters them in the tool or CI secret store.
