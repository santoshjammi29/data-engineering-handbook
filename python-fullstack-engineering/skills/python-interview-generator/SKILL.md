---
name: python-interview-generator
description: Author role-calibrated interview questions (Junior -> Distinguished Architect), active-recall flashcards, coding/debugging drills, production scenarios, and architecture talking points.
---

# Python Interview Generator (`python-interview-generator`)

## Purpose
Author role-calibrated interview questions (Junior -> Distinguished Architect), active-recall flashcards, coding/debugging drills, production scenarios, and architecture talking points.

## Activation Criteria
Trigger when expanding `interview/` or `INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md` with new Python, FastAPI, data-engine, cloud, or banking questions.

## Required Inputs
Target seniority tier (`01_junior` .. `05_distinguished_architect`, `06_flashcards`, `07_coding_interviews`, `08_production_scenarios`), topic focus, and count.

## Step-by-Step Workflow
1. Inspect existing IDs (`### Q001:`.., `| FC-001 |`.., `TP-PY-001`..) to preserve strict sequential numbering without collisions.
2. Draft crisp, realistic questions grounded in production Python and regulated banking scenarios — avoid textbook trivia.
3. For Distinguished/Staff questions, include Expected Answer, Reasoning, Alternatives/Trade-Offs, Common Mistakes, and Follow-Up.
4. Verify formatting matches `scripts/generate_inventory.py` regexes so automated inventory counts stay exact.
5. Run `validate_track.py` and `generate_inventory.py` to confirm zero broken links and exact totals.

## Coding & Documentation Standards
Exact heading regex compliance (`### Q\d+:`, `| FC-\d+ |`, `\d+\. \*\*\`TP-PY-\d+\`\*\*`); clear, concise answers; zero fabricated stats.

## Security Requirements
Use synthetic company/account examples only; never reference proprietary client incidents or real customer data.

## Validation Commands
```bash
uv run python scripts/generate_inventory.py
uv run python scripts/validate_track.py
```

## Output Conventions
Updated markdown files in `interview/` or `INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md`.

## Definition of Done
Sequential IDs verified, `generate_inventory.py` reflects exact new count, and `validate_track.py` passes with 0 errors.

## Common Mistakes to Avoid
Breaking regex heading formats; duplicating existing Q IDs; writing vague answers without trade-offs or failure modes.

## References
`../../interview/README.md`, `../../INTERVIEW_AND_ARCHITECTURE_TALKING_POINTS.md`, `../../scripts/generate_inventory.py`
