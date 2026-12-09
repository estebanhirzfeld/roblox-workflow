# roblox-workflow

Gentle Shell workflow for building Roblox games: the `roblox-fastfood` line (6 time-boxed stations) with the `roblox-manifesto` criteria, the five `roblox-*` agents, the game bootstrap command and the model-profile notes.

Each game is its own repo, created from the [roblox-starter](https://github.com/estebanhirzfeld/roblox-starter) template. This repo holds only the workflow, not game code.

## Install or update

```sh
sh tools/install-global.sh
```

It runs `tools/check-global.sh` first, copies everything it is about to replace to `~/.gentle-shell/agent/.roblox-workflow-bak-<time>/`, then installs:

- skills (whole folders) to `~/.agents/skills/`: `roblox-fastfood` (with design lenses, the contract template, `templates/blender/` and the archived 15-stage pipeline), `roblox-manifesto` (design criteria), `roblox-economy-monetization` (with the Lune economy sim) and `roblox-trends` (collectors, reports and tests)
- `global/agents/roblox-*.md` to `~/.gentle-shell/agent/agents/`
- `tools/new-game.sh` to `~/.local/bin/roblox-new-game`

`sh tools/test-all.sh` runs everything deterministic here (guard, installer syntax, 24 trends tests, the economy sim including a case that must fail, and the Blender prop round trip) and ends with `ALL_OK`.

Edit the files here, never the installed copies, then re-run the installer.

## Start a game

In Gentle Shell with the `roblox` profile, say you want to make a Roblox game. The skill asks whether to create a new game from the starter template, asks for the name and the visibility, and runs:

```sh
roblox-new-game my-game            # private by default
roblox-new-game my-game --public
roblox-new-game my-game --dry-run  # show what would happen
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
| `global/skills/roblox-economy-monetization/` | Fair monetization rules + deterministic economy simulation |
| `global/skills/roblox-trends/` | Collectors (Roblox, DevForum, Rolimons, YouTube) and reports; the model only analyzes |
| `tools/new-game.sh` | Creates a game repo from the starter template and clones it |
| `docs/profile-roblox.md` | Paste-ready `roblox` profile and fallbacks (the config file is human-controlled) |
| `odd/tasks/` | Specs and evidence for each workflow version |
