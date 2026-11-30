# Judgment Day 2026-11-30: ledger and disposition
Target: roblox-workflow feat/v3-1-evidence @ 2f01292 vs main 393916f (22 files, 1414 added lines). Judges A and B blind, read-only, 25 candidate rows (A: 15, B: 10). Severe: 1 (JD-B-001). Rounds used: 1 of 2. Terminal: JUDGMENT: APPROVED (c086d5f, verified by scoped re-judgment). The other 24 rows are informational by protocol; they were fixed afterwards as ordinary work, as below.

| Row(s) | Claim | Disposition |
|---|---|---|
| B-001, A-003 | Economy sim claimed to catch inflation/trivial economies, had only upper bounds | FIXED c086d5f (MIN_LAST_BUY, MIN_STAGE_GAP, honest SKILL); test-all runs a trivial economy that must fail |
| A-001 | Stage 4 required `sign`, which needs a stage-10 run | FIXED: stage 4 requires guardian authorship/review, signature stays stage 5/12 |
| A-002 | verify_fbx cannot prove axis/scale | FIXED honestly: it now compares triangles and bbox with the report (exit 1 on mismatch, tamper test), and the docs say only the Studio calibration proves scale |
| A-004, B-009 | piece contract said config.json, layout says a Luau config module | FIXED |
| A-005, B-007 | "Verified" piece library with zero verified pieces; no path from the installed workflow | FIXED: status line in the contract, SKILL "Pieces" section |
| A-006 | keep/discard criteria not measurable | FIXED: measurable criteria in out-of-the-box.md (still unmeasured: T6 pending) |
| A-007 | gate 2 needs a real-input driver that does not exist | FIXED: explicit fallback (human plays; scripted run is `assumed` without a focus probe) |
| A-008 | make_prop exported before its gate | FIXED: no FBX on failure; size check documented as a guard for replaced shapes |
| A-009 | UVs/manifest promised, not done | FIXED: claims removed; report says UVs are default only |
| A-010, B-010 | installer rm -rf without backup, copied __pycache__ | FIXED: backs up everything, strips caches |
| A-011 | economy SKILL pointed to a relative path that does not exist | FIXED: installed path |
| A-012 | two tests compared a render with itself | FIXED: removed |
| A-013 | production code special-cased a test fixture; shorts share overstated; channels by title | FIXED: malformed dates handled, `shortsHashtagSharePct`, channelId |
| A-014, B-003 | docs promised 429 backoff; YouTube collector had none; bad JSON traceback | FIXED: retry with backoff for 429/5xx, 403 not retried, bad JSON is a RuntimeError; tests |
| A-015 | GLOBAL_OK validated almost nothing | FIXED: frontmatter and referenced-path checks (negative cases fail); tools/test-all.sh runs the real tests |
| B-002 | Rolimons "8000 games" but 500 stored | FIXED: `--keep N` (0 = all); SKILL says top 500 by default |
| B-004, B-005, B-006 | growth baseline, breakout floor, whole-word boundary untested | FIXED: 6 tests; 5 deliberate mutations each make the suite fail |
| B-008 | README did not describe the installer | FIXED |

Not fixed here: pieces/checkpoints remains unsigned and not run in Studio (lives in roblox-starter); playtest bot driver; Blender import scale in Studio; T6 trial.
