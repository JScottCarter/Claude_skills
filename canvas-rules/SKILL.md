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
rely on spacing alone, or increase row