---
name: document-geometry
description: >
  Derive page layout geometry and author all text content for a one-pager PDF.
  Consumes an Audience Brief from audience-analysis and ranked source content.
  Produces a fully specified Geometry Spec with every section height calculated,
  every string measured against its character budget, and all cells verified PASS
  before output. Called by the one-pager orchestrator after audience-analysis
  completes. Do NOT trigger independently unless an Audience Brief is already
  available in context. Do NOT produce any PDF output — geometry and authoring only.
---

# Document Geometry Skill

Translate an Audience Brief and ranked content into a fully specified, measurement-
verified Geometry Spec ready for pdf-canvas-render to execute. No drawing happens
here. No assumptions about height are acceptable — every value must be calculated.

## What This Skill Produces

A **Geometry Spec** in the exact format below, with a String Verification Table
where every row shows PASS. If any row shows FAIL, rewrite that string before
outputting the spec. The renderer will refuse to proceed until all strings pass.

---

## Methodology

### Step 1: Section Architecture

From the Audience Brief's ranked content items, define sections. Let content volume
and audience priority determine section count — do not default to a template.

Assign each section a type from this list:
- `hero` — full-width headline banner
- `two-col` — side-by-side panels (explanation + contrast)
- `chart` — embedded matplotlib figure
- `card-grid` — N x M grid of colored cards
- `steps` — numbered action steps
- `repeating-rows` — glossary, data table, term/definition pairs
- `quote-bar` — full-width closing statement
- `footer` — metadata strip

Assign each section a weight: `high`, `medium`, or `low`.
High-weight sections earn more vertical space. Low-weight sections should be
questioned — if a section is low weight, consider cutting it entirely.

### Step 2: Derive All Geometry

**Fixed page constraints:**
```
Page:         Letter 612 x 792pt
Left margin:  27pt  (0.38in)
Right margin: 27pt  (0.38in)
Top margin:   30pt  (0.42in)
Bottom margin:18pt  (0.25in)
Usable width: 558pt
Usable height:744pt
```

**CRITICAL — Label spacing values:**
Every section that contains a label (section title, term name, step label, card
name) MUST include explicit `label_gap` in its spec. The renderer uses
`draw_label(..., gap=label_gap)` which returns `y - font_size - gap`. If
`label_gap` is missing, the renderer defaults to 4pt, but heights computed
without it will be wrong.

**Label height formula (use everywhere):**
```python
label_h = font_size + label_gap   # e.g. 7.5 + 4 = 11.5pt
```

**For each section, calculate height explicitly:**

hero:
```
height = top_padding + headline_font_size + line_gap + subline_font_size + bottom_padding
```

two-col:
```
# Each column: pad_top + label_h(label_sz, label_gap) + sum(text_h + body_gap) + pad_bot
left_h  = pad_top + (label_sz + label_gap) + sum(text_h(body, ...) + body_gap) + pad_bot
right_h = pad_top + (label_sz + label_gap) + sum(text_h(body, ...) + body_gap) + pad_bot
section_h = max(left_h, right_h)   <- ALWAYS use max, never assume equal
```

repeating-rows:
```
# Each row: label_h(lbl_sz, lbl_gap) + text_h(defn, ...) + row_gap
row_h = (lbl_sz + lbl_gap) + text_h(defn, body_font, body_sz, body_leading, col_w) + row_gap
section_h = pad_top + header_h + sum(row_h per row) + pad_bot
```

card-grid:
```
card_h = pad_top + (name_font_size + label_gap) + text_h(desc, ...) + pad_bot
row_h  = max(card_h across all cards in row)   <- use max across row
```

steps:
```
step_h = accent_bar_h + pad_top + (label_sz + label_gap) + text_h(title,...) + title_body_gap + text_h(body,...) + pad_bot
```

chart:
```
height = usable_width * (fig_height_in / fig_width_in)   <- preserve aspect ratio
```

quote-bar:
```
height = pad_top + (label_sz + label_gap) + text_h(text, font, sz, lead, PW - 32) + pad_bot
# If quote-bar has attribution line: add attribution_sz + 4
```

footer:
```
height = font_size + 2 * padding
```

**Y-cursor plan — calculate before drawing:**
```
y_start = 792 - top_margin = 762pt
y_after_section_1 = y_start - section_1_h - gap_1
y_after_section_2 = y_after_section_1 - section_2_h - gap_2
...
y_final = y_after_last_section
required: y_final > bottom_margin (18pt)
```

If `y_final <= 18`: sections are too tall. Reduce in this priority order:
1. Cut the lowest-weight section entirely
2. Reduce card-grid body text (shorten descriptions)
3. Reduce gaps between sections (minimum 8pt)
4. Reduce padding inside cards/steps (minimum 5pt)

Do not reduce font sizes below 7pt for body or 8pt for headers.

### Step 3: Derive Character Budgets

For every constrained text container, calculate the character budget:

```python
from reportlab.pdfbase.pdfmetrics import stringWidth

# Approximate budget for planning
avg_char_width = font_size * 0.55   # Helvetica approximation
char_budget = int(available_width / avg_char_width)

# Exact verification — use this for every final string
fits = stringWidth(text, font_name, font_size) <= available_width
```

Document every budget:
```
[container]         available_pt   font    size   budget_chars
hero headline       518pt          HB      20     ~47 chars
left panel title    290pt          HB      12     ~44 chars
comparison cell     91pt           H       7.5    ~22 chars
card title          162pt          HB      9.5    ~31 chars
card body cell      148pt          H       8      ~34 chars/line
step title          162pt          HB      9      ~33 chars
step body cell      148pt          H       8      ~34 chars/line
```

### Step 4: Author All Text to Budget

Write every string that will appear in the PDF. Write to the character budget —
do not exceed it and then expect the renderer to handle overflow.

Rules:
- Shorter is always better for business readers. The budget is a ceiling, not a target.
- If a string won't fit: shorten the string. Never widen the container.
- Copy follows geometry. Geometry follows content. Content follows audience.

### Step 5: String Verification Table

Measure every authored string against its budget using stringWidth().
Every row must show PASS before the Geometry Spec is output.

```
Container          | Text                        | Width_pt | Budget_pt | Result
-------------------|-----------------------------|---------:|----------:|-------
hero headline      | [text]                      |     Xpt  |    518pt  | PASS
comparison bad_1   | [text]                      |     Xpt  |     91pt  | PASS
comparison good_1  | [text]                      |     Xpt  |     91pt  | PASS
...
```

If any row shows FAIL: rewrite the string and re-measure. Do not output the
Geometry Spec until the table is all-PASS.

---

## Output Format

**IMPORTANT: Every section with labels MUST include `label_gap` and `pad_top`
values. The renderer's draw_label function uses these to prevent text overlap.**

```
GEOMETRY SPEC
-------------
Page: Letter 612 x 792pt
Margins: L=27 R=27 T=30 B=18  |  Usable: 558 x 744pt

SECTIONS (draw order):
  1. hero
     height: Xpt
     gap: Xpt
     headline: "[text]"
     subline:  "[text]"

  2. two-col
     section_h: Xpt  (left=Xpt, right=Xpt, using max)
     left_width: Xpt  |  right_width: Xpt  |  col_gap: Xpt
     pad_top: Xpt
     gap: Xpt
     left:
       label: "[text]"
       label_gap: Xpt          <-- REQUIRED for draw_label spacing
       bodies: ["[text]", "[text]"]
       body_gap: Xpt
     right:
       label: "[text]"
       label_gap: Xpt          <-- REQUIRED for draw_label spacing
       bodies: ["[text]", "[text]"]
       body_gap: Xpt

  3. repeating-rows
     height: Xpt
     pad_top: Xpt
     gap: Xpt
     header: "[text]"          <-- optional section header
     header_gap: Xpt
     lbl_sz: Xpt              <-- term label font size (repeating-rows uses lbl_sz/lbl_gap)
     lbl_gap: Xpt             <-- REQUIRED: gap between term and definition (matches draw_label gap param)
     body_font: "Helvetica"
     body_sz: Xpt
     body_leading: Xpt
     col_w: Xpt
     col_xs: [X, X, X]        <-- x-positions for each column
     row_hs: [Xpt, Xpt]       <-- height per row
     rows:
       row 1: [("Term1", "Defn1"), ("Term2", "Defn2"), ("Term3", "Defn3")]
       row 2: [("Term4", "Defn4"), ("Term5", "Defn5"), ("Term6", "Defn6")]

  4. steps
     step_width: Xpt  |  step_height: Xpt
     pad_top: Xpt
     gap: Xpt
     steps:
       1 | label: "STEP 1" | label_gap: Xpt | title: "[text]" | body: "[text]"
       2 | label: "STEP 2" | label_gap: Xpt | title: "[text]" | body: "[text]"
       3 | label: "STEP 3" | label_gap: Xpt | title: "[text]" | body: "[text]"

  5. quote-bar
     height: Xpt
     pad_top: Xpt
     gap: Xpt
     label: "[text]"           <-- e.g., "THE CENTRAL INSIGHT"
     label_gap: Xpt            <-- REQUIRED: gap between label and quote text
     attribution: "[text]"     <-- optional
     text: "[quote]"

  6. footer
     height: Xpt
     left: "[text]"  |  center: "[text]"  |  right: "[text]"

Y-CURSOR PLAN:
  Start:       762pt
  After hero:  Xpt  (gap: Xpt)
  After two-col: Xpt  (gap: Xpt)
  After rows:  Xpt  (gap: Xpt)
  After steps: Xpt  (gap: Xpt)
  After quote: Xpt  (gap: Xpt)
  Final y:     Xpt  |  Clearance: Xpt  |  STATUS: [OK / TOO TIGHT — see note]

STRING VERIFICATION TABLE:
  [all rows — every one must show PASS]

READY FOR RENDER: [YES / NO — NO if any string FAIL or y_final <= 18]
```

---

## Edge Cases

**Content requires more sections than will fit:**
Cut the lowest-weight section first. Then reduce gaps. Do not reduce font sizes
below minimums. Report what was cut and why in the Geometry Spec notes.

**Chart data is not numeric:**
Skip the chart section entirely. Replace with a second card-grid or a larger
two-col section. Do not fabricate numbers.

**A card description is too long for its budget after two rewrites:**
Split the description into two lines explicitly in the spec. Mark it as
`multiline: true` so the renderer calculates card_h accordingly.

**User changes the audience after geometry is set:**
Start over from audience-analysis. Do not patch geometry for a different audience
— the section weights and content selection will be wrong.

**Missing label_gap in section spec:**
The renderer defaults to gap=4pt via draw_label's default parameter, but
the height calculation MUST match. If you compute height assuming gap=4 but
the renderer uses gap=6, you get either overflow or wasted space. Always
include explicit label_gap values in every section that has labels.
