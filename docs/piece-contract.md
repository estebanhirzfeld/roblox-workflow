# Piece contract (systems library)

**Status (2026-11-30): zero pieces meet the verification bar below.** The pilot (`checkpoints`, in roblox-starter) passes `check-piece.sh` but is unsigned by the guardian and was not run in Studio. A piece is verified only when its own `VERIFIED.md` says so.

A **piece** is a reusable game system that has been built, tested and (when guarded) signed once, then copied into games and configured. The goal: a prompt assembles and configures proven pieces instead of generating them again. A piece that is not verified is not a piece.

## Layout (one folder per piece, copied as a unit into a game repo)
```
pieces/<piece-name>/
  PIECE.md            contract: what it does, API, remotes, attributes/tags, config keys, dependencies
  src/                Luau files with the Rojo layout the starter already uses (shared/server/client/build)
  tests/              Lune specs for pure logic (run offline) + optional Rehearse spec for real input
  src/shared/<Piece>Config.luau  every tunable value with its default (the game overrides it, never edits logic)
  VERIFIED.md         evidence: commit, date, check.sh result, lune result, guardian sign (if guarded), known gaps
```

## PIECE.md must state
1. **Purpose** in one sentence and the **return reason** it serves (design-lenses 2 and 6).
2. **Public API**: modules, functions, remotes (registered only through the shared `Remotes` API), attributes, tags.
3. **Config keys** with types, ranges and defaults.
4. **Guarded?** yes/no. Yes = touches data, purchases, currency, `Remotes`, or `Touched`/prompt/click rewards: needs guardian `sign` and re-sign after any edit.
5. **Dependencies**: starter modules it needs and other pieces; no hidden coupling to a specific game.
6. **Real input path**: how a real player triggers each step (walk onto, press, tap). Every validated entry point must be reachable by it.
7. **Known gaps**: what is not verified.

## Verification bar (all required before a piece enters the library)
- `sh tools/check-piece.sh <name>` (starter): copies the starter plus the piece to a throwaway game, runs `tools/check.sh` and the piece specs. Must end `PIECE_OK`.
- `bash tools/check.sh` ends `CHECK_OK` in a game that contains the piece.
- `lune run tests` passes, with real-input and hostile cases (non-number values, held jump, fast or airborne crossing, skipped step).
- Guarded: guardian `sign` on the exact commit, written by anyone; reachability proven by `grep` of call sites.
- Studio-verified at least once in Play by a scripted scenario that uses real input (movement, `user_keyboard_input` with a focus probe, or a Rehearse spec). Record Verified or Assumed.
- Restart-safe: after `RequestRestart` there is exactly one instance of everything the piece builds.
- No game-specific content (names, numbers, art) in the piece; check with `tools/check-global.sh`-style grep in its own folder.

## Assembly (what the operator does from a prompt)
1. Match the request to pieces (read each `PIECE.md`); list what is missing and must be written (and later extracted).
2. Copy pieces into the game, set the values in each piece's config module (`src/shared/<Piece>Config.luau`) from `docs/contracts.md` and `art/style.json`, wire remotes through `Remotes`.
3. Re-run the pieces' tests inside the game; any guarded piece that was edited is unsigned until `sign`.
4. Record each piece and its commit in the game's `docs/contracts.md`.

## Keep / discard (from odd/tasks/out-of-the-box.md S4)
Keep the library if the trial tycoon assembles >= 2 pieces in less operator time than writing them, and every piece's tests pass in the game. Discard if copying plus configuring costs more than writing, or if pieces cannot stay game-neutral.

## Candidate pieces (pilot first)
checkpoints (progress by server-polled position, real-input gated; from tycoon-mini 8912a84), session end/restart (starter), purchases (ProcessReceipt with ledger), data save (ProfileStore), droppers/collectors (tycoon), shop UI, rounds/lobby.
