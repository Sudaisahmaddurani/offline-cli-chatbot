# DEVCHAT Repository Structure

- `bot.py` — Main offline Textual TUI application, command router, math/codec/subnet/hash utilities, and atomic memory persistence.
- `data/` — Modular offline JSON knowledge packs (`cybersecurity/`, `programming/`, `general/`) plus session exports (`data/exports/`).
- `src/` — Reserved package directory for extracted modules and reusable helpers.
- `scripts/` — Automation and validation scripts (`scripts/check_repo.py`).
- `tests/` — Local verification and smoke test scripts.
