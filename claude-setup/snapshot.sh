#!/bin/bash
# Copy the parts of the setup that can't be linked back into this folder:
# ~/.claude/settings.json and any launch agents listed in launchagents/.
# Run before committing.
#
# To start tracking a launch agent, copy it into launchagents/ once;
# after that this script keeps it current.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
shopt -s nullglob
[ -e "$HOME/.claude/settings.json" ] && cp "$HOME/.claude/settings.json" "$HERE/claude/settings.json"
for p in "$HERE"/launchagents/*.plist; do
  sed "s#$HOME#__HOME__#g" "$HOME/Library/LaunchAgents/$(basename "$p")" > "$p"
done
git -C "$HERE" status --short -- .
