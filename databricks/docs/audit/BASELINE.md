# Audit baseline

GitHub `main` at `91d307f12d65c45d7cb9964141b524c772ac2138`. Repository metadata was private and active at the start of work.

The tree contained 487 files totaling 61,964,259 uncompressed bytes. The curriculum contained 105 generated recipes.

- `azure-reference/2_page_version/DarkSheet/Azure_Developers_2_page_sheet_dark.svg` measured 6,092,795 bytes.
- `azure-reference/1_page_version/DarkSheet/Azure_Developers_sheet-dark.svg` measured 6,057,630 bytes.
- `azure-reference/2_page_version/LightSheet/Azure_Developers_2_page_sheet_light.svg` measured 6,038,642 bytes.

## Execution and source evidence

- The original `make check` equivalent passed 60 tests with 47 Spark tests deselected. It verified notebook generation, the tier report, README blocks, Python syntax, bundle schema and seven resource paths.
- Local Spark plus OSS Delta passed 46 eligible recipes and one negative assertion canary. Baseline tiers were T0 = 1, T1 = 58, T2 = 46 and T3 = 0.
- `runner.py` attempted to drop every persistent table in the caller session's default database after each notebook. The baseline used a disposable test session.
- Canonical generator sources live in `src/handbook/generators/`. Banking and reusable blueprints exist under `projects/banking-risk/` and `projects/blueprints/`. No managed deployment was part of the local smoke run.
