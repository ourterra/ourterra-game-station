---
paths:
  - "**/test/**"
  - "**/tests/**"
  - "**/Tests/**"
  - "**/*.test.*"
  - "**/*_test.gd"
  - "**/test_*.gd"
  - "**/test_*.py"
  - "**/test_*.lua"
---

# Tests

- A regression test must be seen failing before the fix.
- Deterministic: fixed seed, fixed time step, no network, no dependence on frame rate.
- A runner that did not start or found zero tests is a failure, not a pass.
- Test behavior and acceptance criteria, not private implementation details.
