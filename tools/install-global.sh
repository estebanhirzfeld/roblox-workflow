#!/bin/sh
# Installs the versioned skills, agents and roblox-new-game into Gentle Shell.
# Everything it replaces is copied to a timestamped backup folder first. usage: sh tools/install-global.sh
set -e
cd "$(dirname "$0")/.."
sh tools/check-global.sh
SKILLS="$HOME/.agents/skills"
AGENT_DIR="$HOME/.gentle-shell/agent/agents"
BAK="$HOME/.gentle-shell/agent/.roblox-workflow-bak-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$BAK/skills" "$BAK/agents" "$SKILLS" "$AGENT_DIR" "$HOME/.local/bin"
OWN=""
for d in global/skills/*/; do OWN="$OWN $(basename "$d")"; done
for s in $OWN; do
	if [ -d "$SKILLS/$s" ]; then
		cp -R "$SKILLS/$s" "$BAK/skills/$s" && rm -rf "$SKILLS/$s" || { echo "backup of $s failed; aborting" >&2; exit 1; }
	fi
	cp -R "global/skills/$s" "$SKILLS/$s"
	find "$SKILLS/$s" -name __pycache__ -prune -exec rm -rf {} + 2>/dev/null || true
done
# staged retirement (D7): third-party or superseded skills are backed up, then removed. Nothing else in $SKILLS is touched.
RETIRED="roblox-gentle-pipeline roblox-economy-monetization roblox-exito roblox-game-ideas roblox-genre-patterns roblox-game-ux roblox-world-level-design roblox-animation-audio-feedback roblox-economy-balancing roblox-policy-compliance roblox-quest-progression-systems roblox-retention-monetization"
for d in "$SKILLS"/scenario-roblox-*; do [ -d "$d" ] && RETIRED="$RETIRED $(basename "$d")"; done
REMOVED=""
for s in $RETIRED; do
	if [ -d "$SKILLS/$s" ]; then
		cp -R "$SKILLS/$s" "$BAK/skills/$s" && rm -rf "$SKILLS/$s" || { echo "backup of $s failed; aborting" >&2; exit 1; }
		REMOVED="$REMOVED $s"
	fi
done
for a in global/agents/roblox-*.md; do
	[ -f "$AGENT_DIR/$(basename "$a")" ] && cp "$AGENT_DIR/$(basename "$a")" "$BAK/agents/"
	cp "$a" "$AGENT_DIR/"
done
[ -f "$HOME/.local/bin/roblox-new-game" ] && cp "$HOME/.local/bin/roblox-new-game" "$BAK/roblox-new-game"
cp tools/new-game.sh "$HOME/.local/bin/roblox-new-game"
chmod +x "$HOME/.local/bin/roblox-new-game"
echo "installed skills ($(echo $OWN | wc -w | tr -d ' ')):$OWN"
echo "retired (backed up, then removed from $SKILLS):${REMOVED:- none present}"
echo "installed agents: $(ls global/agents/roblox-*.md | wc -l | tr -d ' ') roblox-*.md; command: roblox-new-game"
echo "previous copies backed up in $BAK"
