# Audit baseline

GitHub `main` at `8a6d67e47696c27f9b16f32adbc434b088fdf1e5`. Repository metadata was private and active at the start of work.

The tree contained 260 files totaling 5,349,215 uncompressed bytes. The curriculum contained 105 exercises.

- `dbt/../../../assets/whiteboards/open_file_formats_storage_architecture.webp` measured 215,598 bytes.
- `../../../assets/whiteboards/open_file_formats_storage_architecture.webp` measured 215,598 bytes.
- `dbt/../../../assets/whiteboards/scd_types_lakehouse.webp` measured 196,758 bytes.

## Execution and source evidence

- `python -m pytest -q` passed 9 tests. The stand-alone runner passed 105 SQLite fixtures.
- `python scripts/run_all_exercises.py --module does-not-exist --quiet` triggered `ZeroDivisionError`.
- The original runner verified row counts and read `COL[...]` annotations without checking them. Comparing the annotations as raw strings against the first row exposed 37 differences among 160 annotations, including formatting differences and at least one different row ID. The count alone does not establish 37 incorrect queries.
- A scratch regeneration with the historical `scripts/gen_mod*.py` produced substantially different exercises, for example 002 used a different schema and business scenario. The checked-in exercises are the corpus under test.
- The `dbt/` subtree is a separate track with its own tests. This batch leaves its material and publishing configuration alone.
