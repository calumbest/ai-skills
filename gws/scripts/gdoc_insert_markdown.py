#!/usr/bin/env python3
"""Insert a markdown file into a Google Doc as formatted content, via the gws CLI.

For content drafted in markdown that needs to land in a Doc with real headings,
bulleted and numbered lists, bold and links rather than as flat text (or as a hand-pasted blob).

Handles: headings (a single leading `#` maps to the TITLE style, `##`-`####` to
HEADING_2-4), bulleted and numbered lists (nested by indentation: 2 spaces or a tab per
level), `> ` blockquotes (indented), **bold**, *italic* / _italic_, [text](url) links,
pipe tables, footnotes and internal `[text](#heading-slug)` links (GitHub-style slugs).

Tables (`| a | b |` rows; the `|---|` separator row is dropped): inserted as real Docs
tables with 1pt black borders and a bold header row; cells keep bold/italic/links.
Footnotes (`text[^1]` plus a `[^1]: note` definition line anywhere): real Docs footnotes,
note text at 10pt with its own links/emphasis. Both are added in a second pass after the
main insert (one batchUpdate each, bottom-up, re-reading the doc between), so a failure
there leaves the body text in place; the script says which step failed.
(Don't go via pandoc -> .docx -> Drive upload instead; it overrides the doc's named
styles, link format and paragraph spacing.)
With `--stop-at`, that heading and everything after it is dropped, so draft-only
appendices never reach the doc.

Blank lines: by default a blank line between blocks becomes one empty paragraph, as a
markdown reader would show a paragraph break. Runs collapse to one, and no spacer is
added after a heading, before a `##` heading, before a list item or between list items,
so lists stay attached to their intro line. `--compact` drops every blank line (the old default; use it for
inserting into tight templates such as agenda blocks). `--keep-blank` keeps every blank
line as-is and turns a bare `-` into an empty bullet, for docs whose layout depends on
exact spacer lines.

Heading space follows the doc: before parsing, the script reads the
target doc's named styles. A heading whose style has no space above (some docs set
HEADING_3 to 0pt) always gets one spacer line above it after body text, whatever the
markdown's blank lines; a heading whose style already has space above never gets one. If
the styles can't be read, it falls back to the markdown's blank lines as above.

Indices: the whole body goes in with a single insertText, so every styling range
can be computed against the post-insert document. All requests go in one
batchUpdate, applied in order.

Usage:
  python3 gdoc_insert_markdown.py DOC_ID FILE.md --at 670
  python3 gdoc_insert_markdown.py DOC_ID FILE.md --at 670 --replace-to 705
  python3 gdoc_insert_markdown.py DOC_ID FILE.md --at 670 --dry-run
  python3 gdoc_insert_markdown.py DOC_ID FILE.md --at 1 --tab t.abc123  # tabbed docs
  python3 gdoc_insert_markdown.py DOC_ID FILE.md --at 670 --keep-blank  # exact spacer lines
  python3 gdoc_insert_markdown.py DOC_ID FILE.md --at 670 --compact     # no spacer lines

Find the insertion index by dumping paragraph offsets first:
  gws docs documents get --params '{"documentId":"ID","includeTabsContent":true}'
"""

import argparse
import json
import re
import subprocess
import sys

HEADING_STYLE = {1: "TITLE", 2: "HEADING_2", 3: "HEADING_3", 4: "HEADING_4"}
LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
BOLD_RE = re.compile(r"\*\*([^*]+)\*\*")
# Single-delimiter emphasis, resolved after bold so `**x**` is never read as two italics.
# Underscores need non-word neighbours so snake_case names are left alone.
ITALIC_STAR_RE = re.compile(r"(?<![*\w])\*(?![\s*])([^*\n]+?)(?<!\s)\*(?![*\w])")
ITALIC_UNDERSCORE_RE = re.compile(r"(?<![\w])_(?![\s_])([^_\n]+?)(?<!\s)_(?![\w])")
FOOTNOTE_REF_RE = re.compile(r"\[\^([^\]\s]+)\](?!:)")
FOOTNOTE_DEF_RE = re.compile(r"^\[\^([^\]\s]+)\]:\s*(.*)$")
TABLE_SEP_RE = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")


def split_row(line):
    """Cells of a markdown pipe-table row."""
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in line.split("|")]


def parse_inline(text):
    """Strip markdown emphasis/links, returning (clean_text, annotations).

    Annotations are (start, end, kind, payload) offsets into clean_text.
    Links are resolved before bold so that a bolded link keeps both.
    """
    anns = []
    # Footnote references first: zero-width markers, so they're stripped here rather than
    # through resolve() (which assumes the visible text is the match's group 1).
    while True:
        m = FOOTNOTE_REF_RE.search(text)
        if not m:
            break
        text = text[: m.start()] + text[m.end() :]
        anns.append((m.start(), m.start(), "footnote", m.group(1)))

    def resolve(pattern, kind, get_visible, get_payload):
        nonlocal text
        while True:
            m = pattern.search(text)
            if not m:
                return
            visible = get_visible(m)
            text = text[: m.start()] + visible + text[m.end() :]
            shift = len(visible) - (m.end() - m.start())
            # `visible` is always the match's group 1, so a position inside the
            # match (an earlier annotation nested in it, e.g. a link inside
            # **bold**) moves left by the removed opening delimiter, clamped to
            # the visible span. Positions past the match shift by the net size
            # change; positions before it stay put.
            prefix = m.start(1) - m.start()

            def adjust(p):
                if p >= m.end():
                    return p + shift
                if p > m.start():
                    return min(max(p - prefix, m.start()), m.start() + len(visible))
                return p

            anns[:] = [(adjust(s), adjust(e), k, p) for (s, e, k, p) in anns]
            anns.append((m.start(), m.start() + len(visible), kind, get_payload(m)))

    resolve(LINK_RE, "link", lambda m: m.group(1), lambda m: m.group(2))
    resolve(BOLD_RE, "bold", lambda m: m.group(1), lambda m: None)
    resolve(ITALIC_STAR_RE, "italic", lambda m: m.group(1), lambda m: None)
    resolve(ITALIC_UNDERSCORE_RE, "italic", lambda m: m.group(1), lambda m: None)
    return text, anns


def indent_level(raw):
    """Nesting level from leading whitespace: a tab or 2 spaces per level."""
    ws = re.match(r"^[ \t]*", raw).group(0)
    return min(len(ws.replace("\t", "  ")) // 2, 8)


BLANK = {"text": "", "style": "NORMAL_TEXT", "bullet": None, "level": 0, "quote": False, "anns": []}


def doc_spaced_styles(doc_id, tab_id=None):
    """Styles (TITLE, SUBTITLE, HEADING_n) that have space above in this doc (or tab), or None."""
    params = {"documentId": doc_id}
    if tab_id:
        params["includeTabsContent"] = True
    else:
        params["fields"] = "namedStyles"
    try:
        r = subprocess.run(["gws", "docs", "documents", "get", "--params", json.dumps(params)],
                           capture_output=True, text=True, timeout=60)
        doc = json.loads(r.stdout[r.stdout.index("{"):])
    except Exception:
        return None
    styles = doc.get("namedStyles")
    if tab_id:
        stack, styles = list(doc.get("tabs", [])), None
        while stack:
            t = stack.pop()
            if t.get("tabProperties", {}).get("tabId") == tab_id:
                styles = t.get("documentTab", {}).get("namedStyles")
                break
            stack += t.get("childTabs", [])
    if not styles or "styles" not in styles:
        return None
    return {st["namedStyleType"] for st in styles["styles"]
            if st.get("namedStyleType", "").startswith(("HEADING", "TITLE", "SUBTITLE"))
            and st.get("paragraphStyle", {}).get("spaceAbove", {}).get("magnitude", 0) > 0}


def parse_markdown(md, stop_at=None, keep_blank=False, compact=False, spaced=None):
    """Return (paragraphs, footnote definitions).

    Paragraph dicts: text, style, bullet, level, quote, annotations, and for a table
    placeholder `table`: a list of rows, each a list of (text, anns) cells.
    Footnote definitions: {id: (text, anns)}.

    spaced: the doc's styles with space above (doc_spaced_styles). When given, heading
    spacers follow the doc instead of the markdown's blank lines.
    """
    paras = []
    footnotes = {}
    pending_blank = False
    in_table = False
    lines = md.split("\n")
    # The file's trailing newline would otherwise add one spurious spacer.
    while lines and not lines[-1].strip():
        lines.pop()
    for raw in lines:
        line = raw.rstrip()
        if stop_at and line.startswith(stop_at):
            break
        fd = FOOTNOTE_DEF_RE.match(line)
        if fd:
            footnotes[fd.group(1)] = parse_inline(fd.group(2))
            in_table = False
            continue
        if line.lstrip().startswith("|"):
            if TABLE_SEP_RE.match(line):
                continue
            cells = [parse_inline(c) for c in split_row(line)]
            if in_table:
                paras[-1]["table"].append(cells)
            else:
                # The table goes in as an empty placeholder paragraph; insertTable adds
                # its own blank line before and after, so no spacer either side.
                paras.append(dict(BLANK, anns=[], table=[cells]))
                in_table = True
            pending_blank = False
            continue
        if in_table:
            in_table = False
            if not line.strip():
                continue
        if not line.strip():
            if keep_blank:
                paras.append(dict(BLANK, anns=[]))
            elif not compact and paras:
                pending_blank = True
            continue

        bullet, level, quote = None, 0, False
        m = re.match(r"^\s*[*-](?:\s+(.*))?$", line) if keep_blank else re.match(r"^\s*[*-]\s+(.*)$", line)
        if m:
            bullet, level, line = "disc", indent_level(raw), m.group(1) or ""
        else:
            m = re.match(r"^\s*\d+[.)]\s+(.*)$", line)
            if m:
                bullet, level, line = "number", indent_level(raw), m.group(1)
            else:
                m = re.match(r"^\s*>\s?(.*)$", line)
                if m:
                    quote, line = True, m.group(1)

        style = "NORMAL_TEXT"
        h = re.match(r"^(#{1,4})\s+(.*)$", line)
        if h:
            style, line = HEADING_STYLE[len(h.group(1))], h.group(2)
            bullet, level = None, 0

        # Default spacing: one spacer per paragraph break, but never after a heading
        # (it has its own spacing), in front of a list item, or in front of a title or
        # HEADING_2 (the Docs style already adds space above).
        if spaced is not None and style not in ("NORMAL_TEXT", "TITLE"):
            # Follow the doc: a spacer above a heading exactly when its style has no space
            # above and body text (a list item counts) comes right before it.
            prev = paras[-1] if paras else None
            if (style not in spaced and prev and prev["style"] == "NORMAL_TEXT"
                    and prev["text"]):
                paras.append(dict(BLANK, anns=[]))
        elif (pending_blank and not bullet and paras[-1]["style"] == "NORMAL_TEXT"
                and not paras[-1].get("table")
                and style not in ("TITLE", "HEADING_2")):
            paras.append(dict(BLANK, anns=[]))
        pending_blank = False

        text, anns = parse_inline(line)
        paras.append({"text": text, "style": style, "bullet": bullet, "level": level,
                      "quote": quote, "anns": anns})
    # A table placeholder must not be preceded by a spacer: insertTable adds one.
    out = []
    for p in paras:
        if p.get("table") and out and out[-1] is not p and not out[-1]["text"] \
                and not out[-1].get("table") and out[-1]["style"] == "NORMAL_TEXT" and not out[-1]["bullet"]:
            out.pop()
        out.append(p)
    return out, footnotes


def u16len(s):
    """Length in UTF-16 code units — the unit of Docs API indices.

    Python's len() counts code points, so emoji and other astral-plane
    characters (2 UTF-16 units each) silently shift every later range.
    """
    return len(s.encode("utf-16-le")) // 2


def build_requests(paras, at, tab_id=None):
    """One insertText, then styling requests against post-insert indices.

    Returns (requests, post): post lists the footnote references and tables to add in
    the second pass, as ("footnote", index, id) / ("table", index, rows), with indices
    valid after this batch (bullet nesting tabs already accounted for).
    """

    def loc(d):
        if tab_id:
            d["tabId"] = tab_id
        return d

    # Nesting: lead each nested list item with one tab per level. createParagraphBullets
    # consumes leading tabs and sets nestingLevel from them; indenting via
    # updateParagraphStyle does not change the nesting level.
    paras = [dict(p, text="\t" * p.get("level", 0) + p["text"],
                  anns=[(s + p.get("level", 0), e + p.get("level", 0), k, v)
                        for (s, e, k, v) in p["anns"]])
             if p["bullet"] and p.get("level") else p for p in paras]

    body = "".join(p["text"] + "\n" for p in paras)
    requests = [{"insertText": {"location": loc({"index": at}), "text": body}}]

    offsets, cursor = [], at
    for p in paras:
        offsets.append(cursor)
        cursor += u16len(p["text"]) + 1

    # createParagraphBullets consumes each nested item's leading tabs, so every later
    # index moves left by the tabs consumed at or before it.
    post, tabs_so_far = [], 0
    for p, start in zip(paras, offsets):
        if p["bullet"]:
            tabs_so_far += p.get("level", 0)
        if p.get("table"):
            post.append(("table", start - tabs_so_far, p["table"]))
        for a_start, a_end, kind, payload in p["anns"]:
            if kind == "footnote":
                post.append(("footnote", start + u16len(p["text"][:a_start]) - tabs_so_far, payload))
            elif kind == "link" and payload.startswith("#"):
                post.append(("anchor", start + u16len(p["text"][:a_start]) - tabs_so_far,
                             (start + u16len(p["text"][:a_end]) - tabs_so_far, payload[1:])))

    for p, start in zip(paras, offsets):
        end = start + u16len(p["text"]) + 1
        # Always set the named style, NORMAL_TEXT included: paragraphs created by
        # insertText inherit the style of the paragraph at the insertion index, so
        # inserting just before a heading would otherwise leave every body line
        # styled as that heading.
        requests.append({
            "updateParagraphStyle": {
                "range": loc({"startIndex": start, "endIndex": end}),
                "paragraphStyle": {"namedStyleType": p["style"]},
                "fields": "namedStyleType",
            }
        })
        if p.get("quote"):
            requests.append({
                "updateParagraphStyle": {
                    "range": loc({"startIndex": start, "endIndex": end}),
                    "paragraphStyle": {"indentStart": {"magnitude": 36, "unit": "PT"},
                                       "indentFirstLine": {"magnitude": 36, "unit": "PT"}},
                    "fields": "indentStart,indentFirstLine",
                }
            })
        for a_start, a_end, kind, payload in p["anns"]:
            # Annotation offsets are code-point positions in the text; convert
            # to UTF-16 units via the prefix so emoji don't shift the range.
            rng = loc({
                "startIndex": start + u16len(p["text"][:a_start]),
                "endIndex": start + u16len(p["text"][:a_end]),
            })
            if kind == "footnote" or (kind == "link" and payload.startswith("#")):
                continue  # added in the second pass
            if kind in ("bold", "italic"):
                requests.append({
                    "updateTextStyle": {
                        "range": rng, "textStyle": {kind: True}, "fields": kind,
                    }
                })
            else:
                requests.append({
                    "updateTextStyle": {
                        "range": rng,
                        "textStyle": {"link": {"url": payload}},
                        "fields": "link",
                    }
                })

    # Bullets last: createParagraphBullets doesn't shift indices, but applying it
    # before the text styles above made Docs drop some link formatting in testing.
    # One request per contiguous run of the same list kind — per-paragraph calls
    # create separate list entities, which renders numbered items as 1,1,1.
    # Runs are applied bottom-up: consuming a run's nesting tabs shifts every index
    # after it, so a later run must be bulleted before an earlier one.
    PRESET = {"disc": "BULLET_DISC_CIRCLE_SQUARE", "number": "NUMBERED_DECIMAL_ALPHA_ROMAN"}
    bullet_requests = []
    i = 0
    while i < len(paras):
        kind = paras[i]["bullet"]
        if not kind:
            i += 1
            continue
        j = i
        while j + 1 < len(paras) and paras[j + 1]["bullet"] == kind:
            j += 1
        run_end = offsets[j] + u16len(paras[j]["text"]) + 1
        bullet_requests.append({
            "createParagraphBullets": {
                "range": loc({"startIndex": offsets[i], "endIndex": run_end}),
                "bulletPreset": PRESET[kind],
            }
        })
        i = j + 1
    return requests + bullet_requests[::-1], post


def style_requests(anns, text, start, segment=None, tab_id=None, extra=None):
    """updateTextStyle requests for inline annotations of `text` placed at `start`."""
    out = []
    for a_start, a_end, kind, payload in anns:
        if kind == "footnote" or a_end <= a_start:
            continue
        rng = {"startIndex": start + u16len(text[:a_start]), "endIndex": start + u16len(text[:a_end])}
        if segment:
            rng["segmentId"] = segment
        if tab_id:
            rng["tabId"] = tab_id
        style = {"link": {"url": payload}} if kind == "link" else {kind: True}
        out.append({"updateTextStyle": {"range": rng, "textStyle": style,
                                        "fields": "link" if kind == "link" else kind}})
    return out


def gws_json(args):
    r = subprocess.run(["gws"] + args, capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        raise RuntimeError((r.stderr.strip() or r.stdout.strip())[:800])
    return json.loads(r.stdout[r.stdout.index("{"):])


def batch(doc_id, requests):
    return gws_json(["docs", "documents", "batchUpdate", "--params", json.dumps({"documentId": doc_id}),
                     "--json", json.dumps({"requests": requests})])


def get_tab(doc_id, tab_id=None):
    """(body content, footnotes) of the doc, or of one tab."""
    params = {"documentId": doc_id}
    if tab_id:
        params["includeTabsContent"] = True
    doc = gws_json(["docs", "documents", "get", "--params", json.dumps(params)])
    if not tab_id:
        return doc["body"]["content"], doc.get("footnotes", {})
    stack = list(doc.get("tabs", []))
    while stack:
        t = stack.pop()
        if t.get("tabProperties", {}).get("tabId") == tab_id:
            dt = t["documentTab"]
            return dt["body"]["content"], dt.get("footnotes", {})
        stack += t.get("childTabs", [])
    raise RuntimeError(f"tab {tab_id} not found")


def slug(text):
    """GitHub-style heading anchor: lowercase, punctuation dropped, spaces to hyphens."""
    return re.sub(r"\s", "-", re.sub(r"[^\w\s-]", "", text.strip().lower()))


def link_anchors(doc_id, anchors, tab_id=None):
    """Point `[text](#heading-slug)` links at the matching heading. Returns unresolved slugs."""
    content, _ = get_tab(doc_id, tab_id)
    ids = {}
    for e in content:
        ps = e.get("paragraph", {}).get("paragraphStyle", {})
        if ps.get("headingId"):
            text = "".join(r.get("textRun", {}).get("content", "") for r in e["paragraph"]["elements"])
            ids.setdefault(slug(text), ps["headingId"])
    reqs, missing = [], []
    for start, (end, target) in anchors:
        hid = ids.get(target)
        if not hid:
            missing.append(target)
            continue
        rng = {"startIndex": start, "endIndex": end}
        link = {"headingId": hid}
        if tab_id:
            rng["tabId"] = tab_id
            link = {"heading": {"id": hid, "tabId": tab_id}}
        reqs.append({"updateTextStyle": {"range": rng, "textStyle": {"link": link}, "fields": "link"}})
    if reqs:
        batch(doc_id, reqs)
    return missing


# 1pt solid black is also the Docs default for a new table (the API then reports the
# border as unset); setting it explicitly keeps the borders if the default ever changes.
BORDER = {"color": {"color": {"rgbColor": {}}}, "width": {"magnitude": 1, "unit": "PT"}, "dashStyle": "SOLID"}


def add_table(doc_id, index, rows, tab_id=None):
    ncols = max(len(r) for r in rows)
    loc = {"index": index}
    if tab_id:
        loc["tabId"] = tab_id
    batch(doc_id, [{"insertTable": {"rows": len(rows), "columns": ncols, "location": loc}}])
    content, _ = get_tab(doc_id, tab_id)
    table = min((e for e in content if "table" in e and e["startIndex"] >= index),
                key=lambda e: e["startIndex"])
    cells = [(r, c, cell["content"][0]["startIndex"])
             for r, row in enumerate(table["table"]["tableRows"])
             for c, cell in enumerate(row["tableCells"])]
    reqs = []
    # Last cell first: each request applies in order, so a cell's style ranges are
    # computed before any earlier cell's text shifts it.
    for r, c, start in reversed(cells):
        text, anns = rows[r][c] if c < len(rows[r]) else ("", [])
        if not text:
            continue
        loc = {"index": start}
        if tab_id:
            loc["tabId"] = tab_id
        reqs.append({"insertText": {"location": loc, "text": text}})
        if r == 0:
            anns = anns + [(0, len(text), "bold", None)]
        reqs += style_requests(anns, text, start, tab_id=tab_id)
    tloc = {"index": table["startIndex"]}
    if tab_id:
        tloc["tabId"] = tab_id
    reqs.append({"updateTableCellStyle": {
        "tableStartLocation": tloc,
        "tableCellStyle": {f"border{s}": BORDER for s in ("Top", "Bottom", "Left", "Right")},
        "fields": "borderTop,borderBottom,borderLeft,borderRight"}})
    batch(doc_id, reqs)


def add_footnote(doc_id, index, note, tab_id=None):
    text, anns = note
    loc = {"index": index}
    if tab_id:
        loc["tabId"] = tab_id
    reply = batch(doc_id, [{"createFootnote": {"location": loc}}])
    fid = reply["replies"][0]["createFootnote"]["footnoteId"]
    if not text:
        return
    # A new footnote holds " \n" (Docs' own space after the number); write after it.
    seg = {"segmentId": fid, "index": 1}
    if tab_id:
        seg["tabId"] = tab_id
    rng = {"segmentId": fid, "startIndex": 1, "endIndex": 1 + u16len(text)}
    if tab_id:
        rng["tabId"] = tab_id
    reqs = [{"insertText": {"location": seg, "text": text}},
            {"updateTextStyle": {"range": rng, "textStyle": {"fontSize": {"magnitude": 10, "unit": "PT"}},
                                 "fields": "fontSize"}}]
    reqs += style_requests(anns, text, 1, segment=fid, tab_id=tab_id)
    batch(doc_id, reqs)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("doc_id")
    ap.add_argument("markdown_file")
    ap.add_argument("--at", type=int, required=True, help="Insertion index")
    ap.add_argument("--replace-to", type=int,
                    help="Delete from --at to this index first (replaces existing content)")
    ap.add_argument("--tab", help="Tab ID to write into (tabbed docs; omit for single-tab docs)")
    ap.add_argument("--stop-at", default=None,
                    help="Drop this heading line and everything after it, e.g. '## Notes to self' (default: keep everything)")
    ap.add_argument("--keep-blank", action="store_true",
                    help="Keep every blank line as an empty paragraph and a bare '-' as an empty bullet")
    ap.add_argument("--compact", action="store_true",
                    help="Drop every blank line (default: one spacer per paragraph break)")
    ap.add_argument("--dry-run", action="store_true",
                    help="Print the request payload without sending it")
    args = ap.parse_args()

    md = open(args.markdown_file).read()
    spaced = None
    if not (args.compact or args.keep_blank):
        spaced = doc_spaced_styles(args.doc_id, args.tab)
        print("Doc styles with space above: " + (", ".join(sorted(spaced)) or "none")
              if spaced is not None else
              "Could not read doc styles; following the markdown's blank lines", file=sys.stderr)
    paras, footnotes = parse_markdown(md, stop_at=args.stop_at, keep_blank=args.keep_blank,
                                      compact=args.compact, spaced=spaced)
    if not paras:
        sys.exit("Nothing to insert — check --stop-at")

    requests = []
    if args.replace_to:
        if args.replace_to <= args.at:
            sys.exit("--replace-to must be greater than --at")
        rng = {"startIndex": args.at, "endIndex": args.replace_to}
        if args.tab:
            rng["tabId"] = args.tab
        requests.append({"deleteContentRange": {"range": rng}})
    body_requests, post = build_requests(paras, args.at, tab_id=args.tab)
    requests += body_requests
    missing = [pid for kind, _, pid in post if kind == "footnote" and pid not in footnotes]
    if missing:
        sys.exit(f"Footnote reference(s) with no [^id]: definition: {', '.join(missing)}")

    print(f"{len(paras)} paragraphs, {len(requests)} requests", file=sys.stderr)
    for p in paras[:4]:
        print(f"  [{p['style']}{' ' + p['bullet'].upper() if p['bullet'] else ''}] {p['text'][:70]}",
              file=sys.stderr)

    if post:
        print(f"Then: {sum(k == 'anchor' for k, _, _ in post)} internal link(s), "
              f"{sum(k == 'table' for k, _, _ in post)} table(s), "
              f"{sum(k == 'footnote' for k, _, _ in post)} footnote(s)", file=sys.stderr)
    if args.dry_run:
        print(json.dumps({"requests": requests,
                          "post": [(k, i, f"{len(pid)} rows" if k == "table" else pid)
                                   for k, i, pid in post]}, indent=2))
        return

    # documentId is a path param; requests go in the request body via --json.
    # Putting requests in --params makes the CLI stringify the array (HTTP 411).
    result = subprocess.run(
        ["gws", "docs", "documents", "batchUpdate",
         "--params", json.dumps({"documentId": args.doc_id}),
         "--json", json.dumps({"requests": requests})],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        err = (result.stderr.strip() or result.stdout.strip())[:800]
        if result.returncode in (137, -9):
            err += ("\n(SIGKILL with no output = endpoint security software likely killed Node — "
                    "check node is at /usr/local/bin/node; see SKILL.md)")
        sys.exit(f"batchUpdate failed: {err}")
    # Internal links first: they don't move any text, and their indices are only valid
    # before the tables and footnotes go in.
    anchors = [(i, pl) for k, i, pl in post if k == "anchor"]
    if anchors:
        missing = link_anchors(args.doc_id, anchors, tab_id=args.tab)
        if missing:
            print("No heading found for internal link(s), left unlinked: #" + ", #".join(missing),
                  file=sys.stderr)
    # Second pass, bottom-up so each insertion leaves earlier indices valid.
    for kind, index, payload in sorted((x for x in post if x[0] != "anchor"), key=lambda x: -x[1]):
        try:
            if kind == "table":
                add_table(args.doc_id, index, payload, tab_id=args.tab)
            else:
                add_footnote(args.doc_id, index, footnotes[payload], tab_id=args.tab)
        except Exception as e:
            sys.exit(f"Body inserted, but adding {kind} at index {index} failed "
                     f"(later items were added; earlier ones were not): {e}")
    print("OK", file=sys.stderr)


if __name__ == "__main__":
    main()
