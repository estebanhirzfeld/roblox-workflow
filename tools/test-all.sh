#!/bin/sh
# Everything deterministic in this repo, one command. Final line: ALL_OK (exit 0) or ALL_FAIL <step> (exit 1).
cd "$(dirname "$0")/.." || exit 1
run() { name="$1"; shift; printf '%s ... ' "$name"; if out="$("$@" 2>&1)"; then echo ok; else echo FAIL; echo "$out" | tail -8; echo "ALL_FAIL $name"; exit 1; fi; }
run "check-global" sh tools/check-global.sh
run "installer syntax" sh -n tools/install-global.sh
run "new-game syntax" sh -n tools/new-game.sh
run "trends tests" python3 -B -I global/skills/roblox-trends/scripts/test_trends.py
sim() { d="$(mktemp -d)"; cp global/skills/roblox-economy/templates/economy-sim.luau "$d/"; (cd "$d" && lune run economy-sim); r=$?; rm -rf "$d"; return $r; }
run "economy sim (sample passes)" sim
trivial() { d="$(mktemp -d)"; sed 's/growth = 1.15/growth = 1.02/g; s/baseCost = 120/baseCost = 12/; s/baseCost = 1400/baseCost = 14/' global/skills/roblox-economy/templates/economy-sim.luau > "$d/economy-sim.luau"; (cd "$d" && lune run economy-sim >/dev/null 2>&1); r=$?; rm -rf "$d"; [ $r -ne 0 ]; }
run "economy sim (trivial economy must fail)" trivial
installer() {
	h="$(mktemp -d)"; fail=0
	for s in scenario-roblox-ui roblox-exito roblox-gentle-pipeline roblox-economy-monetization some-other-skill; do mkdir -p "$h/.agents/skills/$s"; echo "$s" > "$h/.agents/skills/$s/SKILL.md"; done
	HOME="$h" sh tools/install-global.sh >"$h/out.txt" 2>&1 || { cat "$h/out.txt"; fail=1; }
	n=0; for d in global/skills/*/; do n=$((n+1)); s="$(basename "$d")"; [ -f "$h/.agents/skills/$s/SKILL.md" ] || { echo "missing $s"; fail=1; }; done
	[ "$n" -eq 17 ] || { echo "expected 17 own skills, found $n"; fail=1; }
	bak="$(ls -d "$h"/.gentle-shell/agent/.roblox-workflow-bak-* 2>/dev/null | head -1)"
	for s in scenario-roblox-ui roblox-exito roblox-gentle-pipeline roblox-economy-monetization; do
		[ ! -e "$h/.agents/skills/$s" ] || { echo "not retired $s"; fail=1; }
		[ -n "$bak" ] && [ -f "$bak/skills/$s/SKILL.md" ] || { echo "no backup of $s"; fail=1; }
	done
	[ "$(cat "$h/.agents/skills/some-other-skill/SKILL.md")" = some-other-skill ] || { echo "unrelated skill touched"; fail=1; }
	[ -n "$bak" ] && [ ! -e "$bak/skills/some-other-skill" ] || { echo "unrelated skill backed up"; fail=1; }
	rm -rf "$h"; return $fail
}
run "installer (fresh HOME, retirement + backup)" installer
newgame() {
	ROOT="$(pwd)"; h="$(mktemp -d)"; starter="$h/starter"; work="$h/work"; fail=0
	mkdir -p "$starter/tools" "$work"
	printf '#!/bin/sh\nexit 0\n' > "$starter/tools/check.sh"; chmod +x "$starter/tools/check.sh"
	echo starter > "$starter/README.md"; echo '*.log' > "$starter/.gitignore"
	git -C "$starter" init -q -b main && git -C "$starter" add -A && git -C "$starter" -c user.name=t -c user.email=t@t commit -qm starter
	export HOME="$h" GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
	# --here --local: the game must land in the current folder, on a fresh git repo, and keep hidden files alone
	mkdir -p "$work/.atl"
	(cd "$work" && ROBLOX_STARTER_LOCAL="$starter" sh "$ROOT/tools/new-game.sh" my-game --here --local >"$h/o1.txt" 2>&1) || { cat "$h/o1.txt"; fail=1; }
	[ -x "$work/tools/check.sh" ] || { echo "no starter files in --here target"; fail=1; }
	[ -d "$work/.git" ] || { echo "no git repo after --local"; fail=1; }
	[ -d "$work/.atl" ] || { echo "hidden folder clobbered"; fail=1; }
	[ "$(git -C "$work" log -1 --format=%s)" = "chore: start my-game from roblox-starter $(git -C "$starter" rev-parse --short HEAD)" ] || { echo "wrong first commit"; fail=1; }
	# a second run in the same folder must refuse (already a repo)
	(cd "$work" && ROBLOX_STARTER_LOCAL="$starter" sh "$ROOT/tools/new-game.sh" my-game --here --local >"$h/o2.txt" 2>&1) && { echo "accepted a non-empty --here folder"; fail=1; }
	# a visible file must block --here, and nothing may be created
	mkdir -p "$h/dirty"; echo x > "$h/dirty/notes.txt"
	(cd "$h/dirty" && ROBLOX_STARTER_LOCAL="$starter" sh "$ROOT/tools/new-game.sh" g2 --here --local >"$h/o3.txt" 2>&1) && { echo "accepted a folder with visible files"; fail=1; }
	[ ! -e "$h/dirty/.git" ] || { echo "created a repo in a non-empty folder"; fail=1; }
	unset HOME GIT_AUTHOR_NAME GIT_AUTHOR_EMAIL GIT_COMMITTER_NAME GIT_COMMITTER_EMAIL
	rm -rf "$h"; return $fail
}
run "new-game (--here keeps the folder, refuses non-empty)" newgame
B=/Applications/Blender.app/Contents/MacOS/Blender
if [ -x "$B" ]; then
	blender() { o="$(mktemp -d)"; "$B" -b --python global/skills/roblox-fastfood/templates/blender/make_prop.py -- --name T --size 4 3 4 --max-tris 300 --out "$o" >/dev/null 2>&1 && "$B" -b --python global/skills/roblox-fastfood/templates/blender/verify_fbx.py -- "$o/T.fbx" "$o/T.report.json" >/dev/null 2>&1; r=$?; rm -rf "$o"; return $r; }
	run "blender prop + verify" blender
else
	echo "blender prop + verify ... skipped (Blender not installed)"
fi
echo ALL_OK
