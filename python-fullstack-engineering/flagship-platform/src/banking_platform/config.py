"""Configuration for the Banking Data Engineering & Intelligence Platform."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


def _default_track_root() -> Path:
    """Resolve the python-fullstack-engineering track root from this module path."""
    # .../flagship-platform/src/banking_platform/config.py -> track root is 3 parents up
    return Path(__file__).resolve().parents[3]


class PlatformSettings(BaseSettings):
    """Typed platform settings loaded from environment variables with safe local defaults."""

    model_config = SettingsConfigDict(
        env_prefix="BDEIP_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    env: Literal["local", "dev", "staging", "prod"] = "local"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    database_url: str = Field(
        default="sqlite:///./flagship-platform/local_bdeip.db",
        description="SQLAlchemy database URL (SQLite locally, PostgreSQL in compose/cloud).",
    )
    datasets_dir: Path = Field(
        default_factory=lambda: _default_track_root() / "datasets" / "synthetic",
        description="Directory containing deterministic synthetic banking datasets.",
    )
    readonly_duckdb_path: Path = Field(
        default_factory=lambda: (
            _default_track_root() / "datasets" / "synthetic" / "banking_analytics.duckdb"
        ),
        description="Path to read-only DuckDB analytical store.",
    )
    api_base_url: str = "http://127.0.0.1:8000"
    jwt_issuer: str = "https://auth.example.com"
    jwt_audience: str = "bdeip-api.example.com"
    local_test_signing_secret: SecretStr = Field(
        default=SecretStr("local-dev-ephemeral-signing-key-not-for-prod"),
        description="Local/test-only HS256 signing key; production must use OIDC JWKS.",
    )
    sql_max_rows: int = Field(default=200, ge=1, le=5000)

    # Optional RFC-compliant cloud placeholders (zero real credentials)
    azure_tenant_id: str = "00000000-0000-0000-0000-000000000000"
    azure_subscription_id: str = "00000000-0000-0000-0000-000000000000"
    azure_key_vault_url: str = "https://kv-bdeip-dev.vault.azure.net/"
    databricks_host: str = "https://adb-0000000000000000.0.azuredatabricks.net"
