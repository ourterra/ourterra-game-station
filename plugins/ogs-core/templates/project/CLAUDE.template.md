# {{PROJECT_NAME}}

A game built with Ourterra Game Station.

## Facts
- Engine: {{ENGINE}} (keep this exact version; upgrade only on purpose)
- Platforms: {{PLATFORMS}}
- Language of code and comments: English
- Performance targets: see `design/performance-budget.md`

## Commands
- Run: {{RUN_COMMAND}}
- Test: {{TEST_COMMAND}}
- Export or build: {{BUILD_COMMAND}}

## Where things live
- `design/`: brief, system designs, decisions, art bible, budgets
- `production/`: plan, bugs, playtests, reviews, release notes
- `assets/ledger.csv`: origin and license of every asset

## How we work
1. Question, options, my decision, draft, my approval. Show a plan before changes that touch many files.
2. Tunable numbers live in data files. User-facing text goes through translation keys.
3. Test or run what you change. Say NOT CHECKED for anything that was not executed.
4. Every new asset gets a ledger row with its real source and license. Never invent one.
5. Do not commit, push, publish or upload without my explicit approval.
