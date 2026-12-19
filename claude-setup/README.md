# Keep your Claude Code setup in a git repo

**What I use it for:** my user-level Claude Code setup (global `CLAUDE.md`, slash commands, skills, hooks, settings and a couple of scheduled jobs) used to live only in `~/.claude/`. Before switching jobs I had Claude move it into a repo, so it's backed up, versioned and installs on a new laptop with one command. Edits I make in `~/.claude/` land in the repo automatically, because those files are links.

## How it works

- `claude/CLAUDE.md`, `claude/commands/`, `claude/hooks/`, `claude/skills/`: put your files here. `install.sh` links each one into `~/.claude/`, so editing either place edits the repo copy.
- `claude/settings.json`: a copy, not a link, because Claude Code rewrites this file itself. `snapshot.sh` copies it back.
- `launchagents/` (macOS, optional): `.plist` files for jobs that run on a schedule or at login. `snapshot.sh` keeps them current and swaps your home folder for `__HOME__`, so they install under any user name.

Anything `install.sh` would overwrite is moved to `~/.claude/backups/` first, and it's safe to re-run.

## Setup

1. Copy this folder into a repo of your own (a private one, since settings and `CLAUDE.md` can hold personal details).
2. Move your existing files from `~/.claude/` into `claude/` (and any launch agents from `~/Library/LaunchAgents/` into `launchagents/`).
3. Run `./install.sh` (add `--launchagents` to load the launch agents).

On a new laptop: clone the repo and run step 3. Credentials (for example CLI logins and connector accounts) aren't covered and need signing in again.

## Keeping it current

Run `./snapshot.sh` before committing, after changing settings or a launch agent. A new skill or command added straight to `~/.claude/` isn't picked up: move it into `claude/` and re-run `./install.sh`.
