---
name: multi-page-pdf
description: "Builds multi-page PDF documents with ReportLab Platypus, including reports, guides, and training materials with tables and cards. Use when a multi-page PDF file is requested or another skill needs one. For one page use one-pager. For merging, splitting, or reading PDFs use pdf."
compatibility: Requires Python 3 with reportlab and pdfplumber.
---

# Multi-Page PDF

Build flowing documents with tables that stay on the page.

Progress:
- [ ] 1. Plan sections, each with a job no other section does
- [ ] 2. Copy the helpers
- [ ] 3. Validate every table before building
- [ ] 4. Build
- [ ] 5. Run the checks and inspect every page

## Helpers

Install what is missing: `pip install reportlab pdfplumber`.

Copy `scripts/mp.py` from this skill next to your build script and import it. It provides `Theme`, `para`, `grid`, `card`, `card_row`, and `build`, and re-exports the common Platypus flowables.

## Using the helpers

```python
from mp import *
th = Theme(primary='#1a5c3a', accent='#8e44ad')
story = [Paragraph('Title', th.title), Paragraph('Section', th.h1), para('Body text.', th),
         grid('Comparison', [['Option', 'Cost'], ['A', '$10']], [100, PW - 100], th),
         card([Paragraph('Key point', th.body)], th)]
build('output.pdf', story, th, 'Document name')
```

`grid` validates before it builds. Widths must sum to `PW`. Fix a failed column by resizing it or rewriting the text.

## Check the result

```bash
python scripts/check_pdf.py output.pdf
```

This fails if any word is outside the page, warns about half-empty pages, and saves a PNG per page. If it fails, fix the cause, rebuild, and run it again.

## How Table nesting works

`Table(data)` takes a list of rows. Each row is a list of cells. A cell can be a list of flowables, which stack vertically.

| Call | Result |
|---|---|
| `Table([items], colWidths=[w])` | 1 row, one column per item. Wrong: content runs off the page |
| `Table([[items]], colWidths=[w])` | 1 row, 1 column, items stacked. Use for a card |
| `Table([[a, b]], colWidths=[w1, w2])` | 1 row, 2 columns. Use for side-by-side |
| `Table([[i] for i in items], colWidths=[w])` | One row per item, 1 column |

## Stop rules

- Measure the worst case in every column before the first build. Fix all failures together.
- Make at most 3 build attempts. If the same failure repeats, stop and ask.
- Do not report success until you have looked at every page image.

## Gotchas

- Every table cell must be a Paragraph. Raw strings do not wrap. `grid` handles this.
- A column that fits "9" may not fit "12". Measure the longest value.
- Inner tables must be narrower than the outer cell's width minus its padding, or text escapes the card.
- Frames add 6pt of padding per side. Tables wider than `PW` stick out past body text.
- Do not nest `KeepTogether`, and keep `PageBreak` outside it.
- Forced page breaks after a short section leave pages half empty. Let content flow unless the break has a reason.
- A heading set to keep with the next element can push a whole table to the next page. If a page ends early, add a short intro sentence after the heading or remove `keepWithNext`.
- Vary the theme per document so printed guides are easy to tell apart.
