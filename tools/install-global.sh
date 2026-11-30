#!/bin/sh
# Installs the versioned global skill and agents into Gentle Shell. Backs up the installed copies first.
set -e
cd "$(dirname "$0")/.."
sh tools/check-global.sh
SKILL_DIR="$HOME/.agents/skills/roblox-gentle-pipeline"
AGENT_DIR="$HOME/.gentle-shell/agent/agents"
BAK="$AGENT_DIR/.bak-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$BAK" "$SKILL_DIR"
cp "$SKILL_DIR/SKILL.md" "$BAK/pipeline-SKILL.md" 2>/dev/null || true
cp "$AGENT_DIR"/roblox-*.md "$BAK/" 2>/dev/null || true
cp global/skills/roblox-gentle-pipeline/SKILL.md "$SKILL_DIR/SKILL.md"
rm -rf "$SKILL_DIR/references"
cp -R global/skills/roblox-gentle-pipeline/references "$SKILL_DIR/references"
rm -rf "$SKILL_DIR/templates"
cp -R global/skills/roblox-gentle-pipeline/templates "$SKILL_DIR/templates"
cp global/agents/roblox-*.md "$AGENT_DIR/"
rm -rf "$HOME/.agents/skills/roblox-economy-monetization"
cp -R global/skills/roblox-economy-monetization "$HOME/.agents/skills/roblox-economy-monetization"
rm -rf "$HOME/.agents/skills/roblox-trends"
cp -R global/skills/roblox-trends "$HOME/.agents/skills/roblox-trends"
mkdir -p "$HOME/.local/bin"
cp tools/new-game.sh "$HOME/.local/bin/roblox-new-game"
chmod +x "$HOME/.local/bin/roblox-new-game"
echo "installed skill, agents and roblox-new-game; previous copies in $BAK"
