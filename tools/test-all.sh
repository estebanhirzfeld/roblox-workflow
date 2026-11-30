#!/bin/sh
# Everything deterministic in this repo, one command. Final line: ALL_OK (exit 0) or ALL_FAIL <step> (exit 1).
cd "$(dirname "$0")/.." || exit 1
run() { name="$1"; shift; printf '%s ... ' "$name"; if out="$("$@" 2>&1)"; then echo ok; else echo FAIL; echo "$out" | tail -8; echo "ALL_FAIL $name"; exit 1; fi; }
run "check-global" sh tools/check-global.sh
run "installer syntax" sh -n tools/install-global.sh
run "trends tests" python3 -B -I global/skills/roblox-trends/scripts/test_trends.py
sim() { d="$(mktemp -d)"; cp global/skills/roblox-economy-monetization/templates/economy-sim.luau "$d/"; (cd "$d" && lune run economy-sim); r=$?; rm -rf "$d"; return $r; }
run "economy sim (sample passes)" sim
trivial() { d="$(mktemp -d)"; sed 's/growth = 1.15/growth = 1.02/g; s/baseCost = 120/baseCost = 12/; s/baseCost = 1400/baseCost = 14/' global/skills/roblox-economy-monetization/templates/economy-sim.luau > "$d/economy-sim.luau"; (cd "$d" && lune run economy-sim >/dev/null 2>&1); r=$?; rm -rf "$d"; [ $r -ne 0 ]; }
run "economy sim (trivial economy must fail)" trivial
B=/Applications/Blender.app/Contents/MacOS/Blender
if [ -x "$B" ]; then
	blender() { o="$(mktemp -d)"; "$B" -b --python global/skills/roblox-gentle-pipeline/templates/blender/make_prop.py -- --name T --size 4 3 4 --max-tris 300 --out "$o" >/dev/null 2>&1 && "$B" -b --python global/skills/roblox-gentle-pipeline/templates/blender/verify_fbx.py -- "$o/T.fbx" "$o/T.report.json" >/dev/null 2>&1; r=$?; rm -rf "$o"; return $r; }
	run "blender prop + verify" blender
else
	echo "blender prop + verify ... skipped (Blender not installed)"
fi
echo ALL_OK
