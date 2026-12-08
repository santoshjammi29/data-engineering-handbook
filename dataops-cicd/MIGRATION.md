# Migration Guide (v1 → v2 Restructure)

This guide tracks every path, taxonomy, and governance change made during the v2 handbook restructure (`restructure/handbook-v2-batch-1` through `batch-4`).

## Path & File Mapping

| Legacy Path | New Canonical Path | Compatibility |
|---|---|---|
| `docs/ENTERPRISE_AZURE_DEVOPS_AUDIT.md` | `docs/archive/2026-12-enterprise_azure_devops_baseline_audit.md` | Superseded baseline archived; links updated across `docs/`. |
| `README.md` (393 lines) | `README.md` (< 120 lines) + generated folder indexes (`modules/README.md`, `architectures/README.md`, `runbooks/README.md`, `docs/README.md`) | All top-level directory names preserved for external deep-links. |
| `topics/README.md` (Primary + Secondary 109 topics) | `curriculum/extended/cross_platform_topics.md` (Secondary 109 topics) + `curriculum/README.md` (Primary 43 topics) | Compatibility stub retained at `topics/README.md` for external sister-repo links. |
| `interview/06_devsecops_and_production_support_scenarios.md` | `interview/05_devsecops_and_production_support_scenarios.md` | Swapped via `git mv` so role tiers `01`–`05` precede flashcards. |
| `interview/05_flashcards_deck_50.md` | `interview/06_flashcards_deck_50.md` | Swapped via `git mv`; `docs/ROADMAP.md`, `manifest.json`, and tests updated. |
| `modules/01`–`05`, `09` inline production links | `projects/enterprise-azure-data-platform-devops/` | Canonical runnable home banners added; isolated teaching samples preserved in `modules/`. |
| `modules/13` emergency triage index | `runbooks/` | Cross-linked canonical 12-section `SEV-1`/`SEV-2` runbooks. |
