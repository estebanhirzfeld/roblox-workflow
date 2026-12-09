# Contracts (single source of truth; change this first, then code)

One page at station 0, filled in fully before station 1. Specific game facts live here, never in skills or agents.

## Game
- Proven loop (cite the `roblox-trends` evidence) + unique twist:
- Core loop in one sentence (action -> feedback -> reward -> new capability):
- Return reason (why the player comes back tomorrow):
- Monetization stance (human's choice): `fair` | `aggressive` (see design-lenses 7). Nothing sold / what is sold:
- Time boxes (override the defaults only if the human says so):

## Module APIs
One block per module: path, owner (builder/guardian), public functions with argument and return types, dependencies.

## Remotes register API
Remotes are registered only through the shared `Remotes` API. Per remote: name, direction, payload types, server validation (type, range, rate, state), who may fire it.

## Attributes and tags
Name, type, owner, who reads/writes, replication notes.

## Guardian-owned list
Paths that are guarded (data, purchases, currency, `Remotes` validation layer, Touched/ProximityPrompt/ClickDetector reward handlers). Anyone else touching them leaves them UNSIGNED.
-

## Session Scenario
Exact scripted steps from join to reset (plus rejoin if the game saves anything). Every step names the REAL player input that triggers it (walk onto, jump across, press a key, tap a button) and the observable result. A scenario driver uses that input; it never calls a validated entry point (remote handler, claim function) directly.

| # | Real input | Observable result |
|---|---|---|
| 1 | | |

Hostile cases (next to the happy path): held jump, fast/airborne crossing, diagonal approach, skipping a step, non-number or out-of-range payloads, double fire, rejoin mid-step.

| # | Hostile input | Expected result |
|---|---|---|
| H1 | | |

## Allowed edit surfaces per builder
Disjoint; one writer per path. A builder returns `files_changed` and `diff_stat`; the parent rejects an empty or out-of-surface diff.

| Builder / task | Allowed edit surfaces |
|---|---|
| | |

## Station 5 metric window and thresholds (declared BEFORE publish)
Source: Creator Hub analytics + `AnalyticsService` events instrumented at station 1.
- Window (days of live data, 3-7 typical):
- Metrics and thresholds (kill / iterate / scale) for D1, D7, play time, bounce, CTR: 
- Note: manifesto figures are heuristics, not gates; set thresholds from the human's own targets.
- Events instrumented at station 1:
