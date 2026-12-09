# Gmail via gws

## Searching

```bash
gws gmail users threads list --params '{"userId":"me","q":"newer_than:7d from:alex budget","maxResults":10}' 2>/dev/null
```

- `q` takes standard Gmail search operators (`from:`, `to:`, `subject:`, `newer_than:`, `has:attachment`, quoted phrases).
- Thread list results are stubs. Fetch content with `gws gmail users threads get --params '{"userId":"me","id":"<threadId>"}'`; message bodies are base64url-encoded under `payload` (decode in Python; watch for `multipart` nesting where the text lives in `parts[]`).
- An empty search result is weak evidence of absence. Before reporting "no email about X," try at least one alternate phrasing or a sender-based query.

## Writing

- **Read-only by default.** Do not draft or send email without the user's explicit approval, and show them the full draft text first.
