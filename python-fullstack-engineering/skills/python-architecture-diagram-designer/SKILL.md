---
name: python-architecture-diagram-designer
description: Design Mermaid-safe system architecture diagrams and link canonical `.webp` whiteboards without duplicating visual asset folders.
---

# Python Architecture Diagram Designer (`python-architecture-diagram-designer`)

## Purpose
Design Mermaid-safe system architecture diagrams and link canonical `.webp` whiteboards without duplicating visual asset folders.

## Activation Criteria
Trigger when adding or updating diagrams in `docs/whiteboard_diagrams/`, `README.md`, or module documentation.

## Required Inputs
System or workflow to visualize, components/actors, trust boundaries, failure paths, and relevant canonical `.webp` asset (if any).

## Step-by-Step Workflow
1. Check `../../../assets/whiteboards/` first to reuse an existing canonical `.webp` whiteboard via relative link.
2. Author a clean Mermaid diagram (`flowchart LR/TD`, `sequenceDiagram`, or `stateDiagram-v2`) under `docs/whiteboard_diagrams/diagrams_catalog.md` with sequential `## DIA-NN:` heading.
3. Apply strict Mermaid safety rules: quote edge labels with parens `-->|"Label (text)"|`, never use raw `<` or `>` in labels, no semicolons in `sequenceDiagram` notes, escape literal `$` as `\$`.
4. Run `validate_track.py` to verify Mermaid safety and every relative link.

## Coding & Documentation Standards
Keep diagrams scannable (5–12 nodes per diagram); show explicit trust/failure boundaries (DLQ, Quarantine, HITL, Rollback).

## Security Requirements
Never embed real internal hostnames, IPs, subscription IDs, or credentials in diagram labels.

## Validation Commands
```bash
uv run python scripts/validate_track.py
```

## Output Conventions
Mermaid diagram entry (`## DIA-NN:`) in `docs/whiteboard_diagrams/diagrams_catalog.md` and index update in `docs/whiteboard_diagrams/README.md`.

## Definition of Done
Zero Mermaid lint errors, zero duplicate `assets/whiteboards/` folders inside the track, and all `.webp` links resolve to real files.

## Common Mistakes to Avoid
Creating a local `python-fullstack-engineering/assets/whiteboards/` directory; leaving unquoted parentheses or raw `<`/`>` in Mermaid labels; fabricating `.webp` filenames.

## References
`../../docs/whiteboard_diagrams/README.md`, `../../../assets/whiteboards/README.md`, `../../AGENTS.md`
