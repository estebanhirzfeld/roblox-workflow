#!/bin/sh
# Guards global/: genre-neutral (no test-game content), no pinned models, valid frontmatter, and every
# `templates/...` or `references/...` path a SKILL mentions exists. It runs no tests: use tools/test-all.sh for that.
set -e
cd "$(dirname "$0")/.."
if grep -rniE "\bcoin\b|\bisland\b|rbxassetid|60 ?s round|LastScore" global; then echo "FAIL: game-specific content in global/"; exit 1; fi
if grep -nE "^(model|thinking):" global/agents/*.md; then echo "FAIL: agents must not pin models (the profile is the source of truth)"; exit 1; fi
for f in global/skills/*/SKILL.md global/agents/*.md; do
	head -1 "$f" | grep -q '^---$' || { echo "FAIL: $f has no frontmatter"; exit 1; }
	sed -n '2,6p' "$f" | grep -q '^name: ' || { echo "FAIL: $f has no name:"; exit 1; }
	sed -n '2,6p' "$f" | grep -q '^description: ' || { echo "FAIL: $f has no description:"; exit 1; }
done
for skill in global/skills/*/; do
	for ref in $(grep -oE '(templates|references|scripts)/[A-Za-z0-9_./-]+\.(py|luau|md)' "$skill/SKILL.md" | sort -u); do
		[ -e "$skill/$ref" ] || [ -e "global/skills/roblox-gentle-pipeline/$ref" ] || { echo "FAIL: $skill/SKILL.md mentions $ref which does not exist"; exit 1; }
	done
done
echo GLOBAL_OK
