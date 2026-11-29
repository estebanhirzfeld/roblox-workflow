#!/bin/sh
# Creates a new Roblox game repo from the roblox-starter GitHub template and clones it.
#
# Usage: roblox-new-game <name> [--public|--private] [--dir <parent>] [--dry-run]
#   <name>      repo and folder name: letters, digits, '-', '_' (e.g. hello-world)
#   --private   default; --public makes the GitHub repo public
#   --dir       parent folder for the clone (default: ~/Desktop)
#   --dry-run   print what would happen and change nothing
set -eu

TEMPLATE="${ROBLOX_STARTER_TEMPLATE:-estebanhirzfeld/roblox-starter}"
VISIBILITY="--private"
PARENT="$HOME/Desktop"
DRY_RUN=0
NAME=""

usage() {
	sed -n '4,9p' "$0" | sed 's/^# \{0,1\}//'
	exit 2
}

while [ $# -gt 0 ]; do
	case "$1" in
		--public) VISIBILITY="--public" ;;
		--private) VISIBILITY="--private" ;;
		--dir) shift; [ $# -gt 0 ] || usage; PARENT="$1" ;;
		--dry-run) DRY_RUN=1 ;;
		-h|--help) usage ;;
		-*) echo "error: unknown option $1" >&2; usage ;;
		*) [ -z "$NAME" ] || { echo "error: only one name allowed" >&2; exit 2; }; NAME="$1" ;;
	esac
	shift
done

[ -n "$NAME" ] || { echo "error: missing <name>" >&2; usage; }
case "$NAME" in
	*[!A-Za-z0-9_-]*) echo "error: name may only contain letters, digits, '-' and '_': $NAME" >&2; exit 2 ;;
esac

command -v gh >/dev/null 2>&1 || { echo "error: GitHub CLI 'gh' is not installed" >&2; exit 1; }
OWNER="$(gh api user --jq .login)"
TARGET="$PARENT/$NAME"
[ ! -e "$TARGET" ] || { echo "error: $TARGET already exists" >&2; exit 1; }
if gh repo view "$OWNER/$NAME" >/dev/null 2>&1; then
	echo "error: GitHub repo $OWNER/$NAME already exists" >&2
	exit 1
fi

echo "template:   $TEMPLATE"
echo "new repo:   $OWNER/$NAME ($VISIBILITY)"
echo "local path: $TARGET"
if [ "$DRY_RUN" -eq 1 ]; then
	echo "dry run: nothing created"
	exit 0
fi

mkdir -p "$PARENT"
gh repo create "$OWNER/$NAME" $VISIBILITY --template "$TEMPLATE"

# GitHub fills a template repo asynchronously: wait until main exists before cloning.
tries=0
until gh api "repos/$OWNER/$NAME/branches/main" >/dev/null 2>&1; do
	tries=$((tries + 1))
	[ "$tries" -le 30 ] || { echo "error: $OWNER/$NAME has no main branch after 60 s" >&2; exit 1; }
	sleep 2
done

gh repo clone "$OWNER/$NAME" "$TARGET"
cd "$TARGET"

ID="$(gh api user --jq .id)"
NAME_FULL="$(gh api user --jq '.name // .login')"
git config user.name "$NAME_FULL"
git config user.email "$ID+$OWNER@users.noreply.github.com"

[ -x tools/check.sh ] || { echo "error: clone is missing tools/check.sh; is $TEMPLATE the starter?" >&2; exit 1; }

echo
echo "created $OWNER/$NAME at $TARGET"
echo "next (human steps):"
echo "  1. in a separate terminal: cd $TARGET && rojo serve"
echo "  2. Roblox Studio: + New Experience, connect the Rojo plugin"
echo "  3. open Gentle Shell in $TARGET with the 'roblox' profile and start at stage 0"
