# Repository architecture

- **Root governance** (`LICENSE`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`) applies to every track; tracks no longer carry identical copies.
- **`docs/shared/`** holds cross-track maintainer docs (taxonomy, whiteboard blueprints). **`docs/archive/`** holds superseded plans.
- **`tools/audit.py`** reports broken relative links, duplicate files and committed junk. Run `python3 tools/audit.py` (exit 1 on broken links/junk).
- **`scripts/check_invariants.py`** enforces markdown/mermaid/whiteboard invariants.
- Counts (files, diagrams, exercises) must not be typed by hand in new prose; derive them from the tools.

See `docs/REFACTOR_STATUS.md` for what remains of the structure-v2 plan.
