# Roblox workflow v3.1 (evidence from the first real starter run)
Apply the [workflow] and [workflow: starter] findings of the first run of the starter in Studio to the global skill/agents (this repo) and to the starter template (~/Desktop/roblox-starter).
Evidence (read-only source): ~/Desktop/tycoon-mini/docs/v3-evidence.md, quoted verbatim below.

## Specs

S1 Starter, JuiceKit: "`src/client/JuiceKit.client.luau` (LocalScript) and `src/client/JuiceKit.luau` (ModuleScript) both map to an instance named `JuiceKit`; `script.Parent.JuiceKit` returns the LocalScript itself." Fix: "rename to `JuiceKitStart.client.luau` + `WaitForChild("JuiceKit")`".
S2 Starter, session: "`SessionService` has no external "end session" API: its timer kept overwriting `SessionTimeLeft` after another service ended the run." Also "start session before respawn" (tycoon-mini 0c532ab). Fix: timer stops when `SessionState ~= "running"`, an external end entry point, `startSession()` before respawning characters.
S3 Starter, ignore + project: "`*.rbxl.lock` not ignored"; "`FallenPartsDestroyHeight` is not script-writable (must be a Rojo property)".
S4 Starter, lighting: "LightingApplier overwrites Edit values on every Play start and does not manage Sky". Fix: optional `lighting.Sky` block applied as a singleton; document that `art/style.json` is the source of truth and Edit-only changes are overwritten in Play.
S5 Starter README: "LightingStyle cannot be set from MCP" is false here" -> human step only when a Play read does not match.
S6 Skill, stage 0: "the SKILL still points at `~/Desktop/roblox-starter`"; "no "rojo alive" probe"; LightingStyle note corrected; project name/title renamed in slice 0.
S7 Skill, scenarios: "scenarios must specify HOW the player triggers each step (walk, press), never call the validated entry point"; "Scenario scripts that call the validated entry point, or walk instead of jumping, pass over real defects."
S8 Skill, fun: "v3 has no "fun" gate ... Proposal: explicit human fun verdict at stages 3 and 12".
S9 Skill + builder agent, numbers: "builder numbers in style.json must be "unverified until a capture""; "the builder's handoff should carry the capture requirement"; "Edit-mode captures are not representative of Play".
S10 Skill + guardian agent, signing: "a guarded module written by a non-guardian must count as unsigned until `sign`"; "The flow cannot rely on the author's own verification."; H1 was found by "Independent signer + `grep` for call sites".
S11 Skill, single writer: "no single-writer lock (a `/btw` side thread wrote code)"; "A side question should open without write authority."
S12 Skill, dark looks: "Dark games MUST change `art/style.json` at stage 2 before any look capture".

## Tasks
T1 S1-S5 starter fixes + README (repo ~/Desktop/roblox-starter, branch fix/v3-1-evidence) - inline - commit: roblox-starter 1412526 (check OK, lune 45/45, rojo build OK; Studio runtime not exercised)
T2 S6-S12 skill + builder/guardian agents + this doc (this repo, branch feat/v3-1-evidence) - inline - commit: this branch (check-global GLOBAL_OK; text-only, not exercised by a game run)

## Log
L1 (user, 2026-11-30): "Aplicar v3.1 (workflow + starter)" - "Cambios al SKILL/agentes acá y fixes del starter en ~/Desktop/roblox-starter, con commits por unidad".
L3 (user, 2026-11-30, mid-T1): "creo que vale la pena seguir con lo que te plantee de out of the box y luego hacer una prueba para ver que se queda y que se descarta". Decision: finish v3.1 first. Capabilities for the next feature: bot de playtest, Blender headless, mercado + marketing, lentes de game design, with: "mercado y marketing tiene que ver mas tambien en como se disena el juego para la rentabilidad, piensa y propone mecanismos de recompensas, puntos de dolor y demas para anadir compras en robux dentro del juego, lo del bot de playtest, siempre y cuando sea determinista, si tiene que ir sacando screnshots controlado por un agente, no sirve, para eso que lo haga un humano".
L2 Out of scope, recorded open: repeating `ContentId rbxassetid://203785492` warning (origin unknown); `WireframeHandleAdornment` rendered nothing (undiagnosed); the `/btw` write authority is a Gentle Shell harness defect, not fixable here; stages 6, 7, 10-14, DataStore, purchases, rejoin, phone and multiplayer remain unvalidated.
L4 (2026-11-30): assess workflow 01fa7eb = medium, review not due. assess starter 1412526 escalated item 6 (SessionService runtime has no automated test) = high, review due + independent verifier. Human declined the native review for this candidate and declined launching the verifier in ~/Desktop/roblox-starter. Starter commit stands self-verified only (check.sh CHECK_OK, lune 45/45, rojo build tree checked); SessionService EndSession/timer/restart order and the Sky block are unverified until a Studio run.
