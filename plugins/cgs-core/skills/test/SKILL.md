---
name: test
description: Run or write tests with the right runner for the engine.
argument-hint: "[scope]"
---

# Test

Scope: $ARGUMENTS

1. Find the existing setup (GUT or gdUnit4, Unity Test Framework, Unreal Automation, Vitest, Playwright, `cargo test`, `unittest`, plain `luajit` test files) and its command in `CLAUDE.md`. If none exists, propose one via the engine plugin's test skill.
2. Test rules and formulas as plain code first; scene tests for wiring; play-mode or browser tests for the critical path.
3. For a bug: write the failing test, watch it fail, fix, watch it pass.
4. Make tests deterministic: seeded randomness, fixed time step, no dependence on frame rate or network.
5. A flaky test is a bug: run it repeatedly, find the cause (timing, order, shared state, randomness), fix it. Do not hide it with retries or delete it.
6. Report the command, exit code and counts. A runner that did not start, found zero tests, or crashed is a FAILURE or NOT CHECKED, never a pass.
