---
name: licenses
description: Check asset licenses against the ledger and write CREDITS.md.
argument-hint: "[--write-credits]"
---

# License audit

Arguments: $ARGUMENTS

1. Run:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/license_audit.py" --root . 
```

On Windows use `py -3` instead of `python3`.

Add `--write-credits` to create `CREDITS.md` from the ledger.

2. Fix findings with the person: add missing ledger rows (never invent a source or license; ask), remove or replace assets that cannot be redistributed, note required attribution.
3. Also check code dependencies and engine add-ons (`addons/`, `Packages/manifest.json`, `Plugins/`, `package.json`).
4. Flag for an open-source release: non-commercial (NC) or no-derivatives (ND) terms, "free for personal use", assets from stores whose license forbids redistributing the raw files (for example Mixamo, Unity Asset Store, Fab and most paid packs), and fonts without an embedding license.

The audit checks records, not ownership: it cannot prove that a file really comes from the source written in the ledger.
