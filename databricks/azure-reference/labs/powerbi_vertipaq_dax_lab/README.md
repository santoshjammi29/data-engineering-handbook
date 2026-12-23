# Power BI VertiPaq Compression, DAX Grain & Query Folding Lab

Runnable, stdlib + `sqlite3` lab verifying three core Power BI semantic model & DAX engineering mechanics:

1. **VertiPaq Columnar Compression Footprint** — models **Dictionary + Bit-Packing + Run-Length Encoding (RLE)** memory usage, demonstrating why dropping high-cardinality `TransactionGUID` strings and splitting raw `DateTime` columns into integer `DateKey` + `TimeMinuteKey` slashes model RAM.
2. **DAX Grain Preservation, `DIVIDE()` Safety & Virtual `TREATAS` Relationships** — executes an in-memory `sqlite3` simulation proving:
   - Naive header-to-line joins inflate order fees (`40` vs exact order grain `20`),
   - Order-grain aggregation (`SUMX(VALUES(OrderID), CALCULATE(MAX(Fee)))` equivalent) restores exact `20`,
   - `DIVIDE(num, den, 0)` avoids divide-by-zero errors on empty denominators,
   - Virtual `TREATAS` month/currency budget lookup prevents bi-directional many-to-many filter ambiguity.
3. **Incremental Refresh Query Folding Order** — asserts every `RangeStart` / `RangeEnd` partition filter appears *before* any non-foldable Power Query M transformation so incremental refresh never degrades into a full-table scan.

## Architecture Whiteboards

- [Power BI DAX Engine Mechanics & Context Transition](../../../../assets/whiteboards/powerbi_dax_engine_context.webp)
- [Power BI Direct Lake Mode & VertiPaq Semantic Engine](../../../../assets/whiteboards/powerbi_direct_lake_vertipaq.webp)
- [Power BI Direct Lake & VertiPaq Architecture Deep Dive](../../../../assets/whiteboards/powerbi_direct_lake_vertipaq_architecture.webp)

## Files

- `verify_vertipaq_dax.py` — runnable verifier (`estimate_vertipaq_column_bytes`, `verify_dax_grain_and_treatas`, `check_query_folding_order`).

## Run Locally

```bash
python3 databricks/azure-reference/labs/powerbi_vertipaq_dax_lab/verify_vertipaq_dax.py
```
