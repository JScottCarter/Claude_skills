# Claude Skills

A collection of reusable skills for Claude (Anthropic) that chain together to convert source content into polished documents for any target audience.

## What Are Skills?

Skills are plain text standard operating procedures written in markdown. Each one defines a Supplier, Input, Process, Output, and Customer. Process improvement folks will recognize this as a SIPOC. If you work in data engineering, the structure is similar to a data contract: the input and output define the schema, the process defines the transformation rules, and the customer defines who the output serves and what they expect.

In AI terms, when people talk about agents, they are talking about an orchestrator that chains skills like these together. The skill is the building block. The agent is the system that uses them.

A good skill is less than 100 lines. Any more and it probably needs to be split.

## How They Work Together

Skills compound. An orchestrator skill chains individual skills into a full pipeline. For example, the `one-pager` orchestrator runs this sequence:

```
Source Content
    |
    v
audience-analysis --> Identifies who the document is for
    |
    v
audience-translation --> Reframes content for that audience
    |
    v
doc-geometry --> Plans page layout and authors all text
    |
    v
mckinsey-qa --> Validates pyramid structure and messaging
    |
    v
canvas-render --> Produces the final single-page PDF
```

The `lecture-study-guide` orchestrator follows a different path:

```
Lecture Video + Transcript
    |
    v
lecture-frames --> Extracts and deduplicates slide images
    |
    v
lecture-pdf --> Builds a multi-page study guide PDF
```

You do not need to prompt with every detail. You explain to Claude how each step should work once, and the orchestrator handles the sequencing.

## Skills in This Repo

### Orchestrators
These skills chain other skills together into end-to-end processes.

| Skill | What It Does |
|-------|-------------|
| `one-pager` | Converts any source content into a single-page print-ready PDF for a target audience |
| `lecture-study-guide` | Creates a multi-page PDF study guide from a lecture video, transcript, or both |

### Audience and Content
These skills handle audience identification and content translation.

| Skill | What It Does |
|-------|-------------|
| `audience-analysis` | Identifies the primary audience and extracts highest-signal content items |
| `audience-translation` | Reframes content from its original frame into content for a specified target audience |
| `mckinsey-qa` | Validates governing message, pyramid structure, and visual hierarchy before render |

### Document Geometry and Layout
These skills calculate page layout and author text content.

| Skill | What It Does |
|-------|-------------|
| `document-geometry` | Derives page layout geometry and authors all text content for a one-pager |
| `doc-geometry` | Derives section architecture and Y-cursor plan for single-page PDFs |
| `doc-measure` | Explicit height formulas for every canvas PDF section type |

### PDF Rendering (Canvas)
These skills render single-page PDFs using the ReportLab canvas API.

| Skill | What It Does |
|-------|-------------|
| `canvas-render` | Renders a verified Geometry Spec into a single-page PDF |
| `pdf-canvas-render` | Final render step called by the one-pager orchestrator |
| `canvas-helpers` | Drawing primitives: text measurement, tracked drawing, shape helpers |
| `canvas-rules` | Mandatory rules for Y-cursor tracking, section assertions, divider geometry |
| `canvas-sections` | Section renderers: hero, two-col, steps, quote-bar, repeating-row |

### PDF Rendering (Platypus)
These skills render multi-page PDFs using ReportLab's Platypus framework.

| Skill | What It Does |
|-------|-------------|
| `platypus-pdf` | Multi-page PDF layout using SimpleDocTemplate and flowables |
| `platypus-cards` | Card and layout patterns: numbered badges, checklist rows, multi-row grids |
| `reportlab-platypus` | Extended Platypus patterns for study guides and reference documents |

### Lecture Processing
These skills handle video and transcript processing for study guides.

| Skill | What It Does |
|-------|-------------|
| `lecture-frames` | Extracts and deduplicates slide frames from lecture video using ffmpeg |
| `lecture-pdf` | Builds a multi-page study guide PDF from transcript and optional slide images |

### Utility
| Skill | What It Does |
|-------|-------------|
| `schedule` | Creates scheduled tasks that run on demand or on an interval |

## Installation

Copy the skill folders into your Claude project's `.claude/skills/` directory. Each skill is a folder containing a `SKILL.md` file.

```
your-project/
  .claude/
    skills/
      audience-analysis/
        SKILL.md
      audience-translation/
        SKILL.md
      one-pager/
        SKILL.md
      ...
```

## Dependencies

Some skills reference Anthropic-provided skills that are not included in this repo due to licensing:

- `docx` -- Word document creation and manipulation
- `pdf` -- PDF processing, merging, splitting, and forms
- `pptx` -- PowerPoint creation and manipulation
- `xlsx` -- Excel spreadsheet creation and analysis

These are available through Anthropic's Claude services directly.

## Portability

These skills are written for Claude, but the thinking is portable. The same SIPOC structure can be adapted to ChatGPT Custom GPTs, Google Gemini Gems, or any LLM that supports reusable instruction sets. The formats differ but the design approach is the same. You are investing in how to think about problems and processes, not in a vendor.

## Background

This collection started with a small problem: helping a family member convert a dry lecture video into useful study notes. The first pass worked, but the real discovery was that the same source material could be reframed for completely different audiences. A CEO, a board member, a five year old. The skills grew from that realization.

For more context on how these skills were built and how they compound, see the LinkedIn post that accompanies this repo.

## License

These skills are provided as-is for personal and educational use. They were built independently and are not affiliated with or endorsed by Anthropic.
