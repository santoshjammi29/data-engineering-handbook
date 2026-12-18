# Level 02 — Intermediate Python: OOP, Typing, Packaging, Testing & Connectors

> **Navigation:** [← Level 01](../01_python_foundations/README.md) · **Level 02** · [Level 03 →](../03_advanced_python/README.md)

## Overview

Level 02 transitions you from writing standalone scripts to engineering maintainable Python packages. You will design composable domain models with classes, ABCs, `dataclass(frozen=True, slots=True)`, `Enum`, and `Protocol`s; enforce static contracts with generics; structure modern `pyproject.toml` + `uv` packages with structured logging and `pytest` mocking; and build parameterized SQL and retry-resilient HTTP connectors.

## Prerequisites

- Completion of [Level 01 — Python Foundations](../01_python_foundations/README.md).
- Familiarity with functions, exceptions, `pathlib`, `Decimal`, and UTC `datetime`.

## Learning Modules

| # | Module | Core Concepts | Runnable Examples |
| :--- | :--- | :--- | :--- |
| 01 | [OOP, Classes & Composition](01_oop_classes_and_composition/README.md) | Classes, constructors, `@classmethod`/`@staticmethod`, encapsulation, composition over inheritance, polymorphism, `ABC` | [`examples.py`](01_oop_classes_and_composition/oop_classes_and_composition.py) |
| 02 | [Dataclasses, Enums & Properties](02_dataclasses_enums_and_properties/README.md) | `@dataclass(frozen=True, slots=True)`, `__post_init__`, `StrEnum`, `@property`, descriptors intro | [`examples.py`](02_dataclasses_enums_and_properties/dataclasses_enums_and_properties.py) |
| 03 | [Typing, Protocols & Generics](03_typing_protocols_and_generics/README.md) | Type annotations, structural `Protocol`, `TypeVar` & `Generic[T]`, `TypedDict`, `TypeGuard`, mypy patterns | [`examples.py`](03_typing_protocols_and_generics/typing_protocols_and_generics.py) |
| 04 | [Packaging, uv, Pytest & Logging](04_packaging_uv_pytest_logging/README.md) | `pyproject.toml`, `uv`, `unittest.mock`, structured JSON logging, typed config, custom exception hierarchies | [`examples.py`](04_packaging_uv_pytest_logging/packaging_uv_pytest_logging.py) |
| 05 | [SQL & HTTP Connectors](05_sql_and_http_connectors/README.md) | Parameterized `sqlite3` queries, SQL injection prevention, transactions, HTTP client abstraction, retries, repository separation | [`examples.py`](05_sql_and_http_connectors/sql_and_http_connectors.py) |

## Quick Verification

```bash
uv run python curriculum/02_intermediate_python/01_oop_classes_and_composition/oop_classes_and_composition.py
uv run pytest -q tests/test_curriculum_l0_l3.py
```
