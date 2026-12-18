> 🧭 **Modern Data Engineering Ecosystem Navigation**
> - 📘 **Architecture & Concept:** [Data System Design — Metadata Catalogs & Federation](https://github.com/santoshjammi29/data-engineering-handbook/tree/main/data-system-design/modules/03_metadata_catalogs_and_federation) *(You are here)*
> - 💻 **Hands-On Recipe:** [Databricks Handbook — Notebook 011: Unity Catalog Namespaces](https://github.com/santoshjammi29/data-engineering-handbook/blob/main/databricks/notebooks/02_unity_catalog_and_governance/011_unity_catalog_3_level_namespace_catalogs_schemas_tables_and_volumes_architecture.py)
> - 🔬 **Empirical Lab:** [Banking Risk Lakehouse — BCBS 239 Lineage Validator](https://github.com/santoshjammi29/data-engineering-handbook/blob/main/databricks/projects/banking-risk/src/common/bcbs239_lineage_validator.py)
> - 🚨 **Incident Runbook:** [Azure Runbook 04: RBAC & Secret Rotation](https://github.com/santoshjammi29/data-engineering-handbook/blob/main/databricks/azure-reference/runbooks/04_entra_id_rbac_and_keyvault_secret_rotation_disasters.md)
> - 🎯 **Interview Defense:** [Interview Handbook — Pillar 02: Databricks Lakehouse Platform](https://github.com/santoshjammi29/data-engineering-handbook/blob/main/data-system-design/interview-preparation/pillars/02_databricks_lakehouse.md)
> - 🌐 **Interactive Web Practice:** [Practice on moderndataengineer.uk](https://moderndataengineer.uk/sql)

# Module 03: Metadata Catalogs, Open Lineage & Cross-Cloud Lakehouse Federation

[Previous module](../02_table_format_tradeoff_matrix/README.md) · [Handbook](../../README.md) · [Roadmap](../../docs/ROADMAP.md) · [Next module](../04_storage_optimization_and_clustering/README.md)

![Unity Catalog & Lakehouse Governance Blueprint](https://moderndataengineer.uk/diagrams/unity_catalog_architecture.webp)
> *Interactive Architectural Blueprint: [Unity Catalog Governance Architecture](https://moderndataengineer.uk/whiteboards?diagram=unity-catalog-governance). Fallback: [GitHub Raw](../../../assets/whiteboards/unity_catalog_architecture.webp).*

---

## 1. The Multi-Catalog Fragmentation Problem

Enterprise lakehouses must federate access across hybrid and multi-cloud environments. Without catalog federation, organizations duplicate petabytes of data across Snowflake, Databricks, BigQuery, and Microsoft Fabric.

```mermaid
flowchart LR
    subgraph CentralCatalog["Central Governed Catalog"]
        direction TB
        UC["Unity Catalog / Polaris<br/>(3-Tier Namespace)"]
        ACLS["Column Masking<br/>& Row Filters"]
        LINEAGE["Lineage & Audit<br/>Telemetry"]
        UC --> ACLS
        UC --> LINEAGE
    end

    subgraph ComputeEngines["Multi-Engine Federation (Zero-Copy)"]
        direction TB
        DBX["Databricks (Photon)"]
        SNOW["Snowflake (Iceberg<br/>External Volume)"]
        BQ["Google BigQuery<br/>(BigLake Iceberg)"]
        FABRIC["Microsoft Fabric<br/>(OneLake Shortcut)"]
    end

    subgraph PhysicalStorage["Single Source of Truth"]
        direction TB
        STORAGE["ADLS Gen2 / S3 / GCS<br/>(Parquet + UniForm)"]
    end

    UC <-->|"Delta Sharing / REST"| DBX
    UC <-->|"Iceberg REST"| SNOW
    UC <-->|"BigLake"| BQ
    UC <-->|"OneLake Shortcut"| FABRIC

    DBX --> STORAGE
    SNOW --> STORAGE
    BQ --> STORAGE
    FABRIC --> STORAGE
```

---

## 2. Cross-Cloud Federation: Databricks Unity Catalog to BigQuery & Snowflake

### A. Snowflake Iceberg External Tables via Delta UniForm
1. Enable UniForm (`delta.universalFormat.enabledFormats = 'iceberg'`) in Databricks.
2. Databricks writes Parquet data and Iceberg `metadata.json`.
3. In Snowflake, configure an `EXTERNAL VOLUME` pointing to the storage container, and create an Iceberg table referencing the generated Iceberg metadata location:

```sql
-- Snowflake Zero-Copy Read from Databricks Lakehouse
CREATE OR REPLACE ICEBERG TABLE snowflake_dw.public.fct_orders
  EXTERNAL_VOLUME = 'adls_databricks_ext_volume'
  CATALOG = 'SNOWFLAKE'
  METADATA_FILE_PATH = 'silver/orders/metadata/v1.metadata.json';
```

### B. Google BigQuery BigLake Federation
BigQuery reads Delta and Iceberg tables directly via **BigLake External Tables** without data movement:
```sql
CREATE EXTERNAL TABLE `gcp_project.lakehouse.dim_customers`
WITH CONNECTION `projects/gcp_project/locations/us/connections/lakehouse_conn`
OPTIONS (
  format = 'ICEBERG',
  uris = ['gs://enterprise-lakehouse-bucket/silver/dim_customers/metadata/v1.metadata.json']
);
```

---

## 3. Dynamic Data Masking & Row-Level Security in Governed Catalogs

Catalogs enforce column-level dynamic masking and row-level access control at query compile time, irrespective of whether the query originates from Spark, SQL, or Python.

```sql
-- Unity Catalog: Masking PII Column
CREATE OR REPLACE FUNCTION mask_email(email STRING)
RETURN CASE
  WHEN is_account_group_member('compliance_officers') THEN email
  ELSE concat('***@', split(email, '@')[1])
END;

ALTER TABLE gold_customers ALTER COLUMN email_address SET MASK mask_email;
```
