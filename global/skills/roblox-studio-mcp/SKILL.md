---
name: roblox-studio-mcp
description: "Trigger: driving Roblox Studio from an agent through the Studio MCP server (connect, tools, execute_luau, Edit vs Play datamodels, playtest, console, screen/video capture, input simulation, save_place, MCP permissions), the Studio sync probe before a station, or handing Studio to the asset artist. Operator-only; code idioms live in roblox-luau."
---

# Studio via MCP (operator protocol)

Serves the fastfood OPERATOR (R2: only Studio driver), the sync probe before every Studio station, and evidence R6 for gates R5 a (console), b/d (loop, first minute), c (phone HUD). Tool names and arguments below come from the connected server's own schemas and the Studio MCP docs (`## Sources`); the tool set changes with Studio versions: read the live tool list, do not assume. Workflow rules (not Roblox documentation) are marked [workflow].

## Connect (human step)
Studio > Assistant > ... > Manage MCP Servers > Enable Studio as MCP server (green indicator = a client is connected). Quick connect covers Claude Code, Claude Desktop, Codex CLI, Cursor, Gemini CLI, VS Code, Antigravity; otherwise run `/Applications/RobloxStudio.app/Contents/MacOS/StudioMCP` (macOS) or `cmd.exe /c %LOCALAPPDATA%\Roblox\mcp.bat` (Windows) as a stdio server named `Roblox_Studio`. Restart Studio and the client if tools do not appear. Connected clients can read and modify open places: only trusted clients.

## Every call
- `studio_id` is required: `list_roblox_studios` first (id, name, `mode` Edit/Play, place/file info). Several windows may be open: choose by name, confirm with the user before modifying their game, say which place you touched.
- `datamodel_type` (`Edit` | `Client` | `Server`) on code/tree/edit tools. In Play use `Client`/`Server`; `Edit` is rejected while playing. Call `get_studio_state` when unsure.

## Tools (live server, Studio of this machine)
| Group | Tools |
|---|---|
| Explore | `search_game_tree` (path/class/keyword filters, `max_depth` default 3, max 10; keep it narrow), `inspect_instance`, `script_search` (fuzzy name), `script_grep` (query is a Luau pattern: escape `[` `(` with `%`; <= 50 matches), `script_read` (dot path, line ranges) |
| Edit | `multi_edit` (atomic ordered edits on one script; creates it with `className` + first edit `old_string: ""`; `datamodel_type` Edit) |
| Run | `execute_luau` |
| Playtest | `start_stop_play` (`is_start`), `get_console_output`, `screen_capture` (`capture_id` required, optional `camera_position` + `look_at_position`), `video_capture` (`is_start` true/false; returns file paths), `character_navigation` (x,y,z or `instance_path`, speed 0.1-10), `user_keyboard_input`, `user_mouse_input` |
| Save | `save_place` (never publishes) |
| Assets | `search_asset`, `insert_asset`, `upload_image`, `store_image`, `generate_mesh/material/texture/animation/avatar/scene`, `generate_procedural_model` + `wait_job_finished` |
| Knowledge | `list_roblox_skills` / `get_roblox_skill` (Roblox-authored guides: `rbx-debug`, `rbx-perf-profiling`, `rbx-scene-analysis`, `rbx-unit-test`, `rbx-device-simulator-lua`, `rbx-network-simulator`, `rbx-open-cloud-usage`, `rbx-permissions`, `rbx-import-asset`, ...), `http_get` (allow-listed Roblox docs URLs ending `.md`) |
| Other | `subagent` (types listed in its schema, e.g. explore), `open_cloud_invoke`, `list_plugin_actions`/`open_plugin`, `submit_feedback` |
Load the matching `get_roblox_skill` before work in its area (docs and engine APIs change faster than memory).

## Edit vs Play
- Edit = the saved place; edits via `multi_edit` and Edit-context `execute_luau` are real edits. Play = server + client simulations; stopping play resets all instances to the pre-test state, so changes made in Server/Client contexts are discarded.
- `execute_luau` runs on Studio's main thread: until it yields Studio is frozen and the connection may drop. Heavy work: batches of ~1000 items with one `task.wait()` per batch; build each batch in a container outside the DataModel and parent it before that batch's wait; a loop waiting on state must `task.wait()`.
- Wrap deliberate Edit mutations in `ChangeHistoryService:TryBeginRecording`/`FinishRecording` so the user can undo in one step. Prefer read-only queries while exploring.
- Return a value (or `print` and read `get_console_output`) and judge by the result, not by "no error".
- [workflow] `execute_luau` reports a syntax error only as "Failed to parse command code" with no line: keep scripts short and bisect (halve the script until it parses).
- [workflow] In Edit, `require` of a module can return a cached pre-sync value: read synced config in Play.

## Sync probe (before every Studio station; S7: do not assume Rojo)
Pass = (sync alive OR the project's build was re-run) AND one recently changed file is confirmed in Studio (new name/content, read via `script_read`/`inspect_instance`).
- Rojo project: `pgrep -fl "rojo serve"`; the human runs `rojo serve` and connects the plugin; agents never start/stop it unless asked.
- Script Sync project: sync is two-way; do not edit the same script in Studio and on disk at once.
- Build-script project (emits `.rbxlx`): re-run the build, reopen/reload the place, confirm the changed file.
- Fail = STOP, ask the human to restart/reload, re-probe. Never debug "code not working" before the probe passes. Rojo/build projects: the file system is truth, so `multi_edit` on synced scripts is overwritten; edit files, use MCP to inspect/playtest.

## Playtest and evidence (R6) [workflow]
1. `start_stop_play` true; `get_console_output`; drive the scenario (`character_navigation`, input tools, `execute_luau` in Server/Client to assert state); capture; ALWAYS `start_stop_play` false at the end.
2. Look/build evidence counts only from Play (Edit does not run appliers/build scripts). Screenshots by default; `video_capture` only for motion/timing/flicker. A video "partial" status means capture ended early, not that gameplay ended.
3. Timed captures (t=2/10/30 s) per camera, 2 phone captures, contact sheet in `artifacts/<slice>/`. Codemode scripts have no timers: space captures with `sleep` between separate calls. Reject magenta/blank/partial frames and retry.
4. Multi-client (gate f): `start_stop_play` starts a solo playtest (one client; observed, not documented); for >1 player use `StudioTestService` (up to 8 clients) or ask the human.
5. A lost reply is possible: read `get_studio_state` before retrying a play toggle; retry only read-only calls.

## Save, permissions, limits
- `save_place` = Ctrl+S: new version for Roblox-opened places, file write for local `.rbxl/.rbxlx`. Statuses: Saved, NotNeeded, NeedsUserAction (never saved: the human saves once), Busy (playtest running), Failed. Do not call after every edit (one version-history entry each); never publish.
- MCP Permissions (per user, per game; Assistant > ... > Settings > MCP Permissions, or the MCP button in Studio): gate Open Cloud scopes (`open_cloud_invoke`, no API key), upload folders, DataStore/MemoryStore from `execute_luau`, HTTP allow list. Only the human can enable them. Ask before anything touching money, players, secrets or publishing; never work around a permission that is off. Open Cloud needs a published game. DataStore/MemoryStore calls from `execute_luau` also need Game Settings > Security > Enable Studio Access to API Services.
- Inserted Creator Store assets can contain backdoor scripts: inspect (`search_game_tree` + `script_read`) and remove unexpected scripts; sandbox third-party models.
- `submit_feedback` sends content to Roblox: show the user the exact text and get explicit confirmation before each send; never include code or personal data.
- Do not close windows or signal Studio processes; the human or orchestrator owns that.

## Hand-off to the asset artist (R2) [workflow]
Operator stops all Studio calls and names holder + mode (Edit). Asset artist returns `studio_state` (mode Edit, `AssetStaging` clean, `save_place` ok). Operator verifies with `get_studio_state` + `search_game_tree` before resuming.

## Unverified (from third-party pack)
Dropped or kept only as [workflow]: "67 ms per call", "28 tools", "SIGTERM hangs Studio", dark Edit captures when windows overlap, MCP proxy relay delays, Studio-process RAM figures, `RBX_MAX` slot toolkit (Python scripts of `scenario-roblox-expert`), `set_active_studio` (does not exist in the live list). Re-verify any of them live before relying on them.

## Sources
- Studio MCP tools, setup, `studio_id`, multiple Studios: https://create.roblox.com/docs/studio/mcp
- MCP permissions, `open_cloud_invoke`, published-game requirement: https://create.roblox.com/docs/studio/mcp-open-cloud
- Live tool schemas of the connected Roblox_Studio server (argument names, `is_start`, `capture_id`, `video_capture`, `save_place` statuses, `execute_luau` main-thread/chunk rules, `datamodel_type`): `list_roblox_studios`, `tools/list` of the server.
- Stop resets the place, Server & Clients, `StudioTestService`: https://create.roblox.com/docs/studio/testing-modes
- Backdoors and sandboxing third-party assets: https://create.roblox.com/docs/scripting/security/third-party-vulnerabilities
- Rojo file-system-first model and `servePlaceIds`/`rojo serve`: https://create.roblox.com/docs/projects/rojo ; https://rojo.space/docs/v7/project-format/ ; Script Sync two-way caveat: https://create.roblox.com/docs/scripting/sync
- `ChangeHistoryService` recording: https://create.roblox.com/docs/reference/engine/classes/ChangeHistoryService
