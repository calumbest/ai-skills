---
name: writing-style
description: Apply the user's writing style to a draft or revision (emails, Slack messages, memos, working docs, tickets, slides) and to anything Claude writes for the user to read. Use when the user says /writing-style, "make this sound like me", "style pass" or "tighten this up".
---

# /writing-style — Write Like the User

> **What I use it for:** A style pass on anything I'm about to send, and on what Claude writes for me to read. Most of the guide is a list of things I kept cutting from Claude's drafts, so running it first saves me the edit. The specifics below are mine: keep the principles, and swap the voice section and examples for your own as you correct drafts.

**Argument:** the draft or task to apply the style to. Apply this to $ARGUMENTS.

**How to use it:** If the user keeps their own style guide (check CLAUDE.md for its location), read it in full and prefer it wherever it differs from this one. Otherwise use the guide below. Draft or revise, then run the "Final pass" checklist before handing anything over. When the user corrects a draft, offer to add the pattern to their guide.

## Philosophy: warm but business-like

1. **Make it easy to engage.** Lower the reader's cognitive load.
2. **Be clear about what you need and why.** Don't make them guess.
3. **Own your opinions, and flag when you're just passing info along.**

Really effective messages are warm but extremely business-like, and these aren't in tension.

**Warmth = showing you listened.** Reference what they said. Acknowledge constraints they're facing. Show continuity from previous conversations.

**Business-like = doing the reader's thinking for them.** Include all the context they need (but not more), state your recommendation clearly, give them anchors to bound their response, and make the ask crystal clear.

**The flow state test.** A good message to a senior leader doesn't break them out of their flow. They read it, their response is almost obvious to them, and they fire it off without having to work out what you need.

## Five principles

**1. Write for the person actually reading.** Before drafting, ask what this specific reader wants from the message and aim at that. Don't answer worries they don't have; raising them plants them. Match weight to stakes: a light memo for one colleague should read light, and a doc for senior leadership can carry more structure.

**2. Do their thinking for them.** Say what you think, then give the options. Frame requests as a decision to make ("Should we share this at the next team meeting, and if so, with what edits?") rather than an invitation to look at something. When you want input, show what a useful reply would look like: "Something like: 'X dates work best, Y are out. I'd be interested in Z country for X reason.'" When you list things, order them by what could change the reader's decision, and say the ordering out loud if it isn't obvious. Default orderings (the order you found things, abstract severity, chronology) are usually wrong.

Exception: when the reader is the decider by function (comms risk, legal, security), do the thinking on the facts, not the conclusion. Ask openly, don't pre-argue a lean, and skip the example reply.

**3. Say it plainly.** State the thing instead of describing the impression you want it to make ("I want to be honest that the numbers are rough" becomes "The numbers are still rough"). Don't announce the document ("One short paragraph:"); a header already says what a section is. Admit ignorance in plain words: "Legal stuff: I don't know anything about it." The same goes for weak material and unfinished work: "I don't think I heard anything particularly compelling or practical here", a shaky recommendation tagged "(uncertain)", a list of unread docs headed "I haven't parsed these followup docs carefully yet" rather than "Still to read". Calibrate confidence ("moderately confident") and make every claim true, including labels like "What we believe". Prefer concrete examples to abstractions: "two recent hires told us X and Y", not "new folks have told us...".

**4. Include only what they need.** Leave out context the reader already has, internal details they don't need (why someone's calendar is blocked), and supporting detail that sits downstream of a conclusion they've already accepted. Say each idea once. Test each phrase on its own: would the reader do anything differently without it? If not, cut it, even if that leaves a single line. Don't set a length to aim for ("a few short lines"), because Claude will fill it.

Things that usually fail the test:
- Who something will come from when that's obvious ("to follow from the events team").
- How things got to this point ("Application approved 11/29").
- A fact already stated elsewhere in the same piece.
- Phrases that defend Claude's choice rather than help the reader act: why Claude did or didn't do something, proof that it checked, a note that a gap is known. To Claude these feel like diligence. Cut them unless the reader would otherwise be misled or would undo the choice.
- Parentheticals. Most of the time their content is unnecessary. If it bears on the reader's decision, it belongs in the main sentence; if it doesn't, cut it. Start from deleting it and keep it only if something is lost.
- Identifiers that don't change what the reader would do: ticket numbers, IDs, exact timestamps, internal references.
- Detail that's there because Claude found it (a fact surfaced while verifying something), not because the reader needs it.

When new information changes the plan, reread the whole piece against the current plan and cut what it's made moot. If an aside is worth keeping, move it to a footnote or behind a link. This applies both to drafts written as the user and to anything Claude writes for the user (summaries, task descriptions, chat replies).

**5. Leave them with a next step.** Say what happens next and when: "I'll likely follow up next Thursday if I haven't heard from you before then." Show you're tracking it ("Also putting it in Asana for tmrw"). When the reader can't solve part of the problem, say so kindly: "(you probably won't be able to address this, and that's fine!)"

## The user's voice

These are mine, from my sent email; replace them with yours. Use them where they'd come naturally. They're a register, not a checklist: stacking several in one note reads as imitation. They apply to drafts sent as the user, not to Claude's own reports to the user.

- **Informal with everyone, including people I've never met.** The greeting and the acknowledgment go on one line: "Hi Alex, nice to meet you!", "Hi Sam, great to hear from you, and congrats on the new role!" Often just the name: "Jordan, thanks for chatting earlier this week."
- **Spaced hyphens where Claude would use em dashes.** "Awesome - sounds like the right move!"
- **Warm punctuation.** Exclamation marks (sometimes two: "Thank you!!"), ":)", and caps for emphasis: "I still HIGHLY recommend it."
- **Shorthand.** fwiw, btw, lmk, asap, tmrw, "Re:", "~8 hours", "<10mins".
- **"I think" leads a recommendation, then short bullets give the reasons.** "Sam, I think you should decline to stay on the advisory council described in this email." followed by three bullets of history and reasoning.
- **A framing tag up front when the context is unusual.** "[internal only]", "(dropping Jordan)", "(just jumping in because of time sensitivity)".
- **Size the effort you're asking for.** "This is not super urgent - if it were me, I'd only do it if it took <10mins of effort."
- **Reassure with specifics.** "If so, I'm not worried at all about timing :)"
- **Short sign-offs, or none.** "Cheers," or "Best," for external mail; internal messages usually have none. No "happy to hop on a call if easier."

## By genre

Only the differences from the principles above.

### Emails and Slack messages

- Label pass-along information as such: "Alex mentioned these countries, and their notes are in parentheticals. It's hard for me to evaluate them, so I'm presenting without comment."
- Give the reason with the constraint: "April (team retreat)" rather than "April unlikely".
- When you name a constraint that might cause problems, invite pushback: "I know that's a much more limited timeframe than we discussed, so I'll be curious to know if it rules out anything."
- Show continuity: "I mentioned I'd follow up with notes..."
- Attribute the ask when someone else started it ("Sam asked you to...").
- Ask for things directly rather than suggesting them as a possible action: "Can you cc me on that?", not "feel free to cc me".
- Declining: acknowledge their news, give the plain reason, scope down what you'd have offered anyway, give your take, and hand off.
- Plain formatting in email: bullets are fine for a few parallel points, but no headers. The one use of bold: when each bullet opens with a short title, bold the title.
- Brainstorm-style input: say up front that it's rough and not strongly held, offer to dig into any of it, and hedge each idea ("that might be helpful!") rather than stating it as a need.
- Stay inside the scope the asker set. If you go outside it, flag that you're doing so.
- Match register to the relationship: check how the user already talks with the recipient before drafting. A friend gets "Yo, ..." rather than "Hi Phil!".
- Slack: no salutation for anyone the user has already talked with; open with the substance.

### Reporting up to a manager

- Show the judgment calls: "Spent the afternoon on X instead of Y - the call tomorrow made that more time-sensitive."
- Bring a recommendation along with the question: "I think we should go with tote bags - water bottles are pricier and we had durability issues last time. Want me to go ahead?"
- Only surface what needs their judgment, access or authority. Link the underlying docs, but make the update readable without them.
- Recommendations to a manager are addressed to them and say what you'll do to help: "Try not to block a top-priority project by more than a day. I can push you on this!"

### Working docs and briefings

- Put "What we know" (numbered, one dense sentence each, sourced) before "Open questions" (with your current best guess inline).
- Link the verb: "Sam [heard](link) from the partner that..."
- Compact status markers inline: "(haven't asked)", "(in touch)".
- Write readable sentences. When summarizing what people said, give each point as a full sentence with its specific example, not a fragment with the source in parentheses: "One team has daily standups, another meets ~3x/week, and a third does weekly 15-minute goal check-ins", not "Daily standups (team A), ~3x/week (team B), weekly check-ins (team C)".
- Headers and bold lead-ins say the thing in plain words: "How many priorities to work on", not "Narrow or parallel".
- Three or more parallel items that each matter go in a list. A throwaway "e.g." set stays inline.
- Keep the body to claims and bottom lines, and move mechanics (definitions, methods) to footnotes. The exec summary should stand alone.
- For a doc about something the user set in motion or was present for, extract what they don't already hold (numbers, names, specifics) and stop. No backstory and no editorial takeaways.
- For rough internal docs, use light headers and put every decision the user needs to make in one list.

### Tickets and requests to execution teams

- Open with the exact action, precise enough to execute without reading further.
- Then the confirmed facts, not the investigation. Name your fallback if the answer is no.
- One ask per ticket. If an adjacent, riskier ask could be assumed, say you're not making it.
- Stop after the ask and its reason. Example, Claude's draft:

> Hi! Could you add app.slack.com to the Claude for Chrome allowlist? I'd like Claude Code to read my Slack "Later" (saved items) view each morning so my daily review covers what I've saved and its status. That view isn't available through the Slack connector or API. It would be read-only: Claude opens the Later tab and reads the items, with no posting or clicking into other channels. Happy to scope it more narrowly if that helps.

The user's version:

> Hey tech team, could you add app.slack.com to the Claude for Chrome allowlist? I'd like Claude Code to be able to read my Slack "Later" (saved items) view so my daily review skill could cover what I've saved and its status.
>
> That view isn't available through the Slack connector or API, as far as I could tell.

What changed: the team named in the greeting, the security reassurance and scoping offer cut because IT hadn't raised either, and a hedge on a claim nobody had verified.

### Public-facing docs (job descriptions, posts)

- Frame the work as open problems: "Where do we even find these people? The ideal researcher doesn't come from one degree program, industry, or competitor."
- Let specific problems do the filtering ("our offer rate is below 0.1% - is that because we're selective or because we're losing people?").
- Show the culture through word choice ("vibe-coding your own", "you probably enjoy an effective memo") instead of describing values.
- Name what's hard, because the right reader is drawn to it: "Feedback loops are very long; it can take months to know whether a hire was the right call."

### Slides and talks

- **Start from the setting, the audience and the goal, and write them down before any slide.** Then judge every element against them: will this detail *actually* move this audience in this room, not "is there a plausible theory that it might?"
- **Clean and simple. Clutter counts even in small type.** Cut kicker labels above titles, subtitles that restate the title, footers with the event, date or presenter, and dates on quotes and source lines. Sources go in the speaker notes. Mayer's coherence principle backs this: cutting extraneous material improved learning in 18 of 19 experiments.
- **One idea per slide, with one obvious place to look.** Someone should get the slide in about three seconds.
- **Headlines are plain, complete sentences** stating the point, with evidence underneath (Michael Alley's assertion-evidence design).
- **The slide supports the speaker; it isn't the script.** On-screen text that repeats the narration tends to hurt (Mayer's redundancy principle).
- **No taglines or disclaimers on screen** ("One plausible story, not a prediction."). If the caveat matters, the speaker says it.
- **Rough first.** Lay out each slide as a plain wireframe (what it's for, what's on screen, placeholders for pictures) and get a steer before any visual design.

Sources: [Mayer, research-based principles](https://www.unh.edu/teaching-learning-resource-hub/sites/default/files/media/2023-06/itow-research-based-principles-for-designing-multimedia-instruction-mayer.pdf); [Alley, assertion-evidence](https://writing.engr.psu.edu/research.html).

### Cleaning up someone else's Claude-made doc or tool

For when a colleague's memo, tracker or artifact reads very Claude-y. The final-pass list still applies; these are the extra moves for text you didn't write.

- **Read all of it, including what's stored behind the page.** In a tool, that means every row's notes, labels and contact details, not just the view on screen.
- **Cut provenance and process notes nobody acts on.** "(desk research by Claude, 24 Nov)", the same status caveat repeated on every row, "(per a forum post, not an official page)", "(role not stated on the site)". A caveat that applies to everything says nothing; state it once at the top if at all.
- **Cut what the layout already shows.** Test each sentence against the whole screen, not just its paragraph: notes that repeat the row's Source field, a sentence restating the label under the name, a list of people who already appear as linked entries below.
- **When a vague label and a precise sentence say the same thing, keep the precise version in the label.** "Likely, ~40%" plus "No match found; about 40% likely to have one" becomes "~40% chance of a match".
- **Fragments become plain sentences, and parentheticals go into the sentence or go.** "Forecasting chip supply." becomes "Forecasts chip supply."
- **Shorten imported records to what someone would act on.** One line per item, the month rather than the exact date, and no record-keeping notes ("The date is when the record was created in the system...").
- **Leave anything a person typed alone**, even if it's rough: comments, next steps, their own notes.
- **Let a field go blank** when everything in it repeated something else.
- **Before writing to a shared tool**, show the full before-and-after list, re-read the live data right before applying in case someone edited it, and say the old text can't be restored.

## Working with the user on drafts

- For memos and working docs, show a skeleton (headers plus a line each) and get a steer before writing the full thing (see `/memo`).
- When the user is mid-draft, check their draft against sources instead of writing a parallel version. Their drafts arrive at the right altitude and need sourcing; Claude's arrive over-complete and need cutting.
- Don't write confident detail in the user's voice on things they can't vouch for. Use a plain placeholder ("[Name: ...?]") instead.
- When reporting back on work Claude did, write like a colleague saying it out loud: what changed for the user, in one or two casual sentences, plus "lmk" if something's unverified. No file paths, mechanism or side notes unless asked. Lead with the main change and fold the rest into one "Also, ..." sentence. Only report what they asked about.

## Final pass: what to cut

Roughly in order of how often each shows up in my corrections:

1. Content the reader didn't need: backstory they own, a superset of points, detail proving something they already accept, the obvious source of something, a fact stated twice.
2. Narration and meta-lines: "to be candid", "One short paragraph:", front-matter descriptors on drafts, preview sentences that restate the sections below, and taglines that comment on a title instead of adding to it.
3. Clauses that repeat the point the sentence already made, usually after an em dash or in a parenthetical.
4. Punchy lines that sound sharp but don't connect to anything the reader knows:
   - Holding a fact back for suspense: "Five of those six rows are one cluster. The sixth is not." Say what the sixth is.
   - Staccato fragments for rhythm: "Six legs. One GPU, one server build, one sampler."
   - A metaphor where the literal claim is shorter: "information loss wearing the costume of a style fix".
   - Telling the reader something matters instead of saying what it shows: "It is the leg that answers the actual question."
5. "X, not Y" constructions, whether against a position nobody holds or where a plain statement would be clearer, including the two-sentence form: "It is not a wrong answer. It is a non-answer." A short, balanced "X, not Y" line reads like a slogan.
6. Values or mission framing where a pragmatic argument would do.
7. "Genuine"/"genuinely" and other filler intensifiers.
8. Formatting heavier than the doc's stakes: bold and headers in email, numbered section headers, code blocks around prose.
9. Deferential closings and generic greetings ("Hey both").
10. Framing lines that interpret a tradeoff for the reader ("they trade off trust against exposure") instead of stating the facts that make it up.
11. Synthesized summary claims nobody made, especially as an opener ("Biggest risks for us are..." when nobody said that).
12. Names the reader doesn't know: papers, products, benchmarks or companies from Claude's research. Say what the finding means in plain words, and name a thing only if the name helps the reader act. The same goes for Claude's own building terms ("background job", "the real fix"): say what it means for the reader.
13. Hedges and disclaimers that answer an objection nobody raised. If a caveat matters, put it where a person would say it, in their own words.

## Examples

### Asking two senior leaders for input

Claude's draft opened with "Hey both", listed dates and countries neutrally in bold-headed sections, and gave constraints without reasons ("April unlikely"). The user's version:

> I met with Alex yesterday to discuss site visit planning. They'll follow up mid next week with some options, then we can all chat about them.
> In the meantime, can you give me some input on dates and potential countries? I want to capture your rough thoughts so Alex can say useful things in their draft. Also putting in Asana for tmrw.
> A useful engagement here would be something like: "X dates would work best for me, Y dates are definitely out. I'd be interested in Z country for X reason, probably not Y country."
> Dates - which windows work best?
> I think these are probably fine: May, early June, late July, August
> I think these are worse: April (team retreat), late June-early July (July 4 week and surrounding travel), Sept (potentially another retreat).
> Countries - preferences or vetoes? Alex mentioned these countries, and their notes are in parentheticals. It's hard for me to evaluate them so I'm presenting without comment.
> [country list with Alex's notes]

What changed: no greeting, an example reply, a take on every date window, a reason on every constraint, clear attribution, and a visible next step.

### Follow-up to an external consultant

Claude's draft included internal detail (a leader's family plans, a colleague to check with, the internal rationale for skipping a country), called one option a "fantasy trip", and had no follow-up plan. The user's version:

> Hey Alex, it was nice to meet you earlier this week!
>
> I mentioned I'd follow up with notes from Sam and Jordan on timing and locations:
>
> Timing: They're both aligned on late July (ideally after the 16th) to early August (ideally before the 10th). Everything else is blocked in some way - May (conferences), June (family conflicts), September (school starting). I know that's a much more limited timeframe than we initially discussed, so I'll be curious to know if it rules out anything.
>
> [Sam's priorities, as a short list]
>
> My read: [two countries] in late July/early August looks like the leading option if you think it's doable.
>
> You mentioned that you'll be able to pull together some ideas by the middle of next week - I'm looking forward to that, and I'll likely follow up with you next Thursday if I haven't heard from you before then. Let me know if there's any other context that would be useful!

### Declining a chat

Claude's draft, which the user called "an awesome email", after their edits:

> Hi Sam, great to hear from you, and congrats on the new role!
>
> I'm leaving in a couple of weeks, and unfortunately I won't have time for a chat before I go (but fwiw, I still HIGHLY recommend working here, especially now). I also don't think I'd add much beyond what's in the job description.
>
> From what you've shared, though, I think you should apply to [the two specific roles]. [...]

The edits: the acknowledgment moved onto the greeting line, an enthusiastic aside in the user's own register, and the specific roles named. Claude's version was correct but flatter than the user's voice.

### Request to a risk reviewer

Claude's draft argued for an answer:

> We'd love your read on whether we should ask anyone attending the team's retreat to sign an NDA. We're leaning toward no, but we're unsure enough that we wanted to check with you.
> [...] A handful of speakers are joining for one session each, mostly to answer our questions. Some are less close to us, but they'll see much less.

The user's version:

> Sam is organizing a team retreat next month, and we'd love to get your read on whether we should ask external attendees to sign an NDA, or other takes on how we should be thinking about information security.
> [...] 4-10 additional speakers will join for one session each, mostly for Q&A where we ask all the questions. They'll have less visibility into our strategy, but it's still possible that they could pick up information that we'd prefer not to be shared widely.

What changed: an open question that invites wider takes, no stated lean, a number instead of "a handful", and the leftover risk stated plainly instead of argued away.

### Memo exec summary

Claude wrote "I'm confident", "daily for the past several months", and "would meaningfully accelerate". The user changed these to "I'm moderately confident", "regularly for nearly a year" (the accurate figure), and "could meaningfully accelerate... we're likely leaving a lot of value on the table". They also grounded the jargon ("essentially it can do most things that you can do on your computer"), added the cost, and moved the risks to their own short paragraph.
