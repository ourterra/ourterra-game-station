---
paths:
  - "**/net/**"
  - "**/network/**"
  - "**/multiplayer/**"
  - "**/*network*"
  - "**/*multiplayer*"
---

# Networking

- The server or host is authoritative; validate every message from clients.
- Decide reliability and rate per message; keep a bandwidth budget.
- Test with latency, jitter and packet loss, not only on localhost.
- No secrets in the client; no personal data beyond what the game needs.
