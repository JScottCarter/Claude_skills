---
name: lecture-study-guide
description: >
  Create a multi-page PDF study guide from a lecture video, transcript, or both.
  Orchestrates lecture-frames (video extraction) and lecture-pdf (PDF generation).
  Triggers on: "study guide," "lecture notes," "video to PDF," "exam prep,"
  or any request to turn a lecture recording or transcript into a reviewable document.
---

# Lecture Study Guide Orchestrator

Sequences two sub-skills based on available inputs.

## Pipeline

```
If video file available:
  Step 1 → lecture-frames   (extract + deduplicate slide images)
  Step 2 → lecture-pdf      (build PDF from images + transcript)

If transcript only (no video):
  Step 1 → lecture-pdf      (build PDF from transcript alone — no images)
```

## Step 1 — Gather Inputs

Before calling any sub-skill, confirm:

```
[ ] Video file path (MP4 or similar) — OR — confirm transcript-only mode
[ ] Transcript (with or without timestamps)
[ ] Course context: course name, chapter number, topic title
```

If transcript has no timestamps: proceed with lecture-pdf using content-based
slide alignment. Note in output that alignment is approximate.

## Step 2 — Call lecture-frames (video path only)

Pass: video path, output directory, threshold (default 50).
Receive: slide image directory + timestamp list.
Verify: visually inspect extracted frames before proceeding.

## Step 3 — Call lecture-pdf

Pass: transcript + slide images (if available) + course context.
Read platypus-pdf before writing any Table() calls in the PDF script.
Receive: completed PDF at `/mnt/user-data/outputs/<Topic>_Study_Guide.pdf`

## Step 4 — Report to User

```
Study guide complete.
File: [path]
Slides: [N unique slides extracted / transcript-only]
Pages: [N pages]
Color scheme: [scheme used]
```

## Hard Rules

- Never use third-party video download sites (see lecture-frames for safe alternatives)
- Always read platypus-pdf before any Table() call — silent overflow has no error
- Verify page count and open PDF visually before reporting complete
