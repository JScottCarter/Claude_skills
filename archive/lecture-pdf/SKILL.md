---
name: lecture-pdf
description: >
  Build a multi-page study guide PDF from a lecture transcript and optional
  slide images. Uses ReportLab Platypus. Read platypus-pdf before writing
  any Table() calls. Triggers when creating study guides, exam prep docs,
  or annotated slide PDFs from transcripts or lecture recordings.
---

# Lecture PDF Builder

Produces a polished study guide PDF from transcript + optional slide images.
Read platypus-pdf before writing any Table() or layout code.

## What This Produces

- Title page: course info, chapter, topic, color scheme
- One section per slide/segment: slide image (if available) + commentary
- Section structure: "What's on the Slide" bullets + "Instructor Commentary"
- Headers/footers with page numbers
- Unique color palette per guide

## Transcript Parsing

For each slide/segment, extract:
- Timestamp range (flexible format: `0:00`, `[00:00]`, `00:00:00`)
- **Bullet points**: key facts visible on the slide
- **Commentary**: instructor elaboration, examples, emphasis cues, exam hints

Commentary is the primary value. Capture:
- Definitions in the instructor's words
- Emphasis signals ("this is critical," "you'll see this on the exam")
- Real-world examples and analogies
- Cross-references to other topics

Use `<b>bold</b>` (ReportLab HTML) to highlight key terms in commentary.

## PDF Structure (Platypus)

Read platypus-pdf for the bracket rule before writing any Table() calls.

```python
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
    PageBreak, Table, TableStyle, KeepTogether)

LM = RM = 0.75 * inch
PW = letter[0] - LM - RM   # ≈ 468pt

# Slide image: 6.5" wide, 16:9 aspect → 3.66" tall
IMG_W = 6.5 * 72;  IMG_H = IMG_W * (9/16)
```

Each slide section wrapped in `KeepTogether` to prevent mid-section page splits.

## Color Schemes (rotate per guide)

| Guide | Primary Hex | Accent |
|---|---|---|
| 1 | #1a3a5c (Dark Blue) | #c0392b (Red) |
| 2 | #1a5c3a (Dark Green) | #8e44ad (Purple) |
| 3 | #1a4a5c (Dark Teal) | #b8860b (Gold) |
| 4 | #5c1a2a (Burgundy) | #b87333 (Copper) |
| 5 | #2a1a5c (Dark Indigo) | #d4880f (Amber) |

## Supplemental Video Extras

For non-lecture training videos, add at the end:
- Quick Reference Table (framework dimensions)
- Key Takeaways section
- Connection Notes (callout boxes linking to main course material)

## Verification

After building:
```python
from pypdf import PdfReader
pages = len(PdfReader(output_path).pages)
print(f"VERIFIED: {pages} pages — {output_path}")
```

Check visually: open PDF and confirm no content is cut off at right edge
(Table bracket bugs produce invisible off-page overflow — text extraction
will not catch this).

## Output

Save to `/mnt/user-data/outputs/<Topic>_Study_Guide.pdf`
