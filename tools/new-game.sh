#!/bin/sh
# Creates a new Roblox game repo from the roblox-starter template.
#
# Usage: roblox-new-game <name> [--here] [--local] [--public|--private] [--dir <parent>] [--dry-run]
#   <name>      repo name: letters, digits, '-', '_' (e.g. hello-world)
#   --here      put the game in the CURRENT folder (keep your Gentle Shell session); it must hold no visible files and no .git
#   --local     no GitHub: copy the local starter (ROBLOX_STARTER_LOCAL, default ~/Desktop/a/roblox-starter) and git init
#   --private   default; --public makes the GitHub repo public (ignored with --local)
#   --dir       parent folder for the new folder <parent>/<name> (default: ~/Desktop; ignored with --here)
#   --dry-run   print what would happen and change nothing
set -eu

TEMPLATE="${ROBLOX_STARTER_TEMPLATE:-estebanhirzfeld/roblox-starter}"
LOCAL_TEMPLATE="${ROBLOX_STARTER_LOCAL:-$HOME/Desktop/a/roblox-starter}"
VISIBILITY="--private"
PARENT="$HOME/Desktop"
DRY_RUN=0
HERE=0
LOCAL=0
NAME=""

usage() {
	sed -n '4,11p' "$0" | sed 's/^# \{0,1\}//'
	exit 2
}

while [ $# -gt 0 ]; do
	case "$1" in
		--public) VISIBILITY="--public" ;;
		--private) VISIBILITY="--private" ;;
		--dir) shift; [ $# -gt 0 ] || usage; PARENT="$1" ;;
		--here) HERE=1 ;;
		--local) LOCAL=1 ;;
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

if [ "$HERE" -eq 1 ]; then
	TARGET="$(pwd)"
	[ ! -e "$TARGET/.git" ] || { echo "error: $TARGET is already a git repository" >&2; exit 1; }
	VISIBLE="$(ls "$TARGET")"
	[ -z "$VISIBLE" ] || { echo "error: --here needs a folder without visible files; $TARGET has: $(echo $VISIBLE)" >&2; exit 1; }
else
	TARGET="$PARENT/$NAME"
	[ ! -e "$TARGET" ] || { echo "error: $TARGET already exists" >&2; exit 1; }
fi

if [ "$LOCAL" -eq 1 ]; then
	[ -d "$LOCAL_TEMPLATE/.git" ] || { echo "error: local starter $LOCAL_TEMPLATE is not a git repo (set ROBLOX_STARTER_LOCAL)" >&2; exit 1; }
	echo "template:   $LOCAL_TEMPLATE (local, $(git -C "$LOCAL_TEMPLATE" rev-parse --short HEAD))"
	echo "new repo:   local only (no GitHub)"
else
	command -v gh >/dev/null 2>&1 || { echo "error: GitHub CLI 'gh' is not installed (or use --local)" >&2; exit 1; }
	OWNER="$(gh api user --jq .login)"
	if gh repo view "$OWNER/$NAME" >/dev/null 2>&1; then
		echo "error: GitHub repo $OWNER/$NAME already exists" >&2
		exit 1
	fi
	echo "template:   $TEMPLATE"
	echo "new repo:   $OWNER/$NAME ($VISIBILITY)"
fi
echo "local path: $TARGET"
if [ "$DRY_RUN" -eq 1 ]; then
	echo "dry run: nothing created"
	exit 0
fi

# Fill a scratch folder first, then move it into TARGET without overwriting anything.
STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT
if [ "$LOCAL" -eq 1 ]; then
	git -C "$LOCAL_TEMPLATE" archive HEAD | tar -x -C "$STAGE"
	git -C "$STAGE" init -q -b main
	git -C "$STAGE" add -A
	git -C "$STAGE" commit -qm "chore: start $NAME from roblox-starter $(git -C "$LOCAL_TEMPLATE" rev-parse --short HEAD)"
else
	gh repo create "$OWNER/$NAME" $VISIBILITY --template "$TEMPLATE"
	# GitHub fills a template repo asynchronously: wait until main exists before cloning.
	tries=0
	until gh api "repos/$OWNER/$NAME/branches/main" >/dev/null 2>&1; do
		tries=$((tries + 1))
		[ "$tries" -le 30 ] || { echo "error: $OWNER/$NAME has no main branch after 60 s" >&2; exit 1; }
		sleep 2
	done
	rmdir "$STAGE"
	gh repo clone "$OWNER/$NAME" "$STAGE"
	ID="$(gh api user --jq .id)"
	NAME_FULL="$(gh api user --jq '.name // .login')"
	git -C "$STAGE" config user.name "$NAME_FULL"
	git -C "$STAGE" config user.email "$ID+$OWNER@users.noreply.github.com"
fi

mkdir -p "$TARGET"
for f in "$STAGE"/* "$STAGE"/.[!.]* "$STAGE"/..?*; do
	[ -e "$f" ] || continue
	[ ! -e "$TARGET/$(basename "$f")" ] || { echo "error: $TARGET/$(basename "$f") already exists; nothing moved after it (the new repo is complete in $STAGE)" >&2; trap - EXIT; exit 1; }
	mv "$f" "$TARGET/"
done

[ -x "$TARGET/tools/check.sh" ] || { echo "error: $TARGET is missing tools/check.sh; is the template the starter?" >&2; exit 1; }

echo
echo "created $NAME at $TARGET"
echo "next (human steps):"
echo "  1. in a separate terminal: cd $TARGET && rojo serve"
echo "  2. Roblox Studio: + New Experience, connect the Rojo plugin"
if [ "$HERE" -eq 1 ]; then
	echo "  3. stay in this Gentle Shell session (roblox profile) and start the fastfood line at station 0 (Order)"
else
	echo "  3. open Gentle Shell in $TARGET with the 'roblox' profile and start the fastfood line at station 0 (Order)"
fi
[ "$LOCAL" -eq 0 ] || echo "  later: gh repo create $NAME --private --source . --push   (when you want it on GitHub)"
