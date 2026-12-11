# Scripts

Small standalone utility scripts I wrote to solve concrete day-to-day friction — too lightweight to deserve a standalone repository, and not yet wrapped as an agent Skill.

## Current Scripts

| Script | What It Does | Entry |
| --- | --- | --- |
| [video-resize-1080p](video-resize-1080p/README.md) | Resize any video to fit within 1920×1080 with one FFmpeg command (stream-copy if already ≤1080p) | `scripts/video-resize-1080p/video_resize.py` |

## Rules

- Each script lives in its own folder `scripts/<tool-name>/` with a short `README.md` explaining usage and dependencies.
- If a script is meant to be called directly by AI agents, wrap it with a `SKILL.md` and place it under `skills/<tool-name>/` instead.
- Never commit credentials, local machine paths, or private data.
