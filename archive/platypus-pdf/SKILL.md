---
name: platypus-pdf
description: >
  Multi-page PDF layout using ReportLab Platypus (SimpleDocTemplate + flowables).
  Read before writing ANY Table() call — the bracket rule causes silent off-page
  overflow with no error. Use for study guides, reports, multi-page documents.
  For single-page pixel-precise layouts use canvas-render instead.
---

# Platypus PDF

## CRITICAL: The Table Bracket Rule

Get this wrong and content renders off the right edge. No error is raised.
Text extraction will not catch it. Only visual inspection reveals the bug.

```python
items = [Para1, Spacer, Para2, Para3]

# WRONG — items becomes 4 columns, only 1 width given
Table([items], colWidths=[full_width])

# CORRECT — double bracket: 1 row, each item is its own column
Table([[item] for item in items], colWidths=[full_width])

# CORRECT — triple bracket: 1 row, 1 column, cell = stacked list
Table([[items]], colWidths=[full_width])
```

**Audit before every Table() call:**
```python
assert len(first_row) == len(colWidths), "columns ≠ widths — layout bug"
```

## Document Setup

```python
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
    PageBreak, Table, TableStyle, KeepTogether)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.colors import HexColor, white

W, H = letter
LM = RM = 0.65 * inch
PW = W - LM - RM   # ≈ 518pt

def build_doc(output_path, story):
    doc = SimpleDocTemplate(output_path, pagesize=letter,
        leftMargin=LM, rightMargin=RM,
        topMargin=0.65*inch, bottomMargin=0.55*inch)
    doc.build(story, onFirstPage=header_footer_fn, onLaterPages=header_footer_fn)

def PS(name, **kw):
    return ParagraphStyle(name, **kw)
```

## Core Patterns

**Single-column card (triple bracket):**
```python
card = Table([[content_list]], colWidths=[PW])
card.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,-1), HexColor('#f2f5fb')),
    ('TOPPADDING', (0,0), (-1,-1), 14), ('BOTTOMPADDING', (0,0), (-1,-1), 14),
    ('LEFTPADDING', (0,0), (-1,-1), 14), ('RIGHTPADDING', (0,0), (-1,-1), 14),
    ('LINEABOVE', (0,0), (-1,0), 4, accent_color),
]))
```

**Two-column layout (double bracket):**
```python
half = (PW - gap) / 2
row = Table([[left_content, right_content]], colWidths=[half, half])
row.setStyle(TableStyle([
    ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ('TOPPADDING', (0,0), (-1,-1), 12), ('BOTTOMPADDING', (0,0), (-1,-1), 12),
    ('LEFTPADDING', (0,0), (-1,-1), 14), ('RIGHTPADDING', (0,0), (-1,-1), 14),
]))
```

## Silent Failure Reference

| Pattern | Symptom | Cause |
|---|---|---|
| `Table([items])` N items | First visible, rest off-page right | N columns, 1 width |
| `Table([[items]])` N items | Same | Still N columns |
| `Table([[[items]]])` N items | ✅ All stacked correctly | 1 col, cell = list |
| Nested `KeepTogether` | Error or ignored | Do not nest |
| `PageBreak` inside `KeepTogether` | Break ignored | Must be in story directly |

For card patterns, numbered badges, and checklist rows: read platypus-cards.
