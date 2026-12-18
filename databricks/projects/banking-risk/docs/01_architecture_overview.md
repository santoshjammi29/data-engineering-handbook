# Enterprise Banking Lakehouse: Architecture & Governance

## System Architecture

The Lakehouse is architected on Microsoft Azure and Databricks following a Zero-Trust split-plane model:

1. **Ingestion Plane**: Azure Data Factory (ADF) with Self-Hosted Integration Runtimes connects to on-premises core banking systems via Azure ExpressRoute and Private Endpoints.
2. **Storage Plane (Customer-Owned)**: ADLS Gen2 storage accounts deployed with hierarchical namespace, accessed exclusively through Unity Catalog Storage Credentials mapped to User-Assigned Managed Identities.
3. **Execution Plane (Serverless)**: Databricks Serverless Compute pools provisioned in 2-6 seconds, eliminating idle VM cluster costs while leveraging the Photon vectorized query engine.
4. **Governance Plane**: Unity Catalog provides a unified 3-level namespace (`catalog.schema.table`), automated column-level lineage satisfying BCBS 239 regulatory mandates, and runtime SQL UDFs for dynamic column masking and row-level security.

## Medallion Architecture

- **Bronze Layer**: Append-only ingestion via Auto Loader (`cloudFiles`) with automated schema evolution (`addNewColumns`) and unmapped attribute preservation (`_rescued_data`).
- **Silver Layer**: Lakeflow Declarative Pipelines enforcing data quality gates (`EXPECT ... ON VIOLATION FAIL UPDATE`), deduplication, and SCD Type 2 tracking via `APPLY CHANGES INTO`.
- **Gold Layer**: Dimensional star schemas and regulatory marts clustered via Liquid Clustering (`CLUSTER BY`) with Deletion Vectors enabled for high-performance updates and reporting.
