---
name: audience-translation
description: >
  Translate source content from its original frame into content for a
  user-specified target audience. Call when the target audience IS known.
  If audience is unknown, call audience-analysis first. Consumes an
  Audience Brief if available. Produces a Translation Brief for doc-geometry.
  Do NOT summarize for the source's original audience — replace the frame.
---

# Audience Translation

The source was made for someone. The one-pager is for someone else.
Strip the source's frame, replace it with the target's frame.
This is not summarization — summarization preserves the original frame.

## Step 1 — Translation Distance

| Distance | Condition |
|---|---|
| Minimal | Same domain, similar knowledge level |
| Moderate | Same domain, different role or seniority |
| Large | Different domain, different knowledge, different motivation |
| Extreme | Source assumes expertise the target does not have |

Identify the jargon gap (which terms will target not recognize?) and the
motivation gap (why does the source audience care vs. why would the target?).
If motivations differ, the entire framing must change — not just vocabulary.

## Step 2 — Reader Profile

If an Audience Brief is available, consume it directly.
Otherwise build from the user-stated audience:
- **Stakes**: what does getting this wrong cost them?
- **Knowledge baseline**: what do they already know?
- **Decision mode**: Act / Approve / Share / Understand
- **Trust triggers**: data / peer examples / authority / simplicity / relevance

## Step 3 — Filter and Translate

| Content serves target? | Action |
|---|---|
| Yes, directly | Include. Translate vocabulary. Keep insight. |
| Yes, framed wrong | Include. Replace frame with target's context. |
| Partially | Extract useful core. Discard the rest. |
| No | Discard entirely. |
| Untranslatable | Flag. Do not force. |

Produce 5–8 items. More means filtering is incomplete. Default to cutting.
Every item that survives must answer: *"So what for this reader?"*

## Step 4 — Governing Message

Before writing the Translation Brief, state the governing message:
One sentence, conclusion-first, that the reader should leave with.
Test: can the reader act on or disagree with it? If not, it's a topic not a message.

## Output — Translation Brief

```
TRANSLATION BRIEF
-----------------
Source: [title, URL, or description]
Target audience: [user-supplied — do not modify]
Target intent: [what reader should do or believe after reading]
Translation distance: [Minimal / Moderate / Large / Extreme]
Governing message: "[one conclusion, ≤15 words, conclusion-first]"

Reader profile:
  Stakes / Knowledge baseline / Decision mode / Trust triggers

Jargon table:  "[source term]" → "[target replacement]"

Translated items (5–8, ranked by "so what" impact):
  1. [insight in target's language] → serves target because [reason]
  2. ...

Content gaps:  [gap] — [inferable / requires user input]
Items discarded:  [item] — [reason]

TRANSLATION BRIEF STATUS: COMPLETE / INCOMPLETE
```

## Edge Cases

**Audience changed mid-pipeline:** Restart from this skill. Do not patch geometry.
**Multiple audiences stated:** Find shared value frame. One frame only — do not split.
**Target intent contradicts source:** Flag conflict, require user input before proceeding.
