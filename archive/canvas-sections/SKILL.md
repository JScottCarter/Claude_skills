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
                        gap=step.get('label_gap', 3))
        # MUST capture draw_wrapped return for step title
        py = draw_wrapped(c, step['title'], sx + 10, py,
                          'Helvetica-Bold', 9, BODY, 13, sw - 20)
        py -= 3  # small gap between title and body
        py = draw_wrapped(c, step['body'], sx + 10, py,
                          'Helvetica-Oblique', 8, SUBTLE, 12, sw - 20)
        assert py >= (y - sh) - 1, f"Step {i+1} overflow {(y-sh)-py:.1f}pt"
    return y - sh - spec['gap']
```

## Quote Bar

**Attribution label above quote text uses draw_label return.**

```python
def render_quote(c, y, spec, LM, PW):
    h = spec['height']
    rounded_rect(c, LM, y - h, PW, h, 5, NAVY)
    qy = y - spec.get('pad_top', 13)
    # Label centered — use draw_label and capture return (canvas-rules Rule 5)
    lbl_font, lbl_sz = 'Helvetica-Bold', 7.5
    lbl_w = stringWidth(spec['label'], lbl_font, lbl_sz)
    # draw_label doesn't support centering, so draw manually + advance consistently
    c.saveState(); c.setFont(lbl_font, lbl_sz); c.setFillColor(GOLD)
    c.drawString(LM + (PW - lbl_w)/2, qy, spec['label']); c.restoreState()
    qy = qy - lbl_sz - spec.get('label_gap', 6)   # same math as draw_label return
    _y = draw_wrapped(c, spec['text'], LM + 16, qy,
                      'Helvetica-BoldOblique', 9.5, WHITE, 14, PW - 32, align='center')
    assert _y >= (y - h) - 1, f"Quote overflow {(y-h)-_y:.1f}pt"
    return y - h - spec['gap']
```

## Repeating-Row (Glossary / Data Table)

**Term label to definition spacing uses draw_label return.**

```python
def render_repeating_rows(c, y, spec, LM, PW):
    h = spec['height']
    pad_top = spec.get('pad_top', 10)
    pad_bot = spec.get('pad_bot', 8)

    # Section header
    gy = y - pad_top
    gy = draw_label(c, spec['header'], LM, gy,
                    'Helvetica-Bold', spec.get('header_sz', 10), NAVY,
                    gap=spec.get('header_gap', 6))

    col_gap = spec.get('col_gap', 14)
    col_w = (PW - col_gap) / 2
    inner_w = col_w - 12  # padding

    for r, row in enumerate(spec['rows']):
        left, right = row
        col_end_ys = []
        for side_i, (term, defn) in enumerate([(left['term'], left['defn']),
                                                 (right['term'], right['defn'])]):
            cx = LM + side_i * (col_w + col_gap)
            ty = draw_label(c, term, cx, gy, 'Helvetica-Bold',
                            spec.get('term_sz', 8), AMBER,
                            gap=spec.get('term_gap', 3))
            ty = draw_wrapped(c, defn, cx, ty, 'Helvetica',
                              spec.get('body_sz', 9.5), BODY,
                              spec.get('body_leading', 13.5), inner_w)
            col_end_ys.append(ty)

        gy -= spec['row_heights'][r]

        # Divider between rows (not after last)
        if r < len(spec['rows']) - 1:
            div_y = divider_y(min(col_end_ys), gy,
                              spec.get('body_leading', 13.5),
                              spec.get('body_sz', 9.5))
            c.saveState(); c.setStrokeColor(DIVIDER); c.setLineWidth(0.5)
            c.line(LM, div_y, LM + PW, div_y); c.restoreState()

    assert gy >= (y - h) - 1, f"Repeating-rows overflow {(y-h)-gy:.1f}pt"
    return y - h - spec['gap']
```
