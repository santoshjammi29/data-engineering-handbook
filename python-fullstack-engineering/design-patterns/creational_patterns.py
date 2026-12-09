"""Creational Design Patterns (8 runnable banking & data-engineering implementations)."""

from __future__ import annotations

import copy
from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass, field
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Any

# ---------------------------------------------------------------------------
# 1. Factory Method — Payment Rail Processor Creation
# ---------------------------------------------------------------------------


class PaymentRail(ABC):
    @abstractmethod
    def settle(self, amount: Decimal) -> dict[str, Any]:
        """Settle payment on the target rail."""


class SepaRail(PaymentRail):
    def settle(self, amount: Decimal) -> dict[str, Any]:
        fee = (amount * Decimal("0.0005")).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        return {"rail": "SEPA", "net": str(amount - fee), "fee": str(fee)}


class SwiftRail(PaymentRail):
    def settle(self, amount: Decimal) -> dict[str, Any]:
        fee = Decimal("15.00")
        return {"rail": "SWIFT", "net": str(amount - fee), "fee": str(fee)}


def create_payment_rail(rail_code: str) -> PaymentRail:
    rails: dict[str, type[PaymentRail]] = {"SEPA": SepaRail, "SWIFT": SwiftRail}
    if rail_code not in rails:
        raise ValueError(f"Unsupported payment rail: {rail_code}")
    return rails[rail_code]()


def demo_pattern_factory_method() -> dict[str, object]:
    sepa = create_payment_rail("SEPA").settle(Decimal("1000.00"))
    swift = create_payment_rail("SWIFT").settle(Decimal("1000.00"))
    return {"pattern": "factory_method", "sepa": sepa, "swift": swift}


# ---------------------------------------------------------------------------
# 2. Abstract Factory — Cloud Storage & Secret Provider Family
# ---------------------------------------------------------------------------


class BlobClient(ABC):
    @abstractmethod
    def uri(self, container: str, key: str) -> str: ...


class SecretClient(ABC):
    @abstractmethod
    def secret_ref(self, name: str) -> str: ...


class CloudPlatformFactory(ABC):
    @abstractmethod
    def create_blob_client(self) -> BlobClient: ...

    @abstractmethod
    def create_secret_client(self) -> SecretClient: ...


class AzureBlobClient(BlobClient):
    def uri(self, container: str, key: str) -> str:
        return f"abfss://{container}@banklake.dfs.core.windows.net/{key}"


class AzureKeyVaultClient(SecretClient):
    def secret_ref(self, name: str) -> str:
        return f"https://bank-kv.vault.azure.net/secrets/{name}"


class AzureFactory(CloudPlatformFactory):
    def create_blob_client(self) -> BlobClient:
        return AzureBlobClient()

    def create_secret_client(self) -> SecretClient:
        return AzureKeyVaultClient()


class LocalBlobClient(BlobClient):
    def uri(self, container: str, key: str) -> str:
        return f"file:///tmp/{container}/{key}"


class LocalSecretClient(SecretClient):
    def secret_ref(self, name: str) -> str:
        return f"env://{name}"


class LocalFactory(CloudPlatformFactory):
    def create_blob_client(self) -> BlobClient:
        return LocalBlobClient()

    def create_secret_client(self) -> SecretClient:
        return LocalSecretClient()


def demo_pattern_abstract_factory() -> dict[str, object]:
    azure: CloudPlatformFactory = AzureFactory()
    local: CloudPlatformFactory = LocalFactory()
    return {
        "pattern": "abstract_factory",
        "azure_uri": azure.create_blob_client().uri("bronze", "txns.parquet"),
        "azure_secret": azure.create_secret_client().secret_ref("ledger-db-key"),
        "local_uri": local.create_blob_client().uri("bronze", "txns.parquet"),
    }


# ---------------------------------------------------------------------------
# 3. Builder — Validated Wire Transfer Instruction Builder
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class WireTransferInstruction:
    sender_iban: str
    receiver_iban: str
    amount: Decimal
    currency: str
    reference: str
    priority: str


class WireTransferBuilder:
    def __init__(self) -> None:
        self._sender_iban = ""
        self._receiver_iban = ""
        self._amount = Decimal("0.00")
        self._currency = "EUR"
        self._reference = ""
        self._priority = "STANDARD"

    def from_account(self, iban: str) -> WireTransferBuilder:
        self._sender_iban = iban
        return self

    def to_account(self, iban: str) -> WireTransferBuilder:
        self._receiver_iban = iban
        return self

    def with_amount(self, amount: str, currency: str = "EUR") -> WireTransferBuilder:
        self._amount = Decimal(amount).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        self._currency = currency
        return self

    def with_reference(self, ref: str) -> WireTransferBuilder:
        self._reference = ref
        return self

    def urgent(self) -> WireTransferBuilder:
        self._priority = "URGENT"
        return self

    def build(self) -> WireTransferInstruction:
        if not self._sender_iban or not self._receiver_iban:
            raise ValueError("Both sender and receiver IBANs are required")
        if self._amount <= Decimal("0.00"):
            raise ValueError("Amount must be positive")
        return WireTransferInstruction(
            sender_iban=self._sender_iban,
            receiver_iban=self._receiver_iban,
            amount=self._amount,
            currency=self._currency,
            reference=self._reference,
            priority=self._priority,
        )


def demo_pattern_builder() -> dict[str, object]:
    wire = (
        WireTransferBuilder()
        .from_account("GB00BANK0000000001")
        .to_account("DE00BANK0000000002")
        .with_amount("2500.50", "EUR")
        .with_reference("INV-2026-001")
        .urgent()
        .build()
    )
    return {
        "pattern": "builder",
        "amount": str(wire.amount),
        "currency": wire.currency,
        "priority": wire.priority,
    }


# ---------------------------------------------------------------------------
# 4. Singleton vs. Dependency Injection — Testable Clock & Rates Container
# ---------------------------------------------------------------------------


class FxRateProvider:
    def __init__(self, rates: dict[str, Decimal]) -> None:
        self._rates = rates

    def convert(self, amount: Decimal, pair: str) -> Decimal:
        rate = self._rates[pair]
        return (amount * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)


class TreasuryService:
    """Prefers explicit Dependency Injection over hidden global Singleton."""

    def __init__(self, fx_provider: FxRateProvider) -> None:
        self._fx = fx_provider

    def quote_eur_to_usd(self, eur_amount: Decimal) -> Decimal:
        return self._fx.convert(eur_amount, "EURUSD")


def demo_pattern_singleton_vs_di() -> dict[str, object]:
    prod_svc = TreasuryService(FxRateProvider({"EURUSD": Decimal("1.0850")}))
    test_svc = TreasuryService(FxRateProvider({"EURUSD": Decimal("1.1000")}))
    return {
        "pattern": "singleton_vs_di",
        "prod_quote": str(prod_svc.quote_eur_to_usd(Decimal("100.00"))),
        "test_quote": str(test_svc.quote_eur_to_usd(Decimal("100.00"))),
        "isolated": True,
    }


# ---------------------------------------------------------------------------
# 5. Prototype — Cloning Risk Scenario Templates
# ---------------------------------------------------------------------------


@dataclass
class StressScenario:
    name: str
    shocks: dict[str, Decimal] = field(default_factory=dict)

    def clone_with(self, new_name: str, overrides: dict[str, Decimal]) -> StressScenario:
        cloned = copy.deepcopy(self)
        cloned.name = new_name
        cloned.shocks.update(overrides)
        return cloned


def demo_pattern_prototype() -> dict[str, object]:
    base = StressScenario("base_2026", {"rates_bps": Decimal("50"), "fx_pct": Decimal("2.5")})
    severe = base.clone_with("severe_2026", {"rates_bps": Decimal("250")})
    return {
        "pattern": "prototype",
        "base_rates_bps": str(base.shocks["rates_bps"]),
        "severe_rates_bps": str(severe.shocks["rates_bps"]),
        "unmutated_base": base.shocks["rates_bps"] == Decimal("50"),
    }


# ---------------------------------------------------------------------------
# 6. Object Pool — Bounded Database Connection Pool
# ---------------------------------------------------------------------------


@dataclass
class PooledConnection:
    conn_id: int
    in_use: bool = False


class BoundedConnectionPool:
    def __init__(self, max_size: int) -> None:
        self._pool = [PooledConnection(conn_id=i + 1) for i in range(max_size)]

    def acquire(self) -> PooledConnection:
        for conn in self._pool:
            if not conn.in_use:
                conn.in_use = True
                return conn
        raise RuntimeError("Connection pool exhausted")

    def release(self, conn: PooledConnection) -> None:
        conn.in_use = False


def demo_pattern_object_pool() -> dict[str, object]:
    pool = BoundedConnectionPool(max_size=2)
    c1 = pool.acquire()
    c2 = pool.acquire()
    pool.release(c1)
    c3 = pool.acquire()
    pool.release(c2)
    pool.release(c3)
    return {
        "pattern": "object_pool",
        "reused_conn_id": c3.conn_id == c1.conn_id,
        "first_id": c1.conn_id,
        "reused_id": c3.conn_id,
    }


# ---------------------------------------------------------------------------
# 7. Registry — Pluggable Data Quality Rule Registry
# ---------------------------------------------------------------------------


class RuleRegistry:
    def __init__(self) -> None:
        self._rules: dict[str, Callable[[dict[str, Any]], bool]] = {}

    def register(self, name: str) -> Callable[[Callable[[dict[str, Any]], bool]], Callable[[dict[str, Any]], bool]]:
        def decorator(fn: Callable[[dict[str, Any]], bool]) -> Callable[[dict[str, Any]], bool]:
            self._rules[name] = fn
            return fn

        return decorator

    def evaluate(self, record: dict[str, Any]) -> dict[str, bool]:
        return {name: fn(record) for name, fn in self._rules.items()}


def demo_pattern_registry() -> dict[str, object]:
    reg = RuleRegistry()

    @reg.register("positive_amount")
    def _pos(rec: dict[str, Any]) -> bool:
        return Decimal(str(rec["amount"])) > Decimal("0")

    @reg.register("valid_currency")
    def _ccy(rec: dict[str, Any]) -> bool:
        return rec["currency"] in {"EUR", "GBP", "USD"}

    verdict = reg.evaluate({"amount": "125.00", "currency": "GBP"})
    return {"pattern": "registry", "verdict": verdict, "all_passed": all(verdict.values())}


# ---------------------------------------------------------------------------
# 8. Config Factory — Environment-Scoped Typed Settings Builder
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class RuntimeConfig:
    env: str
    db_pool_size: int
    strict_tls: bool
    log_level: str


def build_runtime_config(env: str) -> RuntimeConfig:
    presets = {
        "dev": RuntimeConfig("dev", db_pool_size=2, strict_tls=False, log_level="DEBUG"),
        "staging": RuntimeConfig("staging", db_pool_size=8, strict_tls=True, log_level="INFO"),
        "prod": RuntimeConfig("prod", db_pool_size=25, strict_tls=True, log_level="WARNING"),
    }
    if env not in presets:
        raise ValueError(f"Unknown environment: {env}")
    return presets[env]


def demo_pattern_config_factory() -> dict[str, object]:
    dev = build_runtime_config("dev")
    prod = build_runtime_config("prod")
    return {
        "pattern": "config_factory",
        "dev_pool": dev.db_pool_size,
        "prod_pool": prod.db_pool_size,
        "prod_strict_tls": prod.strict_tls,
    }
