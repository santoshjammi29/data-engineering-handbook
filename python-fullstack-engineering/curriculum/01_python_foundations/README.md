# Level 01 — Python Foundations: Data Structures, Functions, I/O & Core Algorithms

> **Navigation:** [← Level 00](../00_absolute_beginner/README.md) · **Level 01** · [Level 02 →](../02_intermediate_python/README.md)

## Overview

Level 01 builds core Python fluency for data engineering and financial software: choosing the right collection (`list`, `tuple`, `set`, `dict`), avoiding mutability bugs, writing pure composable functions, handling failures defensively, streaming structured files (`CSV`, `JSON`, `XML`) via `pathlib`, and mastering timezone-aware UTC datetimes, `Decimal` rounding, regex validation, and reconciliation algorithms.

## Prerequisites

- Completion of [Level 00 — Absolute Beginner](../00_absolute_beginner/README.md).
- Comfort with `Decimal`, control flow, and terminal execution via `uv run python`.

## Learning Modules

| # | Module | Core Concepts | Runnable Examples |
| :--- | :--- | :--- | :--- |
| 01 | [Collections & Mutability](01_collections_and_mutability/README.md) | `list`, `tuple`, `set`, `dict`, shallow vs deep copy, slicing, nested structures, comprehensions | [`examples.py`](01_collections_and_mutability/collections_and_mutability.py) |
| 02 | [Functions, Scope & Functional Tools](02_functions_scope_and_functional/README.md) | `*args`/`**kwargs`, LEGB scope, closures, `lambda`, `map`/`filter`/`zip`/`enumerate`, custom `sorted()` | [`examples.py`](02_functions_scope_and_functional/functions_scope_and_functional.py) |
| 03 | [Exceptions & Defensive Code](03_exceptions_and_defensive_code/README.md) | `try`/`except`/`else`/`finally`, exception chaining (`raise ... from`), input validation, EAFP vs LBYL | [`examples.py`](03_exceptions_and_defensive_code/exceptions_and_defensive_code.py) |
| 04 | [Files, CSV, JSON, XML & Pathlib](04_files_csv_json_xml_pathlib/README.md) | `pathlib.Path`, `csv.DictReader`, `json`, `xml.etree.ElementTree`, streaming line-by-line | [`examples.py`](04_files_csv_json_xml_pathlib/files_csv_json_xml_pathlib.py) |
| 05 | [Datetime, Decimal, Regex & Algorithms](05_datetime_decimal_regex_algorithms/README.md) | UTC `datetime`, `business_date`, `ROUND_HALF_EVEN`, regex validators, duplicate detection, statements | [`examples.py`](05_datetime_decimal_regex_algorithms/datetime_decimal_regex_algorithms.py) |

## Quick Verification

```bash
uv run python curriculum/01_python_foundations/01_collections_and_mutability/collections_and_mutability.py
uv run pytest -q tests/test_curriculum_l0_l3.py
```
