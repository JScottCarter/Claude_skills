---
name: lecture-study-guide
description: "Turns a lecture or training video, transcript, or both into a multi-page PDF study guide for a chosen audience. Use when the user asks for a study guide, lecture notes as a PDF, exam prep from a lecture, or a video to PDF. Requires multi-page-pdf for the build. Not for HTML quiz tools."
compatibility: Requires the multi-page-pdf skill, Python 3 with reportlab and pdfplumber, and for slide extraction Pillow and ffmpeg.
---

# Lecture Study Guide

Turn a recording into a guide this reader will use.

Progress:
- [ ] 1. Confirm audience, inputs, and context
- [ ] 2. Write the Reader Brief
- [ ] 3. Detect the format
- [ ] 4. Extract slides if needed
- [ ] 5. Translate the content
- [ ] 6. Pass the guide standard
- [ ] 7. Build with multi-page-pdf
- [ ] 8. Run the checks and inspect every page

## 1. Confirm inputs

Confirm the audience, the transcript, any video file, and the topic, including the course and chapter if there is one. Do not infer the audience from the source.

## 2. Reader Brief

Answer these before choosing content. If the audience or emotional outcome is unclear, ask.

1. **Situation:** Where will this be read? A desk allows depth. A glance in a meeting must land in 10 seconds. A dinner table allows three ideas.
2. **Emotional outcome:** What should the reader feel? Examples: in control, connected, equipped. It governs tone and what gets cut.
3. **One-sentence goal:** What can the reader say or do tomorrow? It must be testable. "Understand AI agents" fails. "Ask one good follow-up question about AI" passes.
4. **Concept ceiling:** Set the hard limit from this table. Extra concepts are cut, not moved to background.

| Translation distance | Study or reference | Glance or conversation |
|---|---|---|
| Minimal: same domain | 10 to 15 | 5 to 7 |
| Moderate: adjacent domain | 7 to 10 | 3 to 5 |
| Large: different domain | 4 to 6 | 2 to 3 |
| Extreme: no overlap | 3 to 4 | 3 |

5. **Structure signal:** The format tells readers who the document is for. Numbered primitives, tiers, spec tables, and glossaries say "technical reference." For non-experts, use short cards, analogies, or "you might hear X, it means Y." Do not keep the source's structure and swap the words.

**Smart friend test:** Would a smart friend who knows the subject explain it this way over coffee? If not, change the brief.

**Scope gate:** List planned sections and the job of each. If two do the same job, cut one. If a glossary, a concept section, and a decoder cover the same terms, keep one.

For exam prep, keep instructor emphasis such as "this is critical," definitions in the instructor's words, and examples.

## 3. Detect the format

| Format | Signs | Structure |
|---|---|---|
| A: Slides | Slides on screen | One section per slide: image, what it shows, commentary |
| B: Talking head | Speaker only | Sections from the Reader Brief: cards, tables, takeaways. No frame extraction |
| C: Mixed | Both | Slide sections where slides exist, Format B elsewhere |

Ask the user if you cannot tell. If they say it is one person talking, it is Format B.

## 4. Extract slides

Only for Format A or C with a video file. Run this skill's script:

```bash
python scripts/extract_frames.py video.mp4 slides [seconds_between_samples] [threshold]
```

It samples every 5 seconds by default, keeps one image per distinct slide, and prints when each one starts.

The default threshold is 50. Raise it to 80 to 120 for near-duplicates, or for webcam overlays and animation. Lower it if slides are missing. Inspect the images, then match them to the transcript by timestamp or content.

**Safety:** Never use third-party video download sites, including sites reached by editing a YouTube URL. Ask the user for the file or their screenshots. Browser canvas capture of YouTube has failed before because of content protection, so do not spend time on it.

## 5. Translate the source

The source was made for someone else. Replace its frame.

- Identify distance, jargon gap, and motivation gap. If motivations differ, change the framing, not only the vocabulary.
- Keep only what serves the one-sentence goal. Everything else is discarded, even as background.
- Rewrite in the reader's world, using analogies from their work or life.
- Each concept appears once. Repetition is not reinforcement.
- Multiple audiences get one shared frame.
- Give credit to the source author by name and link.

## 6. Guide standard

This applies to every guide, without being asked. Do not build until every check passes.

- **One governing message:** the lecture's main takeaway for this reader, in one sentence near the top of page 1.
- **Answer first:** each section opens with its takeaway, then the explanation and examples.
- **One message per section or slide.**
- **Titles that state the insight:** "Motivation Theories" fails. "Fair treatment drives effort more than pay alone" passes, if the lecture says so. For exam prep, keep the instructor's term in the title so it can be found: "Equity theory: people compare their rewards with others'."
- **At most 8 content elements per page.** A slide image counts as one.
- **One frame:** the same reader and purpose throughout.

Never change a definition, or state a claim the lecture did not make, to get a stronger title. Glossaries and slide captions may keep plain labels.

Show `GUIDE STANDARD: PASS or FAIL` with the governing message and any fixes. After 2 revision rounds, show the user the conflict and ask.

## 7. Build

Load `multi-page-pdf` and follow it. Use its helpers, validation, and stop rules. The guide standard above replaces the document standard in that skill, so do not run both.

- Slide image: 6.5 inches wide at 16:9 is about 3.66 inches tall. Keep each slide section in `KeepTogether`.
- Use `<b>` for key terms in commentary.
- Give each guide its own theme.
- Include author credit. Leave out timestamps unless the user wants them.

## Gotchas

- Adding plain-language words is not enough if the structure still mirrors the source. Past guides failed readers as repetitive and too technical even with good vocabulary.
- Twelve simplified concepts still overwhelm a reader whose ceiling is three.
- Transcripts without timestamps can be aligned by content. Say that alignment is approximate.

## Report

Give the file, page count, format, slides extracted, theme, audience, and what was cut.
