# Contribute a SQL exercise

[Browse exercises](scripts/curriculum_matrix.md) · [Topic index](topics/README.md)

## Change a worked example

Start with [exercise 001](labs/exercises/01_core_sql_fundamentals/001_logical_query_execution_order.sql). Its dataset, solution and assertions belong together. When changing a generated exercise, update the matching module generator in [scripts](scripts/) as well as its SQL output. For exercises 001–020 the source is [gen_mod01_02.py](scripts/gen_mod01_02.py).

Explain the business question, the grain of the result, and the failure case the query handles. State the SQL engine for engine-specific syntax. Keep IDs stable so existing bookmarks and numeric CLI queries continue to work.

## Verify the result

From the repository root, use Python 3 to inspect an exercise and run its module.

```sh
python3 scripts/interactive_shell.py 001
python3 scripts/run_all_exercises.py --module 01_core_sql_fundamentals
```

The first command prints the SQL source. The second executes the module's assertions. A row-count mismatch belongs in the fixture, query or assertion review. Use the [test harness](tests/test_sql_execution.py) to see how the assertion is interpreted.

## Publish catalog changes

After changing exercise metadata, run `python3 scripts/generate_readme_matrix.py`, then `python3 scripts/build_readme.py`. Review the generated [exercise matrix](scripts/curriculum_matrix.md) and [full reference](REFERENCE.md). Run `python3 scripts/build_readme.py --check` and `python3 scripts/run_all_exercises.py` before submitting the change. Run `bash scripts/install-hooks.sh` once after cloning to install the local `gitleaks` and large-file pre-commit hook. Include the exercise ID, expected result and test command in the PR.
