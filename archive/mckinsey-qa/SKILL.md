---
name: mckinsey-qa
description: >
  McKinsey document quality gate for one-pagers and executive documents.
  Validates governing message, pyramid structure, action-oriented titles,
  element count, and visual hierarchy before render. Called by the one-pager
  orchestrator between document-geometry and canvas-render. Blocks render
  if any check fails and returns specific corrections required.
---

# McKinsey Document QA Gate

Run between geometry spec and render. Block if any check fails.

## The Five McKinsey Standards

**1. One Governing Message**
Every page has exactly one conclusion the reader should leave with.
It must be expressible in a single sentence before any supporting evidence.

**2. Pyramid Structure**
Content flows: Governing message → supporting arguments → implications.
Never context → finding → so-what. The reader sees the answer first.

**3. Action-Oriented Titles**
Titles state the insight, not the topic.
- ❌ "Overview of AI Agents" — describes the subject
- ✓ "AI agents act without step-by-step guidance — your child writes the rules"

**4. Element Count ≤ 8**
No more than 8 distinct content elements per page.
A "content element" is any card, column, row, bullet group, or callout.

**5. Visual Hierarchy**
Clear reading order: title → subtitle → body → footnote.
Font size steps: title ≥ 18pt, section header ≥ 10pt, body ≥ 8pt, footnote ≥ 7pt.
White space is intentional, not accidental.

---

## QA Checklist (run before every render)

```
[ ] Governing message: stated in hero headline in ≤12 words as a conclusion
[ ] Pyramid: most important content in top-left, least important bottom-right
[ ] Section titles: every title answers "so what," not "what is"
[ ] Element count: ≤8 content blocks total on the page
[ ] Font hierarchy: title > section headers > body > footnote (no inversions)
[ ] Single frame: one value frame governs all content (no mixed messages)
```

## Scoring

All 6 checks must pass. If any fail, output:

```
MCKINSEY QA RESULT: FAIL
Blocking issues:
  [ ] [check name]: [specific problem] → [specific correction required]
Return to document-geometry with corrections. Do not proceed to render.
```

If all pass:

```
MCKINSEY QA RESULT: PASS
Governing message: "[the one conclusion, ≤12 words]"
Proceed to canvas-render.
```

## Title Rewriting Guide

| Descriptive (FAIL)               | Action-oriented (PASS)                          |
|----------------------------------|-------------------------------------------------|
| "What Is an AI Agent?"           | "AI acts on its own — your child sets the rules"|
| "Words Your Kid Uses"            | "Six words that unlock every conversation"      |
| "The Foundation"                 | "Safety checks come before any action"          |
| "Memory & Honesty"               | "The AI tracks every word and every decision"   |

**Test:** Can the reader act on or disagree with the title?
If yes → action-oriented. If no → descriptive — rewrite.
