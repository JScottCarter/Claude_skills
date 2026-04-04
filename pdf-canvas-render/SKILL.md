---
name: pdf-canvas-render
description: >
  Render a fully specified Geometry Spec into a single-page PDF using the ReportLab
  canvas API. Called by the one-pager orchestrator as the final step after
  document-geometry produces a verified spec. Requires a Geometry Spec with
  READY FOR RENDER: YES before proceeding. Produces one PDF file and reports
  final y position and page count. Do NOT trigger independently without a verified
  Geometry Spec in context. Do NOT use Platypus, SimpleDocTemplate, or any
  flow-based layout — direct canvas drawing only.
---

# PDF Canvas Render Skill

Execute a verified Geometry Spec as a single-page PDF. No layout decisions are
made here — all measurements, text, colors, and section heights arrive from
document-geometry. This skill draws and verifies only.

## What This Skill Produces

A single `.pdf` file at the specified output path, confirmed to be exactly 1 page.
Final y position and clearance reported to console.

---

## Pre-Draw Checklist

Refuse to draw if any of these conditions are not met. Report the failure clearly.

```
[ ] Geometry Spec is present in context
[ ] READY FOR RENDER shows YES
[ ] String Verification Table shows all PASS
[ ] Y-cursor plan shows final y > 18pt
[ ] All section heights are explicit calculated values (no "approximate")
[ ] Side-by-side panels both use section_h = max(left_h, right_h)
[ ] canvas-helpers read: wrap_text, text_h, draw_wrapped, draw_label available
[ ] canvas-rules read: ALL FIVE rules understood (especially Rule 5: draw_label return)
```

If any box cannot be checked: return to document-geometry. Do not proceed.

---

## Implementation

### Canvas Setup

Always use direct canvas API. Never use Platypus or SimpleDocTemplate.

```python
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
import io, os
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.colors import HexColor, white
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import stringWidth

W, H = letter   # 612, 792
c = canvas.Canvas(output_path, pagesize=letter)
```

### Core Drawing Helpers

Include these helpers — they are required by all section renderers.

```python
def set_fill(c, col):   c.setFillColor(col)
def set_stroke(c, col): c.setStrokeColor(col)

def rounded_rect(c, x, y, w, h, r, fill_color,
                 stroke_color=None, stroke_width=0):
    c.saveState()
    set_fill(c, fill_color)
    if stroke_color:
        set_stroke(c, stroke_color)
        c.setLineWidth(stroke_width)
    else:
        c.setStrokeColor(fill_color)
        c.setLineWidth(0)
    c.roundRect(x, y, w, h, r, fill=1, stroke=1 if stroke_color else 0)
    c.restoreState()

def wrap_text(text, font, size, max_w):
    from reportlab.pdfbase.pdfmetrics import stringWidth as sw
    words = text.split()
    lines, current = [], []
    for word in words:
        test = ' '.join(current + [word])
        if sw(test, font, size) <= max_w:
            current.append(word)
        else:
            if current: lines.append(' '.join(current))
            current = [word]
    if current: lines.append(' '.join(current))
    return lines

def draw_wrapped(c, text, x, y, font, size, color, leading, max_w, align='left'):
    """Draw wrapped text. Returns y after last line. Caller MUST capture."""
    from reportlab.pdfbase.pdfmetrics import stringWidth as sw
    lines = wrap_text(text, font, size, max_w)
    c.saveState()
    set_fill(c, color)
    c.setFont(font, size)
    for line in lines:
        tw = sw(line, font, size)
        if align == 'center':
            c.drawString(x + (max_w - tw) / 2, y, line)
        elif align == 'right':
            c.drawString(x + max_w - tw, y, line)
        else:
            c.drawString(x, y, line)
        y -= leading
    c.restoreState()
    return y   # <-- MUST capture

def draw_label(c, text, x, y, font, size, color, gap=4):
    """Draw single-line label. Returns y for next element below.
    Caller MUST capture return value (canvas-rules Rule 5).
    The returned y accounts for label height + gap."""
    c.saveState()
    set_fill(c, color)
    c.setFont(font, size)
    c.drawString(x, y, text)
    c.restoreState()
    return y - size - gap  # <-- MUST capture, same as draw_wrapped

def fig_to_reader(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=160, bbox_inches='tight',
                facecolor=fig.get_facecolor())
    buf.seek(0)
    plt.close(fig)
    return ImageReader(buf)
```

### Section Renderers

Implement one renderer per section type. Each renderer receives the current `y`
and returns the updated `y` after advancing by actual rendered height + gap.

**CRITICAL: Every call to draw_label MUST capture its return value.
Discarding draw_label's return value causes label/body text overlap.**

**hero:**
```python
def render_hero(c, y, spec, LM, PW):
    h = spec['height']
    rounded_rect(c, LM, y - h, PW, h, 6, NAVY)
    # headline centered
    c.saveState()
    c.setFont('Helvetica-Bold', 20)
    set_fill(c, WHITE)
    tw = stringWidth(spec['headline'], 'Helvetica-Bold', 20)
    c.drawString(LM + (PW - tw) / 2, y - 24, spec['headline'])
    c.restoreState()
    draw_wrapped(c, spec['subline'], LM + 20, y - 43,
                 'Helvetica', 9.5, SUBLINE_COLOR, 13, PW - 40, align='center')
    return y - h - spec['gap']
```

**two-col (side-by-side panels):**

Every label MUST use draw_label with return capture. The previous version
had comment stubs (`# ... draw label, title, body paragraphs`) which led
the model to skip proper label spacing. This version is fully explicit.

```python
def render_two_col(c, y, spec, LM):
    lw, rw, cg = spec['left_width'], spec['right_width'], spec['col_gap']
    section_h = spec['section_h']  # already max(left_h, right_h)
    rx = LM + lw + cg

    # Left panel background
    rounded_rect(c, LM, y - section_h, lw, section_h, 5, SLATE)
    # Right panel background
    rounded_rect(c, rx, y - section_h, rw, section_h, 5, SLATE)

    # --- LEFT PANEL ---
    pad = spec.get('pad_top', 12)
    cy = y - pad
    # Label — MUST capture return value (canvas-rules Rule 5)
    cy = draw_label(c, spec['left']['label'], LM + 12, cy,
                    'Helvetica-Bold', 7.5, AMBER, gap=spec['left'].get('label_gap', 4))
    # Body paragraphs
    for body_text in spec['left']['bodies']:
        cy = draw_wrapped(c, body_text, LM + 12, cy,
                          'Helvetica', 9.5, LIGHT_TXT, 13.5, lw - 24)
        cy -= spec['left'].get('body_gap', 4)

    # --- RIGHT PANEL ---
    cy = y - pad
    # Label — MUST capture return value
    cy = draw_label(c, spec['right']['label'], rx + 12, cy,
                    'Helvetica-Bold', 7.5, AMBER, gap=spec['right'].get('label_gap', 4))
    # Body paragraphs
    for body_text in spec['right']['bodies']:
        cy = draw_wrapped(c, body_text, rx + 12, cy,
                          'Helvetica', 9.5, LIGHT_TXT, 13.5, rw - 24)
        cy -= spec['right'].get('body_gap', 4)

    return y - section_h - spec['gap']
```

**repeating-rows (glossary / jargon decoder):**

Term labels MUST use draw_label with return capture.

```python
def render_repeating_rows(c, y, spec, LM, PW):
    section_h = spec['height']
    bottom = y - section_h
    pad = spec.get('pad_top', 10)

    # Optional section header
    gy = y - pad
    if 'header' in spec:
        gy = draw_label(c, spec['header'], LM + 12, gy,
                        'Helvetica-Bold', 8, AMBER, gap=spec.get('header_gap', 6))

    # Rows of term/definition pairs (may be multi-column)
    for row_idx, row_cols in enumerate(spec['rows']):
        col_end_ys = []
        for col_idx, (term, defn) in enumerate(row_cols):
            tx = spec['col_xs'][col_idx]
            # MUST capture draw_label return — positions the definition below the term
            def_y = draw_label(c, term, tx, gy, 'Helvetica-Bold',
                               spec.get('lbl_sz', 8), NAVY,
                               gap=spec.get('lbl_gap', 4))
            end_y = draw_wrapped(c, defn, tx, def_y,
                                 spec.get('body_font', 'Helvetica'),
                                 spec.get('body_sz', 8.5), SUBTLE,
                                 spec.get('body_leading', 12),
                                 spec['col_w'])
            col_end_ys.append(end_y)
        gy -= spec['row_hs'][row_idx]

    return y - section_h - spec.get('gap', 8)
```

**card-grid:**
```python
def render_card_grid(c, y, spec, LM, PW):
    card_w = spec['card_width']
    card_h = spec['card_height']   # pre-calculated in Geometry Spec
    gap    = spec['gap']
    cols   = spec['cols']
    gap_x  = (PW - cols * card_w) / (cols - 1)

    for row_idx, row in enumerate(spec['rows']):
        for col_idx, card in enumerate(row):
            cx = LM + col_idx * (card_w + gap_x)
            cy_card = y - card_h
            rounded_rect(c, cx, cy_card, card_w, card_h, 4, HexColor(card['color']))
            # Card label — MUST capture return
            inner_y = draw_label(c, card['name'], cx + 10, y - 10,
                                 'Helvet