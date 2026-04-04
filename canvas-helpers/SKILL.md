---
name: canvas-helpers
description: >
  ReportLab canvas drawing primitives: text measurement (text_h, wrap_text),
  tracked drawing (draw_wrapped, draw_label), and shape helpers (rounded_rect,
  accent_bar). Read before writing any canvas PDF rendering code. Required by
  canvas-render and canvas-sections. See canvas-rules for usage mandates.
---

# Canvas Drawing Helpers

Core functions for all ReportLab direct-canvas PDF work.
Read canvas-rules before using draw_wrapped or draw_label.

## Imports

```python
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase.pdfmetrics import stringWidth
W, H = letter  # 612, 792
```

## Measurement (call BEFORE drawing)

```python
def wrap_text(text, font, size, max_w):
    words = text.split()
    lines, cur = [], []
    for word in words:
        test = ' '.join(cur + [word])
        if stringWidth(test, font, size) <= max_w: cur.append(word)
        else:
            if cur: lines.append(' '.join(cur))
            cur = [word]
    if cur: lines.append(' '.join(cur))
    return lines if lines else ['']

def text_h(text, font, size, leading, max_w):
    """Height a wrapped block will consume: n_lines x leading.
    Always call this before drawing to derive section heights."""
    return len(wrap_text(text, font, size, max_w)) * leading

def label_h(font_size, gap=4):
    """Height a label consumes: font_size + gap.
    Use when pre-measuring section heights that contain labels."""
    return font_size + gap
```

## Drawing (return values MUST be captured — see canvas-rules)

**CRITICAL: Both draw_wrapped AND draw_label return the y position where the
next element should start. Callers MUST capture the return value. Discarding
either return value is the #1 cause of text overlap in canvas PDFs.**

```python
def draw_wrapped(c, text, x, y, font, size, color, leading, max_w, align='left'):
    """Draw wrapped text. Returns y after last line. Caller MUST capture."""
    lines = wrap_text(text, font, size, max_w)
    c.saveState(); c.setFillColor(color); c.setFont(font, size)
    for line in lines:
        tw = stringWidth(line, font, size)
        if align == 'center': c.drawString(x + (max_w - tw)/2, y, line)
        elif align == 'right': c.drawString(x + max_w - tw, y, line)
        else: c.drawString(x, y, line)
        y -= leading
    c.restoreState()
    return y  # <-- MUST be captured by caller

def draw_label(c, text, x, y, font, size, color, gap=4):
    """Draw a single-line label. Returns y for the NEXT element below.

    The returned y already accounts for the label height (font size) plus
    a minimum gap. Caller MUST capture the return value — same contract
    as draw_wrapped.

    Args:
        gap: vertical space between label bottom and next element (default 4pt).
             Minimum 3pt to avoid visual collision. Use 5-6pt for breathing room.

    Returns:
        y - size - gap: the baseline where the next element should start drawing.
    """
    c.saveState(); c.setFillColor(color); c.setFont(font, size)
    c.drawString(x, y, text)
    c.restoreState()
    return y - size - gap  # <-- MUST be captured by caller, same as draw_wrapped
```

## Shapes

```python
def rounded_rect(c, x, y, w, h, r, fill, stroke=No