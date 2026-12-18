"""Typer CLI entry point for the Banking Data Engineering & Intelligence Platform."""

from __future__ import annotations

import json
from datetime import date
from decimal import Decimal

import typer

from banking_platform.config import PlatformSettings
from banking_platform.schemas import (
    DQCheckRequest,
    Principal,
    ReconciliationRequest,
    Role,
)
from banking_platform.services import BankingPlatformService

app = typer.Typer(
    name="bdeip",
    help="Banking Data Engineering & Intelligence Platform operational CLI.",
    no_args_is_help=True,
)


def _cli_principal() -> Principal:
    return Principal(
        actor_id="cli-operator@example.com",
        role=Role.ADMIN,
        correlation_id="CORR-CLI",
    )


def _build_service(database_url: str | None = None) -> BankingPlatformService:
    settings = PlatformSettings(database_url=database_url) if database_url else PlatformSettings()
    return BankingPlatformService(settings=settings)


@app.command("health")
def health(database_url: str | None = typer.Option(None, help="Override database URL.")) -> None:
    """Display platform health and overview metrics."""
    svc = _build_service(database_url)
    overview = svc.get_overview(_cli_principal())
    typer.echo(overview.model_dump_json(indent=2))


@app.command("seed")
def seed(database_url: str | None = typer.Option(None, help="Override database URL.")) -> None:
    """Idempotently seed operational tables from datasets/synthetic/."""
    svc = _build_service(database_url)
    counts = svc.seed_from_synthetic(_cli_principal())
    typer.echo(json.dumps({"status": "seeded", "counts": counts}, indent=2))


@app.command("reconcile")
def reconcile(
    business_date: str = typer.Option("2026-01-15", help="ISO business date (YYYY-MM-DD)."),
    source_total: str = typer.Option("1000.00", help="Decimal source control total."),
    target_total: str = typer.Option("1000.00", help="Decimal target control total."),
    database_url: str | None = typer.Option(None, help="Override database URL."),
) -> None:
    """Run a Decimal control-total reconciliation check."""
    svc = _build_service(database_url)
    result = svc.run_reconciliation(
        _cli_principal(),
        ReconciliationRequest(
            business_date=date.fromisoformat(business_date),
            source_amounts=[Decimal(source_total)],
            target_amounts=[Decimal(target_total)],
        ),
    )
    typer.echo(result.model_dump_json(indent=2))


@app.command("audit-verify")
def audit_verify(
    database_url: str | None = typer.Option(None, help="Override database URL."),
) -> None:
    """Verify the SHA-256 hash-chained audit trail integrity."""
    svc = _build_service(database_url)
    result = svc.verify_audit_chain(_cli_principal())
    typer.echo(result.model_dump_json(indent=2))
    if not result.valid:
        raise typer.Exit(code=2)


@app.command("dq-check")
def dq_check(
    business_date: str = typer.Option("2026-01-15", help="ISO business date (YYYY-MM-DD)."),
    dataset_name: str = typer.Option("transactions", help="Dataset name to validate."),
    database_url: str | None = typer.Option(None, help="Override database URL."),
) -> None:
    """Run data quality validation checks against operational transactions."""
    svc = _build_service(database_url)
    result = svc.run_dq_check(
        _cli_principal(),
        DQCheckRequest(
            dataset_name=dataset_name,
            business_date=date.fromisoformat(business_date),
        ),
    )
    typer.echo(result.model_dump_json(indent=2))


def main() -> None:
    """Console script entry point registered in pyproject.toml."""
    app()


if __name__ == "__main__":
    main()
