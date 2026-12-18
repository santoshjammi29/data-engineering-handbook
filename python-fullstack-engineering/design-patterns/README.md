# Python & Enterprise Design Patterns (32 Runnable Implementations)

> **Navigation:** [Track Home](../README.md) · [Recipes](../recipes/README.md) · [Exercises](../exercises/README.md) · [Solutions](../solutions/README.md)

This directory contains **32 runnable, banking- and data-engineering-grade design patterns** organized into 4 cohesive Python 3.11+ modules. Every pattern exposes a deterministic `demo_pattern_<name>() -> dict[str, object]` entry point verified by `tests/test_recipes_exercises_patterns.py`.

## Pattern Catalog

| Category | Module | Count | Patterns |
| :--- | :--- | ---: | :--- |
| **Creational** | [`creational_patterns.py`](creational_patterns.py) | 8 | Factory Method, Abstract Factory, Builder, Singleton vs. DI, Prototype, Object Pool, Registry, Config Factory |
| **Structural** | [`structural_patterns.py`](structural_patterns.py) | 8 | Adapter, Decorator, Facade, Proxy, Composite, Bridge, Flyweight, Anti-Corruption Layer |
| **Behavioral** | [`behavioral_patterns.py`](behavioral_patterns.py) | 8 | Strategy, Observer, Command, Chain of Responsibility, State Machine, Template Method, Specification, Pipeline/Filter |
| **Distributed & Banking** | [`distributed_and_banking_patterns.py`](distributed_and_banking_patterns.py) | 8 | Repository, Unit of Work, Transactional Outbox, Saga Orchestrator, CQRS, Circuit Breaker, Idempotent Consumer, Maker-Checker Guard |
| **Total** | **4 modules** | **32** | All runnable locally with zero external dependencies |

## Running Locally

```bash
cd /Users/santosh/Documents/antigravity/data-engineering-handbook/python-fullstack-engineering
uv run pytest -q tests/test_recipes_exercises_patterns.py -k design_patterns
```
