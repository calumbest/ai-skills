#!/usr/bin/env python3
"""Extract readable text from a Google Doc via the gws CLI.

Handles the things naive extractors miss:
  - tabs (including nested child tabs)
  - tables (rendered as | cell | cell | rows)
  - hyperlinks (rendered as [text](url))
  - smart chips: richLink (Drive files, rendered as [title](url)) and person chips
  - footnotes (rendered as [^N] refs with a Footnotes section per tab/body;
    footnote text lives in a separate `footnotes` map, not the body)
  - comments and their replies (fetched separately via the Drive API)

Comments are ON by default. They live outside the document body, so
documents.get never returns them -- which means review threads, corrections,
and reviewer asks are invisible to a body-only read; on working docs that is
often where the actual decisions live.
Only the most recent --max-comments are shown; truncation is always announced.

Usage:
  python3 gdoc_extract.py DOC_ID [--tabs t.abc,t.def]
  python3 gdoc_extract.py DOC_ID --comments-since 2026-07-23
  python3 gdoc_extract.py DOC_ID --no-comments
  python3 gdoc_extract.py --file cached_doc.json [--tabs t.abc]

With no --tabs, prints every tab prefixed by a "===== TAB: title (id) =====" header.
"""

import argparse
import html
import json
import subprocess
import sys

COMMENT_FIELDS = (
    "comments(id,createdTime,modifiedTime,author(displayName),content,"
    "quotedFileContent(value),resolved,"
    "replies(author(displayName),content,createdTime)),nextPageToken"
)


def fetch_doc(doc_id):
    cmd = [
        "gws", "docs", "documents", "get",
        "--params", json.dumps({"documentId": doc_id, "includeTabsContent": True}),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"gws failed: {result.stderr.strip()[:500]}")
    return json.loads(result.stdout)


def fetch_comments(doc_id, max_pages=10):
    """Return (comments, truncated_by_paging) from the Drive API.

    Comments are a Drive resource, not a Docs one, so this is a second call.
    A failure here must not lose the body text -- callers get an empty list
    and a warning on stderr instead.
    """
    comments, token = [], None
    for _ in range(max_pages):
        params = {"fileId": doc_id, "fields": COMMENT_FIELDS, "pageSize": 100}
        if token:
            params["pageToken"] = token
        result = subprocess.run(
            ["gws", "drive", "comments", "list", "--params", json.dumps(params)],
            capture_output=True, text=True,
        )
        if result.returncode != 0:
            print(
                f"WARNING: could not fetch comments: {result.stderr.strip()[:300]}",
                file=sys.stderr,
            )
            return comments, False
        payload = json.loads(result.stdout)
        comments.extend(payload.get("comments", []))
        token = payload.get("nextPageToken")
        if not token:
            return comments, False
    return comments, True


def format_comments(comments, since=None, max_comments=40, paged_out=False):
    total = len(comments)
    if since:
        comments = [c for c in comments if c.get("createdTime", "") >= since]
    comments.sort(key=lambda c: c.get("createdTime", ""))
    shown = comments[-max_comments:] if max_comments else comments
    dropped = len(comments) - len(shown)

    lines = [f"===== COMMENTS ({len(shown)} shown of {total} on the doc) ====="]
    if since:
        lines.append(f"(filtered to comments created on or after {since})")
    if dropped:
        lines.append(
            f"WARNING: {dropped} older comments in range not shown "
            f"(--max-comments {max_comments}). Raise it or use --comments-since."
        )
    if paged_out:
        lines.append("WARNING: hit the page limit; the doc has more comments than were fetched.")
    if not shown:
        lines.append("(none)")
        return lines

    for c in shown:
        author = c.get("author", {}).get("displayName", "?")
        when = c.get("createdTime", "")[:16]
        state = " [RESOLVED]" if c.get("resolved") else ""
        lines.append("-" * 60)
        lines.append(f"{when} | {author}{state}")
        anchor = html.unescape((c.get("quotedFileContent") or {}).get("value", "")).strip()
        if anchor:
            lines.append(f"  ON: {' '.join(anchor.split())}")
        lines.append(f"  >> {html.unescape(c.get('content', '')).strip()}")
        for r in c.get("replies", []):
            r_who = r.get("author", {}).get("displayName", "?")
            r_when = r.get("createdTime", "")[:16]
            body = html.unescape(r.get("content", "")).strip()
            lines.append(f"     REPLY {r_when} {r_who}: {body}")
    return lines


def walk_tabs(tabs, out):
    for t in tabs:
        out.append(t)
        walk_tabs(t.get("childTabs", []), out)


def para_text(para, refs=None):
    parts = []
    for el in para.get("elements", []):
        fr = el.get("footnoteReference")
        if fr:
            num = fr.get("footnoteNumber", fr.get("footnoteId", "?"))
            parts.append(f"[^{num}]")
            if refs is not None:
                refs.append((fr.get("footnoteId"), num))
            continue
        rl = el.get("richLink")  # smart chip linking a Drive file / Calendar event
        if rl:
            props = rl.get("richLinkProperties", {})
            uri = props.get("uri", "")
            parts.append(f"[{props.get('title') or uri}]({uri})")
            continue
        person = el.get("person")  # people smart chip
        if person:
            pp = person.get("personProperties", {})
            parts.append(pp.get("name") or pp.get("email", ""))
            continue
        tr = el.get("textRun")
        if not tr:
            continue
        txt = tr.get("content", "")
        link = tr.get("textStyle", {}).get("link", {}).get("url")
        if link:
            parts.append(f"[{txt.strip()}]({link})")
        else:
            parts.append(txt)
    return "".join(parts).rstrip()


HEADING_PREFIX = {
    "HEADING_1": "# ",
    "HEADING_2": "## ",
    "HEADING_3": "### ",
    "HEADING_4": "#### ",
}


def extract(content, refs=None):
    lines = []
    for el in content:
        if "paragraph" in el:
            para = el["paragraph"]
            style = para.get("paragraphStyle", {}).get("namedStyleType", "")
            bullet = "  - " if para.get("bullet") else ""
            text = para_text(para, refs)
            if not text:
                continue
            lines.append(HEADING_PREFIX.get(style, bullet) + text)
        elif "table" in el:
            lines.append("[TABLE]")
            for row in el["table"].get("tableRows", []):
                cells = []
                for cell in row.get("tableCells", []):
                    cell_lines = extract(cell.get("content", []), refs)
                    cells.append(" / ".join(l.strip("- ").strip() for l in cell_lines if l.strip()))
                lines.append("| " + " | ".join(cells) + " |")
            lines.append("[/TABLE]")
        elif "tableOfContents" in el:
            lines.extend(extract(el["tableOfContents"].get("content", []), refs))
    return lines


def format_footnotes(fn_map, refs):
    """Render a segment's footnotes map, ordered by first reference in the text.

    Unreferenced footnotes (shouldn't happen, but the API allows it) are
    appended with a '?' number rather than dropped silently.
    """
    if not fn_map:
        return []
    order, seen = [], set()
    for fid, num in refs or []:
        if fid in fn_map and fid not in seen:
            seen.add(fid)
            order.append((num, fid))
    for fid in fn_map:
        if fid not in seen:
            order.append(("?", fid))
    lines = ["", "Footnotes:"]
    for num, fid in order:
        content = fn_map[fid].get("content", [])
        text = " ".join(l.strip() for l in extract(content, []) if l.strip())
        lines.append(f"[^{num}]: {text}")
    return lines


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("doc_id", nargs="?", help="Google Doc ID")
    ap.add_argument("--file", help="Path to cached documents.get JSON instead of fetching")
    ap.add_argument("--tabs", help="Comma-separated tab IDs to print (default: all)")
    ap.add_argument("--no-comments", action="store_true",
                    help="Skip the comments section (comments are included by default)")
    ap.add_argument("--comments-only", action="store_true",
                    help="Print only comments, not the document body")
    ap.add_argument("--comments-since", metavar="DATE",
                    help="Only show comments created on/after this date, e.g. 2026-07-23")
    ap.add_argument("--max-comments", type=int, default=40,
                    help="Most recent N comments to show (default 40, 0 = all)")
    args = ap.parse_args()

    if not args.doc_id and not args.file:
        ap.error("provide DOC_ID or --file")
    if (args.comments_only or not args.no_comments) and not args.doc_id:
        # Comments need a live doc ID; --file only carries body content.
        if args.comments_only:
            ap.error("--comments-only requires DOC_ID (comments are not in cached JSON)")
        args.no_comments = True

    doc = json.load(open(args.file)) if args.file else fetch_doc(args.doc_id)

    def print_comments():
        comments, paged_out = fetch_comments(args.doc_id)
        print("\n".join(format_comments(
            comments,
            since=args.comments_since,
            max_comments=args.max_comments,
            paged_out=paged_out,
        )))

    if args.comments_only:
        print_comments()
        return

    all_tabs = []
    walk_tabs(doc.get("tabs", []), all_tabs)
    wanted = set(args.tabs.split(",")) if args.tabs else None

    if not all_tabs:  # untabbed doc
        refs = []
        lines = extract(doc.get("body", {}).get("content", []), refs)
        lines += format_footnotes(doc.get("footnotes", {}), refs)
        print("\n".join(lines))
    else:
        for t in all_tabs:
            tp = t.get("tabProperties", {})
            if wanted and tp.get("tabId") not in wanted:
                continue
            print(f"===== TAB: {tp.get('title')} ({tp.get('tabId')}) =====")
            doc_tab = t.get("documentTab", {})
            refs = []
            lines = extract(doc_tab.get("body", {}).get("content", []), refs)
            lines += format_footnotes(doc_tab.get("footnotes", {}), refs)
            print("\n".join(lines))
            print()

    if not args.no_comments:
        print()
        print_comments()


if __name__ == "__main__":
    main()
