---
name: reportlab-platypus
description: >
  Use this skill whenever building a multi-page PDF using ReportLab's Platypus framework
  (SimpleDocTemplate + flowables). Triggers include: study guides, reference documents,
  training materials, reports with multiple sections, any document where content flows
  across pages. Do NOT use for single-page PDFs (use pdf-canvas-render instead) or
  for PDF manipulation like merge/split (use pdf skill). Critical: always read this
  skill before writing any Table() calls — the bracket rules are non-obvious and
  produce silent layout failures if wrong.
---

# ReportLab Platypus Skill

Multi-page PDF layout using `SimpleDocTemplate` + flowables. This skill exists
primarily to prevent the most common and dangerous silent failure mode in Platypus:
the **Table bracket bug**, which renders content off-page with no error or warning.

---

## CRITICAL: The Table Bracket Rule

This is the single most important rule in this skill. Get this wrong and content
renders off the right edge of the page. ReportLab will not raise an error.
Text extraction will not reveal the problem. Only visual rendering catches it.

### The Rule

`Table(data)` expects `data = list_of_rows`, where each row is `list_of_cells`,
and each cell is a single flowable, a string, or a **list of flowables to stack**.

```
data  = [ row,  row,  row  ]     ← list of rows
row   = [ cell, cell, cell ]     ← list of cells (one per column)
cell  = Flowable | string | [Flowable, Flowable, ...]  ← stacked flowables
```

### The Bug Pattern

```python
# ❌ WRONG — 1 row, N columns, but only 1 colWidth given
# All content after column 1 renders off-page. No error raised.
items = [Para1, Spacer, Para2, Para3]
Table([items], colWidths=[full_width])
#     ↑ items is the row — so each element becomes its own column

# ✅ CORRECT — 1 row, 1 column, cell stacks all items vertically
Table([[items]], colWidths=[full_width])
#     ↑↑ double bracket wraps items as the single cell value

# ✅ ALSO CORRECT — explicit multi-row, cleanest for simple cases
Table([[item] for item in items], colWidths=[full_width])
```

### The Bracket Count Rule

Count brackets from `Table(` inward to the first data item:

| Bracket depth | Meaning | Use when |
|---|---|---|
| `Table([item, ...])` | Each item = one row (rows must be lists) | Unusual, avoid |
| `Table([[item, ...]])` | One row; each item = one column | Multi-column layout |
| `Table([[[item, ...]]])` | One row, one column; cell = stacked items | Single-column card/banner |

**Quick check before every Table call:**  
Count items in the first row. Count colWidths entries. They must be equal.

```python
# Audit helper — run this mentally before every Table()
row_item_count = len(first_row)
colwidths_count = len(colWidths)
assert row_item_count == colwidths_count, "Layout bug: columns ≠ widths"
```

---

## Common Patterns

### Pattern 1: Single-Column Card with Background Color

For cards, banners, and callout boxes containing multiple stacked elements:

```python
content = [
    Paragraph('CARD TITLE', title_style),
    Spacer(1, 6),
    Paragraph('Body text...', body_style),
    Paragraph('More text...', body_style),
]

# Triple bracket: 1 row × 1 col × stacked list
card = Table([[content]], colWidths=[available_width])
card.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,-1), HexColor('#f0f4f8')),
    ('TOPPADDING', (0,0), (-1,-1), 14),
    ('BOTTOMPADDING', (0,0), (-1,-1), 14),
    ('LEFTPADDING', (0,0), (-1,-1), 14),
    ('RIGHTPADDING', (0,0), (-1,-1), 14),
    ('LINEABOVE', (0,0), (-1,0), 4, accent_color),   # top accent bar
]))
```

### Pattern 2: Two-Column Layout

```python
half = (available_width - gap) / 2

left_content  = [Paragraph(...), Spacer(1,4), Paragraph(...)]
right_content = [Paragraph(...), Spacer(1,4), Paragraph(...)]

# Double bracket: 1 row × 2 cols; each cell = list of stacked flowables
row = Table([[left_content, right_content]], colWidths=[half, half])
row.setStyle(TableStyle([
    ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ('BACKGROUND', (0,0), (0,-1), HexColor('#eef4ee')),  # left col bg
    ('BACKGROUND', (1,0), (1,-1), HexColor('#fdecea')),  # right col bg
    ('TOPPADDING', (0,0), (-1,-1), 12),
    ('BOTTOMPADDING', (0,0), (-1,-1), 12),
    ('LEFTPADDING', (0,0), (-1,-1), 14),
    ('RIGHTPADDING', (0,0), (-1,-1), 14),
]))
```

### Pattern 3: Badge + Content Header (Number + Title)

For numbered cards with a colored badge on the left:

```python
inner_w   = available_width - 2 * card_padding
badge_w   = 36
gap       = 10
content_w = inner_w - badge_w - gap

badge = Table([[Paragraph(str(num), badge_style)]],
              colWidths=[badge_w], rowHeights=[badge_w])
badge.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,-1), tier_color),
    ('TOPPADDING', (0,0), (-1,-1), 6),
    ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ('LEFTPADDING', (0,0), (-1,-1), 0),
    ('RIGHTPADDING', (0,0), (-1,-1), 0),
    ('ROUNDEDCORNERS', [badge_w // 2]),
]))

# Right side: title stacked below a label (use list of Paragraphs as cell)
right_cell = [
    Paragraph('SECTION LABEL', label_style),
    Paragraph('Card Title Text', title_style),
]

# 2-column header: badge | right_cell
# Each cell is a single value — badge is a Table, right_cell is a list
header = Table([[badge, right_cell]], colWidths=[badge_w + gap, content_w])
header.setStyle(TableStyle([
    ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ('LEFTPADDING', (0,0), (-1,-1), 0),
    ('RIGHTPADDING', (0,0), (-1,-1), 0),
    ('TOPPADDING', (0,0), (-1,-1), 0),
    ('BOTTOMPADDING', (0,0), (-1,-1), 0),
]))
```

### Pattern 4: Checklist Row (Checkbox + Text)

```python
cb_width   = 30
text_width = available_width - cb_width

# Each cell is a single Paragraph OR a list of Paragraphs
checkbox_cell = Paragraph('■', checkbox_style)
text_cell     = [Paragraph(item_name, name_style),
                 Paragraph(item_desc, desc_style)]

row = Table([[checkbox_cell, text_cell]], colWidths=[cb_width, text_width])
```

### Pattern 5: Multi-Row Grid (e.g., two-column header + two-column body)

```python
# Legitimate multi-row table — each list element IS a full row
grid = Table([
    [Paragraph('Left Header', lh_style), Paragraph('Right Header', rh_style)],
    [left_body_content_list, right_body_content_list],
], colWidths=[half, half])
```

---

## Document Setup

```python
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak,
    Table, TableStyle, KeepTogether
)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.colors import HexColor, white

W, H = letter
LM = RM = 0.65 * inch
PW = W - LM - RM   # usable page width ≈ 518pt for 0.65" margins

def build_doc(output_path, story):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        leftMargin=LM, rightMargin=RM,
        topMargin=0.65*inch, bottomMargin=0.55*inch,
    )
    doc.build(story, onFirstPage=header_footer_fn, onLaterPages=header_footer_fn)
```

---

## Style Helper

```python
def PS(name, **kw):
    """Shorthand ParagraphStyle constructor."""
    return ParagraphStyle(name, **kw)

# Example styles
BODY   = PS('body',  fontName='Helvetica', fontSize=10, leading=15, textColor=HexColor('#333'))
LABEL  = PS('label', fontName='Helvetica-Bold', fontSize=8, leading=12, textColor=HexColor('#555'))
TITLE  = PS('title', fontName='Helvetica-Bold', fontSize=14, leading=18, textColor=HexColor('#1a2f5c'))
```

---

## Card Construction with KeepTogether

Wrap each card in `KeepTogether` to prevent it from splitting across pages:

```python
def make_card(content_list, bg_color, accent_color, width):
    """Single-column card with background and top accent bar."""
    card = Table([[content_list]], colWidths=[width])
    card.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), bg_color),
        ('TOPPADDING', (0,0), (-1,-1), 14),
        ('BOTTOMPADDING', (0,0), (-1,-1), 14),
        ('LEFTPADDING', (0,0), (-1,-1), 14),
        ('RIGHTPADDING', (0,0), (-1,-1), 14),
        ('LINEABOVE', (0,0), (-1,0), 4, accent_color),
    ]))
    return [KeepTogether([card]), Spacer(1, 10)]
```

---

## Verification Protocol

Run this mental audit before generating any PDF:

```
[ ] Every Table call: count items in first row == count of colWidths entries
[ ] Single-column cards use triple bracket: Table([[[...]]])
[ ] Multi-column layouts have matching colWidths for every column
[ ] KeepTogether wraps each logical card/block
[ ] KeepTogether is NOT nested inside another KeepTogether (causes errors)
[ ] PageBreak is outside KeepTogether, not inside
```

**After PDF generation, always verify visually** — do not rely on text extraction
to confirm layout correctness. Text extraction returns all text regardless of
whether it rendered on-page or overflowed off the right edge.

---

## Silent Failure Modes to Know

| Pattern | Symptom | Root Cause |
|---|---|---|
| `Table([items])` with N items | First item visible, rest off-page right | N columns, 1 width |
| `Table([[items]])` with N items | Same as above | Still N columns |
| `Table([[[items]]])` with N items | ✅ All items stacked in one cell | Correct: 1 col, cell=list |
| `KeepTogether([KeepTogether([...]]])` | Error or ignored | Nested KeepTogether |
| `PageBreak` inside `KeepTogether` | PageBreak ignored | Must be in story directly |
| Text extraction shows all content | Layout may still be broken | Extraction ignores page bounds |

---

## Integration with Other Skills

- **pdf-canvas-render**: Use for single-page PDFs with exact geometry control. Incompatible with Platypus.
- **pdf**: Use for PDF manipulation (merge, split, encrypt). Not for layout.
- **document-geometry**: Upstream geometry planning for one-pagers (canvas-based, not Platypus).
- **one-pager orchestrator**: Single-page canvas workflow. Do not mix with Platypus.

For multi-page documents with flowing content → this skill.  
For single-page pixel-precise layouts → `pdf-canvas-render`.
