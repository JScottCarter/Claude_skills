---
name: canvas-rules
description: >
  Mandatory rules for ReportLab canvas PDF layout: Y-cursor tracking,
  fixed-offset prohibition, section content assertions, divider geometry,
  and label spacing. All known production layout bugs violate these rules.
  Read before writing any canvas section renderer or data-row loop.
---

# Canvas Layout Rules

These rules exist because production defects in this system violated them.

## Rule 1 — Always capture draw_wrapped return value

```python
# WRONG — discards return, next item placed by guessed line count
draw_wrapped(c, text, x, y, font, size, color, leading, max_w)
y -= 13.5 * 2   # blows up if text wraps to 3 lines

# CORRECT — return value is the tracked y cursor
y = draw_wrapped(c, text, x, y, font, size, color, leading, max_w)
y -= gap        # only a gap, no line-count assumption
```

## Rule 2 — Never use fixed line-count offsets

If you write `y -= font_size * N` after wrapped text: stop.
Either pre-measure with `text_h()` or capture the return value.
Fixed offsets silently overflow — no error, no warning.

## Rule 3 — Assert content stays inside its box

```python
# Before drawing: section is tall enough
needed = text_h(text, font, size, leading, max_w) + pad_top + pad_bot
assert needed <= section_h, f"Section short by {needed - section_h:.1f}pt"

# After drawing: content stayed inside
assert final_y >= section_bottom - 1, \
    f"Overflow by {section_bottom - final_y:.1f}pt — fix section_h"
```

## Rule 4 — Divider geometry between text rows

**The failure mode:** `gy - row_h + TERM_GAP/2` is computed before advancing
the cursor. It places the line 3pt above the next row's baseline — inside the
letterforms. Invisible until rendered.

**Font geometry constants (Helvetica approximations):**
```python
cap_h  = 0.68 * font_size  # top of uppercase letters above baseline
desc   = 0.20 * font_size  # descender depth below baseline
```

**Correct formula — compute AFTER advancing gy:**
```python
def divider_y(row_end_y, gy_next, leading, font_size):
    """Midpoint of visual gap between rows. Call after gy -= row_h."""
    content_bottom = row_end_y + leading - 0.20 * font_size
    next_top       = gy_next  + 0.68 * font_size
    return (content_bottom + next_top) / 2

# WRONG — before advancing, inside next row's letters
div = gy - row_h + gap/2
c.line(x0, div, x1, div)

# CORRECT — advance first, then midpoint
gy -= row_h
div = divider_y(min(col_end_ys), gy, leading, font_size)
c.line(x0, div, x1, div)
```

Visual gap must be >= 6pt for a divider to clear the text on both sides.
If `(cap_h + desc + row_gap - leading) < 6`: remove the divider line,
rely on spacing alone, or increase row_gap.

## Rule 5 — Always capture draw_label return value (label-to-body spacing)

**This is the #1 cause of text overlap in one-pager PDFs.**

`draw_label` returns the y position where the next element should start,
exactly like `draw_wrapped`. If you discard this return value, the label
and body text will render at the same y position and visually collide.

```python
# WRONG — draws label, then body at same y (OVERLAP!)
draw_label(c, "SECTION TITLE", x, cy, 'Helvetica-Bold', 7.5, AMBER)
cy = draw_wrapped(c, body_text, x, cy, 'Helvetica', 9.5, BODY, 13.5, col_w)

# WRONG — manual offset that may be too small or forgotten
draw_label(c, "SECTION TITLE", x, cy, 'Helvetica-Bold', 7.5, AMBER)
cy -= 10  # fragile, easy to forget
cy = draw_wrapped(c, body_text, x, cy, 'Helvetica', 9.5, BODY, 13.5, col_w)

# CORRECT — capture draw_label return, which includes font_size + gap
cy = draw_label(c, "SECTION TITLE", x, cy, 'Helvetica-Bold', 7.5, AMBER, gap=4)
cy = draw_wrapped(c, body_text, x, cy, 'Helvetica', 9.5, BODY, 13.5, col_w)
```

**Minimum gap values:**
- Label above body text: gap >= 3pt (default 4pt)
- Label above sub-label: gap >= 2pt
- Section header label: gap >= 5pt for visual hierarchy

**Pre-measurement must match:**
When computing section heights in doc-measure, use `label_h(font_size, gap)`
which equals `font_size + gap`. This MUST match the gap parameter passed to
draw_label at render time.

## Summary — The Five Rules

| # | Rule | Violation symptom |
|---|---|---|
| 1 | Capture draw_wrapped return | Body text overlaps next section |
| 2 | No fixed line-count offsets | Multi-line text overflows box |
| 3 | Assert content fits box | Silent off-page content |
| 4 | Divider after advancing gy | Line cuts through letterforms |
| 5 | Capture draw_label return | Label overlaps body text |
