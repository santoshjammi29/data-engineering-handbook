"""Verification tests for AI, RAG, Vector DB Cost Math, and MLOps Drift reference engine."""
from __future__ import annotations

import sys
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from rag_mlops_reference_engine import (  # noqa: E402
    CheckpointStore,
    compute_psi,
    estimate_vector_db_footprint,
    reciprocal_rank_fusion,
    run_agent_graph,
)


def main() -> None:
    # 1. RRF rewards documents appearing high in both BM25 and Dense lists
    fused = reciprocal_rank_fusion(
        [
            ["doc_a", "doc_b", "doc_c"],
            ["doc_d", "doc_a", "doc_b"],
        ],
        k=60,
    )
    assert fused[0][0] == "doc_a"
    assert round(fused[0][1], 6) == round((1 / 61) + (1 / 62), 6)

    # 2. Vector DB cost math & quantization ratios (10M x 1536d)
    fp32 = estimate_vector_db_footprint(10_000_000, 1536, "fp32", "pgvector")
    int8 = estimate_vector_db_footprint(10_000_000, 1536, "int8", "qdrant")
    binary = estimate_vector_db_footprint(10_000_000, 1536, "binary", "qdrant")

    assert float(fp32["hnsw_ram_gib"]) > 80.0
    assert abs(float(fp32["hnsw_ram_gib"]) / float(int8["hnsw_ram_gib"]) - 4.0) < 0.05
    assert abs(float(fp32["hnsw_ram_gib"]) / float(binary["hnsw_ram_gib"]) - 32.0) < 0.1
    assert float(int8["est_monthly_usd"]) < float(fp32["est_monthly_usd"])

    # 3. PSI drift detection thresholds
    stable = compute_psi([500, 300, 200], [505, 295, 200])
    assert stable["status"] == "STABLE"
    assert float(stable["psi"]) < 0.10

    drifted = compute_psi([500, 300, 200], [100, 200, 700])
    assert drifted["status"] == "SIGNIFICANT_DRIFT"
    assert float(drifted["psi"]) >= 0.20

    for bad_exp, bad_act in (
        ([-1, 50, 50], [30, 30, 40]),
        ([50, 50], [50, float("nan")]),
        ([50, float("inf")], [50, 50]),
    ):
        try:
            compute_psi(bad_exp, bad_act)
            raise AssertionError("Expected ValueError for negative/non-finite PSI counts")
        except ValueError:
            pass

    # 4. Stateful LangGraph cycle + HITL checkpoint interrupt & resume
    store = CheckpointStore()
    paused = run_agent_graph(
        store,
        thread_id="tx-42",
        task="drop_legacy_stage_table",
        requires_approval=True,
        critic_passes_on_attempt=2,
    )
    assert paused.step == "HITL_WAIT"
    assert paused.completed is False
    assert paused.attempts == 2

    # Human approves via checkpoint state update, then resumes
    snap = store.load("tx-42")
    assert snap is not None
    snap.approved = True
    store.save(snap)

    resumed = run_agent_graph(store, thread_id="tx-42", task="drop_legacy_stage_table")
    assert resumed.completed is True
    assert resumed.step == "END"
    assert resumed.attempts == 2
    assert "final:verified" in resumed.artifacts

    print("PASS: verify_ai_rag_mlops passed all RRF, VectorDB cost, PSI drift, and HITL graph checks.")


if __name__ == "__main__":
    main()
