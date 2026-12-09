#!/bin/sh
# Prints a launchd job that snapshots Roblox + DevForum + Rolimons every 6 hours. It INSTALLS NOTHING.
# usage: sh schedule.sh [data-dir]     then review it and, if you want it, run the two commands it prints.
# YouTube is not scheduled: it needs your API key, so you run collect_youtube.py yourself.
set -eu
here="$(cd "$(dirname "$0")" && pwd)"
data="${1:-$HOME/.local/share/roblox-trends}"
label="dev.roblox-workflow.trends"
plist="$HOME/Library/LaunchAgents/$label.plist"
cat <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$label</string>
  <key>ProgramArguments</key><array>
    <string>/bin/sh</string><string>-c</string>
    <string>/usr/bin/python3 -I "$here/collect.py" --out "$data" &amp;&amp; /usr/bin/python3 -I "$here/collect_http.py" --out "$data" --source devforum &amp;&amp; /usr/bin/python3 -I "$here/collect_http.py" --out "$data" --source rolimons</string>
  </array>
  <key>StartInterval</key><integer>21600</integer>
  <key>RunAtLoad</key><false/>
  <key>StandardOutPath</key><string>$data/schedule.log</string>
  <key>StandardErrorPath</key><string>$data/schedule.log</string>
</dict></plist>
PLIST
{
	echo "To install (your decision), save the XML above to $plist and run:"
	echo "  launchctl bootstrap gui/\$(id -u) $plist"
	echo "To remove it:"
	echo "  launchctl bootout gui/\$(id -u) $plist && rm $plist"
} >&2
