---
name: canvas-render
description: >
  Render a verified Geometry Spec into a single-page PDF using the ReportLab
  canvas API. Requires canvas-helpers, canvas-rules, and canvas-sections.
  Triggers when a Geometry Spec with READY FOR RENDER: YES is available.
  Do NOT proceed without a verified spec. Do NOT use Platypus.
---

# Canvas Render

Executes a verified Geometry Spec. No layout decisions made here.
Read canvas-helpers, canvas-rules, and canvas-sections before writing code.

## Pre-Draw Checklist — Refuse if any box is unchecked

```
[ ] Geometry Spec present with READY FOR RENDER: YES
[ ] String Verification Table: all rows PASS
[ ] Y-cursor plan: final y > 18pt
[ ] All section heights are explicit calculated values (no "approximate")
[ ] Two-col sections: height = max(left_h, right_h) — confirmed in spec
[ ] canvas-helpers read: wrap_text, text_h, draw_wrapped available
[ ] canvas-rules read: Y-tracking mandate and divider formula understood
```

## Color System

Define at top of script. Never hardcode hex values inline.

```python
NAVY    = HexColor('#0f1f3d')   # hero, section headers
INDIGO  = HexColor('#1a3269')   # quote bar
AMBER   = HexColor('#e8960c')   # section labels, accents
SLATE   = HexColor('#f2f5fb')   # panel backgrounds
WHITE   = white
BODY    = HexColor('#2a2a2a')   # body text
SUBTLE  = HexColor('#5a6a7a')   # secondary text, dividers
DIVIDER = HexColor('#c8d8e8')   # separator lines
SUBLINE = HexColor('#b8c8f0')   # hero subline
```

## Draw Sequence

```python
# canvas-helpers, canvas-rules, canvas-sections must be read before coding
W, H = letter
c = canvas.Canvas(output_path, pagesize=letter)
y = H - TOP_MARGIN  # 762pt

RENDERERS = {
    'hero':           render_hero,
    'two-col':        render_two_col,
    'steps':          render_steps,
    'quote-bar':      render_quote,
    'repeating-rows': render_repeating_rows,
}

for section in spec['sections']:
    y = RENDERERS[section['type']](c, y, section, LM, PW)

render_footer(c, BOTTOM_MARGIN, spec['footer'], LM, W - RM)
print(f"Final y: {y:.1f}pt | Clearance: {y - BOTTOM_MARGIN:.1f}pt")
c.save()
```

## Post-Draw Verification

```python
from pypdf import PdfReader
n = len(PdfReader(output_path).pages)
if n != 1:
    print(f"ERROR: {n} pages — return to doc-geometry, y-cursor plan is wrong.")
else:
    print(f"VERIFIED: {output_path} — 1 page ✓")
```

## What This Skill Does Not Do

- Does not make layout decisions — all geometry from spec
- Does not calculate heights — use doc-measure
- Does not rewrite text — all strings arrive pre-verified PASS
- Does not use Platypus or SimpleDocTemplate
- Does not produce multi-page output under any circumstances

Return to doc-geometry if spec is incomplete. Do not fix layout during render.
