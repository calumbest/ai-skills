#!/bin/bash
# Link the user-level Claude Code setup in this folder into ~/.claude.
# Safe to re-run. Anything already in the way (a real file, not our link)
# is moved to ~/.claude/backups/claude-setup-<timestamp>/ first.
#
#   ./install.sh                 link CLAUDE.md, commands, hooks, skills; copy settings.json if missing
#   ./install.sh --launchagents  also install the launch agents in launchagents/ (macOS)
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$HERE/claude"
DEST="$HOME/.claude"
BACKUP="$DEST/backups/claude-setup-$(date +%Y%m%d-%H%M%S)"

link() {  # link <repo path> <target path>
  local src="$1" dst="$2"
  if [ -L "$dst" ] && [ "$(readlink "$dst")" = "$src" ]; then return; fi
  if [ -e "$dst" ] || [ -L "$dst" ]; then
    mkdir -p "$BACKUP/$(dirname "${dst#$DEST/}")"
    mv "$dst" "$BACKUP/${dst#$DEST/}"
    echo "backed up $dst"
  fi
  mkdir -p "$(dirname "$dst")"
  ln -s "$src" "$dst"
  echo "linked $dst"
}

shopt -s nullglob
[ -e "$SRC/CLAUDE.md" ] && link "$SRC/CLAUDE.md" "$DEST/CLAUDE.md"
for f in "$SRC"/commands/*.md; do link "$f" "$DEST/commands/$(basename "$f")"; done
for f in "$SRC"/hooks/*; do link "$f" "$DEST/hooks/$(basename "$f")"; done
for d in "$SRC"/skills/*/; do d="${d%/}"; link "$d" "$DEST/skills/$(basename "$d")"; done

# settings.json is copied, not linked: Claude Code rewrites it in place,
# which would replace a link with a plain file. snapshot.sh copies it back.
if [ -e "$SRC/settings.json" ]; then
  if [ ! -e "$DEST/settings.json" ]; then
    cp "$SRC/settings.json" "$DEST/settings.json"
    echo "copied settings.json"
  elif ! diff -q "$SRC/settings.json" "$DEST/settings.json" >/dev/null; then
    echo "settings.json differs from the repo copy; left alone. Compare with:"
    echo "  diff $SRC/settings.json $DEST/settings.json"
  fi
fi

# Launch agents are stored with __HOME__ in place of your home folder
# (snapshot.sh does that), so they work for any user name.
if [ "${1:-}" = "--launchagents" ]; then
  mkdir -p "$HOME/Library/LaunchAgents"
  for p in "$HERE"/launchagents/*.plist; do
    out="$HOME/Library/LaunchAgents/$(basename "$p")"
    sed "s#__HOME__#$HOME#g" "$p" > "$out"
    launchctl unload "$out" 2>/dev/null || true
    launchctl load "$out"
    echo "loaded $(basename "$p")"
  done
fi
