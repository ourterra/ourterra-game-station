---
name: security
description: Audit secrets, netcode, saves, dependencies and release build settings.
argument-hint: "[area]"
---

# Security audit

Area: $ARGUMENTS

1. **Secrets**: keys, tokens, keystores and certificates in the working tree and in git history. Report locations only, never print the values. A leaked secret must be rotated, not just deleted.
2. **Network**: server authority, input validation, rate limits, TLS, no credentials in the client.
3. **Files**: saves and mods treated as untrusted input; no deserialization that can instantiate scripts or classes (in Godot avoid loading untrusted `.tres`/`.res` or using `str_to_var` with objects).
4. **Web**: no `eval` or `innerHTML` with user data, pinned dependency versions, Content Security Policy where hosting allows.
5. **Dependencies and plugins**: origin, license, maintenance, what they run at build time.
6. **Release build**: debug menus, cheat keys and remote consoles disabled.
7. **AI and editor bridges** (Unity or Unreal MCP servers): local only, no port forwarding, stop them when not in use.

Rank findings by impact and likelihood with a concrete fix.
