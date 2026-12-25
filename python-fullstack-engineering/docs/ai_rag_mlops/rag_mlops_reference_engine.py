"""Pure-stdlib Reference Engine for Production AI, RAG, Vector DB Cost Math & MLOps Drift.

Implements:
1. Reciprocal Rank Fusion (RRF) for hybrid BM25 + dense retrieval.
2. Vector DB RAM & monthly infra cost estimator (pgvector vs Chroma vs Qdrant).
3. Population Stability Index (PSI) drift detector.
4. Deterministic StateGraph checkpointer with bounded retries and HITL interrupt/resume.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field


def reciprocal_rank_fusion(
    ranked_lists: list[list[str]],
    weights: list[float] | None = None,
    k: int = 60,
) -> list[tuple[str, float]]:
    """Fuse multiple 1-indexed ranked document ID lists using RRF."""
    if not ranked_lists:
        return []
    if weights is None:
        weights = [1.0] * len(ranked_lists)
    if len(weights) != len(ranked_lists):
        raise ValueError("weights length must match ranked_lists length")
    if k < 0:
        raise ValueError("k must be non-negative")

    scores: dict[str, float] = {}
    for idx, doc_ids in enumerate(ranked_lists):
        weight = weights[idx]
        for rank_idx, doc_id in enumerate(doc_ids, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + weight / (k + rank_idx)

    return sorted(scores.items(), key=lambda item: (-item[1], item[0]))


QUANTIZATION_BYTES_PER_DIM: dict[str, float] = {
    "fp32": 4.0,
    "fp16": 2.0,
    "int8": 1.0,
    "binary": 0.125,
}

ENGINE_USD_PER_GIB_MONTH: dict[str, float] = {
    "pgvector": 11.5,  # Managed Postgres memory-optimized RDS tier proxy
    "chroma": 4.5,     # Self-hosted container node RAM proxy
    "qdrant": 5.2,     # Managed/cluster memory + NVMe rescore proxy
}


def estimate_vector_db_footprint(
    num_vectors: int,
    dimensions: int,
    quantization: str = "fp32",
    engine: str = "pgvector",
    hnsw_overhead_multiplier: float = 1.5,
) -> dict[str, float | str]:
    """Estimate raw vector bytes, HNSW RAM (GiB), and approximate monthly RAM cost."""
    if num_vectors <= 0 or dimensions <= 0:
        raise ValueError("num_vectors and dimensions must be positive")
    if quantization not in QUANTIZATION_BYTES_PER_DIM:
        raise ValueError(f"Unsupported quantization: {quantization}")
    if engine not in ENGINE_USD_PER_GIB_MONTH:
        raise ValueError(f"Unsupported engine: {engine}")

    bytes_per_dim = QUANTIZATION_BYTES_PER_DIM[quantization]
    raw_bytes = num_vectors * dimensions * bytes_per_dim
    hnsw_bytes = raw_bytes * hnsw_overhead_multiplier
    gib = 1024.0**3
    raw_gib = raw_bytes / gib
    hnsw_ram_gib = hnsw_bytes / gib
    est_monthly_usd = hnsw_ram_gib * ENGINE_USD_PER_GIB_MONTH[engine]

    return {
        "engine": engine,
        "quantization": quantization,
        "raw_gib": round(raw_gib, 3),
        "hnsw_ram_gib": round(hnsw_ram_gib, 3),
        "est_monthly_usd": round(est_monthly_usd, 2),
    }


def compute_psi(
    expected_counts: list[int | float],
    actual_counts: list[int | float],
    epsilon: float = 1e-6,
) -> dict[str, float | str]:
    """Compute Population Stability Index (PSI) and classify drift severity."""
    if len(expected_counts) != len(actual_counts) or not expected_counts:
        raise ValueError("expected_counts and actual_counts must be non-empty and equal length")

    for count in [*expected_counts, *actual_counts]:
        val = float(count)
        if not math.isfinite(val) or val < 0:
            raise ValueError("All bin counts must be finite and non-negative")

    exp_total = float(sum(expected_counts))
    act_total = float(sum(actual_counts))
    if exp_total <= 0 or act_total <= 0:
        raise ValueError("Distribution totals must be positive")

    psi = 0.0
    for idx, exp_c in enumerate(expected_counts):
        act_c = actual_counts[idx]
        exp_pct = max(float(exp_c) / exp_total, epsilon)
        act_pct = max(float(act_c) / act_total, epsilon)
        psi += (act_pct - exp_pct) * math.log(act_pct / exp_pct)

    if psi < 0.10:
        status = "STABLE"
    elif psi < 0.20:
        status = "MODERATE_DRIFT"
    else:
        status = "SIGNIFICANT_DRIFT"

    return {"psi": round(psi, 4), "status": status}


@dataclass
class GraphState:
    thread_id: str
    task: str
    step: str = "START"
    attempts: int = 0
    max_attempts: int = 3
    requires_approval: bool = False
    approved: bool = False
    artifacts: list[str] = field(default_factory=list)
    completed: bool = False


class CheckpointStore:
    """In-memory superstep checkpointer simulating PostgresSaver thread snapshots."""

    def __init__(self) -> None:
        self._snapshots: dict[str, GraphState] = {}

    def save(self, state: GraphState) -> None:
        self._snapshots[state.thread_id] = GraphState(
            thread_id=state.thread_id,
            task=state.task,
            step=state.step,
            attempts=state.attempts,
            max_attempts=state.max_attempts,
            requires_approval=state.requires_approval,
            approved=state.approved,
            artifacts=list(state.artifacts),
            completed=state.completed,
        )

    def load(self, thread_id: str) -> GraphState | None:
        snap = self._snapshots.get(thread_id)
        if snap is None:
            return None
        return GraphState(
            thread_id=snap.thread_id,
            task=snap.task,
            step=snap.step,
            attempts=snap.attempts,
            max_attempts=snap.max_attempts,
            requires_approval=snap.requires_approval,
            approved=snap.approved,
            artifacts=list(snap.artifacts),
            completed=snap.completed,
        )


def run_agent_graph(
    store: CheckpointStore,
    thread_id: str,
    task: str,
    requires_approval: bool = False,
    critic_passes_on_attempt: int = 2,
) -> GraphState:
    """Execute planner -> executor -> critic loop with HITL interrupt_before pause."""
    existing = store.load(thread_id)
    if existing is None:
        state = GraphState(
            thread_id=thread_id,
            task=task,
            step="PLAN",
            requires_approval=requires_approval,
        )
        store.save(state)
    else:
        state = existing

    while not state.completed:
        if state.step == "PLAN":
            state.artifacts.append(f"plan:{state.task}")
            state.step = "EXECUTE"
            store.save(state)
        elif state.step == "EXECUTE":
            state.attempts += 1
            state.artifacts.append(f"exec:attempt_{state.attempts}")
            state.step = "CRITIC"
            store.save(state)
        elif state.step == "CRITIC":
            if state.attempts >= critic_passes_on_attempt:
                state.step = "HITL_WAIT" if state.requires_approval and not state.approved else "FINALIZE"
                store.save(state)
                if state.step == "HITL_WAIT":
                    return state
            elif state.attempts >= state.max_attempts:
                raise RuntimeError(f"Recursion limit reached after {state.attempts} attempts")
            else:
                state.step = "EXECUTE"
                store.save(state)
        elif state.step == "HITL_WAIT":
            if not state.approved:
                return state
            state.step = "FINALIZE"
            store.save(state)
        elif state.step == "FINALIZE":
            state.artifacts.append("final:verified")
            state.step = "END"
            state.completed = True
            store.save(state)
        else:
            raise ValueError(f"Unknown graph step: {state.step}")

    return state
