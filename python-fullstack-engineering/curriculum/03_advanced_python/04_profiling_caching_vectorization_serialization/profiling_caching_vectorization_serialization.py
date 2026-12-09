"""Level 03, Module 04: Profiling, Caching, Vectorization, Serialization & Big-O.

Demonstrates cProfile/pstats, tracemalloc streaming vs eager memory, lru_cache
hit/miss telemetry, NumPy vectorized portfolio analytics, JSON/CSV/struct binary
serialization size comparison, and O(N) vs O(N^2) reconciliation scaling.
"""

from __future__ import annotations

import cProfile
import csv
import io
import json
import pstats
import struct
import tracemalloc
from decimal import Decimal
from functools import lru_cache

import numpy as np


def example_cprofile_hotspot_capture() -> dict[str, object]:
    """Profile a synthetic ledger aggregation and extract total function calls."""

    def compute_ledger_sum(n: int) -> Decimal:
        total = Decimal("0.00")
        for i in range(n):
            total += Decimal(i) / Decimal("100")
        return total

    profiler = cProfile.Profile()
    profiler.enable()
    result = compute_ledger_sum(500)
    profiler.disable()

    buf = io.StringIO()
    stats = pstats.Stats(profiler, stream=buf).sort_stats("cumulative")
    stats.print_stats(3)
    assert result == Decimal("1247.50")
    assert stats.total_calls > 0
    return {"ledger_sum": str(result), "profiled_calls": stats.total_calls}


def example_memory_streaming_vs_materialized() -> dict[str, int]:
    """Compare peak heap memory of eager list creation vs lazy generator sum."""
    n = 5000

    tracemalloc.start()
    eager_list = [i * 100 for i in range(n)]
    eager_sum = sum(eager_list)
    _, eager_peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    tracemalloc.start()
    lazy_sum = sum(i * 100 for i in range(n))
    _, lazy_peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    assert eager_sum == lazy_sum
    assert lazy_peak < eager_peak
    return {"eager_peak_bytes": eager_peak, "lazy_peak_bytes": lazy_peak}


def example_lru_cache_fx_lookup() -> dict[str, object]:
    """Memoize pure FX pair lookups with lru_cache and verify cache hits."""
    rates = {"GBP/EUR": Decimal("1.17"), "GBP/USD": Decimal("1.27")}

    @lru_cache(maxsize=32)
    def lookup_rate(pair: str) -> Decimal:
        return rates[pair]

    for _ in range(5):
        _ = lookup_rate("GBP/EUR")
    _ = lookup_rate("GBP/USD")

    info = lookup_rate.cache_info()
    assert info.hits == 4 and info.misses == 2
    return {"hits": info.hits, "misses": info.misses, "currsize": info.currsize}


def example_numpy_vectorized_portfolio_risk() -> dict[str, float]:
    """Compute weighted portfolio exposure across 10,000 synthetic positions via NumPy."""
    rng = np.random.default_rng(seed=42)
    exposures = rng.uniform(100.0, 10000.0, size=10_000)
    risk_weights = rng.uniform(0.1, 1.0, size=10_000)

    # Vectorized dot product runs in compiled C/SIMD loops
    total_rwa = float(np.dot(exposures, risk_weights))
    mean_rwa = float(np.mean(exposures * risk_weights))
    assert total_rwa > 0.0 and mean_rwa > 0.0
    return {"positions": 10_000, "total_rwa": round(total_rwa, 2), "mean_rwa": round(mean_rwa, 2)}


def example_serialization_json_csv_binary_struct() -> dict[str, int]:
    """Compare serialized byte sizes across JSON, CSV, and packed binary struct."""
    # Fixed schema: (txn_seq: uint32, amount_cents: int64, epoch_sec: uint32)
    records = [(i, 12500 + i, 1773576000 + i) for i in range(100)]

    json_bytes = json.dumps(
        [{"seq": s, "cents": c, "ts": t} for s, c, t in records]
    ).encode("utf-8")

    csv_buf = io.StringIO()
    writer = csv.writer(csv_buf)
    writer.writerow(["seq", "cents", "ts"])
    writer.writerows(records)
    csv_bytes = csv_buf.getvalue().encode("utf-8")

    # Binary struct: 4 + 8 + 4 = 16 bytes per record (1,600 bytes total)
    packer = struct.Struct("<IqI")
    binary_bytes = b"".join(packer.pack(s, c, t) for s, c, t in records)
    unpacked_first = packer.unpack_from(binary_bytes, 0)

    assert unpacked_first == records[0]
    assert len(binary_bytes) < len(csv_bytes) < len(json_bytes)
    return {
        "json_bytes": len(json_bytes),
        "csv_bytes": len(csv_bytes),
        "binary_struct_bytes": len(binary_bytes),
    }


def example_big_o_set_vs_list_reconciliation() -> dict[str, object]:
    """Show exact algorithmic step reduction from O(N*M) list scan to O(N+M) set lookup."""
    core_ids = [f"TXN-{i:05d}" for i in range(500)]
    rail_ids = [f"TXN-{i:05d}" for i in range(250, 750)]

    rail_set = set(rail_ids)
    matched_fast = [tid for tid in core_ids if tid in rail_set]
    assert len(matched_fast) == 250
    return {
        "matched_count": len(matched_fast),
        "naive_comparisons_worst_case": len(core_ids) * len(rail_ids),
        "hash_set_operations": len(core_ids) + len(rail_ids),
    }


def main() -> None:
    """Execute all module examples and print deterministic summaries."""
    examples = [
        example_cprofile_hotspot_capture,
        example_memory_streaming_vs_materialized,
        example_lru_cache_fx_lookup,
        example_numpy_vectorized_portfolio_risk,
        example_serialization_json_csv_binary_struct,
        example_big_o_set_vs_list_reconciliation,
    ]
    for fn in examples:
        print(f"[{fn.__name__}] -> {fn()}")


if __name__ == "__main__":
    main()
