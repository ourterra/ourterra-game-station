---
name: addons
description: Add vetted Godot add-ons such as Terrain3D, Voxel Tools, Effekseer and gdUnit4, with licenses.
---

# Godot add-ons

Check what Godot already does before adding anything: Jolt physics, navigation meshes (built on Recast), GPU particles, MultiMesh and HLOD are built in.

| Need | Add-on | License | Source |
|---|---|---|---|
| Large sculpted terrain with texture painting and LOD | Terrain3D | MIT | github.com/TokisanGames/Terrain3D |
| Voxel or smooth destructible terrain | Voxel Tools (godot_voxel) | MIT | github.com/Zylann/godot_voxel |
| Complex VFX authored in an editor | Effekseer for Godot 4 | MIT | github.com/effekseer/EffekseerForGodot4 |
| Unit and scene tests | gdUnit4 | MIT | github.com/godot-gdunit-labs/gdUnit4 |
| Simpler unit tests | GUT | read its LICENSE | github.com/bitwes/Gut |

## Adding one

1. Ask before installing: name, version, license, source, and whether it has native code (GDExtension) for every target platform. Web and iOS need builds for those platforms, which many extensions do not ship.
2. Use the project's release page, not a copy from elsewhere. Pick the release that names your Godot version. If none does, say so and test before relying on it.
3. Copy only the `addons/<name>/` folder. Keep its LICENSE file.
4. Enable it in Project Settings > Plugins (editor plugins only).
5. Record it in `assets/ledger.csv` or `THIRD_PARTY_NOTICES.md` with the version.
6. Run `cgs-godot:test` and open the editor once to see its messages.

## Checked in December 2026

- Terrain3D 1.1.0 lists Godot 4.5 to 4.8 and later. Check the platform notes for mobile and web before choosing it.
- gdUnit4 release 6.2.3 predates 4.8; the 7.0 line tests 4.8.
- Effekseer for Godot 4 release 1.80.7. Verify it has binaries for your target before adding.

Versions move: confirm on the release page before you install.
