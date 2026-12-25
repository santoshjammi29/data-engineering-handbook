# 01 — LangChain Runnables, LangGraph StateGraph & Deep Agents

> **Core Distinction:** Use linear chains (`LCEL` runnables) for stateless single-pass transformations; use **LangGraph `StateGraph`** whenever an application needs cycles, durable checkpoints, tool retry loops, or Human-in-the-Loop (`HITL`) pauses.

## 1. LangChain Runnables vs. LangGraph `StateGraph`

| Dimension | LangChain LCEL (`prompt \| llm \| parser`) | LangGraph `StateGraph` |
| :--- | :--- | :--- |
| **Control Flow** | Directed Acyclic Graph (DAG) only | Directed Cyclic Graph (reflection, retries, critique loops) |
| **State Persistence** | Ephemeral per-call memory | Durable thread-scoped checkpoints (`MemorySaver` / PostgresSaver) |
| **Human-in-the-Loop** | Awkward custom callbacks | Native `interrupt_before` / `interrupt_after` + state resume |
| **Failure Recovery** | Re-run entire chain from start | Replay or resume from last committed superstep checkpoint |
| **Multi-Agent Pattern** | Sequential tool-calling wrapper | Supervisor, hierarchical subgraphs, or handoff state machines |

## 2. Stateful Graph Mechanics & Reducers

In LangGraph, state is a typed schema (`TypedDict` or Pydantic `BaseModel`) passed between nodes. Each node returns a **partial state update**, and **reducer functions** (e.g., `operator.add` or `add_messages`) define how parallel or iterative updates merge instead of overwriting history.

```mermaid
flowchart TD
    START(["Start (thread_id)"]) --> PLAN["Planner Node"]
    PLAN --> EXEC["Executor Node (Tool Calls)"]
    EXEC --> CRITIC{"Critic Node (Quality Gate)"}
    CRITIC -->|"Retry (Attempts Below Max)"| EXEC
    CRITIC -->|"Needs Approval (High Risk)"| HITL["interrupt_before: Human Review"]
    HITL -->|"Approved (Resume Checkpoint)"| FINAL["Synthesize Final Output"]
    CRITIC -->|"Passed (Verified)"| FINAL
    FINAL --> END(["End"])
```

### Key Implementation Pattern (Conceptual Python)

```python
from typing import Annotated, TypedDict
import operator

class AgentState(TypedDict):
    task: str
    plan: list[str]
    messages: Annotated[list[str], operator.add]
    attempts: int
    approved: bool
```

1. **Superstep Checkpointing:** After every node finishes, the checkpointer serializes `(thread_id, checkpoint_id, channel_values, next_nodes)` to PostgreSQL (`langgraph-checkpoint-postgres`).
2. **Idempotent Nodes:** Because a worker crash after a tool call replays the last incomplete superstep, side-effecting nodes (DB writes, API mutations) must attach an idempotency key derived from `(thread_id, step_id)`.
3. **Bounded Cycles:** Always track `attempts` in state and enforce a hard `recursion_limit` (for example `max_attempts = 3`) in conditional edge routing so adversarial inputs cannot cause infinite token burn.

## 3. Human-in-the-Loop (`interrupt_before`)

For destructive or regulated actions (SQL `DELETE`, production schema DDL, external payouts):
1. Compile the graph with `interrupt_before=["execute_sensitive_action"]` and a persistent checkpointer.
2. Execution halts cleanly before the sensitive node, persisting exact state to Postgres and freeing worker memory.
3. A human reviewer inspects the proposed action in a UI, optionally patches state via `update_state(config, {"approved": True})`, and resumes with `graph.invoke(None, config)` using the same `thread_id`.

## 4. Deep Agents (Planner–Executor–Critic Subgraphs)

"Deep Agents" move beyond single-turn ReAct loops (`thought -> action -> observation`) for long-horizon research, code migration, or root-cause investigation:

```mermaid
flowchart LR
    SUP["Supervisor Agent"] -->|"Delegate Subtask"| P["Planner Subgraph (Decompose DAG)"]
    P -->|"Task Queue"| E["Executor Subgraph (Isolated Sandbox + Tools)"]
    E -->|"Artifacts & Logs"| C["Critic Subgraph (Verify Against Acceptance Criteria)"]
    C -->|"Gap Found"| P
    C -->|"All Criteria Met"| SUP
```

### Why Deep Agents Fail Without Guardrails (and How to Harden Them)

| Failure Mode | Symptom | Production Mitigation |
| :--- | :--- | :--- |
| **Context Window Bloat** | Subagent tool outputs fill 128k context, degrading reasoning | Store raw artifacts (logs, SQL results) in external scratchpad/DB; pass concise summaries + pointer IDs in state |
| **Subagent Drift** | Planner invents out-of-scope subtasks | Enforce structured JSON output (`Pydantic` schema) with explicit `max_subtasks` and allowed tool allowlists per role |
| **Silent Partial Failure** | Executor claims success without running verification | Separate **Executor** (writes code/SQL) from **Critic** (runs deterministic tests/assertions) in distinct nodes |
| **Unbounded Latency & Cost** | Nested loops trigger 50+ LLM calls per request | Enforce per-thread token budget and wall-clock timeout in state; short-circuit to graceful escalation |

## 5. Reference Implementation

See [`rag_mlops_reference_engine.py`](rag_mlops_reference_engine.py) (`CheckpointStore` + `AgentStateMachine`) for a deterministic pure-stdlib implementation demonstrating superstep checkpointing, bounded reflection retries, and `interrupt_before` HITL pause/resume.
