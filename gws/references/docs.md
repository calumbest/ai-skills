# Google Docs via gws

## Reading a Doc

```bash
gws docs documents get --params '{"documentId":"<id>"}' 2>/dev/null
```

- **Tables are a separate element type; a paragraph-only walk drops them silently.** `body.content[]` holds `paragraph`, `table`, `sectionBreak`, and `tableOfContents`. Iterating only `paragraph` returns clean-looking text missing every table (in table-heavy docs that can be a quarter of the content). Recurse into `tableRows[].tableCells[].content`, including nested tables.
- **Tabbed docs**: pass `{"includeTabsContent": true}`. Content lives under `tabs[].documentTab.body`, IDs under `tabs[].tabProperties.tabId` (recurse into `childTabs`).
- **`?tab=t.0` in a URL is not reliably the first tab.** Tab IDs are not positional. Resolve the `tab=` id against `tabs[].tabProperties.tabId` depth-first instead of assuming an index.
- **Footnotes are not in the body.** The body only carries `footnoteReference` elements (id + number); the text lives in a separate `footnotes` map on the document (or on each `tabs[].documentTab`). A body-only walk silently drops every footnote — on docs written to push detail into footnotes, that's where the substance is.
- **Smart chips are separate element types too.** A Drive-file chip is a `richLink` element (`richLinkProperties.title`/`.uri`), a person chip is a `person` element — neither is a `textRun`, so a textRun-only walk renders `Drive: ` with the actual link silently gone. Hyperlinks on regular text live at `textRun.textStyle.link.url`.
- **Comments never appear in `documents.get` at all.** They are a Drive resource: `gws drive comments list --params '{"fileId":"<docId>","fields":"comments(author(displayName),content,quotedFileContent(value),resolved,replies(author(displayName),content)),nextPageToken","pageSize":100}'` (paginate via `nextPageToken`). Review threads and reviewer asks are invisible to a body-only read.
- `scripts/gdoc_extract.py` in this skill handles all of the above (tabs, tables, links, chips, footnotes, comments): `python3 scripts/gdoc_extract.py DOC_ID`.
- For plain text of a long doc, prefer a Drive export (see `drive.md`) over parsing structural JSON.

## Creating a Doc

```bash
gws docs documents create --json '{"title": "Doc title"}'
# Returns documentId; edit link is https://docs.google.com/document/d/<id>/edit
```

The title goes in `--json` (request body), not `--params`: `documents.create` has no query params, and a title passed via `--params` is silently ignored — the call succeeds and creates an untitled doc.

Never use `gws drive files create` for this: it creates `application/octet-stream` regardless of the mimeType param.

## Editing: choose the smallest tool

1. **Targeted text changes** → `batchUpdate` with `replaceAllText`. Always check the response for `occurrencesChanged > 0`; if the search text changed between your read and write, the call returns `{}` and did nothing.
2. **Restructuring one section** → surgical multi-request `batchUpdate` (below). Preserves formatting and comments outside the touched region.
3. **Full rewrite** → avoid. `deleteContentRange` + `insertText` strips all formatting. For a structural rewrite, write a local markdown copy and either insert it with `scripts/gdoc_insert_markdown.py` (below) or let the user paste it in.
4. **Feedback rather than edits** — anchored comments, replies, suggestion-mode (tracked) changes → these need Google's Docs API Developer Preview, which your Google Cloud project must be enrolled in. Without it, stick to reading and direct edits, or leave comments through the Drive comments API (unanchored).

For `batchUpdate`, the split matters in a doc-specific way: `documentId` goes in `--params`, the `requests` array goes in `--json`. Putting `requests` in `--params` makes the CLI stringify the array and Google returns an opaque **HTTP 411** (not the usual silent ignore).

If `batchUpdate` 500s while the doc is being actively edited (write-lock contention): one retry, then stop and hand over the text to paste manually.

## Formatting recipe (building a styled Doc)

Combine all requests in ONE `batchUpdate`, in order:

1. `deleteContentRange` to clear existing content (only if `endIndex > 2`; 2 means the doc is empty)
2. `insertText` at index 1
3. `updateParagraphStyle` with `"namedStyleType"` (TITLE, SUBTITLE, HEADING_1, HEADING_2) per paragraph
4. `updateTextStyle` with `"bold"` / `"italic"` on character ranges
5. `createParagraphBullets` per contiguous bullet group

Key mechanics:

- Build the payload in a Python heredoc; shell escaping breaks on newlines.
- Character indices start at 1 (0 is the section break). Track position cumulatively as you insert.
- **Compute all offsets in UTF-16 code units** (`len(s.encode('utf-16-le'))//2` in Python) so emoji and other surrogate pairs don't shift ranges.
- You cannot delete the trailing newline at the end of a body segment (400 error). Insert at index 1 instead of deleting first.
- If the call is SIGKILLed (exit 137, no output), endpoint security software likely killed Node; see SKILL.md. Fix the install; don't chunk the requests.

`scripts/gdoc_insert_markdown.py` automates this whole recipe for markdown source (headings, nested bullets and numbered lists, `> ` quotes, bold, italic, links): one `insertText`, every styling range computed in UTF-16 units against the post-insert document. Blank lines become one spacer paragraph per paragraph break by default (none after headings, before a `##` heading or before list items); `--compact` drops them, `--keep-blank` keeps every one. `--tab t.<id>` targets a tab; `--dry-run` prints the payload without calling the API.

## Surgical edits to a live Doc

Rebuild only the contiguous section that changes: delete its `[start, nextHeadingStart)` range, `insertText` the replacement at `start`. Use `replaceAllText` for in-place tweaks elsewhere.

- **Order requests from highest start-index to lowest, `replaceAllText` last.** Top-down index ops keep hardcoded indices valid; a lower-index change would shift everything below it. `replaceAllText` is index-free, so it runs safely at the end.
- **Heading-style inheritance gotcha**: inserting at the start of a heading paragraph makes the inserted paragraphs inherit that heading style. After the insert, reset the inserted range to `NORMAL_TEXT` with `updateParagraphStyle`, then promote the intended headings.

## Tabs

Tab **content is editable**: put the `tabId` in every `location`/`range` object, e.g. `"location": {"index": N, "tabId": "t.0"}`. Inserts work anywhere in the tab, not just at the end. Only *creating new tabs* is UI-only; for content destined for a new tab, write it into an existing tab and ask the user to cut/paste.
