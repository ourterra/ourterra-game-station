# Game Station Team (`cgs-team`)

Twenty studio roles as Claude Code subagents: creative director, technical director, producer, game, level and narrative designers, art director, technical artist, UI/UX and audio designers, gameplay, systems, AI and network programmers, QA engineer, performance analyst, release manager, localization lead, privacy and security reviewer and a teacher.

Optional on purpose. Every installed role adds its description to every turn, so install this plugin only if you work with subagents. The code reviewer ships in `cgs-core`.

## Install

Add the marketplace once (see the repository README) and install `cgs-core` first, then:

```
/plugin install cgs-team@claude-game-station
```

## Use

```
/cgs-team:team <feature>
```

or ask for one role by name, for example "let the technical director review this plan".

Subagents start without your conversation and use extra usage. They cannot ask you questions; they report open questions back.
