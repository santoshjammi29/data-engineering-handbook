"""Runnable Table-Formats Lab: Optimistic Concurrency, Snapshots & Compaction Check.

Run: python3 data-system-design/labs/iceberg_vs_delta_acid_lab.py
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Commit:
    version: int
    files: tuple[str, ...]
    writer: str


class TransactionLog:
    """Minimal optimistic-concurrency lakehouse log supporting time travel."""

    def __init__(self) -> None:
        self._commits: list[Commit] = [Commit(0, (), "init")]

    @property
    def version(self) -> int:
        return self._commits[-1].version

    def read_snapshot(self, version: int | None = None) -> tuple[str, ...]:
        v = self.version if version is None else version
        return self._commits[v].files

    def append(self, base_version: int, new_files: tuple[str, ...], writer: str) -> Commit:
        if base_version != self.version:
            raise RuntimeError(
                f"ConcurrentModificationException: base={base_version}, head={self.version}"
            )
        merged = self._commits[-1].files + new_files
        commit = Commit(self.version + 1, merged, writer)
        self._commits.append(commit)
        return commit

    def needs_compaction(self, target_files: int = 10) -> bool:
        return len(self.read_snapshot()) > target_files


def main() -> None:
    log = TransactionLog()
    c1 = log.append(0, ("part-000.parquet", "part-001.parquet"), "ingest_a")
    assert c1.version == 1

    try:
        log.append(0, ("part-002.parquet",), "stale_writer")
        raise AssertionError("Stale writer should have raised ConcurrentModificationException")
    except RuntimeError:
        pass

    assert log.read_snapshot(0) == ()
    assert len(log.read_snapshot(1)) == 2

    for i in range(10):
        log.append(log.version, (f"small-{i}.parquet",), "microbatch")
    assert log.needs_compaction(target_files=10) is True
    print("PASS: iceberg_vs_delta_acid_lab verified (OCC conflict caught, time travel & compaction OK).")


if __name__ == "__main__":
    main()
