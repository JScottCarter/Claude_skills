---
name: canvas-sections
description: >
  Canvas section renderers: hero, two-col, steps, quote-bar, repeating-row.
  Each takes current y, draws within pre-measured height, asserts fit, returns
  updated y. Requires canvas-helpers and canvas-rules.
---

# Canvas Section Renderers

All heights must be pre-measured via canvas-helpers. Every renderer asserts
content stayed inside its box. See canvas-rules for Y-tracking, divider rules,
and the MANDATORY label return-capture rule (Rule 5).

**CRITICAL REMINDER:** Both `draw_wrapped` AND `draw_label` return the y
position for the next element. You MUST capture both return values. Failing
to capture `draw_label`'s return is the #1 cause of label-over-body overlap.

## Hero

**BUGFIX (2026-04-03): Headline auto-scaling.**
The previous version hardcoded `Helvetica-Bold` at 20pt without checking
whether the headline string fits within `PW`. Headlines longer than ~28
characters at 20pt overflow the page width and clip on both edges.

**Fix:** Measure the headline at 20pt. If `tw > PW - 40` (20pt horizontal
padding), step down 1pt at a time until it fits. Floor at 14pt — below that,
the headline is too small for a hero section. If 14pt still overflows, the
headline text must be shortened upstream in doc-geometry.

The vertical offset from the top of the hero box (`y - pad_top - font_size`)
now uses the resolved font size instead of a hardcoded `27`, and the gap
between headline and subline uses `font_size + 4` instead of a fixed `47`.

```python
def hero_font_size(headline, max_w, pad=40):
    """Resolve headline font size. Start at 20pt, step down until it fits.
    Returns (font_size, text_width). Floors at 14pt — if that overflows,
    the headline must be shortened in doc-geometry."""
    font = 'Helvetica-Bold'
    for sz in range(20, 13, -1):  # 20, 19, 18, ... 14
        tw = stringWidth(headline, font, sz)
        if tw <= max_w - pad:
            return sz, tw
    # Floor — 14pt is minimum readable hero size
    return 14, stringWidth(headline, font, 14)

def render_hero(c, y, spec, LM, PW):
    h = spec['height']
    rounded_rect(c, LM, y - h, PW, h, 6, NAVY)

    # Auto-scale headline to fit within PW
    sz, tw = hero_font_size(spec['headline'], PW)
    pad_top = spec.get('pad_top', 18)
    headline_baseline = y - pad_top - sz  # baseline = top - pad - font_size

    c.saveState(); c.setFont('Helvetica-Bold', sz); c.setFillColor(WHITE)
    c.drawString(LM + (PW - tw)/2, headline_baseline, spec['headline'])
    c.restoreState()

    subline_y = headline_baseline - (sz * 0.35 + 4)  # proportional gap below headline
    _y = draw_wrapped(c, spec['subline'], LM + 20, subline_y,
                      'Helvetica', 9.5, SUBLINE, 13, PW - 40, align='center')
    assert _y >= (y - h) - 1, f"Hero overflow {(y-h)-_y:.1f}pt"
    return y - h - spec['gap']
```

## Two-Column

**Label-to-body spacing uses draw_label return value (canvas-rules Rule 5).**

```python
def render_two_col(c, y, spec, LM):
    lw, rw, cg = spec['lw'], spec['rw'], spec['col_gap']
    h = spec['height']  # = max(left_col_h, right_col_h) from canvas-helpers formula
    rounded_rect(c, LM, y - h, lw, h, 5, SLATE)
    rounded_rect(c, LM + lw + cg, y - h, rw, h, 5, WARM)
    for side, col_x, col_w, col_spec in [('left', LM, lw, spec['left']),
                                           ('right', LM + lw + cg, rw, spec['right'])]:
        cy = y - spec['pad_top']
        # MUST capture draw_label return — this is where body text starts
        cy = draw_label(c, col_spec['label'], col_x + 12, cy,
                        'Helvetica-Bold', 7.5, GOLD, gap=col_spec.get('label_gap', 4))
        for body in col_spec['bodies']:
            cy = draw_wrapped(c, body, col_x + 12, cy, 'Helvetica', 9.5,
                              BODY, 13.5, col_w - 24)
            cy -= col_spec.get('body_gap', 4)
        assert cy >= (y - h) - 1, f"{side} col overflow {(y-h)-cy:.1f}pt"
    return y - h - spec['gap']
```

## Steps (horizontal)

**Label-to-title and title-to-body spacing both use return values.**

```python
def render_steps(c, y, spec, LM, PW):
    sw, sh = spec['step_w'], spec['step_h']
    gx = (PW - len(spec['steps']) * sw) / (len(spec['steps']) - 1)
    for i, step in enumerate(spec['steps']):
        sx = LM + i * (sw + gx)
        rounded_rect(c, sx, y - sh, sw, sh, 4, SLATE)
        accent_bar(c, sx, y, sw, 4, GOLD)
        py = y - 4 - spec['pad_top']
        # MUST capture draw_label return for step label
        py = draw_label(c, step['label'], sx + 10, py,
                        'Helvetica-Bold', 7, ACCENT,
                        