---
name: doc-geometry
description: >
  Derive page layout geometry for a one-page PDF: section architecture,
  Y-cursor plan, Geometry Spec output. Calls doc-measure for all height
  calculations. Enforces executive standards (governing message, action
  titles, ≤8 elements). Called by one-pager after audience-translation.
  Do not estimate heights — always compute in Python.
---

# Document Geometry

Translates a Translation Brief into a verified Geometry Spec for canvas-render.
Read doc-measure before calculating any heights.

## Page Constants

```
Letter 612 × 792pt  |  L=27  R=27  T=30  B=18  |  Usable: 558 × 744pt
y_start = 762pt
```

## Step 1 — Section Architecture

| Type | Use when |
|---|---|
| `hero` | Governing message + one-sentence framing |
| `two-col` | Paired explanation/analogy or two distinct frames |
| `card-grid` | 3–6 parallel items of equal weight |
| `steps` | 2–4 sequential actions or conversation starters |
| `repeating-rows` | Glossary, data table, term/definition pairs |
| `quote-bar` | Single closing insight or attribution |
| `footer` | Source, attribution, metadata |

**Hard limit: ≤ 8 content elements.** Cut lowest-weight items first.

## Step 2 — Executive Standards

```
[ ] Hero title: governing insight in ≤12 words — conclusion, not topic
[ ] All section titles: answer "so what" not "what is"
[ ] Content order: most important finding first (pyramid order)
[ ] Single value frame: one governing message throughout
```

Rewrite failing titles before computing geometry.

## Step 3 — Compute Heights (use doc-measure formulas)

```python
h_two_col = max(col_h(left_args), col_h(right_args))   # ALWAYS max
h_rows    = pad_top + header_h + sum(row_h(...)) + pad_bot
```

## Step 4 — Y-Cursor Plan

```
y = 762 - h_section_1 - gap_1 - h_section_2 - gap_2 - ... = y_final
REQUIRED: y_final > 18pt
Overflow fix order: cut section → shorten text → reduce gaps (min 8pt)
```

## Step 5 — String Verification

Every string must appear in the verification table with PASS (from doc-measure).
Do not set READY FOR RENDER: YES until all rows pass.

## Output

```
GEOMETRY SPEC
Governing message: "[≤12-word conclusion]"
SECTIONS: [type / height / content fields per section]
Y-CURSOR PLAN: [start → each section → final y | clearance | OK/TIGHT]
STRING VERIFICATION TABLE: [all PASS]
QUALITY CHECK: [run the quality check — must PASS before render]
READY FOR RENDER: YES / NO
```

## Edge Cases

Two-col height mismatch: always `max()`, never assume equal.
Audience changed: restart from audience-translation, do not patch existing spec.
