---
name: doc-measure
description: >
  Explicit height formulas for every canvas PDF section type including
  repeating-rows. Character budget derivation and string verification table.
  Called by doc-geometry before producing a Geometry Spec. Never estimate
  line counts — always compute heights in Python using these formulas.
---

# Document Measurement

All heights computed in Python before the Geometry Spec is written.

## Height Formulas

```python
from reportlab.pdfbase.pdfmetrics import stringWidth

def wrap_n(text, font, size, max_w):
    """Line count for wrapped text. Mirrors wrap_text in canvas-helpers."""
    words = text.split(); lines, cur = [], []
    for w in words:
        t = ' '.join(cur + [w])
        if stringWidth(t, font, size) <= max_w: cur.append(w)
        else:
            if cur: lines.append(' '.join(cur))
            cur = [w]
    if cur: lines.append(' '.join(cur))
    return max(len(lines), 1)

def text_h(text, font, size, leading, max_w):
    return wrap_n(text, font, size, max_w) * leading

# ──────────────────────────────────────────────────────────────
# Hero — BUGFIX (2026-04-03): dynamic headline font sizing
# ──────────────────────────────────────────────────────────────
# PREVIOUS (buggy):
#   h_hero = pad_top + 24 + text_h(subline, 'Helvetica', 9.5, 13, PW - 40) + pad_bot
#
# The constant `24` assumed the headline would always be a single line of
# Helvetica-Bold at 20pt (20pt font + 4pt gap = 24pt). No width check was
# performed. Headlines wider than PW - 40 (~518pt) overflow the page and
# clip on both edges. This is invisible in text extraction — only visual
# inspection catches it.
#
# FIX: Resolve the headline font size first using hero_font_size(), then
# compute headline_h from the resolved size. The gap between headline
# baseline and subline top is proportional (sz * 0.35 + 4) instead of a
# fixed 24pt offset.

def hero_font_size(headline, max_w, pad=40):
    """Resolve headline font size. Start at 20pt, step down until it fits.
    Returns (font_size, text_width). Floors at 14pt.
    If 14pt still overflows, the headline text must be shortened upstream."""
    font = 'Helvetica-Bold'
    for sz in range(20, 13, -1):
        tw = stringWidth(headline, font, sz)
        if tw <= max_w - pad:
            return sz, tw
    return 14, stringWidth(headline, font, 14)

def hero_h(headline, subline, PW, pad_top=18, pad_bot=14):
    """Compute hero section height with auto-scaled headline.
    Returns (total_height, resolved_font_size)."""
    sz, tw = hero_font_size(headline, PW)
    headline_h = sz + (sz * 0.35 + 4)  # font size + proportional gap to subline
    subline_h = text_h(subline, 'Helvetica', 9.5, 13, PW - 40)
    total = pad_top + headline_h + subline_h + pad_bot
    return total, sz

h_hero, hero_sz = hero_h(headline, subline, PW)

# Two-column — ALWAYS max(left, right), never assume equal
def col_h(label_sz, bodies, body_font, body_sz, body_leading,
          col_inner_w, label_gap, body_gaps, pad_top, pad_bot):
    h = pad_top + label_sz + label_gap
    for body, bg in zip(bodies, body_gaps):
        h += text_h(body, body_font, body_sz, body_leading, col_inner_w) + bg
    return h + pad_bot
h_two_col = max(col_h(left_args), col_h(right_args))

# Card-grid
def card_h(title, body, t_font, t_sz, b_font, b_sz, b_lead, inner_w, pad):
    return pad + t_sz + 4 + text_h(body, b_font, b_sz, b_lead, inner_w) + pad
h_card_row = max(card_h(c) for c in row_cards)

# Steps
def step_h(body, b_font, b_sz, b_lead, inner_w, t_sz, pad_t, pad_b):
    return 4 + pad_t + 9 + 3 + t_sz + 5 + text_h(body, b_font, b_sz, b_lead, inner_w) + pad_b
h_steps = max(step_h(s) for s in steps)

# Repeating-row section (glossary / data table)
def row_h(defn, lbl_sz, lbl_gap, b_font, b_sz, b_lead, col_inner_w, row_gap):
    return lbl_sz + lbl_gap + text_h(defn, b_font, b_sz, b_lead, col_inner_w) + row_gap
row_heights = [max(row_h(*TERMS[r*2], ...), row_h(*TERMS[r*2+1], ...))
               for r in range(n_rows)]
h_section = pad_top + header_h + sum(row_heights) + pad_bot

# Quote-bar / footer
h_quote  = pad_top + text_h(text, font, sz, lead, PW - 32) + pad_bot
h_footer = font_size + 2 * pad
```

## Character Budget

```python
budget = int(available_width / (font_size * 0.55))   # Helvetica approx
# Exact check (required for every string)
fits = stringWidth(text, font_name, font_size) <= available_width
```

## String Verification Table

Every string in the Geometry Spec must appear here with PASS before render.
For wrapped text: verify each individual wrapped line. For single-line: verify full string.

**BUGFIX note:** The hero headline must now be verified at its **resolved** font
size (from `hero_font_size()`), not at a hardcoded 20pt. If the headline was
auto-scaled, the verification row should reflect the actual size used.

```
Container     | Text         | Font Size | Width_pt | Budget_pt | Result
hero headline | [text]       | [resolved]|   Xpt    |  PW-40    | PASS / FAIL
```

## Y-Cursor Plan

```
y = 762 - h_s1 - g1 - h_s2 - g2 - ... = y_final
y_final > 18pt required
Overflow fix order: cut section → shorten text → reduce gaps (min 8pt)
```
