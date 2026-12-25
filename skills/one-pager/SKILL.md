---
name: one-pager
description: "Turns a transcript, document, report, or dataset into a single-page print-ready PDF for a chosen audience, which may differ from the source's audience. Use when the user asks for a one-pager, one-page summary, executive overview, or says to distill something onto one page. Not for multi-page documents; use multi-page-pdf or lecture-study-guide."
compatibility: Requires Python 3 with reportlab and pdfplumber.
---

# One-Pager

Produce one page that makes one point for one reader.

Progress:
- [ ] 1. Confirm audience and intent
- [ ] 2. Research the source
- [ ] 3. Write the Reader Brief
- [ ] 4. Translate the content
- [ ] 5. Pass the page standard
- [ ] 6. Build with the engine
- [ ] 7. Run the checks and inspect the image

## 1. Confirm audience and intent

Ask who the reader is and what they should do or believe afterward, unless the user already said. Never infer the audience from the source. A source written for developers can still be for a plant manager.

If the user wants a recommendation, propose an audience and get a yes.

## 2. Research the source

For public sources, search for the creator, original audience, what the source assumes readers know, jargon the target won't share, and the frame to replace. For internal content, note that and continue.

## 3. Reader Brief

Answer these before choosing content. If the audience or emotional outcome is unclear, ask.

1. **Situation:** Where will this be read? A desk allows depth. A glance in a meeting must land in 10 seconds. A dinner table allows three ideas.
2. **Emotional outcome:** What should the reader feel? Examples: in control, connected, equipped. It governs tone and what gets cut.
3. **One-sentence goal:** What can the reader say or do tomorrow? It must be testable. "Understand AI agents" fails. "Ask one good follow-up question about AI" passes.
4. **Concept ceiling:** Set the hard limit from this table. Extra concepts are cut, not moved to background.

| Translation distance | Study or reference | Glance or conversation |
|---|---|---|
| Minimal: same domain | 10 to 15 | 5 to 7 |
| Moderate: adjacent domain | 7 to 10 | 3 to 5 |
| Large: different domain | 4 to 6 | 2 to 3 |
| Extreme: no overlap | 3 to 4 | 3 |

5. **Structure signal:** The format tells readers who the document is for. Numbered primitives, tiers, spec tables, and glossaries say "technical reference." For non-experts, use short cards, analogies, or "you might hear X, it means Y." Do not keep the source's structure and swap the words.

**Smart friend test:** Would a smart friend who knows the subject explain it this way over coffee? If not, change the brief.

## 4. Translate the source

The source was made for someone else. Replace its frame.

- Identify distance, jargon gap, and motivation gap. If motivations differ, change the framing, not only the vocabulary.
- Keep only what serves the one-sentence goal. Everything else is discarded, even as background.
- Rewrite in the reader's world, using analogies from their work or life.
- Each concept appears once. Repetition is not reinforcement.
- Multiple audiences get one shared frame.
- Give credit to the source author by name and link.

## 5. Page standard

This applies to every one-pager, without being asked. Do not build until every check passes. Revise the content, not the checklist.

- **One governing message:** one conclusion, 12 words or fewer, in the headline.
- **Answer first:** conclusion, then support, then implications.
- **Titles that state the insight:** every title answers "so what," not "what is." Test: can the reader act on or disagree with it? If not, rewrite it.
- **At most 8 content elements:** each card, column, row group, or callout counts as one.
- **Placement follows importance:** the most important content sits top left, the least important bottom right.
- **Clear type order:** headline, section titles, body, footnote, with no inversions. The engine sets the sizes and keeps the headline at 18pt or larger.
- **One frame:** no mixed messages.
- **Every section serves the one-sentence goal:** otherwise cut it.

| Describes the topic (fail) | States the insight (pass) |
|---|---|
| "What Is an AI Agent?" | "AI acts on its own, and you set the rules" |
| "Words Your Kid Uses" | "Six words unlock every conversation" |
| "The Foundation" | "Safety checks come before any action" |
| "Memory and Honesty" | "The AI tracks every word and decision" |

Show the result before building:

```
PAGE STANDARD: PASS or FAIL
Governing message: "[the one conclusion]"
Blocking issues: [check]: [problem] -> [correction], or none
```

On FAIL, correct the content and run the checks again. Run at most 2 revision rounds. If a check still fails, show the user the conflict and ask.

## 6. Build with the engine

Install what is missing: `pip install reportlab pdfplumber`.

Copy `scripts/onepage.py` from this skill next to your build script and import it. Do not hand-position text. The same code measures and draws, so a section cannot end up with a height it never measured. That removes the overflow, misalignment, and overlap failures of earlier builds.

Build the page like this:

```python
from onepage import *
render('output.pdf', [
    hero('Headline with the conclusion', 'One sentence of support.'),
    lead('Short opening paragraph.'),
    cards([('Title', 'Body'), ('Title', 'Body')], per_row=2, heading='Section title'),
    checklist('What to do', ['Item', 'Item']),
    quote('Short verified quote.', 'Speaker'),
    footer('Source: author, title, date, link.'),
])
```

Choose sections to fit the approved structure. Add new section functions in your build script, in the same pattern: take `(p, y)`, draw only through `p.text` and `p.fill`, and return the new `y`.

## 7. Checks

Run this skill's `scripts/check_pdf.py`:

```bash
python scripts/check_pdf.py output.pdf 1
```

It checks the page count and that every word is on the page, then saves a PNG. Look at the PNG yourself. Check for bad line breaks, crowding, weak hierarchy, and leftover space. A passing script does not mean the page looks right.

## Stop rules

- `LayoutError` names the problem. Cut content first, starting with the weakest section. Do not shrink type below the engine's floor.
- Under 85% fill means the page looks unfinished. Add content only if it serves the goal. Otherwise accept the space.
- Make at most 3 build attempts. If the same failure repeats, stop and show the user the choice, such as which section to cut.
- Audit everything before the first build, then fix all problems at once. Do not render, wait for the user to find one bug, and repeat.

## Gotchas

- Text extraction shows text even when it renders badly. Only the check and the image count.
- The headline takes one line, or two balanced lines if it is long. If it fails at 18pt on two lines, shorten it.
- A quote must be verified against the source. Otherwise paraphrase without quotation marks.
- Fonts are built-in Helvetica, so characters outside Latin-1 may not render. Replace them or register a TTF font.

## Report

Give the file, standard result, governing message, audience, intent, what was reframed or cut, page count, and fill percentage.
