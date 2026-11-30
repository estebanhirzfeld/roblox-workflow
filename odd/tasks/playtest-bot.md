# Deterministic playtest bot (layer 3: real player input)
Spike Rehearse against defects already known from the v3.1 run, then keep or discard it by the criteria below before any workflow change.
Research: Engram roblox/playtest-bot-research (Rehearse, driveblox input-focus gotcha, Luau Execution has no physics).

## Specs
S1 The bot is deterministic: "lo del bot de playtest, siempre y cuando sea determinista, si tiene que ir sacando screnshots controlado por un agente, no sirve, para eso que lo haga un humano". No screenshots and no model decision inside a run; pass/fail comes from game state and exit code.
S2 Keep/discard criteria for Rehearse (all measured on this Mac):
- K1 Runs: the CLI runs a trivial spec end to end against a Rojo-built place, exit code 0.
- K2 Catches H1: a spec "the player walks onto each pad in order, `Stage` reaches 4 and the session ends" FAILS on tycoon-mini 5a13333 (before the fix 0c532ab) and PASSES on 8912a84.
- K3 Catches M3: a held-jump / airborne crossing spec FAILS on 098f2e9 and PASSES on 8912a84, or the limit is documented (Rehearse notes held keys may not register in unfocused windows).
- K4 Flakes: 10 consecutive runs of the passing K2 spec on 8912a84 give 0 false failures without retries (record the count with and without `--retries`).
- K5 Cost: wall time per spec run recorded; target <= 60 s.
- K6 Input really arrives: a probe proves input reached the game; a run whose input never arrived reports "could not run" (exit 2), never pass.
- K7 Multiplayer: a 2-player spec runs (both players reach pad 1).
Keep if K1, K2, K4 and K6 pass. Discard (build our own harness) if K1 or K2 fails. K3, K5 and K7 decide how far it reaches.
S3 Safety: Rehearse is third-party (MIT, v0.2). Clone into its own new directory, read what the CLI and plugin execute before running them, pin the commit used. Nothing is installed into the starter or the global workflow during the spike.

## Tasks
T1 S3 clone + audit Rehearse, pin commit - inline - done: ~/Desktop/rehearse @ eb76de80842919a578bb99cd7f58eb3179bbae08; audit: no network calls; writes only $TMPDIR/rehearse-<token>.* ; kills only the Studio tree it launched (pgrep -f on its unique script path, children via -parentPid/-editpid); removes only its own recovery files. Needs plugin Rehearse.rbxm in the Studio plugins dir.
T2 S2 K1 - done: PASS. Rehearse example Lobby spec (2 players) on this Mac: exit 0, 2 passed, session 23.15 s, wall 36.4 s. Only noise: Roblox ChatScript SetCore startup errors on both clients (not Rehearse, not the game).
Note: Rehearse has no jump command. The K2/K3 driver is a `s.client` function moving the Humanoid on the client (ledge/step detection, or held jump), so physics and replication are the real client path (tycoon-mini-spike/rehearse-specs/Course.luau, runner tools/rehearse-at.sh <commit>).
T3 S2 K2-K7 specs and measurements - pending
T4 Verdict keep/discard + evidence in this doc - pending

## Log
L1 (user, 2026-11-30): "arranca por el bot, pero hace tu investigacion primero como se hace en la industria gamedev, hay repos etc"
L3 (user): authorized worktree ~/Desktop/tycoon-mini-spike (branch spike/rehearse) and clone ~/Desktop/rehearse; the CLI may open Studio.
L2 (user): chose "Spike con Rehearse primero (recomendado)".

## Handoff (2026-11-30, stopped for quota)
State:
- Done: research (Engram roblox/playtest-bot-research), T1 audit, K1 PASS. Plugin installed at ~/Documents/Roblox/Plugins/Rehearse.rbxm (delete the file to uninstall). Clone ~/Desktop/rehearse @ eb76de8. Worktree ~/Desktop/tycoon-mini-spike (branch spike/rehearse, base 8912a84). Spec rehearse-specs/Course.luau and runner tools/rehearse-at.sh are written but UNCOMMITTED in the worktree.
- Result on 8912a84 (fixed commit): K2 and K3 both FAIL with `fell before S1_P1` after ~1.5 s. Wall time 42 s, exit 1. Because the commit is the fixed one, this is a DRIVER defect, not a game defect. Hypotheses to check first: (a) the -40 fall threshold is relative to the world, and the sector or the spawn may sit at another height (read Spawn.Position.Y and use spawnY - 30); (b) the character is placed 4 studs above the pad (RESPAWN_LIFT) and is still airborne when the driver starts, so add a wait for FloorMaterial ~= Air before moving; (c) the 2-stud ledge probe fires the jump too early or too late for a 6-stud gap at WalkSpeed 16. Log root.Position every 0.25 s through a client `call` to see where it falls.
Next, in order:
1. Read the 8912a84 result. Both K2 and K3 must PASS there. If they fail, the driver is wrong, not the game: inspect `fell/stuck before <piece>` in the report and tune the ledge distance (2 studs), the step threshold (1.5) or the 8 s per-piece limit.
2. `sh tools/rehearse-at.sh 5a13333 --grep K2`: must FAIL (H1, Stage never advances). `sh tools/rehearse-at.sh 098f2e9 --grep K3`: must FAIL (M3, held jump skips pads).
3. K4: 10 consecutive runs on 8912a84 without --retries, count false failures; then with --retries 1.
4. K6: add a spec that proves the input arrived (e.g. a client `call` reads the Humanoid MoveDirection or the position delta after moveTo), and make "no movement" a could-not-run result, never a pass. Also note that the driver bypasses VirtualInput keys (focus gotcha) because it drives the Humanoid directly.
5. K7: a 2-player variant (s.players(2), both reach Checkpoint1).
6. Verdict keep/discard in T4. If kept: plan how Rehearse enters the starter (specs folder + Rojo mapping + a tools/rehearse.sh) and the skill (stage 10 and gate 2 use it), as a separate feature.
Afterwards (feature list from L3): layer 2 deterministic economy simulation (Lune / Luau Execution, no physics), Blender headless, market + fair monetization design (sell time, convenience and cosmetics; no blocked progress, fake urgency or paid random items without odds), game-design lenses for the critic, then a trial game, a REAL tycoon (data, purchases, rejoin), to keep/discard each capability.
Pending human decisions from v3.1: merge feat/v3-1-evidence (this repo) and fix/v3-1-evidence (roblox-starter), push the starter (the template is cloned from GitHub), re-run sh tools/install-global.sh.

## Driver iteration log (2026-11-30, after "seguí")
Worktree commit on spike/rehearse (Course.luau + tools/rehearse-at.sh). Still FAILING on the fixed 8912a84, so still a driver problem; K2/K3 against 5a13333 / 098f2e9 not run yet.
Findings (each one verified by a run):
1. `fell before S1_P1` was the driver. The character stood on the spawn pad but never jumped: `hum.Jump = true` has NO effect because the default client control script overwrites it every frame (state stayed `Running`). Use `hum:ChangeState(Enum.HumanoidStateType.Jumping)`. This matters for any bot that drives a real client Humanoid.
2. Calling ChangeState(Jumping) while airborne launches the character (y=385). Only jump when `FloorMaterial ~= Air`.
3. Fall threshold must be relative to the spawn height, and the driver must wait to stand on the pad first (the character can spawn before the sector exists).
4. Ledge probe 1 stud ahead jumps at the right moment for 6 stud gaps (Stage 1 passes). A "step up" rule that fires 14 studs early is wrong; removed.
Current state: K2 passes S1, S2_P1, S2_P2 and gets `stuck before S2_P3` (y=4, z=-106, Air): the gap-8 / +3 step is the marginal jump; the jump from 1 stud before the edge probably falls just short. Try jumping at 0.5 stud, or sprint (WalkSpeed is the server's measured max, do not change it) and look at the trace around z=-98..-106.
K3 (bunny-hop on checkpoint pads) fell leaving Checkpoint1: hop mode keeps jumping while it walks toward the next piece and drifts off the edge. A real M3 case should hop IN PLACE on the pad for ~1 s, then continue; implement that (hold position with MoveTo to the pad center while hopping, then release).
Honest note on the keep/discard question: Rehearse itself works (K1 PASS). What costs time is that a Humanoid driver for a precision-platforming course is its own piece of engineering. Weigh that when deciding keep/discard; a precise movement bot may be better served by a server-side scripted path than a client walker.
