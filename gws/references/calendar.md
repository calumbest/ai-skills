# Google Calendar via gws

## Listing events

```bash
gws calendar events list --params '{"calendarId":"primary","timeMin":"2026-08-07T00:00:00-04:00","timeMax":"2026-08-08T00:00:00-04:00","singleEvents":true,"orderBy":"startTime"}' 2>/dev/null
```

- Always pass `singleEvents: true` with `orderBy: "startTime"`; without it, recurring events come back as bare series definitions.
- Include the UTC offset in timeMin/timeMax; bare timestamps get interpreted in ways that shift the window.

## Availability

```bash
gws calendar freebusy query --json '{"timeMin":"...","timeMax":"...","items":[{"id":"primary"},{"id":"colleague@example.org"}]}'
```

- The query goes in `--json` (request body): `freebusy.query` has no query params, and fields passed via `--params` are silently ignored.
- The subcommand is `freebusy`, all lowercase. `freeBusy` errors.
- Check every attendee's calendar before proposing times. Sanity-check the other person's timezone from where their own busy blocks fall rather than assuming it.

## Creating events and invites

- `gws calendar events insert` sends real invites. Split the arguments correctly: `calendarId` and `"sendUpdates":"all"` are query params (`--params`); the event itself — `summary`, `start`, `end`, `attendees` — is the request body (`--json`). Attendees passed via `--params` are silently dropped and no invite goes out.

```bash
gws calendar events insert --params '{"calendarId":"primary","sendUpdates":"all"}' \
  --json '{"summary":"...","start":{"dateTime":"..."},"end":{"dateTime":"..."},"attendees":[{"email":"colleague@example.org"}]}'
```
- **Zoom links cannot be created via the API.** `conferenceData.createRequest` only mints Google Meet. For a Zoom meeting: create the event, then hand it to the user to open and click "Add Zoom Meeting" in the Calendar UI (this re-notifies attendees). Never silently substitute a Meet link for a requested Zoom one; say the link is missing and why.
- Confirm event details (time, timezone, attendee list) with the user before sending invites; an invite is an outward-facing action.
