---
name: conventions
description: Bevy 0.20 ECS conventions and pitfalls. Use when writing or reviewing code for the Bevy game engine in Rust.
---

# Bevy conventions

Project conventions win over these. Verified with Bevy 0.20.1. Check the installed version before using any API.

## Structure

- `main.rs`: the app and its plugins. `game.rs`: components, resources, states and rules. `view.rs`: camera, sprites, text, input.
- One plugin per feature.

## ECS

- Components are data; systems are functions; shared values are resources.
- Buffered communication is a message: `#[derive(Message)]`, `app.add_message::<T>()`, `MessageWriter`, `MessageReader`.
- Reactions that should run at once are observers: `#[derive(Event)]` with `add_observer` and `On<T>`.
- `Added<T>` and `Changed<T>` let the view react to the rules without the rules knowing about rendering.
- `Single<...>` skips the system unless exactly one entity matches; use `Query` when zero or many is normal.
- Screens and phases are `States` with `OnEnter`, `OnExit` and `run_if(in_state(..))`.
- Commands apply later: an entity spawned in one system may not be visible to the next one in the same schedule unless they are chained.

## Time

- Simulation in `FixedUpdate`; its `Res<Time>` is the fixed step.
- Input pressed in one frame can be missed or seen twice by fixed systems: read devices in `PreUpdate` into a resource.

## Build settings

- `[profile.dev] opt-level = 1` and `[profile.dev.package."*"] opt-level = 3`, or debug builds crawl.
- Turn on only the features you use (`default-features = false`, `features = ["2d"]`).
- `bevy/dynamic_linking` speeds up rebuilds; pass it on the command line, never ship with it.
- Commit `Cargo.lock` for a game.
