"""Level 02, Module 04: Packaging, uv, Pytest, Mocking, Config & Structured Logging.

Demonstrates stdlib tomllib pyproject.toml inspection, secret-safe typed config,
structured JSON logging, custom domain exception hierarchies, unittest.mock
isolation, and semantic version contract checks.
"""

from __future__ import annotations

import io
import json
import logging
import tomllib
from dataclasses import dataclass, field
from datetime import UTC, datetime
from decimal import Decimal
from unittest.mock import MagicMock


class BankingDomainError(Exception):
    """Base exception for all banking platform errors."""


class TransientGatewayError(BankingDomainError):
    """Retryable upstream timeout or 503 error."""


class ComplianceViolationError(BankingDomainError):
    """Non-retryable sanctions, AML, or policy failure."""


@dataclass(frozen=True, slots=True)
class ServiceConfig:
    env: str
    default_currency: str
    max_retries: int
    api_token: str = field(repr=False)  # Never leak tokens in repr/logs

    @classmethod
    def from_env_map(cls, env_map: dict[str, str]) -> ServiceConfig:
        return cls(
            env=env_map.get("APP_ENV", "dev"),
            default_currency=env_map.get("DEFAULT_CCY", "GBP"),
            max_retries=int(env_map.get("MAX_RETRIES", "3")),
            api_token=env_map.get("API_TOKEN", "syn-local-placeholder"),
        )


def example_tomllib_pyproject_inspection() -> dict[str, object]:
    """Parse a pyproject.toml manifest natively using Python 3.11+ tomllib."""
    sample_toml = """
    [project]
    name = "synthetic-ledger-pkg"
    version = "1.2.0"
    requires-python = ">=3.11"
    dependencies = ["pydantic>=2.9.0,<3.0.0", "httpx>=0.27.2,<1.0.0"]
    """
    parsed = tomllib.loads(sample_toml)
    project = parsed["project"]
    assert project["name"] == "synthetic-ledger-pkg"
    assert len(project["dependencies"]) == 2
    return {
        "name": project["name"],
        "requires_python": project["requires-python"],
        "dep_count": len(project["dependencies"]),
    }


def example_secret_safe_typed_config() -> dict[str, object]:
    """Load typed config from an env dict and prove api_token is hidden from repr."""
    cfg = ServiceConfig.from_env_map(
        {
            "APP_ENV": "staging",
            "DEFAULT_CCY": "EUR",
            "MAX_RETRIES": "5",
            "API_TOKEN": "SYNTHETIC-TOP-SECRET-TOKEN",
        }
    )
    rendered = repr(cfg)
    assert "SYNTHETIC-TOP-SECRET-TOKEN" not in rendered
    assert cfg.max_retries == 5 and cfg.default_currency == "EUR"
    return {"env": cfg.env, "max_retries": cfg.max_retries, "token_hidden_in_repr": True}


def example_structured_json_logging() -> dict[str, object]:
    """Emit structured JSON log entries with UTC timestamps and correlation IDs."""

    class JsonFormatter(logging.Formatter):
        def format(self, record: logging.LogRecord) -> str:
            payload = {
                "ts": datetime(2026, 3, 15, 12, 0, 0, tzinfo=UTC).isoformat(),
                "level": record.levelname,
                "message": record.getMessage(),
                "correlation_id": getattr(record, "correlation_id", "none"),
            }
            return json.dumps(payload, sort_keys=True)

    stream = io.StringIO()
    logger = logging.getLogger("curriculum.l02.m04.demo")
    logger.handlers.clear()
    logger.setLevel(logging.INFO)
    logger.propagate = False
    handler = logging.StreamHandler(stream)
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)

    logger.info(
        "settlement_posted",
        extra={"correlation_id": "00000000-0000-0000-0000-000000000204"},
    )
    log_obj = json.loads(stream.getvalue().strip())
    assert log_obj["level"] == "INFO"
    assert log_obj["correlation_id"] == "00000000-0000-0000-0000-000000000204"
    return log_obj


def example_custom_exception_hierarchy() -> dict[str, bool]:
    """Route retryable vs non-retryable domain errors cleanly by base class."""

    def should_retry(exc: BankingDomainError) -> bool:
        return isinstance(exc, TransientGatewayError)

    retry_transient = should_retry(TransientGatewayError("503 upstream"))
    retry_compliance = should_retry(ComplianceViolationError("sanctions hit"))
    assert retry_transient is True and retry_compliance is False
    return {"retry_transient": retry_transient, "retry_compliance": retry_compliance}


def example_mocking_external_fx_gateway() -> dict[str, object]:
    """Isolate unit tests from live FX APIs using unittest.mock.MagicMock."""
    fx_client = MagicMock()
    fx_client.get_rate.return_value = Decimal("1.25")

    amount_gbp = Decimal("200.00")
    rate = fx_client.get_rate("GBP", "USD")
    converted = amount_gbp * rate

    fx_client.get_rate.assert_called_once_with("GBP", "USD")
    assert converted == Decimal("250.00")
    return {"converted_usd": str(converted), "call_count": fx_client.get_rate.call_count}


def example_uv_dependency_policy_check() -> dict[str, object]:
    """Verify dependencies declare both lower and upper semantic version bounds."""
    deps = ["pydantic>=2.9.0,<3.0.0", "httpx>=0.27.2,<1.0.0", "unpinned-pkg"]
    bounded = [d for d in deps if ">=" in d and "<" in d]
    unbounded = [d for d in deps if d not in bounded]
    assert len(bounded) == 2 and unbounded == ["unpinned-pkg"]
    return {"bounded_count": len(bounded), "unbounded": unbounded}


def main() -> None:
    """Execute all module examples and print deterministic summaries."""
    examples = [
        example_tomllib_pyproject_inspection,
        example_secret_safe_typed_config,
        example_structured_json_logging,
        example_custom_exception_hierarchy,
        example_mocking_external_fx_gateway,
        example_uv_dependency_policy_check,
    ]
    for fn in examples:
        print(f"[{fn.__name__}] -> {fn()}")


if __name__ == "__main__":
    main()
