# Security

## Report a problem

Please report it privately: open the **Security** tab of this repository and choose
**Report a vulnerability**. Do not put details of a vulnerability in a public issue. If the button
is missing, open an issue that only asks for a private contact.

Only the latest version gets fixes.

## What the plugins do on your computer

- `ogs-core` runs three small Python hooks inside Claude Code: a project summary when a session
  starts, a guard that stops edits to secrets and generated files, and a syntax check of edited data
  files. They read your project and do not use the network.
- The other scripts run only when a skill or you call them. `ogs-assets` talks to ComfyUI on your own
  computer unless you give it another address.
- Skills can suggest installing tools from their official sources. Claude Code asks before it runs
  a command, unless you have allowed that command.

## Install only from here

The only source is `ourterra/ourterra-game-station`. Forks and copies are not checked by this project.

## How changes get in

- Only the owner can write to this repository. Everybody else proposes changes in a pull request.
- Automatic checks of a pull request run with a read-only token and without secrets.
- The actions used by the workflows are pinned to exact commits.
- Tests refuse hidden characters, commands embedded in skills, downloads piped into a shell and
  workflows with more rights than reading.
