---
name: lecture-frames
description: >
  Extract and deduplicate slide frames from lecture video files using ffmpeg
  and MSE comparison. Produces numbered slide images for use by lecture-pdf.
  Triggers when a video file is available and frames need to be extracted.
  Do NOT use third-party download sites — see safety rules below.
---

# Lecture Frame Extraction

Extract unique slide frames from a video. Output feeds lecture-pdf.

## Safety — No Third-Party Download Sites

Never use savefrom.net, y2mate, or any site reached by modifying a YouTube URL.
These redirect to malicious domains. For online video:
1. Ask user to provide the MP4 directly, or
2. Use browser canvas capture if Chrome automation is available.

## Extraction

```bash
# Step 1: Extract frames at 5-second intervals
python scripts/extract_and_dedup.py <video_path> <output_dir> \
    --interval 5 --threshold 50
```

The script:
- Samples `ffmpeg -vf fps=1/5` (one frame per 5 seconds)
- Compares consecutive frames using MSE on downscaled grayscale
- Keeps frames where MSE > threshold (real slide change)
- Outputs `slide_01.jpg`, `slide_02.jpg`, … with timestamp estimates

## Threshold Tuning

| Situation | Threshold |
|---|---|
| Distinct slides, no animation | 50 (default) |
| Similar backgrounds / same template | 80–100 |
| Webcam overlay / animated transitions | 100–120 |

Too many duplicates → raise threshold. Missing transitions → lower threshold.

## After Extraction

Visually inspect output images using the `view` tool. Confirm:
- No two consecutive slides are identical
- No transitions were missed between distinct slides
- Timestamp estimates align with transcript chapters

## Troubleshooting

| Error | Fix |
|---|---|
| No frames extracted | Lower threshold or switch to interval-only (no scene detect) |
| Too many near-duplicates | Raise threshold to 80–120 |
| Transcript has no timestamps | Align by reading slide content and matching to transcript text |

## Output

```
slides/
  slide_01.jpg  [timestamp: 0:00–0:45]
  slide_02.jpg  [timestamp: 0:45–2:10]
  ...
```

Pass slide directory and timestamp list to lecture-pdf.
