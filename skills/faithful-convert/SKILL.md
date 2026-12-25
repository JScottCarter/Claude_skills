---
name: faithful-convert
description: Converts or reformats a document, data file, or code file without losing any content. Audits the source first, preserves every section, sidebar, exercise, footnote, and appendix, then reports what was included. Use when the user asks to convert, reformat, clean up, tidy up, organize, restructure, or make readable an existing file or pasted content. Not for summaries, one-pagers, or translating content for a new audience.
---

# Faithful Convert

The user decides what is important. Preserve everything and show what exists. Do not curate, condense, or editorialize.

"Convert" and "clean this up" sound simple, but they carry a high risk of silent content loss. A clean-looking output that dropped a sidebar is a failure.

Progress:
- [ ] 1. Audit the source
- [ ] 2. Confirm format and intent
- [ ] 3. Convert
- [ ] 4. Compare the output with the audit
- [ ] 5. Report

## 1. Audit the source

Read the whole source before writing any output. Show the user this audit:

```
SOURCE AUDIT
File: [name], [type], [lines or pages]
Truncated or unreadable: [NO, or YES with the missing lines/pages]
Sections: [name, line/page range]
Sidebars and callouts: [name, range]
End matter: [exercises, questions, glossary, appendices, references, with ranges]
Other: [tables, figures, captions, footnotes, assessments]
```

If anything is truncated or unreadable, stop. Say exactly what is missing and ask how to proceed. Never work around it silently.

## 2. Confirm format and intent

If the user already named an output format, use it. Otherwise suggest one and wait for a yes:

| Source | Suggest |
|---|---|
| PDF, DOCX, TXT, HTML | Markdown |
| Code | Same language, reformatted |
| CSV, TSV | Cleaned CSV |
| XLSX | Cleaned XLSX, or Markdown tables if it is only for reading |
| Mixed | Ask |

If the request could mean a summary, ask which they want. Default to preserving everything.

## 3. Convert

| Request | What may change |
|---|---|
| Convert, reformat, tidy up, make readable | Formatting only: headings, tables, bullets, bold |
| Clean up | Formatting, plus removing noise such as repeated headers and page numbers. List what was removed |
| Organize, restructure | Layout and grouping. Order changes only if the user asked for that |

For code, change layout only. Behavior, names, and comments stay the same.

Unless the user explicitly asks after seeing the audit, do not:

- Drop, summarize, or condense any part, including sidebars, exercises, and end matter
- Reword content or add commentary that is not in the source
- Stop before the actual end of the source

For a long source, convert section by section in audit order and write to the file as you go.

## 4. Compare with the audit

Go through the audit line by line and find each item in the output. Add anything missing, then compare again. For data files, compare row and column counts.

## 5. Report

```
COMPLETION REPORT
Included: [sections, sidebars, end matter]
Removed as noise: [list, or None]
Flagged or skipped: [list with reason, or None]
Output: [file and format]
```
