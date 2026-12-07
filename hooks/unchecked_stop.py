#!/usr/bin/env python3
"""Stop hook: when Claude's reply says it hasn't checked something, send it back to check before you see it.

What I use it for: I kept having to ask Claude to check things it had just told me it hadn't checked (a figure,
a quote, a claim about a paper), even with a written rule about sourcing in its instructions. A rule in context
wasn't enough, so this checks the finished reply in code.

If the reply's prose (code blocks and `inline code` left out) says "I haven't checked", "from memory", "unverified",
"check a few rows" and the like, the hook blocks the stop once with a reason telling Claude to do the check, or say in
one line why it can't. The second stop in a row (stop_hook_active) always goes through, so an honest "can't check
this from here" still reaches you and it can't loop. Each catch is logged to ~/.claude/unchecked_catches.jsonl, so
you can see how often it fires and tune the patterns.

Set UNCHECKED_STOP_OFF=1 in the environment to silence it (e.g. for headless or scheduled runs).

Install: save this file somewhere stable and add it to the "hooks" section of ~/.claude/settings.json
(or a project's .claude/settings.json):

  "Stop": [{"hooks": [{"type": "command", "command": "python3 /path/to/unchecked_stop.py"}]}]
"""
import json
import os
import re
import sys
import time
from pathlib import Path

LOG = Path.home() / ".claude" / "unchecked_catches.jsonl"

PATTERNS = [
    r"\bI (?:have not|haven't|havent|did not|didn't|didnt) (?:yet )?(?:checked|verified|confirmed|looked (?:it )?up|opened)\b",
    r"\b(?:from|going (?:off|from)|working from|based on|relying on) (?:my )?memory\b",
    r"\bunverified\b",
    r"\bunchecked (?:claim|number|figure|fact|item|detail|quote)s?\b",
    r"\bnot (?:yet )?(?:been )?(?:verified|checked against)\b",
    r"\bcheck a few (?:rows|of (?:them|these|the))\b",
    r"\bspot[- ]check\b",
    r"\b(?:worth|you(?:'d| may| might| should| will)? (?:want|need) to) (?:double[- ]?)?(?:check|verify|confirm)(?:ing)?\b",
    r"\bI(?:'d| would) (?:double[- ]?)?(?:check|verify)\b",
    r"\b(?:can't|cannot|couldn't|could not) (?:confirm|verify)\b",
]
RX = re.compile("|".join(f"(?:{p})" for p in PATTERNS), re.I)

REASON = ('Your reply flags something as unchecked ("{hit}"). Before it goes to the user, do the check now with your '
          "tools: open the source, run the query, read the rows, search the doc or thread. Then give them the checked "
          "answer, saying briefly what you checked. If it really can't be checked from here (no access, it needs "
          "the user's own knowledge, or there's no source to check against), keep the reply and add one plain line "
          "saying why it can't be checked.")


def last_reply(transcript_path):
    """The text of Claude's last turn: assistant text after the last prompt the user typed."""
    texts = []
    try:
        lines = Path(transcript_path).read_text().splitlines()
    except OSError:
        return ""
    for line in lines:
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("isSidechain") or e.get("isMeta"):
            continue
        content = (e.get("message") or {}).get("content")
        if e.get("type") == "user":
            typed = isinstance(content, str) or any(
                isinstance(c, dict) and c.get("type") == "text" for c in content or [])
            if typed:
                texts = []
        elif e.get("type") == "assistant" and isinstance(content, list):
            texts += [c.get("text") or "" for c in content if isinstance(c, dict) and c.get("type") == "text"]
    return "\n".join(texts)


def prose(text):
    text = re.sub(r"```.*?(?:```|\Z)", " ", text, flags=re.S)
    return re.sub(r"`[^`\n]*`", " ", text)


def main():
    if os.environ.get("UNCHECKED_STOP_OFF"):
        return
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return
    if data.get("stop_hook_active"):
        return
    reply = data.get("last_assistant_message") or last_reply(data.get("transcript_path") or "")
    text = prose(reply or "")
    m = RX.search(text)
    if not m:
        return
    hit = m.group(0)
    try:
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with LOG.open("a") as f:
            f.write(json.dumps({"ts": int(time.time()), "session": data.get("session_id"), "cwd": data.get("cwd"),
                                "hit": hit, "context": text[max(0, m.start() - 200):m.end() + 200]}) + "\n")
    except OSError:
        pass
    print(json.dumps({"decision": "block", "reason": REASON.format(hit=hit)}))


if __name__ == "__main__":
    main()
