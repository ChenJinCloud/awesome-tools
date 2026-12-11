# Scripts

Small standalone utility scripts I wrote to solve concrete day-to-day friction — too lightweight to deserve a standalone repository, and not yet wrapped as an agent Skill.

## Rules

- Each script lives in its own folder `scripts/<tool-name>/` (or a single self-contained file if tiny) with a short comment or `README.md` explaining usage and dependencies.
- If a script is meant to be called directly by AI agents, wrap it with a `SKILL.md` and place it under `skills/<tool-name>/` instead.
- Never commit credentials, local machine paths, or private data.
