# Archived Skills

The first version of this collection. These are kept for reference and are not installed with the plugin. Do not install them next to the current skills: their descriptions overlap, and Claude may pick the old one.

| Archived skill | Replaced by |
|---|---|
| `audience-analysis`, `audience-translation` | `one-pager` and `lecture-study-guide`, audience and translation steps |
| `mckinsey-qa` | The built-in standards in `one-pager`, `multi-page-pdf`, and `lecture-study-guide` |
| `doc-geometry`, `document-geometry`, `doc-measure` | `one-pager`, `scripts/onepage.py` measures while it draws |
| `canvas-render`, `pdf-canvas-render`, `canvas-helpers`, `canvas-rules`, `canvas-sections` | `one-pager`, `scripts/onepage.py` |
| `platypus-pdf`, `platypus-cards`, `reportlab-platypus` | `multi-page-pdf` |
| `lecture-frames`, `lecture-pdf` | `lecture-study-guide` |
| `schedule` | The `schedule` skill built into Claude Code |

## Known problems in these versions

- `lecture-frames` runs `scripts/extract_and_dedup.py`, which was never included.
- `platypus-pdf` and `reportlab-platypus` contradict themselves on table brackets. Their code samples are right that `Table([[items]])` stacks a list in one cell. Their summary tables are wrong that it makes one column per item.
- `pdf-canvas-render` calls `accent_bar` without defining it, and its hero headline is fixed at 20pt, so long headlines run off the page.
- `doc-geometry` and `document-geometry` do the same job, as do `canvas-render` and `pdf-canvas-render`.
