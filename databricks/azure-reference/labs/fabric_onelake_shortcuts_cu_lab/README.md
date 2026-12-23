# Microsoft Fabric OneLake Shortcuts, Direct Lake Guardrails & CU Smoothing Lab

Runnable, zero-dependency Python lab validating three high-impact Microsoft Fabric production failure modes:

1. **OneLake Shortcut Binding & Hop Hygiene** — enforces `abfss://` URI structure, **Trusted Workspace Access** (eliminating static SAS tokens/account keys), and `hops <= 2` so chained shortcuts do not hit metadata lease expirations or latency amplification.
2. **Direct Lake Guardrails vs. DirectQuery Fallback** — checks active `_delta_log` file counts, row-group counts, and total rows against Fabric F-SKU limits (`F16`, `F64`, etc.), flags SQL view / uncompacted small-file fallback triggers, and demonstrates `DirectLakeOnly` behavior.
3. **24-Hour Capacity Unit (CU) Smoothing & Throttling Debt** — models Fabric's 86,400-second background smoothing window and classifies carryforward capacity debt into `NORMAL`, `INTERACTIVE_DELAY` (`>= 10 min`), `INTERACTIVE_REJECTION` (`>= 60 min`), and `BACKGROUND_REJECTION` (`>= 1440 min`).

## Architecture Whiteboards

- [Microsoft Fabric Unified Architecture & OneLake](../../../../assets/whiteboards/fabric_onelake_architecture.webp)
- [Microsoft Fabric OneLake Shortcuts & Direct Lake Mode](../../../../assets/whiteboards/fabric_onelake_direct_lake_architecture.webp)
- [Microsoft Fabric CU Smoothing & Throttling Architecture](../../../../assets/whiteboards/fabric_onelake_cu_smoothing_architecture.webp)

## Files

- `verify_fabric_onelake.py` — stdlib-only validator and deterministic simulation suite (`validate_shortcut_binding`, `evaluate_direct_lake_guardrails`, `evaluate_cu_smoothing_debt`).

## Run Locally

```bash
python3 databricks/azure-reference/labs/fabric_onelake_shortcuts_cu_lab/verify_fabric_onelake.py
```
