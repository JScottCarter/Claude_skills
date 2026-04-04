---
name: one-pager
description: >
  Orchestrate the full pipeline to convert any source content — video transcript, document, report, or dataset — into a single-page print-ready PDF for a TARGET audience that may be entirely different from the source content's original audience. Trigger when the user asks for a one-pager, single-page summary, executive overview, or says "distill this into one page" or "make a one-page version of this for [audience]." Always asks the user for target audience and intent before any other step. Calls audience-translation then document-geometry then pdf-canvas-render in sequence. Do NOT infer the target audience from source content. Do NOT skip the Ask or Research steps.
---

# One-Pager Orchestrator Skill

Convert source content into a single-page PDF for a user-defined target audience.
The source is raw material to be translated — not summarized for its original reader.
This skill sequences three specialized skills and enforces handoff contracts between them.

---

## Pipeline

```
Step 1: Ask user          ← target audience + intent. ALWAYS FIRST. Never skip.
Step 2: Research source   ← web search on creator / channel / community
Step 3: audience-translation
Step 4: document-geometry
Step 5: pdf-canvas-render
```

---

## Step 1 — Ask the User (Mandatory Gate)

Before any other action, ask:
1. Who is the primary reader? (role, department, familiarity with topic)
2. What should they do or believe after reading it?

If the user already stated both in their original request: accept it and proceed to Step 2.
Use ask_user_input tool when choices are bounded. Plain text when open-ended.

---

## Step 2 — Research Source Context

Web search the source before calling audience-translation. Find:
- Who created this and what community do they serve?
- What knowledge level does the source assume in its reader?
- What jargon or framing does the source use that the target won't share?

Produce a Source Context block and pass it to audience-translation:

```
SOURCE CONTEXT
Creator/Origin: [name, channel, platform]
Original audience: [who the source was made for]
Knowledge assumptions: [what the source assumes the reader already knows]
Jargon to translate: [terms that won't land with target]
Frame to replace: [lens the source uses that won't work for target audience]
```

Internal content: note "Internal — no web research applicable" and proceed.

---

## Step 3 — Call audience-translation

Pass: source content + target audience + intent + Source Context.

Check Translation Brief:
- STATUS = COMPLETE: continue to document-geometry
- STATUS = INCOMPLETE: surface gaps to user, wait for input before proceeding

---

## Step 4 — Call document-geometry

Pass: Translation Brief + translated content items.

Check Geometry Spec:
- READY FOR RENDER = YES: continue
- Any string FAIL or y_final ≤ 18pt: return to geometry for corrections

---

## Step 5 — Call pdf-canvas-render

Pass: verified Geometry Spec.
Confirm page count = 1 after render. If > 1: return to geometry for cuts.

---

## Report to User

```
One-pager complete.
File: [path/filename.pdf]
Target audience: [who this was built for]
Intent: [what they should do or believe]
Translation note: [what was reframed or dropped from the source]
Page count: 1 (confirmed) | Clearance: Xpt above bottom margin
```

---

## Hard Rules

- Never infer target audience from source content — always ask the user first
- Never summarize for the source's original audience — translate for the target
- Never skip the Ask or Research steps to save time
- Never proceed past a STOP without user input
- Never call pdf-canvas-render before READY FOR RENDER: YES
