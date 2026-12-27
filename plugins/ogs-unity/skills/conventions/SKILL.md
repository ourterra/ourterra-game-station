---
name: conventions
description: Unity 6 C# game code conventions and pitfalls. Use when writing or reviewing Unity code.
---

# Unity conventions

Follow the project's existing conventions first. Where there are none:

## Layout

- `Assets/_Project/{Art,Audio,Prefabs,Scenes,Scripts,Settings}`; third-party packages stay where
  they install themselves.
- One assembly definition per feature plus an editor and a test assembly: faster compiles and
  visible dependencies.

## Code

- `[SerializeField] private` fields, not public ones. Renaming a serialised field needs
  `[FormerlySerializedAs("oldName")]`, or scenes lose the value.
- Cache components in `Awake`; no `Find`, `GetComponent` or LINQ in per-frame code.
- Input and visuals in `Update` with `Time.deltaTime`; physics in `FixedUpdate`.
- Reset static state for play mode without domain reload:
  `[RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]`.
- Async work with `Awaitable` and `destroyCancellationToken`.
- Data in ScriptableObjects; runtime changes to them persist in the editor, not in builds.
- `renderer.material` creates a copy per renderer; use shared materials or property blocks on
  purpose.

More detail and an example component: [references/code.md](references/code.md).

## Editor and assets

- Never write `.meta`, `.unity` or `.prefab` files by hand while an editor is available.
- Verify API names against the installed version (official Unity plugin or documentation);
  Unity 6 renamed and removed a lot (`velocity` to `linearVelocity`, `FindObjectOfType` to
  `FindFirstObjectByType` or `FindAnyObjectByType`, Cinemachine 3 `CinemachineCamera`).
