---
name: audience-analysis
description: >
  Identify the primary audience for source content and extract the highest-signal
  content items for that audience. Use when the target reader is UNKNOWN or
  unspecified. Produces an Audience Brief consumed by audience-translation.
  Do NOT call when the user has already stated the target audience — go directly
  to audience-translation in that case.
---

# Audience Analysis

Determines who a document is for and what they need from it.
Called by the one-pager orchestrator when target audience is not specified.
Output (Audience Brief) is consumed by audience-translation.

## Step 1 — Identify the Audience

List every audience explicitly addressed or implied in the source material.
Include all domains: business roles (Finance, Legal, Operations, IT, Executive),
personal roles (parent, student, patient, consumer, caregiver), and mixed groups.
Do not filter yet.

## Step 2 — Dominance Test (3 questions)

For each candidate audience, answer:
1. Does this audience control the action the document is meant to drive?
2. Does the majority of source content address their concerns?
3. Is getting this wrong costly for them specifically?

If one audience answers "yes" to 2+ questions and others answer 0–1: **Single**.
If two audiences both answer "yes" to 2+ questions: **Mixed** — find shared priority.
If you cannot answer confidently due to ambiguous source: **Unknown** — ask user.

## Step 3 — Content Extraction

Apply audience filter. Keep only items that answer: *"So what for this reader?"*
Keep 5–8 items maximum. More than 8 means filtering is incomplete — cut further.

Rank survivors by: direct impact → concrete/specific → actionable.

## Step 4 — Shared Priority (Mixed only)

Pick the one frame the source has the most evidence for:
Time savings · Cost impact · Risk reduction · Ease of adoption · Knowledge transfer

## Output — Audience Brief

```
AUDIENCE BRIEF
--------------
Source: [title or description]
Dominance verdict: [Single / Mixed / Unknown]
Primary audience: [role or group]
Primary concern: [the one thing they most need to know or do]
Knowledge baseline: [what they already know — assume nothing unstated]
Decision mode: [Act / Approve / Share / Understand]
Trust triggers: [data / peer examples / authority / simplicity / relevance]

[If Mixed:]
Shared priority: [time savings / cost impact / risk reduction / adoption / knowledge]
Shared pain point: [1 sentence]

[If Unknown:]
STOP — ask: "Who is the primary reader of this document?"

Content items (5–8, ranked):
  1. [insight] → relevant because [reason]
  2. ...

Jargon to translate: [terms target won't recognize]
AUDIENCE BRIEF STATUS: COMPLETE / INCOMPLETE
```

## Edge Cases

**User has stated the audience:** Do not call this skill — proceed to audience-translation.
**Source is technical, audience is not:** Flag jargon terms explicitly for translation.
**Single named individual:** Treat as their role, not their name.
