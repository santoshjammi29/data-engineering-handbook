# Power BI VertiPaq, DAX Context & Microsoft Fabric CU Deep Dive

Production tuning reference uniting Power BI semantic model internals with Microsoft Fabric OneLake and F-SKU Capacity Unit (CU) FinOps controls.

## 1. VertiPaq Memory & Compression
- **Columnar encoding**: Dictionary encoding + Bit-Packing + Run-Length Encoding (RLE).
- **Highest RAM offenders**: high-cardinality string GUIDs, split DateTime columns, unused imported columns.
- **Optimization rules**:
  - Replace string surrogate keys with integers (`int64`).
  - Disable Auto Date/Time and bind a single conformed `DimDate` table.
  - Keep star-schema relationships single-direction (`*` → `1`); avoid bi-directional joins.

## 2. DAX Evaluation Context Essentials
- **Row context**: iterates row-by-row (calculated columns, `SUMX`/`FILTER`). Does **not** automatically filter related tables.
- **Filter context**: set by slicers, visuals, and `CALCULATE`. Propagates along `1` → `*` relationships.
- **Context transition**: `CALCULATE` inside a row context converts the current row into an equivalent filter context.
- Always guard division with `DIVIDE(num, den, 0)` instead of raw `/` to avoid `Infinity`/`NaN`.

## 3. Direct Lake Mode & Fallback Triggers
- Reads V-Ordered Delta-Parquet straight from OneLake into RAM with **zero data copy**.
- **Fallback to DirectQuery triggers**: referencing SQL views, unsupported RLS expressions, hitting SKU memory guardrails, or exceeding row/column limits.
- Track fallback count directly in Performance Analyzer / DAX Studio.

## 4. Fabric F-SKU Capacity Unit (CU) Bursting & Smoothing
- **Interactive operations** (DAX queries, visuals): smoothed over short windows (5 minutes).
- **Background operations** (Spark notebooks, Delta compaction, semantic model refreshes): smoothed over **24 hours**.
- **Debt lifecycle**: Bursting absorbs brief spikes → 24h smoothing flattens debt → sustained debt > 100% triggers interactive delay and eventual throttling.
- **FinOps controls**: auto-pause non-prod F-SKUs, schedule `OPTIMIZE`/`VACUUM` off-peak, separate Dev/Test from SLA-critical Prod capacities.
