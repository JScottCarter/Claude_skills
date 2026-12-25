# Claude Skills

A collection of reusable skills for Claude (Anthropic) that chain together to convert source content into polished documents for any target audience.

## What Are Skills?

Skills are plain text standard operating procedures written in markdown. Each one defines a Supplier, Input, Process, Output, and Customer. Process improvement folks will recognize this as a SIPOC. If you work in data engineering, the structure is similar to a data contract: the input and output define the schema, the process defines the transformation rules, and the customer defines who the output serves and what they expect.

In AI terms, when people talk about agents, they are talking about an orchestrator that chains skills like these together. The skill is the building block. The agent is the system that uses them.

A good skill does one job, stays well under 500 lines, and moves code into scripts. Claude loads only the name and description at first, reads the instructions when the skill is needed, and can run a script without reading it.

## Skills in This Repo

| Skill | What It Does |
|-------|-------------|
| `one-pager` | Turns any source content into a single-page print-ready PDF for a chosen audience |
| `multi-page-pdf` | Builds multi-page reports, guides, and training documents with tables and cards |
| `lecture-study-guide` | Turns a lecture video, transcript, or both into a PDF study guide. Uses `multi-page-pdf` |
| `faithful-convert` | Converts or reformats a file without losing content, with an audit before and a report after |
| `pdf2md` | Converts PDFs and Office files to Markdown locally. Needs [pdf2md](https://github.com/JScottCarter/pdf2md) on Windows |

## How They Work

Each document skill settles the audience first, cuts what does not serve that reader, builds with a tested script, then checks the result.

```
Source Content
    |
    v
Audience and Reader Brief --> Who is this for, and what should they do next
    |
    v
Translate --> Replace the source's frame, cut the rest
    |
    v
Build --> A bundled script measures and draws the layout
    |
    v
Check --> A script confirms every word is on the page, then Claude looks at the image
```

The first version of this repo did this with a chain of small skills. Every handoff between them was a place to lose information, and the layout was measured in one skill and drawn in another, so the two could disagree. The current version keeps each job in one skill and puts the exact work in scripts. The originals are in [`archive/`](archive/README.md).

## Repo Layout

```
skills/
  one-pager/
    SKILL.md        Instructions
    scripts/        Code the skill runs
  ...
archive/            First-version skills, for reference only
Example/            Sample PDFs made with the first version
.claude-plugin/     Lets Claude Code install the repo as a plugin
```

## Installation

**Claude Code, as a plugin:**

```
/plugin marketplace add JScottCarter/Claude_skills
/plugin install document-skills-jsc@jscottcarter-skills
```

**Claude Code, by hand:** copy the folders you want from `skills/` into `~/.claude/skills/` for every project, or `.claude/skills/` for one project. Copy the whole folder, not only `SKILL.md`.

**Claude app:** zip a skill's folder and upload it in the skills settings.

If you installed the first version, remove those skills first. See [`archive/`](archive/README.md) for what replaced each one.

## Dependencies

- `one-pager` and `multi-page-pdf`: Python 3, `pip install reportlab pdfplumber`
- `lecture-study-guide`: the same, plus `pip install pillow` and [ffmpeg](https://ffmpeg.org) to extract slides from video
- `pdf2md`: a local install of [pdf2md](https://github.com/JScottCarter/pdf2md)

Anthropic's own skills, such as `docx`, `pdf`, `pptx`, and `xlsx`, are not included because of their license. They are available through Claude directly.

## Portability

These skills are written for Claude, but the thinking is portable. The same SIPOC structure can be adapted to ChatGPT Custom GPTs, Google Gemini Gems, or any LLM that supports reusable instruction sets. The formats differ but the design approach is the same. You are investing in how to think about problems and processes, not in a vendor.

## Background

This collection started with a small problem: helping a family member convert a dry lecture video into useful study notes. The first pass worked, but the real discovery was that the same source material could be reframed for completely different audiences. A CEO, a board member, a five year old. The skills grew from that realization.

For more context on how these skills were built and how they compound, see the LinkedIn post that accompanies this repo.

## License

These skills are provided as-is for personal and educational use. They were built independently and are not affiliated with or endorsed by Anthropic.
