# Power BI PBIP / TMDL Semantic Model Starter

Text-first Power BI **Direct Lake / Star Schema** semantic model designed for Git pull requests, automated DAX/model linting, and dynamic Row-Level Security (RLS).

## Files
- `model.tmdl` — semantic model root metadata & Direct Lake compatibility mode.
- `tables/FactOrders.tmdl` — fact table with explicit measures (`Total Revenue EUR`, `Order Count`, `Avg Order Value`).
- `tables/DimDate.tmdl` — conformal date dimension marked as date table.
- `roles/RegionAccess.tmdl` — dynamic RLS role filtering by `USERPRINCIPALNAME()`.
- `relationships.tmdl` — strictly single-direction many-to-one (`*` → `1`) star schema joins.
- `verify_tmdl.py` — stdlib-only validator ensuring zero bi-directional joins, explicit measures, and RLS coverage.

## Run Locally
```bash
python3 databricks/azure-reference/labs/powerbi_pbip_tmdl/verify_tmdl.py
```
