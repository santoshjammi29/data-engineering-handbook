"""25 reproducible performance benchmarks for Python Full-Stack Data Engineering.

Every benchmark returns a `BenchmarkResult` capturing:
- name, category, input_size
- baseline_label / baseline_ms / baseline_peak_kib
- optimized_label / optimized_ms / optimized_peak_kib
- speedup_ratio and practical engineering takeaway
"""

from __future__ import annotations

import asyncio
import cProfile
import csv
import functools
import io
import json
import sqlite3
import tempfile
import time
import tracemalloc
from collections import deque
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import polars as pl
import pyarrow as pa
import pyarrow.parquet as pq
from pydantic import BaseModel


@dataclass(frozen=True, slots=True)
class BenchmarkResult:
    name: str
    category: str
    input_size: str
    baseline_label: str
    baseline_ms: float
    baseline_peak_kib: float
    optimized_label: str
    optimized_ms: float
    optimized_peak_kib: float
    notes: str

    @property
    def speedup(self) -> float:
        if self.optimized_ms <= 0:
            return 0.0
        return round(self.baseline_ms / self.optimized_ms, 2)


def _measure(fn) -> tuple[float, float, object]:
    """Measure wall time (ms) and tracemalloc peak memory (KiB)."""
    tracemalloc.start()
    t0 = time.perf_counter()
    res = fn()
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return round(elapsed_ms, 3), round(peak_bytes / 1024.0, 2), res


def _cpu_work(n: int) -> int:
    total = 0
    for i in range(n):
        total += (i * i) % 97
    return total


class _PaymentModel(BaseModel):
    tx_id: str
    account_id: str
    amount: float
    currency: str


@dataclass
class _RegularRow:
    tx_id: int
    account_id: int
    amount: float
    currency: str


@dataclass(slots=True)
class _SlottedRow:
    tx_id: int
    account_id: int
    amount: float
    currency: str


def bench_lists_vs_generators() -> BenchmarkResult:
    n = 150_000
    b_ms, b_mem, _ = _measure(lambda: sum([i * 2 for i in range(n) if i % 3 == 0]))
    o_ms, o_mem, _ = _measure(lambda: sum(i * 2 for i in range(n) if i % 3 == 0))
    return BenchmarkResult(
        name="lists_vs_generators",
        category="Core Python",
        input_size=f"{n:,} integers",
        baseline_label="Eager list comprehension",
        baseline_ms=b_ms,
        baseline_peak_kib=b_mem,
        optimized_label="Lazy generator expression",
        optimized_ms=o_ms,
        optimized_peak_kib=o_mem,
        notes="Generators eliminate intermediate list allocations for single-pass reductions.",
    )


def bench_loops_vs_vectorization() -> BenchmarkResult:
    n = 100_000
    arr = np.linspace(1.0, 1000.0, n, dtype=np.float64)
    py_list = arr.tolist()
    b_ms, b_mem, _ = _measure(lambda: [x * 1.025 + 0.5 for x in py_list])
    o_ms, o_mem, _ = _measure(lambda: arr * 1.025 + 0.5)
    return BenchmarkResult(
        name="loops_vs_vectorization",
        category="Numerical Compute",
        input_size=f"{n:,} floats",
        baseline_label="Python loop",
        baseline_ms=b_ms,
        baseline_peak_kib=b_mem,
        optimized_label="NumPy vectorized ufunc",
        optimized_ms=o_ms,
        optimized_peak_kib=o_mem,
        notes="Contiguous C-level SIMD arrays avoid per-element Python object boxing.",
    )


def bench_pandas_vs_polars() -> BenchmarkResult:
    n = 150_000
    rng = np.random.default_rng(42)
    accts = rng.integers(1, 500, size=n)
    amts = rng.uniform(10.0, 5000.0, size=n)
    pdf = pd.DataFrame({"account_id": accts, "amount": amts})
    plf = pl.DataFrame({"account_id": accts, "amount": amts})

    b_ms, b_mem, _ = _measure(lambda: pdf.groupby("account_id", as_index=False)["amount"].agg(["sum", "mean", "count"]))
    o_ms, o_mem, _ = _measure(
        lambda: plf.group_by("account_id").agg(
            pl.col("amount").sum().alias("sum"),
            pl.col("amount").mean().alias("mean"),
            pl.len().alias("count"),
        )
    )
    return BenchmarkResult(
        name="pandas_vs_polars",
        category="Processing",
        input_size=f"{n:,} rows x 500 groups",
        baseline_label="Pandas groupby",
        baseline_ms=b_ms,
        baseline_peak_kib=b_mem,
        optimized_label="Polars multithreaded group_by",
        optimized_ms=o_ms,
        optimized_peak_kib=o_mem,
        notes="Polars uses parallel Rust hash tables over Apache Arrow buffers.",
    )


def bench_pandas_vs_duckdb() -> BenchmarkResult:
    n = 150_000
    rng = np.random.default_rng(7)
    pdf = pd.DataFrame(
        {
            "account_id": rng.integers(1, 200, size=n),
            "ccy": rng.choice(["USD", "GBP", "EUR"], size=n),
            "amount": rng.uniform(1.0, 1000.0, size=n),
        }
    )
    con = duckdb.connect(":memory:")
    con.register("tx_pdf", pdf)
    b_ms, b_mem, _ = _measure(lambda: pdf.groupby(["account_id", "ccy"], as_index=False)["amount"].sum())
    o_ms, o_mem, _ = _measure(
        lambda: con.sql("SELECT account_id, ccy, SUM(amount) AS total FROM tx_pdf GROUP BY 1, 2").fetchall()
    )
    con.close()
    return BenchmarkResult(
        name="pandas_vs_duckdb",
        category="Processing",
        input_size=f"{n:,} rows",
        baseline_label="Pandas multi-key groupby",
        baseline_ms=b_ms,
        baseline_peak_kib=b_mem,
        optimized_label="DuckDB vectorized SQL",
        optimized_ms=o_ms,
        optimized_peak_kib=o_mem,
        notes="DuckDB executes vectorized C++ aggregations directly over registered DataFrames.",
    )


def bench_duckdb_vs_pyspark_scaling_note() -> BenchmarkResult:
    n = 200_000
    rng = np.random.default_rng(99)
    plf = pl.DataFrame(
        {
            "account_id": rng.integers(1, 1000, size=n),
            "amount": rng.uniform(5.0, 2500.0, size=n),
        }
    )
    with tempfile.TemporaryDirectory() as td:
        pq_path = Path(td) / "tx.parquet"
        plf.write_parquet(pq_path)
        con = duckdb.connect(":memory:")

        def _full_scan_pandas() -> float:
            d = pd.read_parquet(pq_path)
            return float(d.loc[d["account_id"] < 50, "amount"].sum())

        def _duckdb_pushdown() -> float:
            row = con.execute(
                f"SELECT SUM(amount) FROM read_parquet('{pq_path}') WHERE account_id < 50"
            ).fetchone()
            return float(row[0]) if row and row[0] is not None else 0.0

        b_ms, b_mem, _ = _measure(_full_scan_pandas)
        o_ms, o_mem, _ = _measure(_duckdb_pushdown)
        con.close()

    return BenchmarkResult(
        name="duckdb_vs_pyspark_scaling_note",
        category="Lakehouse Scaling",
        input_size=f"{n:,} Parquet rows",
        baseline_label="Pandas full Parquet load + filter",
        baseline_ms=b_ms,
        baseline_peak_kib=b_mem,
        optimized_label="DuckDB Parquet pushdown",
        optimized_ms=o_ms,
        optimized_peak_kib=o_mem,
        notes="Use DuckDB/Polars up to tens of GB on single node; move to PySpark/Databricks once data exceeds node RAM/NVMe or requires Unity Catalog multi-TB distributed joins.",
    )


def bench_sequential_vs_threaded() -> BenchmarkResult:
    tasks = 16
    delay_s = 0.005

    def _io_task(_: int) -> int:
        time.sleep(delay_s)
        return 1

    b_ms, b_mem, _ = _measure(lambda: [_io_task(i) for i in range(tasks)])
    o_ms, o_mem, _ = _measure(lambda: list(ThreadPoolExecutor(max_workers=8).map(_io_task, range(tasks))))
    return BenchmarkResult(
        name="sequential_vs_threaded",
        category="Concurrency",
        input_size=f"{tasks} simulated 5ms I/O calls",
        baseline_label="Sequential loop",
        baseline_ms=b_ms,
        baseline_peak_kib=b_mem,
        optimized_label="ThreadPoolExecutor (8 workers)",
        optimized_ms=o_ms,
        optimized_peak_kib=o_mem,
        notes="OS threads release the GIL during blocking I/O waits, overlapping network latency.",
    )


def bench_threading_vs_multiprocessing() -> BenchmarkResult:
    chunks = [80_000] * 4
    b_ms, b_mem, _ = _measure(lambda: list(ThreadPoolExecutor(max_workers=4).map(_cpu_work, chunks)))
    o_ms, o_mem, _ = _measure(lambda: list(ProcessPoolExecutor(max_workers=4).map(_cpu_work, chunks)))
    return BenchmarkResult(
        name="threading_vs_multiprocessing",
        category="Concurrency",
        input_size="4 x 80,000 pure-Python CPU iterations",
        baseline_label="ThreadPoolExecutor (GIL-bound)",
        baseline_ms=b_ms,
        baseline_peak_kib=b_mem,
        optimized_label="ProcessPoolExecutor (spawn)",
        optimized_ms=o_ms,
        optimized_peak_kib=o_mem,
        notes="ProcessPoolExecutor bypasses GIL for large CPU tasks, though spawn startup adds fixed overhead on small batches.",
    )


def bench_asyncio_vs_sync_http() -> BenchmarkResult:
    calls = 30
    latency = 0.003

    def _sync_calls() -> int:
        for _ in range(calls):
            time.sleep(latency)
        return calls

    async def _async_calls() -> int:
        async def _one() -> int:
            await asyncio.sleep(latency)
            return 1

        return sum(await asyncio.gather(*(_one() for _ in range(calls))))

    b_ms, b_mem, _ = _measure(_sync_calls)
    o_ms, o_mem, _ = _measure(lambda: asyncio.run(_async_calls()))
    return BenchmarkResult(
        name="asyncio_vs_sync_http",
        category="Async I/O",
        input_size=f"{calls} simulated 3ms HTTP calls",
        baseline_label="Synchronous sequential requests",
        baseline_ms=b_ms,
        baseline_peak_kib=b_mem,
        optimized_label="asyncio.gather concurrent requests",
        optimized_ms=o_ms,
        optimized_peak_kib=o_mem,
        notes="Asyncio multiplexes dozens of concurrent HTTP calls on a single thread with minimal RAM.",
    )


def bench_concurrency_limits() -> BenchmarkResult:
    total = 40

    async def _run(limit: int) -> int:
        sem = asyncio.Semaphore(limit)
        active = 0
        peak_active = 0

        async def _worker() -> int:
            nonlocal active, peak_active
            async with sem:
                active += 1
                peak_active = max(peak_active, active)
                await asyncio.sleep(0.002)
                active -= 1
                return 1

        await asyncio.gather(*(_worker() for _ in range(total)))
        return peak_active

    b_ms, b_mem, peak_low = _measure(lambda: asyncio.run(_run(2)))
    o_ms, o_mem, peak_bounded = _measure(lambda: asyncio.run(_run(10)))
    return BenchmarkResult(
        name="concurrency_limits",
        category="Async I/O",
        input_size=f"{total} tasks (limit=2 vs limit=10)",
        baseline_label=f"Semaphore(2) (peak={peak_low})",
        baseline_ms=b_ms,
        baseline_peak_kib=b_mem,
        optimized_label=f"Semaphore(10) (peak={peak_bounded})",
        optimized_ms=o_ms,
        optimized_peak_kib=o_mem,
        notes="Bounded Semaphores maximize throughput while protecting partner banking APIs from 429 overload.",
    )


def bench_file_formats_csv_json_parquet() -> BenchmarkResult:
    n = 40_000
    df = pl.DataFrame(
        {
            "tx_id": [f"TX{i:06d}" for i in range(n)],
            "ccy": ["USD" if i % 2 == 0 else "GBP" for i in range(n)],
            "amount": [float(i % 1000) + 0.25 for i in range(n)],
        }
    )
    with tempfile.TemporaryDirectory() as td:
        p_csv = Path(td) / "data.csv"
        p_json = Path(td) / "data.ndjson"
        p_pq = Path(td) / "data.parquet"
        df.write_csv(p_csv)
        df.write_ndjson(p_json)
        df.write_parquet(p_pq, compression="zstd")

        b_ms, b_mem, _ = _measure(lambda: pl.read_csv(p_csv))
        o_ms, o_mem, _ = _measure(lambda: pl.read_parquet(p_pq))
        sizes = f"CSV={p_csv.stat().st_size // 1024}KiB, NDJSON={p_json.stat().st_size // 1024}KiB, Parquet={p_pq.stat().st_size // 1024}KiB"

    return BenchmarkResult(
        name="file_formats_csv_json_parquet",
        category="Storage Formats",
        input_size=f"{n:,} rows ({sizes})",
        baseline_label="CSV read",
        baseline_ms=b_ms,
        baseline_peak_kib=b_mem,
        optimized_label="Parquet (ZSTD) read",
        optimized_ms=o_ms,
        optimized_peak_kib=o_mem,
        notes="Columnar Parquet is dramatically smaller on disk and skips text parsing on read.",
    )


def bench_compression_codecs() -> BenchmarkResult:
    n = 50_000
    table = pa.table(
        {
            "tx_id": [f"TX{i:07d}" for i in range(n)],
            "account": [f"ACC{i % 200:04d}" for i in range(n)],
            "amount": np.linspace(1.0, 5000.0, n),
        }
    )
    with tempfile.TemporaryDirectory() as td:
        p_gzip = Path(td) / "gzip.parquet"
        p_zstd = Path(td) / "zstd.parquet"
        p_snappy = Path(td) / "snappy.parquet"

        b_ms, b_mem, _ = _measure(lambda: pq.write_table(table, p_gzip, compression="gzip"))
        o_ms, o_mem, _ = _measure(lambda: pq.write_table(table, p_zstd, compression="zstd"))
        pq.write_table(table, p_snappy, compression="snappy")
        sizes = f"gzip={p_gzip.stat().st_size // 1024}KiB, zstd={p_zstd.stat().st_size // 1024}KiB, snappy={p_snappy.stat().st_size // 1024}KiB"

    return BenchmarkResult(
        name="compression_codecs",
        category="Storage Formats",
        input_size=f"{n:,} rows ({sizes})",
        baseline_label="Parquet GZIP write",
        baseline_ms=b_ms,
        baseline_peak_kib=b_mem,
        optimized_label="Parquet ZSTD write",
        optimized_ms=o_ms,
        optimized_peak_kib=o_mem,
        notes="ZSTD delivers GZIP-class compression ratios at near-Snappy write speed — ideal default for lakehouse storage.",
    )


def bench_chunked_vs_full_file() -> BenchmarkResult:
    n = 40_000
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["tx_id", "amount"])
    for i in range(n):
        w.writerow([f"TX{i}", f"{(i % 500) + 1}.50"])
    raw_csv = buf.getvalue()

    def _full_load() -> float:
        rows = list(csv.DictReader(io.StringIO(raw_csv)))
        return sum(float(r["amount"]) for r in rows)

    def _stream_rows() -> float:
        reader = csv.DictReader(io.StringIO(raw_csv))
        return sum(float(r["amount"]) for r in reader)

    b_ms, b_mem, _ = _measure(_full_load)
    o_ms, o_mem, _ = _measure(_stream_rows)
    return BenchmarkResult(
        name="chunked_vs_full_file",
        category="File I/O",
        input_size=f"{n:,} CSV rows",
        baseline_label="Full list(DictReader) materialization",
        baseline_ms=b_ms,
        baseline_peak_kib=b_mem,
        optimized_label="Streaming row-by-row generator",
        optimized_ms=o_ms,
        optimized_peak_kib=o_mem,
        notes="Streaming readers keep peak heap memory constant regardless of partner file size.",
    )


def bench_connection_pooling() -> BenchmarkResult:
    queries = 250
    with tempfile.TemporaryDirectory() as td:
        db = Path(td) / "pool.db"
        c0 = sqlite3.connect(db)
        c0.execute("CREATE TABLE kv (k INTEGER PRIMARY KEY, v TEXT)")
        c0.executemany("INSERT INTO kv VALUES (?, ?)", [(i, f"val-{i}") for i in range(500)])
        c0.commit()
        c0.close()

        def _reconnect_each() -> int:
            found = 0
            for i in range(queries):
                c = sqlite3.connect(db)
                if c.execute("SELECT v FROM kv WHERE k = ?", (i,)).fetchone():
                    found += 1
                c.close()
            return found

        pooled = sqlite3.connect(db)

        def _reuse_conn() -> int:
            found = 0
            for i in range(queries):
                if pooled.execute("SELECT v FROM kv WHERE k = ?", (i,)).fetchone():
                    found += 1
            return found

        b_ms, b_mem, _ = _measure(_reconnect_each)
        o_ms, o_mem, _ = _measure(_reuse_conn)
        pooled.close()

    return BenchmarkResult(
        name="connection_pooling",
        category="Database",
        input_size=f"{queries} point lookups",
        baseline_label="Open/close connection per query",
        baseline_ms=b_ms,
        baseline_peak_kib=b_mem,
        optimized_label="Reused pooled connection",
        optimized_ms=o_ms,
        optimized_peak_kib=o_mem,
        notes="Reusing pooled connections eliminates repeated handshake, auth, and cache cold-start overhead.",
    )


def bench_db_indexes() -> BenchmarkResult:
    n = 30_000
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE ledger (id INTEGER PRIMARY KEY, account_id TEXT, amount REAL)")
    con.executemany(
        "INSERT INTO ledger VALUES (?, ?, ?)",
        [(i, f"ACC{i % 5000:05d}", float(i % 1000)) for i in range(n)],
    )
    con.commit()

    def _query_batch() -> int:
        total = 0
        for i in range(200):
            rows = con.execute("SELECT amount FROM ledger WHERE account_id = ?", (f"ACC{i:05d}",)).fetchall()
            total += len(rows)
        return total

    b_ms, b_mem, _ = _measure(_query_batch)
    con.execute("CREATE INDEX idx_ledger_acct ON ledger(account_id)")
    o_ms, o_mem, _ = _measure(_query_batch)
    con.close()
    return BenchmarkResult(
        name="db_indexes",
        category="Database",
        input_size=f"{n:,} rows, 200 lookups",
        baseline_label="Full table scan (no index)",
        baseline_ms=b_ms,
        baseline_peak_kib=b_mem,
        optimized_label="B-Tree indexed lookup",
        optimized_ms=o_ms,
        optimized_peak_kib=o_mem,
        notes="B-Tree indexes convert O(N) full scans into O(log N) seeks.",
    )


def bench_api_caching() -> BenchmarkResult:
    calls = 400
    keys = [f"FX_{i % 10}" for i in range(calls)]

    def _compute(pair: str) -> float:
        acc = 0.0
        for j in range(150):
            acc += (hash(pair) % 100 + j) * 0.001
        return acc

    @functools.lru_cache(maxsize=64)
    def _cached(pair: str) -> float:
        return _compute(pair)

    b_ms, b_mem, _ = _measure(lambda: [_compute(k) for k in keys])
    o_ms, o_mem, _ = _measure(lambda: [_cached(k) for k in keys])
    return BenchmarkResult(
        name="api_caching",
        category="Backend API",
        input_size=f"{calls} calls over 10 hot keys",
        baseline_label="Uncached recomputation",
        baseline_ms=b_ms,
        baseline_peak_kib=b_mem,
        optimized_label="Bounded LRU cache",
        optimized_ms=o_ms,
        optimized_peak_kib=o_mem,
        notes="Bounded TTL/LRU caching collapses repeated reference-data lookups.",
    )


def bench_serialization_methods() -> BenchmarkResult:
    n = 15_000
    models = [_PaymentModel(tx_id=f"TX{i}", account_id=f"A{i % 50}", amount=123.45, currency="GBP") for i in range(n)]
    b_ms, b_mem, _ = _measure(lambda: [json.dumps(m.model_dump()) for m in models])
    o_ms, o_mem, _ = _measure(lambda: [m.model_dump_json() for m in models])
    return BenchmarkResult(
        name="serialization_methods",
        category="Serialization",
        input_size=f"{n:,} Pydantic models",
        baseline_label="model_dump() + json.dumps()",
        baseline_ms=b_ms,
        baseline_peak_kib=b_mem,
        optimized_label="Pydantic v2 Rust model_dump_json()",
        optimized_ms=o_ms,
        optimized_peak_kib=o_mem,
        notes="Direct Rust JSON serialization skips intermediate Python dict construction.",
    )


def bench_spark_join_partitioning_sim() -> BenchmarkResult:
    n = 60_000
    rng = np.random.default_rng(12)
    fact = pl.DataFrame({"ccy": rng.choice(["USD", "GBP", "EUR", "JPY"], size=n), "amt": rng.uniform(1, 500, size=n)})
    dim = pl.DataFrame({"ccy": ["USD", "GBP", "EUR", "JPY"], "fx": [1.0, 1.27, 1.09, 0.0065]})

    def _python_loop_lookup() -> list[float]:
        dim_rows = dim.to_dicts()
        out: list[float] = []
        for r in fact.to_dicts():
            for d in dim_rows:
                if d["ccy"] == r["ccy"]:
                    out.append(r["amt"] * d["fx"])
                    break
        return out

    def _broadcast_hash_join() -> pl.DataFrame:
        return fact.join(dim, on="ccy", how="left").with_columns((pl.col("amt") * pl.col("fx")).alias("usd"))

    b_ms, b_mem, _ = _measure(_python_loop_lookup)
    o_ms, o_mem, _ = _measure(_broadcast_hash_join)
    return BenchmarkResult(
        name="spark_join_partitioning_sim",
        category="Join Strategy",
        input_size=f"{n:,} fact x 4 dim rows",
        baseline_label="Nested-loop join simulation",
        baseline_ms=b_ms,
        baseline_peak_kib=b_mem,
        optimized_label="Vectorized broadcast hash join",
        optimized_ms=o_ms,
        optimized_peak_kib=o_mem,
        notes="Mirroring Spark F.broadcast(dim): small dimension hash joins avoid shuffle and O(N*M) scans.",
    )


def bench_memory_consumption() -> BenchmarkResult:
    n = 50_000
    b_ms, b_mem, _ = _measure(lambda: [_RegularRow(i, i % 100, 10.5, "USD") for i in range(n)])
    o_ms, o_mem, _ = _measure(lambda: [_SlottedRow(i, i % 100, 10.5, "USD") for i in range(n)])
    return BenchmarkResult(
        name="memory_consumption",
        category="Memory Efficiency",
        input_size=f"{n:,} domain objects",
        baseline_label="Standard @dataclass (__dict__)",
        baseline_ms=b_ms,
        baseline_peak_kib=b_mem,
        optimized_label="@dataclass(slots=True)",
        optimized_ms=o_ms,
        optimized_peak_kib=o_mem,
        notes="`slots=True` eliminates per-instance `__dict__`, cutting object memory significantly.",
    )


def bench_streaming_throughput() -> BenchmarkResult:
    n = 40_000
    events = [(i, float(i % 500)) for i in range(n)]

    def _single_event_commit() -> int:
        con = sqlite3.connect(":memory:")
        con.execute("CREATE TABLE ev (id INT, amt REAL)")
        for row in events[:4_000]:
            con.execute("INSERT INTO ev VALUES (?, ?)", row)
            con.commit()
        cnt = con.execute("SELECT COUNT(*) FROM ev").fetchone()[0]
        con.close()
        return cnt

    def _micro_batch_commit() -> int:
        con = sqlite3.connect(":memory:")
        con.execute("CREATE TABLE ev (id INT, amt REAL)")
        buf: deque[tuple[int, float]] = deque()
        for row in events[:4_000]:
            buf.append(row)
            if len(buf) >= 500:
                con.executemany("INSERT INTO ev VALUES (?, ?)", buf)
                con.commit()
                buf.clear()
        if buf:
            con.executemany("INSERT INTO ev VALUES (?, ?)", buf)
            con.commit()
        cnt = con.execute("SELECT COUNT(*) FROM ev").fetchone()[0]
        con.close()
        return cnt

    b_ms, b_mem, _ = _measure(_single_event_commit)
    o_ms, o_mem, _ = _measure(_micro_batch_commit)
    return BenchmarkResult(
        name="streaming_throughput",
        category="Streaming",
        input_size="4,000 events (per-event vs batch=500)",
        baseline_label="Per-event commit",
        baseline_ms=b_ms,
        baseline_peak_kib=b_mem,
        optimized_label="Micro-batch commit (500/batch)",
        optimized_ms=o_ms,
        optimized_peak_kib=o_mem,
        notes="Micro-batching amortizes transaction/fsync overhead across hundreds of stream events.",
    )


def bench_api_load_simulation() -> BenchmarkResult:
    n = 5_000
    payloads = [
        json.dumps({"tx_id": f"TX{i}", "account_id": f"ACC{i % 20}", "amount": 99.95, "currency": "USD"})
        for i in range(n)
    ]
    b_ms, b_mem, _ = _measure(lambda: [_PaymentModel.model_validate(json.loads(p)) for p in payloads])
    o_ms, o_mem, _ = _measure(lambda: [_PaymentModel.model_validate_json(p) for p in payloads])
    return BenchmarkResult(
        name="api_load_simulation",
        category="Backend API",
        input_size=f"{n:,} JSON request payloads",
        baseline_label="json.loads + model_validate",
        baseline_ms=b_ms,
        baseline_peak_kib=b_mem,
        optimized_label="Pydantic model_validate_json",
        optimized_ms=o_ms,
        optimized_peak_kib=o_mem,
        notes="Single-pass Rust JSON validation increases FastAPI request throughput under load.",
    )


def bench_frontend_pagination() -> BenchmarkResult:
    n = 40_000
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, label TEXT)")
    con.executemany("INSERT INTO items VALUES (?, ?)", [(i, f"item-{i}") for i in range(n)])
    con.commit()

    b_ms, b_mem, _ = _measure(lambda: con.execute("SELECT id, label FROM items ORDER BY id LIMIT 50 OFFSET 35000").fetchall())
    o_ms, o_mem, _ = _measure(lambda: con.execute("SELECT id, label FROM items WHERE id > 35000 ORDER BY id LIMIT 50").fetchall())
    con.close()
    return BenchmarkResult(
        name="frontend_pagination",
        category="Frontend / API",
        input_size=f"{n:,} rows (page at offset 35,000)",
        baseline_label="OFFSET 35000 LIMIT 50",
        baseline_ms=b_ms,
        baseline_peak_kib=b_mem,
        optimized_label="Keyset cursor WHERE id > 35000 LIMIT 50",
        optimized_ms=o_ms,
        optimized_peak_kib=o_mem,
        notes="Keyset cursor pagination stays O(log N) on deep pages instead of discarding OFFSET rows.",
    )


def bench_dq_validation_overhead() -> BenchmarkResult:
    n = 60_000
    df = pl.DataFrame(
        {
            "tx_id": [f"TX{i}" for i in range(n)],
            "amount": [float((i % 1000) + 1) for i in range(n)],
            "ccy": ["USD" if i % 2 == 0 else "GBP" for i in range(n)],
        }
    )
    rows = df.to_dicts()
    allowed = {"USD", "GBP", "EUR"}

    def _python_dq() -> int:
        return sum(1 for r in rows if r["amount"] > 0 and r["ccy"] in allowed and r["tx_id"])

    def _polars_dq() -> int:
        return df.filter((pl.col("amount") > 0) & pl.col("ccy").is_in(["USD", "GBP", "EUR"]) & pl.col("tx_id").is_not_null()).height

    b_ms, b_mem, _ = _measure(_python_dq)
    o_ms, o_mem, _ = _measure(_polars_dq)
    return BenchmarkResult(
        name="dq_validation_overhead",
        category="Data Quality",
        input_size=f"{n:,} records",
        baseline_label="Row-by-row Python DQ loop",
        baseline_ms=b_ms,
        baseline_peak_kib=b_mem,
        optimized_label="Vectorized Polars DQ filter",
        optimized_ms=o_ms,
        optimized_peak_kib=o_mem,
        notes="Vectorized DQ gates validate tens of thousands of rows in milliseconds.",
    )


def bench_cprofile_tracemalloc_overhead() -> BenchmarkResult:
    n = 40_000

    def _work() -> int:
        return sum((i * 3) % 17 for i in range(n))

    def _with_cprofile() -> int:
        pr = cProfile.Profile()
        pr.enable()
        out = _work()
        pr.disable()
        return out

    b_ms, b_mem, _ = _measure(_with_cprofile)
    o_ms, o_mem, _ = _measure(_work)
    return BenchmarkResult(
        name="cprofile_tracemalloc_overhead",
        category="Profiling",
        input_size=f"{n:,} iterations",
        baseline_label="With cProfile active",
        baseline_ms=b_ms,
        baseline_peak_kib=b_mem,
        optimized_label="Uninstrumented execution",
        optimized_ms=o_ms,
        optimized_peak_kib=o_mem,
        notes="Deterministic profilers add overhead; use sampling profilers (py-spy) in production.",
    )


def bench_end_to_end_pipeline_latency() -> BenchmarkResult:
    n = 50_000
    rng = np.random.default_rng(2026)
    with tempfile.TemporaryDirectory() as td:
        bronze = Path(td) / "bronze.csv"
        gold_pd = Path(td) / "gold_pd.parquet"
        gold_pl = Path(td) / "gold_pl.parquet"

        pl.DataFrame(
            {
                "account_id": [f"ACC{i % 250:04d}" for i in range(n)],
                "ccy": rng.choice(["USD", "GBP", "EUR"], size=n),
                "amount": rng.uniform(1.0, 5000.0, size=n),
            }
        ).write_csv(bronze)

        def _pandas_e2e() -> int:
            d = pd.read_csv(bronze)
            d = d[d["amount"] > 10.0]
            g = d.groupby(["account_id", "ccy"], as_index=False)["amount"].sum()
            g.to_parquet(gold_pd, index=False)
            return len(g)

        def _polars_duckdb_e2e() -> int:
            lf = pl.scan_csv(bronze).filter(pl.col("amount") > 10.0)
            g = lf.group_by(["account_id", "ccy"]).agg(pl.col("amount").sum().alias("total")).collect()
            g.write_parquet(gold_pl, compression="zstd")
            return g.height

        b_ms, b_mem, _ = _measure(_pandas_e2e)
        o_ms, o_mem, _ = _measure(_polars_duckdb_e2e)

    return BenchmarkResult(
        name="end_to_end_pipeline_latency",
        category="End-to-End ETL",
        input_size=f"{n:,} CSV -> Silver -> Gold Parquet",
        baseline_label="Pandas E2E medallion",
        baseline_ms=b_ms,
        baseline_peak_kib=b_mem,
        optimized_label="Polars Lazy E2E medallion",
        optimized_ms=o_ms,
        optimized_peak_kib=o_mem,
        notes="Lazy CSV scan + multithreaded aggregation + ZSTD Parquet lowers batch cutover latency.",
    )


def bench_decimal_vs_float_ledger_math() -> BenchmarkResult:
    n = 50_000
    b_ms, b_mem, dec_sum = _measure(lambda: sum((Decimal("0.10") for _ in range(n)), Decimal("0.00")))
    o_ms, o_mem, flt_sum = _measure(lambda: sum(0.10 for _ in range(n)))
    drift = abs(float(dec_sum) - flt_sum)  # type: ignore[arg-type]
    return BenchmarkResult(
        name="decimal_vs_float_ledger_math",
        category="Banking Precision",
        input_size=f"{n:,} ledger postings of 0.10",
        baseline_label="Exact Decimal (0.00 drift)",
        baseline_ms=b_ms,
        baseline_peak_kib=b_mem,
        optimized_label=f"Binary float (drift={drift:.2e})",
        optimized_ms=o_ms,
        optimized_peak_kib=o_mem,
        notes="Float is faster but accumulates binary representation drift; always use Decimal or integer minor units for ledgers.",
    )


ALL_BENCHMARKS = [
    bench_lists_vs_generators,
    bench_loops_vs_vectorization,
    bench_pandas_vs_polars,
    bench_pandas_vs_duckdb,
    bench_duckdb_vs_pyspark_scaling_note,
    bench_sequential_vs_threaded,
    bench_threading_vs_multiprocessing,
    bench_asyncio_vs_sync_http,
    bench_concurrency_limits,
    bench_file_formats_csv_json_parquet,
    bench_compression_codecs,
    bench_chunked_vs_full_file,
    bench_connection_pooling,
    bench_db_indexes,
    bench_api_caching,
    bench_serialization_methods,
    bench_spark_join_partitioning_sim,
    bench_memory_consumption,
    bench_streaming_throughput,
    bench_api_load_simulation,
    bench_frontend_pagination,
    bench_dq_validation_overhead,
    bench_cprofile_tracemalloc_overhead,
    bench_end_to_end_pipeline_latency,
    bench_decimal_vs_float_ledger_math,
]
