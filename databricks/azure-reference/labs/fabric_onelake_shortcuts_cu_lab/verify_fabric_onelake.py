"""Stdlib-only validator for Fabric OneLake shortcuts, Direct Lake guardrails, and CU smoothing."""

from __future__ import annotations

from urllib.parse import urlparse

DIRECT_LAKE_SKU_LIMITS: dict[str, dict[str, int]] = {
    "F2": {"max_files": 1_000, "max_row_groups": 1_000, "max_rows": 300_000_000},
    "F4": {"max_files": 1_000, "max_row_groups": 1_000, "max_rows": 300_000_000},
    "F8": {"max_files": 1_000, "max_row_groups": 1_000, "max_rows": 300_000_000},
    "F16": {"max_files": 1_000, "max_row_groups": 1_000, "max_rows": 300_000_000},
    "F32": {"max_files": 2_500, "max_row_groups": 2_500, "max_rows": 750_000_000},
    "F64": {"max_files": 5_000, "max_row_groups": 5_000, "max_rows": 1_500_000_000},
    "F128": {"max_files": 10_000, "max_row_groups": 10_000, "max_rows": 3_000_000_000},
}


def validate_shortcut_binding(uri: str, trusted_workspace_access: bool, hops: int) -> dict[str, object]:
    """Validate OneLake shortcut URI hygiene, Trusted Workspace Access, and hop depth."""
    reasons: list[str] = []
    parsed = urlparse(uri)

    if parsed.scheme != "abfss":
        reasons.append("Shortcut URI must use abfss:// scheme")
    if not parsed.netloc or "@" not in parsed.netloc:
        reasons.append("Shortcut URI must target <container>@<account>.dfs.<endpoint>")
    if not parsed.path or parsed.path == "/":
        reasons.append("Shortcut URI must include a target directory path")

    lowered = uri.lower()
    if any(secret in lowered for secret in ("sig=", "sv=", "accountkey=", "sas=")):
        reasons.append("Static SAS or account key detected in shortcut URI")

    if not trusted_workspace_access:
        reasons.append("Trusted Workspace Access must be enabled (avoid static SAS/keys)")

    if hops < 1:
        reasons.append("Shortcut hop count must be >= 1")
    elif hops > 2:
        reasons.append(f"Shortcut hop depth {hops} exceeds maximum supported hops (<= 2)")

    return {
        "valid": len(reasons) == 0,
        "scheme": parsed.scheme,
        "hops": hops,
        "trusted_workspace_access": trusted_workspace_access,
        "reasons": reasons,
    }


def evaluate_direct_lake_guardrails(
    active_files: int,
    total_row_groups: int,
    total_rows: int,
    uses_sql_view: bool,
    direct_lake_only: bool,
    sku: str = "F64",
) -> dict[str, object]:
    """Evaluate Direct Lake Delta parquet guardrails and fallback/error mode behavior."""
    limits = DIRECT_LAKE_SKU_LIMITS.get(sku.upper())
    if limits is None:
        raise ValueError(f"Unsupported Fabric SKU: {sku}")

    breaches: list[str] = []
    if uses_sql_view:
        breaches.append("SQL analytics endpoint view is unsupported by Direct Lake framing")
    if active_files > limits["max_files"]:
        breaches.append(
            f"Active Delta files ({active_files:,}) exceed {sku.upper()} limit ({limits['max_files']:,})"
        )
    if total_row_groups > limits["max_row_groups"]:
        breaches.append(
            f"Total row groups ({total_row_groups:,}) exceed {sku.upper()} limit ({limits['max_row_groups']:,})"
        )
    if total_rows > limits["max_rows"]:
        breaches.append(
            f"Total rows ({total_rows:,}) exceed {sku.upper()} limit ({limits['max_rows']:,})"
        )

    if not breaches:
        mode = "DIRECT_LAKE"
    elif direct_lake_only:
        mode = "FAIL_DIRECT_LAKE_ONLY"
    else:
        mode = "DIRECT_QUERY_FALLBACK"

    return {
        "sku": sku.upper(),
        "mode": mode,
        "within_guardrails": len(breaches) == 0,
        "direct_lake_only": direct_lake_only,
        "breaches": breaches,
        "limits": limits,
    }


def evaluate_cu_smoothing_debt(
    burst_cu_seconds: float,
    capacity_cu_per_sec: float,
    window_seconds: float = 86_400.0,
) -> dict[str, object]:
    """Model Fabric 24h CU background smoothing and classify carryforward throttling debt."""
    if capacity_cu_per_sec <= 0 or window_seconds <= 0:
        raise ValueError("capacity_cu_per_sec and window_seconds must be positive")
    if burst_cu_seconds < 0:
        raise ValueError("burst_cu_seconds must be non-negative")

    smoothed_cu_per_sec = burst_cu_seconds / window_seconds
    capacity_budget_cu_seconds = capacity_cu_per_sec * window_seconds
    excess_cu_seconds = max(0.0, burst_cu_seconds - capacity_budget_cu_seconds)
    carryforward_debt_minutes = (excess_cu_seconds / capacity_cu_per_sec) / 60.0

    if carryforward_debt_minutes >= 1_440.0:
        state = "BACKGROUND_REJECTION"
    elif carryforward_debt_minutes >= 60.0:
        state = "INTERACTIVE_REJECTION"
    elif carryforward_debt_minutes >= 10.0:
        state = "INTERACTIVE_DELAY"
    else:
        state = "NORMAL"

    return {
        "smoothed_cu_per_sec": round(smoothed_cu_per_sec, 4),
        "capacity_cu_per_sec": capacity_cu_per_sec,
        "utilization_pct": round((smoothed_cu_per_sec / capacity_cu_per_sec) * 100.0, 2),
        "carryforward_debt_minutes": round(carryforward_debt_minutes, 2),
        "state": state,
    }


def main() -> int:
    valid_shortcut = validate_shortcut_binding(
        uri="abfss://gold@stlakehouseprod.dfs.core.windows.net/sales/fact_orders",
        trusted_workspace_access=True,
        hops=1,
    )
    assert valid_shortcut["valid"] is True

    chained_shortcut = validate_shortcut_binding(
        uri="abfss://gold@stlakehouseprod.dfs.core.windows.net/sales/fact_orders",
        trusted_workspace_access=False,
        hops=3,
    )
    assert chained_shortcut["valid"] is False

    uncompacted = evaluate_direct_lake_guardrails(
        active_files=12_000,
        total_row_groups=12_000,
        total_rows=250_000_000,
        uses_sql_view=False,
        direct_lake_only=False,
        sku="F64",
    )
    assert uncompacted["mode"] == "DIRECT_QUERY_FALLBACK"

    compacted_vorder = evaluate_direct_lake_guardrails(
        active_files=45,
        total_row_groups=450,
        total_rows=250_000_000,
        uses_sql_view=False,
        direct_lake_only=True,
        sku="F64",
    )
    assert compacted_vorder["mode"] == "DIRECT_LAKE"

    normal_burst = evaluate_cu_smoothing_debt(
        burst_cu_seconds=16.0 * 3_600.0,
        capacity_cu_per_sec=8.0,
    )
    assert normal_burst["state"] == "NORMAL"

    delayed = evaluate_cu_smoothing_debt(
        burst_cu_seconds=(8.0 * 86_400.0) + (8.0 * 1_800.0),
        capacity_cu_per_sec=8.0,
    )
    assert delayed["state"] == "INTERACTIVE_DELAY"

    print("✓ Fabric OneLake shortcuts, Direct Lake guardrails & CU smoothing checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
