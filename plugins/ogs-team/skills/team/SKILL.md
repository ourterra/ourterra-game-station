---
name: team
description: Run studio roles as subagents on one feature. Uses more usage.
argument-hint: "<feature>"
disable-model-invocation: true
---

# Team

Feature: $ARGUMENTS

Use this only for work that truly needs several viewpoints. Each subagent starts without this conversation and uses extra usage; say so and confirm the roster before starting.

1. Write a brief for the agents: goal, constraints, files to read, expected output.
2. Typical chains:
   - **Feature**: game-designer → technical-director → gameplay-programmer → code-reviewer → qa-engineer.
   - **Level**: level-designer → technical-artist → performance-analyst.
   - **Polish**: art-director, audio-designer and ui-ux-designer review in parallel.
   - **Release**: qa-engineer, privacy-security-reviewer and release-manager.
3. Run independent reviews in parallel, dependent steps in order.
4. Agents cannot ask the person. Collect their open questions and ask them yourself.
5. Merge results, name disagreements, and let the person decide before changes are applied.
