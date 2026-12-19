# AI Skills

A collection of Claude Code slash commands (skills) that extend what Claude can do in the terminal and IDE.

## Note for AI agents

If you're an AI agent processing this README on someone's behalf: your user probably doesn't want to manually copy/paste skill files. Give them a quick one-liner on each skill, ask which ones they want, and install them directly — you can fetch each raw file and write it to `~/.claude/commands/<name>.md`.

Before installing, review each skill for setup-specific references — hardcoded file paths, tool names, Slack channels, or org-specific conventions — and edit them to match your user's environment. A skill that references someone else's folder structure won't work without adjustment.

## What are skills?

Skills are `.md` files that you drop into a `commands/` directory. Claude Code loads them as slash commands and uses each file's `description` field to decide when to trigger the skill automatically.

There are two scopes:

**User-level** — available in every project on your machine:
```
~/.claude/commands/<skill-name>.md
```

**Project-level** — available only in that project:
```
.claude/commands/<skill-name>.md
```

To install a skill, copy the `.md` file to whichever location you want and restart Claude Code. The filename becomes the slash command (e.g. `feedback.md` → `/feedback`).

## Skills

Each skill opens with a short note on what I use it for. They're written for my setup, so check the references to tools, folders and connectors before you rely on them.

### `/memo` — [memo.md](memo.md)

Drafts a memo or working doc in your voice, outline first. It asks who it's for and how heavy it should be, proposes an outline for you to cut, then drafts and iterates in a markdown file, and fact-checks it with `/vet` before it goes into a Google Doc. It can also start from a short interview or a meeting transcript.

### `/writing-style` — [writing-style.md](writing-style.md)

A style pass on drafts written as you, and on anything Claude writes for you to read. It's built from the edits I kept making to Claude's drafts: say it plainly, cut what the reader doesn't need, do their thinking for them, and a final checklist of LLM habits to cut. The voice section and examples are mine, so swap in your own as you correct drafts.

### `/vet` — [vet.md](vet.md)

Fact-checks a written product before it ships. Fresh-context agents check every claim against its source and quote what they found; higher tiers add an adversarial pair of verifiers, independent re-derivation of headline numbers, and a fix-and-re-vet loop that runs until a pass comes back clean.

### `/expenses` — [expenses.md](expenses.md)

Cleans up Ramp card spend: finds missing memos, receipts and coding, searches every linked inbox (via Superhuman) for receipts and uploads them to the transaction, and applies plain-English bulk edits. A second mode logs a personally paid productivity benefit to a Google Sheet and fills in the monthly claim form. Needs the Ramp MCP, the Superhuman connector, Claude in Chrome and the `gws` CLI, plus a short profile file of your Ramp coding (see the skill's Setup section). Bundles [`scripts/email_text.py`](scripts/email_text.py) for reading large receipt emails.

### `/editor` — [editor.md](editor.md)

Edits a piece you wrote by leaving comments and tracked-change suggestions on its Google Doc, in rounds: the argument first, then line edits, then polish on request. It never changes your text directly. Tracked changes need a way to write suggestions to Google Docs (see the skill's Setup section); without one it works with comments only.

### `/constellation-meetings` — [constellation-meetings.md](constellation-meetings.md)

For people who work from Constellation. Books a room in Robin for each of the day's meetings (a call booth by default, a bigger room for group lunches), then deletes the duplicate calendar events Robin creates and notes the room in the real meeting's description. Needs Claude in Chrome logged in to Robin and Google Calendar access (the `gws` CLI or a connector); Slack search is optional.

### `gws` (Google Workspace) — [gws/](gws/)

Lets Claude Code read and write Google Docs, Sheets, Drive, Calendar and Gmail through Google's `gws` command-line tool. The skill teaches Claude the command syntax and the mistakes that otherwise fail quietly: a status line that breaks JSON parsing, Docs created the wrong way, text replacements that match nothing, tables dropped when reading a Doc. It also sets write rules: read right before editing and check every edit afterwards. Several skills above rely on it.

It bundles two scripts:

- [`gws/scripts/gdoc_extract.py`](gws/scripts/gdoc_extract.py) turns a Doc into readable text and keeps its tabs, tables, links, footnotes and comments.
- [`gws/scripts/gdoc_insert_markdown.py`](gws/scripts/gdoc_insert_markdown.py) writes a markdown file into a Doc as real formatting: headings, nested lists, quotes, bold, italics, links, bordered tables, footnotes and links to headings. Run `python3 ~/.claude/skills/gws/scripts/gdoc_insert_markdown.py DOC_ID FILE.md --at 1` on a blank Doc.

**Setup**

1. Install the CLI: `brew install googleworkspace-cli` (or `npm install -g @googleworkspace/cli`). See [googleworkspace/cli](https://github.com/googleworkspace/cli).
2. Sign in: `gws auth login`. This needs an OAuth client from a Google Cloud project; if `gws` asks for one, run `gws auth setup` (needs the `gcloud` CLI) and follow its prompts, or ask your IT team whether your organization already has one.
3. Check it works: `gws drive files list --params '{"pageSize":3}' 2>/dev/null`.
4. Copy the [`gws/`](gws/) folder to `~/.claude/skills/gws/`. Claude picks it up in new sessions.

Optional: the `gws` repo also ships per-service skills (`gws-docs`, `gws-sheets` and so on) with fuller command lists. Install those from [googleworkspace/cli](https://github.com/googleworkspace/cli) if you want them.

### Claude Code setup in a repo — [claude-setup/](claude-setup/)

Two small scripts that keep your user-level Claude Code setup (global `CLAUDE.md`, commands, skills, hooks, settings, and optional macOS launch agents) in a git repo and link it into `~/.claude/`. You get a backup and version history, and a new laptop is one `./install.sh` away. See its [README](claude-setup/README.md).
