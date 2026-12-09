---
name: gws
description: Read and write Google Workspace (Docs, Sheets, Drive, Calendar, Gmail) from Claude Code via the gws CLI. Use for ANY Google Workspace task, including reading or editing a Google Doc, pulling cells from a Sheet, checking or creating calendar events, searching Gmail, and listing, exporting, or uploading Drive files. Works alongside the claude.ai Gmail/Drive/Calendar connectors; use gws when you need something they can't do (Doc structure/indices, tabs, batchUpdate, Sheets ranges). Never say Workspace access is unavailable before checking for this CLI.
---

You have access to Google Workspace through the `gws` command-line tool, run via Bash. It wraps the official Google APIs (Docs, Sheets, Drive, Calendar, Gmail) with keyring-backed auth already set up on this machine.

## Before anything else

1. Check it exists: `command -v gws`. If missing, tell the user to install it (`brew install googleworkspace-cli`, or `npm install -g @googleworkspace/cli`) and run `gws auth login`.
2. `gws` prints `Using keyring backend: keyring` to **stderr**. Never pipe `2>&1` into a JSON parser. Use `2>/dev/null` or keep streams separate.

## Command syntax

Pattern: `gws <service> <resource> [sub-resource] <method> --params '{...}' [--json '{...}']`

There are no bare shortcuts (`gws calendar list` and `gws gmail search` do not exist). The surface mirrors the Google REST APIs. When unsure of parameters, run `gws schema <service.resource.method>` rather than guessing.

Working examples:

```bash
gws docs documents get --params '{"documentId":"<id>"}'
gws sheets spreadsheets values get --params '{"spreadsheetId":"<id>","range":"Sheet1!A1:H30"}'
gws calendar events list --params '{"calendarId":"primary","timeMin":"2026-08-07T00:00:00-04:00","timeMax":"2026-08-08T00:00:00-04:00","singleEvents":true,"orderBy":"startTime"}'
gws gmail users threads list --params '{"userId":"me","q":"newer_than:7d budget","maxResults":10}'
gws drive files list --params '{"q":"name contains '\''foo'\''","pageSize":20}'
gws drive +upload /path/to/file.pdf --name 'file.pdf'
```

Complex JSON payloads (anything with newlines or nesting): build the command in a Python heredoc. Shell escaping breaks on newlines.

**If a `gws` call dies instantly (SIGKILL, exit 137, zero output), suspect endpoint security software killing the process, not a gws bug.** On one managed Mac, the security agent killed Node on large argv payloads. Report it to the user rather than chunking writes to dodge it.

**`--params` is the URL query string; `--json` is the request body. Never put body fields in `--params`:** Google ignores unknown query params, so the call succeeds and the field silently vanishes (e.g. a doc created with `--params '{"title":...}'` comes back untitled). Check the method's `gws schema` output: `parameters` = query params for `--params`, `requestBody` = fields for `--json`. When unsure where an argument landed, add `--dry-run` — it prints the exact URL, query params, and body without calling the API.

**Helper commands (the `+`-prefixed ones: `+upload`, `+append`, `+write`) are different:** they take their own dedicated flags (`--name`, `--spreadsheet`, `--values`, `--text`), never `--params` or `--json`. Run `gws <service> +helper --help` before first use.

## Write safety (always)

- **Read before write, and never write from a stale read.** Fetch the current content immediately before any edit. If time has passed or the user may have edited the doc since your read, re-read first.
- **Verify every write.** After `replaceAllText`, check the response for `occurrencesChanged > 0`; a search string that no longer matches returns clean (`{}`) and does nothing. After other writes, read the changed region back.
- **Create Google Docs with `gws docs documents create`, never `gws drive files create`** (the latter produces a binary `application/octet-stream` file regardless of mimeType).
- **Ask before creating or modifying shared Drive content** unless the user explicitly asked for that change. Reading is always fine.
- If a `batchUpdate` returns a 500 while the user is actively editing the doc (write-lock contention): retry once, then stop and hand the user the text to paste manually.

## Token discipline

- Request only what you need: use `fields` in `--params`, cell `range`s instead of whole Sheets, `maxResults` on list calls.
- For long Docs, export as text (`gws drive files export` with `mimeType: text/plain`) and read the file, rather than parsing the full structural JSON. Use `documents get` when you need indices, tabs, comments anchoring, or tables.

## Reference files

Paths below are relative to this skill's folder (`~/.claude/skills/gws/`). Read the matching reference before non-trivial work in a service. Each holds verified gotchas that will otherwise cost you a failed or silently wrong call.

| File | Read before... |
|---|---|
| `references/docs.md` | Reading a Doc programmatically (incl. footnotes, comments, smart chips), any Doc edit, creating a formatted Doc, tabbed docs |
| `references/sheets.md` | Reading cells from a shared Sheet link, writing or appending cells |
| `references/drive.md` | Search queries, exports, uploads, working with the Drive desktop mount |
| `references/calendar.md` | Listing availability, creating events or invites |
| `references/gmail.md` | Searching or reading email |

## Scripts

- `scripts/gdoc_extract.py DOC_ID`: readable text from a Doc that keeps tabs, tables, links, smart chips, footnotes and comments. Use it instead of a paragraph-only walk.
- `scripts/gdoc_insert_markdown.py DOC_ID FILE.md --at 1`: writes markdown into a Doc as real formatting (headings, lists, links, tables, footnotes). To make a new formatted Doc, create a blank one with `gws docs documents create`, then run this. Read the doc back afterwards.
