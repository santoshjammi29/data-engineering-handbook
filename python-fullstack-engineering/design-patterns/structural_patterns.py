"""Structural Design Patterns (8 runnable banking & data-engineering implementations)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Any

# ---------------------------------------------------------------------------
# 1. Adapter — Legacy ISO-8583 Fixed-Width Payload to Canonical Transaction
# ---------------------------------------------------------------------------


class LegacyCoreAdapter:
    """Adapts a legacy pipe-delimited core banking record to canonical dict."""

    def to_canonical(self, raw_line: str) -> dict[str, Any]:
        acct, cents_str, ccy, side = raw_line.strip().split("|")
        amount = (Decimal(cents_str) / Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        return {"account_id": acct, "amount": str(amount), "currency": ccy, "direction": side}


def demo_pattern_adapter() -> dict[str, object]:
    adapter = LegacyCoreAdapter()
    canonical = adapter.to_canonical("ACC-1001|125050|GBP|CREDIT")
    return {"pattern": "adapter", "canonical": canonical}


# ---------------------------------------------------------------------------
# 2. Decorator — Audit & Timing Wrapper for Pipeline Operations
# ---------------------------------------------------------------------------


def audit_operation(audit_log: list[dict[str, Any]], op_name: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    def wrapper(fn: Callable[..., Any]) -> Callable[..., Any]:
        def inner(*args: Any, **kwargs: Any) -> Any:
            result = fn(*args, **kwargs)
            audit_log.append({"operation": op_name, "status": "OK"})
            return result

        return inner

    return wrapper


def demo_pattern_decorator() -> dict[str, object]:
    log: list[dict[str, Any]] = []

    @audit_operation(log, "calculate_interest")
    def calc_interest(principal: Decimal, rate: Decimal) -> Decimal:
        return (principal * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)

    interest = calc_interest(Decimal("10000.00"), Decimal("0.045"))
    return {"pattern": "decorator", "interest": str(interest), "audit_count": len(log)}


# ---------------------------------------------------------------------------
# 3. Facade — Unified Lakehouse Ingestion Facade
# ---------------------------------------------------------------------------


class SchemaValidator:
    def check(self, rows: list[dict[str, Any]]) -> bool:
        return all("txn_id" in r and "amount" in r for r in rows)


class PiiMasker:
    def mask(self, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        return [{**r, "email": "***@example.com"} if "email" in r else dict(r) for r in rows]


class BronzeWriter:
    def write(self, rows: list[dict[str, Any]]) -> int:
        return len(rows)


class LakehouseIngestionFacade:
    def __init__(self) -> None:
        self._validator = SchemaValidator()
        self._masker = PiiMasker()
        self._writer = BronzeWriter()

    def ingest(self, rows: list[dict[str, Any]]) -> dict[str, Any]:
        if not self._validator.check(rows):
            raise ValueError("Schema validation failed")
        masked = self._masker.mask(rows)
        written = self._writer.write(masked)
        return {"written": written, "sample_email": masked[0].get("email")}


def demo_pattern_facade() -> dict[str, object]:
    facade = LakehouseIngestionFacade()
    out = facade.ingest([{"txn_id": "T1", "amount": "45.00", "email": "alice@example.com"}])
    return {"pattern": "facade", **out}


# ---------------------------------------------------------------------------
# 4. Proxy — Authorization & Caching Proxy for Account Ledger
# ---------------------------------------------------------------------------


class LedgerReader:
    def __init__(self, balances: dict[str, Decimal]) -> None:
        self._balances = balances
        self.reads = 0

    def get_balance(self, account_id: str) -> Decimal:
        self.reads += 1
        return self._balances[account_id]


class AuthorizedCachedLedgerProxy:
    def __init__(self, reader: LedgerReader, allowed_roles: set[str]) -> None:
        self._reader = reader
        self._allowed = allowed_roles
        self._cache: dict[str, Decimal] = {}

    def get_balance(self, role: str, account_id: str) -> Decimal:
        if role not in self._allowed:
            raise PermissionError(f"Role '{role}' is not authorized to read ledger balances")
        if account_id not in self._cache:
            self._cache[account_id] = self._reader.get_balance(account_id)
        return self._cache[account_id]


def demo_pattern_proxy() -> dict[str, object]:
    reader = LedgerReader({"ACC-1": Decimal("5400.00")})
    proxy = AuthorizedCachedLedgerProxy(reader, {"RISK_ANALYST", "AUDITOR"})
    b1 = proxy.get_balance("AUDITOR", "ACC-1")
    b2 = proxy.get_balance("AUDITOR", "ACC-1")
    return {"pattern": "proxy", "balance": str(b1), "cache_hit": b1 == b2 and reader.reads == 1}


# ---------------------------------------------------------------------------
# 5. Composite — Hierarchical Portfolio Risk Aggregation
# ---------------------------------------------------------------------------


class PortfolioNode(ABC):
    @abstractmethod
    def exposure(self) -> Decimal: ...


@dataclass(frozen=True)
class PositionLeaf(PortfolioNode):
    symbol: str
    value: Decimal

    def exposure(self) -> Decimal:
        return self.value


class PortfolioGroup(PortfolioNode):
    def __init__(self, name: str, children: list[PortfolioNode]) -> None:
        self.name = name
        self.children = children

    def exposure(self) -> Decimal:
        return sum((c.exposure() for c in self.children), Decimal("0.00"))


def demo_pattern_composite() -> dict[str, object]:
    retail = PortfolioGroup("retail", [PositionLeaf("MORT-1", Decimal("250000.00")), PositionLeaf("AUTO-1", Decimal("18000.00"))])
    corp = PortfolioGroup("corp", [PositionLeaf("BOND-1", Decimal("500000.00"))])
    bank_total = PortfolioGroup("bank", [retail, corp])
    return {"pattern": "composite", "total_exposure": str(bank_total.exposure())}


# ---------------------------------------------------------------------------
# 6. Bridge — Decoupled Regulatory Report & Output Formatter
# ---------------------------------------------------------------------------


class ReportFormatter(ABC):
    @abstractmethod
    def format(self, title: str, metrics: dict[str, str]) -> str: ...


class JsonLikeFormatter(ReportFormatter):
    def format(self, title: str, metrics: dict[str, str]) -> str:
        body = ", ".join(f"{k}={v}" for k, v in metrics.items())
        return f"{title}: {{{body}}}"


class CsvFormatter(ReportFormatter):
    def format(self, title: str, metrics: dict[str, str]) -> str:
        return f"{title}," + ",".join(f"{k}:{v}" for k, v in metrics.items())


class RegulatoryReport:
    def __init__(self, formatter: ReportFormatter) -> None:
        self._formatter = formatter

    def render(self, metrics: dict[str, str]) -> str:
        return self._formatter.format("BCBS-239", metrics)


def demo_pattern_bridge() -> dict[str, object]:
    metrics = {"lcr": "132.5%", "cet1": "14.2%"}
    return {
        "pattern": "bridge",
        "kv_output": RegulatoryReport(JsonLikeFormatter()).render(metrics),
        "csv_output": RegulatoryReport(CsvFormatter()).render(metrics),
    }


# ---------------------------------------------------------------------------
# 7. Flyweight — Shared Currency Metadata Pool
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class CurrencyMeta:
    code: str
    minor_units: int
    symbol: str


class CurrencyFlyweightFactory:
    _pool: dict[str, CurrencyMeta] = {}

    @classmethod
    def get(cls, code: str) -> CurrencyMeta:
        specs = {"USD": (2, "$"), "EUR": (2, "€"), "GBP": (2, "£"), "JPY": (0, "¥")}
        if code not in cls._pool:
            minor, sym = specs[code]
            cls._pool[code] = CurrencyMeta(code, minor, sym)
        return cls._pool[code]


def demo_pattern_flyweight() -> dict[str, object]:
    usd1 = CurrencyFlyweightFactory.get("USD")
    usd2 = CurrencyFlyweightFactory.get("USD")
    jpy = CurrencyFlyweightFactory.get("JPY")
    return {
        "pattern": "flyweight",
        "shared_instance": usd1 is usd2,
        "jpy_minor_units": jpy.minor_units,
    }


# ---------------------------------------------------------------------------
# 8. Anti-Corruption Layer — Translating Vendor AML Codes to Internal Domain
# ---------------------------------------------------------------------------


class VendorAmlAntiCorruptionLayer:
    _RISK_MAP = {"R0": "LOW", "R1": "MEDIUM", "R2": "HIGH", "R3": "BLOCKED"}

    def translate_screening(self, vendor_payload: dict[str, Any]) -> dict[str, Any]:
        code = str(vendor_payload.get("aml_flg", "R2"))
        return {
            "customer_ref": str(vendor_payload["ext_cust_no"]),
            "risk_tier": self._RISK_MAP.get(code, "HIGH"),
            "requires_manual_review": self._RISK_MAP.get(code, "HIGH") in {"HIGH", "BLOCKED"},
        }


def demo_pattern_anti_corruption_layer() -> dict[str, object]:
    acl = VendorAmlAntiCorruptionLayer()
    internal = acl.translate_screening({"ext_cust_no": "VEND-9981", "aml_flg": "R3"})
    return {"pattern": "anti_corruption_layer", "internal": internal}
