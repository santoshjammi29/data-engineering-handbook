"""Level 03, Module 03: Concurrency — Asyncio, Threads, Processes & Backpressure.

Demonstrates asyncio TaskGroup, timeouts/cancellation, Semaphore bounded
concurrency, bounded Queue producer-consumer backpressure, ThreadPoolExecutor,
and ProcessPoolExecutor on synthetic banking workloads.
"""

from __future__ import annotations

import asyncio
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from decimal import Decimal


def example_asyncio_taskgroup_fanout() -> dict[str, object]:
    """Fetch synthetic account balances concurrently using Python 3.11+ TaskGroup."""

    async def fetch_balance(account_id: str, balance: Decimal) -> tuple[str, Decimal]:
        await asyncio.sleep(0.001)
        return account_id, balance

    async def run() -> dict[str, str]:
        accounts = [
            ("ACC-SYN-01", Decimal("120.00")),
            ("ACC-SYN-02", Decimal("380.00")),
            ("ACC-SYN-03", Decimal("500.00")),
        ]
        tasks: list[asyncio.Task[tuple[str, Decimal]]] = []
        async with asyncio.TaskGroup() as tg:
            for acc, bal in accounts:
                tasks.append(tg.create_task(fetch_balance(acc, bal)))
        return {t.result()[0]: str(t.result()[1]) for t in tasks}

    result = asyncio.run(run())
    assert len(result) == 3 and result["ACC-SYN-03"] == "500.00"
    return result


def example_asyncio_timeout_and_cancellation() -> dict[str, bool]:
    """Cancel a slow upstream clearing call cleanly using asyncio.timeout."""

    async def slow_clearing_call() -> str:
        await asyncio.sleep(5.0)
        return "SETTLED"

    async def run() -> bool:
        timed_out = False
        try:
            async with asyncio.timeout(0.01):
                await slow_clearing_call()
        except TimeoutError:
            timed_out = True
        return timed_out

    timed_out = asyncio.run(run())
    assert timed_out is True
    return {"timed_out_cleanly": timed_out}


def example_asyncio_semaphore_bounded_concurrency() -> dict[str, int]:
    """Limit concurrent in-flight API requests to at most 2 via asyncio.Semaphore."""

    async def run() -> dict[str, int]:
        sem = asyncio.Semaphore(2)
        in_flight = 0
        peak_in_flight = 0

        async def call_rail(txn_id: str) -> str:
            nonlocal in_flight, peak_in_flight
            async with sem:
                in_flight += 1
                peak_in_flight = max(peak_in_flight, in_flight)
                await asyncio.sleep(0.002)
                in_flight -= 1
                return txn_id

        results = await asyncio.gather(*(call_rail(f"TXN-{i}") for i in range(6)))
        return {"completed": len(results), "peak_in_flight": peak_in_flight}

    stats = asyncio.run(run())
    assert stats["completed"] == 6 and stats["peak_in_flight"] <= 2
    return stats


def example_asyncio_queue_backpressure() -> dict[str, object]:
    """Coordinate producer and consumer with a bounded asyncio.Queue(maxsize=2)."""

    async def run() -> dict[str, object]:
        queue: asyncio.Queue[Decimal | None] = asyncio.Queue(maxsize=2)
        consumed_total = Decimal("0.00")
        max_qsize_seen = 0

        async def producer() -> None:
            nonlocal max_qsize_seen
            for amt in [Decimal("10.00"), Decimal("20.00"), Decimal("30.00"), Decimal("40.00")]:
                await queue.put(amt)
                max_qsize_seen = max(max_qsize_seen, queue.qsize())
            await queue.put(None)  # Poison-pill sentinel

        async def consumer() -> None:
            nonlocal consumed_total
            while True:
                item = await queue.get()
                if item is None:
                    queue.task_done()
                    break
                await asyncio.sleep(0.001)
                consumed_total += item
                queue.task_done()

        await asyncio.gather(producer(), consumer())
        return {"consumed_total": str(consumed_total), "max_qsize_seen": max_qsize_seen}

    res = asyncio.run(run())
    assert res["consumed_total"] == "100.00" and int(str(res["max_qsize_seen"])) <= 2
    return res


def example_threadpool_blocking_io() -> dict[str, object]:
    """Execute blocking synthetic verification tasks concurrently in a ThreadPoolExecutor."""

    def verify_account(account_id: str) -> tuple[str, bool]:
        return account_id, account_id.startswith("ACC-SYN-")

    accounts = ["ACC-SYN-01", "ACC-SYN-02", "ACC-SYN-03", "ACC-SYN-04"]
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = dict(pool.map(verify_account, accounts))

    assert all(results.values()) and len(results) == 4
    return {"verified_count": len(results), "all_valid": all(results.values())}


def example_processpool_cpu_chunks() -> dict[str, int]:
    """Sum integer minor-unit ledger chunks across worker processes (GIL-free)."""
    # Using built-in `sum` guarantees picklability under spawn on macOS/Windows/Linux.
    chunks = [
        [100, 200, 300],
        [400, 500, 600],
        [700, 800, 900],
    ]
    with ProcessPoolExecutor(max_workers=2) as pool:
        chunk_totals = list(pool.map(sum, chunks))

    grand_total_cents = sum(chunk_totals)
    assert chunk_totals == [600, 1500, 2400]
    assert grand_total_cents == 4500
    return {"chunk_totals": len(chunk_totals), "grand_total_cents": grand_total_cents}


def main() -> None:
    """Execute all module examples and print deterministic summaries."""
    examples = [
        example_asyncio_taskgroup_fanout,
        example_asyncio_timeout_and_cancellation,
        example_asyncio_semaphore_bounded_concurrency,
        example_asyncio_queue_backpressure,
        example_threadpool_blocking_io,
        example_processpool_cpu_chunks,
    ]
    for fn in examples:
        print(f"[{fn.__name__}] -> {fn()}")


if __name__ == "__main__":
    main()
