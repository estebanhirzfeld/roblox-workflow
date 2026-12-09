# roblox-workflow

Gentle Shell workflow for building Roblox games: the `roblox-fastfood` line (6 time-boxed stations) with the `roblox-manifesto` criteria, the five `roblox-*` agents, the game bootstrap command and the model-profile notes.

Each game is its own repo, created from the [roblox-starter](https://github.com/estebanhirzfeld/roblox-starter) template. This repo holds only the workflow, not game code.

## Install or update

```sh
sh tools/install-global.sh
```

It runs `tools/check-global.sh` first, copies everything it is about to replace to `~/.gentle-shell/agent/.roblox-workflow-bak-<time>/`, then installs:

- the 17 own skills (every folder in `global/skills/`, listed below) to `~/.agents/skills/`
- retires third-party and superseded Roblox skills from `~/.agents/skills/`, each copied to the backup first: `roblox-gentle-pipeline`, `roblox-economy-monetization`, every `scenario-roblox-*` and the design pack (`roblox-exito`, `roblox-game-ideas`, `roblox-genre-patterns`, `roblox-game-ux`, `roblox-world-level-design`, `roblox-animation-audio-feedback`, `roblox-economy-balancing`, `roblox-policy-compliance`, `roblox-quest-progression-systems`, `roblox-retention-monetization`). Any other skill, and any project's `.agents/skills`, is never touched
- `global/agents/roblox-*.md` to `~/.gentle-shell/agent/agents/`
- `tools/new-game.sh` to `~/.local/bin/roblox-new-game`

`sh tools/test-all.sh` runs everything deterministic here (guard, installer syntax, an installer run against a temporary HOME (17 skills installed, retired ones backed up and removed, unrelated skills untouched), 24 trends tests, the economy sim including a case that must fail, and the Blender prop round trip) and ends with `ALL_OK`.

Edit the files here, never the installed copies, then re-run the installer.

## Skills

| Skill | Purpose |
|---|---|
| `roblox-fastfood` | Run/plan the line: 6 stations, rules, gates, contract template, design lenses, Blender templates |
| `roblox-manifesto` | Design criteria from the manifestos (pillars, polish, CTR, human plugin kit) |
| `roblox-polish` | Station 2 checklist: juicy button, tutorial prompt, feedback, visual fixes |
| `roblox-launch` | Analytics instrumentation, storefront (icon, thumbnails, publish) and register metrics |
| `roblox-luau` | Luau language and idioms |
| `roblox-architecture` | Project layout, sync/build toolchain, tests and review |
| `roblox-data` | DataStores, session locking, purchases and receipts |
| `roblox-networking` | Remotes, server validation and anti-exploit |
| `roblox-ui` | HUD, menus, responsive layout and input |
| `roblox-gameplay` | Core loop, rounds, combat, NPC AI and collisions |
| `roblox-world` | Primitive-first building, lighting, terrain and planned asset uploads |
| `roblox-performance` | Profiling, budgets and mobile performance |
| `roblox-studio-mcp` | Operator protocol for driving Studio through MCP |
| `roblox-feel` | Animation, audio, VFX and juice |
| `roblox-policy` | Platform policy and compliance checks |
| `roblox-trends` | Deterministic market collectors and reports |
| `roblox-economy` | Fair economy and monetization design plus a Lune economy sim |

## Start a game

In Gentle Shell with the `roblox` profile, say you want to make a Roblox game. The skill asks whether to create a new game from the starter template, asks for the name and the visibility, and runs:

```sh
roblox-new-game my-game            # private by default, cloned to ~/Desktop/my-game
roblox-new-game my-game --public
roblox-new-game my-game --dry-run  # show what would happen
roblox-new-game my-game --here     # create it in the CURRENT folder: keep this session, no re-open
roblox-new-game my-game --here --local  # no GitHub: copy the local starter and git init
```

Then open Gentle Shell in `~/Desktop/my-game` and continue from station 0 (Order).

## Contents

| Path | What |
|---|---|
| `global/skills/roblox-fastfood/SKILL.md` | Fastfood line: stations 0-5, rules R1-R7, blocking gates, evidence layout |
| `global/skills/roblox-manifesto/SKILL.md` | Design criteria condensed from the manifestos (pillars, polish, CTR, plugin kit) |
| `global/agents/roblox-*.md` | art director, asset artist, builder, critic, guardian |
| `tools/check-global.sh` | Fails on game-specific content or pinned models |
| `tools/install-global.sh` | Installs the skills, the agents and `roblox-new-game`, with a backup |
| `tools/test-all.sh` | All deterministic checks, ends `ALL_OK` |
| `docs/piece-contract.md` | What a reusable verified piece is (today zero pieces meet the bar) |
| `global/skills/roblox-economy/` | Fair monetization rules + deterministic economy simulation |
| `global/skills/roblox-trends/` | Collectors (Roblox, DevForum, Rolimons, YouTube) and reports; the model only analyzes |
| `tools/new-game.sh` | Creates a game repo from the starter template: clones it, or fills the current folder with `--here`, or copies the local starter with `--local` |
| `docs/profile-roblox.md` | Paste-ready `roblox` profile and fallbacks (the config file is human-controlled) |
| `odd/tasks/` | Specs and evidence for each workflow version |
