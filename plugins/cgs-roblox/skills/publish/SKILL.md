---
name: publish
description: Publish a Roblox game and meet the current rules for letting others play it.
---

# Publish a Roblox game

## Before

1. `cgs-roblox:test` passes and a multiplayer playtest in Studio is clean.
2. `cgs-core:licenses` passes; use only assets the person may use.
3. No API keys or cookies in the project.

## Publish

In Studio: **File > Publish to Roblox**. The first publish creates a private experience that only the owner can play.

## Let others play

These rules change often. Read the official page before promising anything: https://create.roblox.com/docs/production/publishing/kids-and-select

Checked in December 2026:

- **Players aged 16 and over:** account at least 2 days old and in good standing, age check (face estimation or ID), and the content questionnaire.
- **Players under 16 as well:** in addition 2-step verification, a content rating of Minimal, Mild or Moderate, Roblox Plus or Premium for 2 months or a refundable fee per game, and an evaluation period with players aged 16 and over.

The person does these steps in their own account. Never ask for their password, cookie or ID document.

## With students

Age checks process a face scan or an ID document. Keep school projects private or test them in Studio, and ask the school's data protection officer before students verify accounts.

## Automated uploads

`rojo upload` can publish from CI with an Open Cloud API key. Create the key with only the scopes it needs, keep it in the CI secret store, and read the Rojo release notes: the required scopes changed in Rojo 7.8.
