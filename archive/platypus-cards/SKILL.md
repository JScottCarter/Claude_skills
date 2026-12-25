---
name: platypus-cards
description: >
  ReportLab Platypus card and layout patterns: numbered badge cards,
  checklist rows, multi-row grids, KeepTogether wrapping. Use alongside
  platypus-pdf which covers the bracket rule and core table patterns.
  Triggers when building study guides, numbered lists, or badge-style cards.
---

# Platypus Card Patterns

Companion to platypus-pdf. Covers advanced layout patterns.
Always read platypus-pdf first — the bracket rule applies to all patterns here.

## Pattern: Numbered Badge Card

```python
inner_w   = available_width - 2 * card_padding
badge_w   = 36; badge_gap = 10
content_w = inner_w - badge_w - badge_gap

badge = Table([[Paragraph(str(num), badge_style)]],
              colWidths=[badge_w], rowHeights=[badge_w])
badge.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,-1), tier_color),
    ('TOPPADDING', (0,0), (-1,-1), 6),   ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ('LEFTPADDING', (0,0), (-1,-1), 0),  ('RIGHTPADDING', (0,0), (-1,-1), 0),
]))

# 2-col header: badge | [label stacked above title]
right_cell = [Paragraph('SECTION LABEL', label_style),
              Paragraph('Card Title Text', title_style)]
header = Table([[badge, right_cell]], colWidths=[badge_w + badge_gap, content_w])
header.setStyle(TableStyle([('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
                             ('LEFTPADDING', (0,0), (-1,-1), 0),
                             ('RIGHTPADDING', (0,0), (-1,-1), 0),
                             ('TOPPADDING', (0,0), (-1,-1), 0),
                             ('BOTTOMPADDING', (0,0), (-1,-1), 0)]))
```

## Pattern: Checklist Row

```python
cb_width   = 30
text_width = available_width - cb_width
checkbox_cell = Paragraph('■', checkbox_style)
text_cell     = [Paragraph(item_name, name_style),
                 Paragraph(item_desc, desc_style)]
# Double bracket: 1 row × 2 cols
row = Table([[checkbox_cell, text_cell]], colWidths=[cb_width, text_width])
```

## Pattern: Multi-Row Grid

```python
# Explicit multi-row — each list IS a complete row
grid = Table([
    [Paragraph('Left Header', lh_style), Paragraph('Right Header', rh_style)],
    [left_body_list, right_body_list],
], colWidths=[half, half])
```

## KeepTogether Card Builder

Wrap every logical card to prevent page splits:

```python
def make_card(content_list, bg_color, accent_color, width):
    """Single-column card: background + top accent bar + stacked content."""
    card = Table([[content_list]], colWidths=[width])  # triple bracket
    card.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), bg_color),
        ('TOPPADDING', (0,0), (-1,-1), 14), ('BOTTOMPADDING', (0,0), (-1,-1), 14),
        ('LEFTPADDING', (0,0), (-1,-1), 14), ('RIGHTPADDING', (0,0), (-1,-1), 14),
        ('LINEABOVE', (0,0), (-1,0), 4, accent_color),
    ]))
    return [KeepTogether([card]), Spacer(1, 10)]
```

## KeepTogether Rules

```
[ ] KeepTogether wraps each logical card/block
[ ] KeepTogether is NOT nested inside another KeepTogether — causes errors
[ ] PageBreak is in story directly, never inside KeepTogether
```
