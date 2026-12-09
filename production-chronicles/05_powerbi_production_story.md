# Chapter 05 — Power BI Semantic Model, DAX, TMDL & Direct Lake Production Lifecycle Story

> **Canonical Spine:** [`00_platform_spine_and_architecture.md`](00_platform_spine_and_architecture.md) · **Parent Index:** [`README.md`](README.md)  
> **Architecture Visuals:** [Power BI Direct Lake & VertiPaq](../assets/whiteboards/powerbi_direct_lake_vertipaq.webp) · [Power BI DAX Engine & Evaluation Context](../assets/whiteboards/powerbi_dax_engine_context.webp) · [Fabric OneLake & Direct Lake Architecture](../assets/whiteboards/fabric_onelake_direct_lake_architecture.webp)  
> **FinScale Scope:** Enterprise Semantic Model (`FinScale_Treasury_Risk`) serving **5,000+ Finance, Treasury, and Risk users** on a dedicated **Fabric `F64` capacity** (`finscale-bi-prod`) over Databricks Gold Delta tables (`finscale_prod.gold`) surfaced via OneLake Shortcuts—authored in **`.pbip` + TMDL + PBIR**, governed with **Calculation Groups**, **Dynamic RLS + OLS**, and promoted via **Azure DevOps + Tabular Editor CLI + `fabric-cicd` + XMLA**.

---

## Interview Story Framing (60-Second & 3-Minute Walkthroughs)

### 60-Second Executive Pitch

> "At FinScale, I architected our enterprise **Power BI Semantic Layer** (`FinScale_Treasury_Risk`) serving over **5,000 Finance, Treasury, and Risk analysts** across `DEV` (`F8`), `UAT` (`F16`), and `PROD` (`F64`) capacities directly on top of Databricks Gold Delta tables via Fabric OneLake Shortcuts. Rather than shipping monolithic binary `.pbix` files, we standardized on **`.pbip` + TMDL** for semantic models and **PBIR** for decoupled thin reports, allowing true Git PR diffs and automated **Tabular Editor Best Practice Analyzer (BPA)** gates in CI. We replaced 450+ duplicate time-intelligence measures with **Calculation Groups**, enforced single-direction Kimball star schemas, and combined **Direct Lake** framing with folded **Incremental Refresh** hybrid partitions so P95 executive P&L queries run under **1.5 seconds**. After rescuing a month-end `SEV-1` where an unguarded `TransactionGUID`, broken M Query Folding, and an unoptimized `FILTER(ALL(FactLedger), ...)` measure bloated model RAM to **9.42 GB** and triggered capacity memory errors, we enforced automated CI VertiPaq size gates, Dynamic RLS/OLS separation, and Service Principal-owned XMLA deployments."

### 3-Minute Principal Architecture Walkthrough

1. **Tenant Governance, Capacities & Network Gateways:** At the tenant level, we restrict Service Principal Power BI/Fabric API access to `sg-finscale-pbi-cicd`, enable **XMLA Read/Write** on `F8`/`F16`/`F64` capacities for Tabular Editor and TMSL partition refreshes, and isolate semantic model workspaces (`ws-finscale-model-prod`) from thin-report App workspaces (`ws-finscale-finance-app-prod`). Private cloud sources (Databricks SQL Warehouse, Azure SQL MI) route through a serverless **VNet Data Gateway** inside `vnet-finscale-hub-uks`, while legacy on-prem SQL Server reconciliation models use a **clustered HA On-Premises Data Gateway** over ExpressRoute.
2. **Star Schema, M Query Folding & DAX/Calculation Group Discipline:** Every semantic model enforces a strict `1:*` single-direction Kimball star schema with integer surrogate keys (`DateKey`, `MerchantKey`) and `autoDateTime` disabled. Power Query M pipelines preserve **Query Folding** (`View Native Query`) before any local transformation. In DAX, we minimize measure sprawl using **Calculation Groups** (`Current`, `MTD`, `YTD`, `PY`, `YoY %` via `SELECTEDMEASURE()`), cache sub-expressions with `VAR`/`RETURN`, and use `KEEPFILTERS`/`TREATAS` instead of bi-directional cross-filtering or row-by-row `FILTER(Fact, ...)` iterators.
3. **Shift-Left TMDL Testing & Decoupled `.pbip` CI/CD:** Pull Requests validate `.tmdl` metadata diffs using **Tabular Editor BPA CLI** (`-B` ruleset, `-V` CI annotations) and run automated **DAX Studio / VertiPaq Analyzer (`VPAX`)** plus `pyadomd` XMLA regression queries comparing KPI totals against Databricks Gold SQL in `UAT`. Azure DevOps YAML (using OIDC WIF from [`04_devops_yaml_cicd_story.md`](04_devops_yaml_cicd_story.md)) deploys the Semantic Model via **`fabric-cicd` / Tabular Editor XMLA** independently of thin reports, swaps `SqlEndpoint`/`Catalog` parameters per environment, triggers targeted partition-level TMSL refreshes, and supports sub-2-minute metadata rollback.
4. **Zero-Trust Security, Direct Lake FinOps & `SEV-1` Guardrails:** `PROD` consumers hold **only Power BI App / `Viewer` access** (never `Contributor`, which bypasses RLS). Dynamic RLS (`USERPRINCIPALNAME()` on `DimSecurityBridge`) and Object-Level Security (`OLS`) isolate merchant regions and hide PII/margin overrides, while Service Principals own all dataset credentials. Understanding **Direct Lake framing** vs. **Import** vs. **DirectQuery fallback** lets us keep resident RAM at **2.08 GB** on `F64` while sustaining 5,000 concurrent analysts.

### End-to-End Power BI Semantic Layer & CI/CD Topology

```mermaid
flowchart LR
    subgraph SRC["Gold Lakehouse & Private Sources"]
        GLD["Databricks Gold Delta (V-Order + Liquid Clustering)"]
        OL["Fabric OneLake Shortcuts (abfss)"]
        SQL["On-Prem / Private SQL (HA & VNet Gateways)"]
    end

    subgraph GIT["Git & Automated CI Quality Gate"]
        PBIP["Git Repo (.pbip + TMDL + PBIR)"]
        BPA["Tabular Editor BPA CLI (Rules + VPAX Size Check)"]
        XMLATEST["UAT XMLA Parity Check (DAX vs Gold SQL)"]
    end

    subgraph CD["Azure DevOps CD (OIDC + fabric-cicd)"]
        DEPLOY["fabric-cicd & Tabular Editor XMLA Deploy"]
        TMSL["Partition-Level TMSL Refresh (T-0 / T-1)"]
    end

    subgraph PBI["Fabric F64 PROD Capacity"]
        MODEL["Semantic Model (Direct Lake + Hybrid Import)"]
        RLS["Dynamic RLS & OLS + Purview Labels"]
        APP["Thin PBIR Reports & Power BI App (5,000+ Viewers)"]
    end

    GLD -->|"Zero-Copy Shortcut"| OL
    OL -->|"Direct Lake Column Framing"| MODEL
    SQL -->|"Folded M via VNet / HA Gateway"| MODEL
    PBIP -->|"PR Diff Review"| BPA
    BPA -->|"0 Errors"| XMLATEST
    XMLATEST -->|"UAT Parity Pass"| DEPLOY
    DEPLOY -->|"TMDL Metadata + Params"| MODEL
    TMSL -->|"Incremental Partition Refresh"| MODEL
    MODEL -->|"Entra ID SSO + USERPRINCIPALNAME"| RLS
    RLS -->|"Viewer / App Audience Only"| APP
```

---

## Stage 1 — Provisioning & Configuration

### Tenant Governance, XMLA Endpoints & Workspace Isolation

Before writing a single DAX measure, FinScale locks down Power BI / Fabric tenant settings and workspace boundaries so semantic models cannot drift into unmanaged "shadow BI":

1. **Tenant Admin Controls:**
   * **Service Principal API Access:** `Allow service principals to use Power BI APIs` and `Service principals can access read-only admin APIs` are enabled **strictly** for Entra security group `sg-finscale-pbi-cicd` (never organization-wide).
   * **XMLA Endpoint (`Read/Write`):** Enabled on `F8` (`DEV`), `F16` (`UAT`), and `F64` (`PROD`) capacities so **Tabular Editor CLI**, **DAX Studio**, **VertiPaq Analyzer**, and **TMSL partition refresh** scripts can connect securely via `powerbi://api.powerbi.com/v1.0/myorg/{workspace}`.
   * **Endorsement & Certification:** Only `sg-finscale-bi-stewards` (Staff Data Engineers & Finance Data Owners) can mark a semantic model **`Certified`**; project teams may mark models **`Promoted`**. Unmanaged `Publish to web` and unauthenticated external sharing are disabled tenant-wide.
2. **Capacity & Workspace Separation (`DEV` / `UAT` / `PROD`):**
   * **Compute Isolation:** `DEV` runs on an `F8` capacity auto-paused outside `08:00–19:00 UTC`; `UAT` runs on a dedicated `F16` capacity for load and parity testing; `PROD` runs on a reserved **`F64`** capacity (`finscale-bi-prod`) so all 5,000+ viewers consume reports without per-user Pro licenses (only authors/developers hold PPU/Pro).
   * **Model vs. Thin-Report Workspace Split:** Semantic models deploy into **`ws-finscale-model-{env}`**, while business-domain thin reports and Power BI Apps live in **`ws-finscale-finance-app-{env}`** and **`ws-finscale-risk-app-{env}`**. This enforces single-source-of-truth Golden Datasets and prevents report authors from accidentally editing model relationships or bypassing RLS.

### Gateway Topology: Clustered HA On-Premises vs. VNet Data Gateway

Because FinScale blocks public internet access on all `UAT`/`PROD` Azure data planes (see [`00_platform_spine_and_architecture.md`](00_platform_spine_and_architecture.md)), Power BI cannot connect directly over the public cloud:

| Gateway Type | Deployment Footprint | Target Data Sources | High Availability & Patching Model |
| :--- | :--- | :--- | :--- |
| **On-Premises Data Gateway (Clustered HA Pair)** | Two dedicated Windows Server 2022 VMs (`gw-finscale-onprem-01`, `gw-finscale-onprem-02`) on ExpressRoute | Legacy on-prem SQL Server (`SSMS`) reconciliation & reference tables (`Import` mode) | Active-active gateway cluster; Power BI distributes queries and fails over automatically during monthly OS patching without breaking scheduled refreshes |
| **Virtual Network (VNet) Data Gateway** | Managed Microsoft PaaS gateway injected into `snet-pbi-vnetgw-uks` inside `vnet-finscale-hub-uks` | Private Azure SQL MI & Databricks SQL Warehouse (`privatelink.azuredatabricks.net`) | Serverless multi-node autoscaling managed by Microsoft (zero VM OS patching); traffic never leaves the Azure backbone / Private Endpoints |

### Enabling `.pbip` + TMDL + PBIR for Git-Native Engineering

FinScale prohibits committing binary `.pbix` files to Azure Repos. Every developer configures Power BI Desktop Preview/GA project features so saving creates a deterministic text folder structure:

* **`FinScale_Treasury_Risk.pbip`**: Lightweight pointer manifest.
* **`FinScale_Treasury_Risk.SemanticModel/`**: Uses **TMDL (Tabular Model Definition Language)** (`definition/model.tmdl`, `expressions.tmdl`, `tables/*.tmdl`, `roles/*.tmdl`) instead of a single 50,000-line `model.bim` JSON file—eliminating Git merge conflicts when two engineers edit separate tables or measures concurrently.
* **`Executive_PnL.Report/`**: Uses **PBIR (Power BI Enhanced Report Format)** storing each page and visual as clean JSON bound to the shared semantic model via `definition.pbir`.

---

## Stage 2 — Development & Core Engineering Patterns

### Kimball Star Schema & Modeling Discipline

1. **Strict `1:*` Single-Direction Star Schema:** Every fact table (`FactLedger`, `FactSettlement`, `FactChargeback`) joins to conformed dimensions (`DimDate`, `DimMerchant`, `DimAccount`, `DimCurrency`, `DimAdjustmentFlag`) via **`1:*` single-direction (`oneDirection`)** relationships. Cross-filtering flows strictly from Dimension → Fact.
2. **Integer Surrogate Keys & Hidden Key Columns:** Join keys use compact `INT64` / `INT32` surrogate keys (`DateKey` as `YYYYMMDD`, `MerchantKey`) with **`isHidden: true`**, **`summarizeBy: None`**, and **`isAvailableInMdx: false`** (skipping unnecessary MDX attribute hierarchy generation in VertiPaq, cutting memory and refresh CPU).
3. **Explicit Date Table & Disabled Auto Date/Time:** `DimDate[Date]` is explicitly marked as the model's **Date Table** (`dataCategory: Time`, `isKey: true`), and `autoDateTime` is disabled globally in `model.tmdl` so Power BI never spawns hidden `LocalDateTable_*` hierarchies for every timestamp column.

### Power Query (M): Protecting Query Folding

In Import and Hybrid partitions, **Query Folding** translates Power Query M transformations into a single native SQL/Spark SQL statement pushed upstream to Databricks SQL Warehouse or SQL Server. If a non-foldable M function is placed *before* a filter (`RangeStart`/`RangeEnd`), the Power BI mashup engine downloads the entire table into gateway/capacity memory and filters locally.

```powerquery
// expressions.tmdl / FactSettlement.tmdl M Partition Expression
// GOOD: Column pruning, type casting, and Incremental Refresh RangeStart/RangeEnd fold 100% upstream.
// Verify via right-click -> "View Native Query" on the final folded step before any local M expression.
let
    Source = DatabricksMultiCloud.Catalogs(
        SqlEndpointHost,
        HttpPath,
        [Catalog = TargetCatalog, Database = null, EnableAutomaticProxyDiscovery = "enabled"]
    ),
    GoldSchema = Source{[Name = TargetCatalog, Kind = "Database"]}[Data]
        {[Name = "gold", Kind = "Schema"]}[Data],
    RawTable = GoldSchema{[Name = "fact_settlement", Kind = "Table"]}[Data],

    // 1. Project only required columns early (reduces upstream Parquet/Delta column scan)
    SelectedColumns = Table.SelectColumns(
        RawTable,
        {
            "settlement_id",
            "settlement_date_key",
            "merchant_key",
            "currency_key",
            "updated_at_utc",
            "gross_amount_decimal",
            "interchange_fee_decimal",
            "settlement_status_code"
        }
    ),

    // 2. Apply Incremental Refresh RangeStart/RangeEnd filter while folding is intact
    // Note: RangeStart is inclusive (>=) and RangeEnd is exclusive (<) to prevent boundary duplicates
    FilteredIncrementalWindow = Table.SelectRows(
        SelectedColumns,
        each [updated_at_utc] >= RangeStart and [updated_at_utc] < RangeEnd
    ),

    // 3. Enforce fixed Decimal.Type (Currency) and Int64.Type cleanly
    TypedColumns = Table.TransformColumnTypes(
        FilteredIncrementalWindow,
        {
            {"settlement_id", Int64.Type},
            {"settlement_date_key", Int64.Type},
            {"merchant_key", Int64.Type},
            {"currency_key", Int64.Type},
            {"gross_amount_decimal", Currency.Type},
            {"interchange_fee_decimal", Currency.Type},
            {"settlement_status_code", type text}
        }
    )
in
    TypedColumns
```

### DAX Engineering, Calculation Groups & TMDL Artifacts

FinScale's DAX engineering standards enforce four rules:
1. **`CALCULATE` & Context Transition Discipline:** Understand that wrapping an expression in `CALCULATE` (or calling any existing measure inside a row iterator like `SUMX(DimMerchant, [Net Settlement])`) triggers **Context Transition**, transforming the current row context into an equivalent filter context. Never invoke row-by-row iterators over 200M-row fact tables when a `CALCULATE` predicate over a dimension column suffices.
2. **`VAR` / `RETURN` Caching & `DIVIDE`:** Store intermediate measures inside `VAR` so the engine evaluates each branch once under the current filter context; always use `DIVIDE(Numerator, Denominator, 0)` instead of `/` with an `IF` guard.
3. **Calculation Groups (Zero Measure Explosion):** Rather than authoring 10 time-intelligence variants (`MTD`, `QTD`, `YTD`, `PY`, `YoY`, `YoY %`) across 45 base KPIs (450+ measures), FinScale maintains a single **`Time Intelligence` Calculation Group** using `SELECTEDMEASURE()`.
4. **Field Parameters:** Thin reports use Field Parameter tables (`Metric Selector`, `Dimension Breakdown`) so executives dynamically toggle `Gross Volume`, `Net Revenue`, and `Interchange Fee` or switch `Region` vs. `Merchant Tier` in a single visual without bookmark sprawl.

```tmdl
// FinScale_Treasury_Risk.SemanticModel/definition/tables/Time Intelligence.tmdl
table 'Time Intelligence'
    lineageTag: 8a14c210-3f7e-4b92-9c84-1102a4e8c101

    calculationGroup
        precedence: 10

        calculationItem Current = SELECTEDMEASURE()

        calculationItem MTD =
            CALCULATE(
                SELECTEDMEASURE(),
                DATESMTD('DimDate'[Date])
            )

        calculationItem YTD =
            CALCULATE(
                SELECTEDMEASURE(),
                DATESYTD('DimDate'[Date])
            )

        calculationItem PY =
            CALCULATE(
                SELECTEDMEASURE(),
                SAMEPERIODLASTYEAR('DimDate'[Date])
            )

        calculationItem 'YoY %' =
            VAR CurrentVal = SELECTEDMEASURE()
            VAR PriorVal =
                CALCULATE(
                    SELECTEDMEASURE(),
                    SAMEPERIODLASTYEAR('DimDate'[Date])
                )
            RETURN
                DIVIDE(CurrentVal - PriorVal, PriorVal)

    column 'Time Calculation'
        dataType: string
        summarizeBy: none
        sourceColumn: Name
        sortByColumn: Ordinal

    column Ordinal
        dataType: int64
        isHidden
        summarizeBy: none
        sourceColumn: Ordinal
```

And here is a base KPI + virtual relationship TMDL table snippet demonstrating `VAR`/`RETURN`, `KEEPFILTERS`, and `TREATAS`:

```tmdl
// FinScale_Treasury_Risk.SemanticModel/definition/tables/FactLedger.tmdl (excerpt)
table FactLedger
    lineageTag: 4c91f102-8d2a-4c12-a110-991a002b8d10

    measure 'Gross Settled Volume' =
        CALCULATE(
            SUM(FactLedger[GrossAmount]),
            KEEPFILTERS(DimStatus[StatusCode] = "SETTLED")
        )
        formatString: \$#,0.00
        displayFolder: "01 - Core Volume"

    measure 'Net Margin %' =
        VAR GrossVol = [Gross Settled Volume]
        VAR NetRev =
            CALCULATE(
                SUM(FactLedger[NetRevenueAmount]),
                KEEPFILTERS(DimStatus[StatusCode] = "SETTLED")
            )
        RETURN
            DIVIDE(NetRev, GrossVol, 0)
        formatString: 0.00%;-0.00%;0.00%
        displayFolder: "02 - Profitability"

    measure 'FX Budget Variance' =
        // Virtual relationship via TREATAS avoids physical Many-to-Many or bi-directional edges
        VAR ActualNet = [Net Revenue]
        VAR BudgetNet =
            CALCULATE(
                SUM(FactTreasuryBudget[BudgetAmount]),
                TREATAS(VALUES(DimDate[MonthKey]), FactTreasuryBudget[MonthKey]),
                TREATAS(VALUES(DimCurrency[CurrencyCode]), FactTreasuryBudget[CurrencyCode])
            )
        RETURN
            ActualNet - BudgetNet
        formatString: \$#,0.00
        displayFolder: "03 - Budget & FX"

    column DateKey
        dataType: int64
        isHidden
        isAvailableInMdx: false
        summarizeBy: none
        sourceColumn: date_key

    column GrossAmount
        dataType: decimal
        isHidden
        formatString: \$#,0.00
        summarizeBy: sum
        sourceColumn: gross_amount_decimal

    partition FactLedger-DirectLake = entity
        mode: directLake
        entityName: fact_ledger
        schemaName: gold
        expressionSource: 'DirectLake - finscale_gold_lakehouse'
```

### Bad vs. Good Engineering Patterns (Data Modeling & DAX)

| Dimension | **Bad Pattern** (Causes Bloat, Ambiguity & FE Bottlenecks) | **Good Pattern** (Sub-Second VertiPaq / Direct Lake Performance) |
| :--- | :--- | :--- |
| **Relationships** | Setting `crossFilteringBehavior: bothDirections` (`Both`) between `FactLedger`, `DimMerchant`, and `FactSettlement` so dimensions cross-filter each other automatically | Strict `1:*` **single-direction** Star Schema (`Dim` → `Fact`); use `TREATAS` or isolated `CROSSFILTER(..., OneWay/Both)` inside a specific measure only when mathematically required |
| **Derived Attributes** | Creating DAX **calculated columns** on a 200M-row fact table (e.g., `FactLedger[MarginBand] = IF(FactLedger[GrossAmount] > 1000, "High", "Low")`), defeating compression and breaking Direct Lake framing | Materialize `margin_band` upstream in **Databricks Gold Delta** (`03_databricks_spark_python_story.md`) and project it as a low-cardinality dimension or native column |
| **Filter Iterators** | Writing `SUMX(FILTER(FactLedger, FactLedger[StatusCode] = "SETTLED"), FactLedger[GrossAmount])`—forces row-by-row Formula Engine scan over 200M rows | Write `CALCULATE(SUM(FactLedger[GrossAmount]), KEEPFILTERS(DimStatus[StatusCode] = "SETTLED"))`—pushes a fast multi-threaded Storage Engine dictionary bitmap filter |
| **Time Intelligence** | Copy-pasting 10 time-shifted measures per KPI across 45 metrics (450+ measures to maintain and test) | Use one **Calculation Group** (`Time Intelligence`) with `SELECTEDMEASURE()` |

---

## Stage 3 — Testing & Quality Verification

FinScale treats semantic model changes with the same rigor as backend application code using a 3-layer automated verification pipeline:

1. **TMDL Git Pull Request Diffs:** Because `.tmdl` splits each table and role into focused text files, reviewers inspect exact diffs in Azure Repos (immediately spotting if someone left `isHidden: false` on a surrogate key, added a `Both` cross-filter, or switched a partition from `directLake` to `directQuery`).
2. **Tabular Editor Best Practice Analyzer (BPA) CLI Gate:** Every PR runs `TabularEditor.exe` against the `.SemanticModel/definition` TMDL folder using FinScale's hardened `finscale-bpa-rules.json` policy (`-B` + `-V` for Azure DevOps error annotations). Any `Severity >= 3` violation fails the PR build immediately.
3. **DAX Studio + VertiPaq Analyzer (`VPAX`) & XMLA Regression Parity:**
   * During local profiling and `UAT` validation, engineers capture **DAX Studio Server Timings** (`SE` vs `FE` split, `CallbackDataID` count) and export a **VertiPaq Analyzer `.vpax`** snapshot to verify column dictionary sizes and RAM footprint.
   * After `UAT` deployment, a Python CI job (`pyadomd` / `Microsoft.AnalysisServices.AdomdClient`) executes golden `EVALUATE SUMMARIZECOLUMNS(...)` queries against the `UAT` XMLA endpoint and asserts exact decimal parity (`<= 0.01` tolerance on FX ratios, exact `0.00` match on ledger totals) against Databricks Gold SQL (`finscale_uat.gold.fact_ledger`).

```json
// quality/bpa/finscale-bpa-rules.json (excerpt enforced by Tabular Editor CLI in CI)
[
  {
    "ID": "FINSCALE_NO_BIDIRECTIONAL_RELATIONSHIPS",
    "Name": "Disallow bi-directional cross-filtering on active relationships",
    "Category": "Modeling",
    "Severity": 3,
    "Scope": "Relationship",
    "Expression": "CrossFilteringBehavior == CrossFilteringBehavior.BothDirections and IsActive",
    "Description": "Bi-directional relationships create filter ambiguity and Storage Engine latency spikes."
  },
  {
    "ID": "FINSCALE_NO_HIGH_CARDINALITY_GUID_IN_FACT",
    "Name": "Block high-cardinality GUID/UUID text columns in Fact tables",
    "Category": "Memory & VertiPaq",
    "Severity": 3,
    "Scope": "DataColumn",
    "Expression": "Table.Name.StartsWith(\"Fact\") and DataType == DataType.String and (Name.Contains(\"GUID\") or Name.Contains(\"UUID\") or Name.Contains(\"CorrelationId\"))",
    "Description": "Unique string GUIDs destroy VertiPaq dictionary/RLE compression and bloat F64 RAM."
  },
  {
    "ID": "FINSCALE_CURRENCY_MUST_BE_DECIMAL",
    "Name": "Financial amount columns must use Decimal (Fixed Decimal), never Double",
    "Category": "Correctness",
    "Severity": 3,
    "Scope": "DataColumn",
    "Expression": "(Name.Contains(\"Amount\") or Name.Contains(\"Fee\") or Name.Contains(\"Balance\")) and DataType == DataType.Double",
    "Description": "IEEE-754 floating point introduces rounding drift in ledger reconciliations."
  },
  {
    "ID": "FINSCALE_HIDE_FOREIGN_KEYS_AND_DISABLE_MDX",
    "Name": "Foreign key columns must be hidden, SummarizeBy=None, IsAvailableInMdx=false",
    "Category": "Memory & VertiPaq",
    "Severity": 2,
    "Scope": "DataColumn",
    "Expression": "Name.EndsWith(\"Key\") and (!IsHidden or SummarizeBy != AggregateFunction.None or IsAvailableInMdx)"
  }
]
```

```python
# tests/test_xmla_gold_parity.py — UAT DAX vs. Databricks Gold SQL regression check
from decimal import Decimal
import os
from pyadomd import Pyadomd  # Uses ADOMD.NET with OIDC Entra token on Self-Hosted VMSS

XMLA_CONN = (
    f"Data Source=powerbi://api.powerbi.com/v1.0/myorg/ws-finscale-model-uat;"
    f"Initial Catalog=FinScale_Treasury_Risk;"
    f"User ID=app:{os.environ['ENTRA_CLIENT_ID']}@{os.environ['ENTRA_TENANT_ID']};"
    f"Password={os.environ['AZURE_FEDERATED_ACCESS_TOKEN']};"
)

DAX_REGRESSION_QUERY = """
EVALUATE
SUMMARIZECOLUMNS(
    'DimDate'[CalendarMonth],
    FILTER(ALL('DimDate'), 'DimDate'[CalendarMonth] = "2026-11"),
    "GrossSettledVolume", [Gross Settled Volume],
    "NetMarginPct", [Net Margin %]
)
"""


def test_uat_xmla_matches_databricks_gold(gold_sql_client) -> None:
    expected_gross = Decimal(
        gold_sql_client.scalar(
            "SELECT SUM(gross_amount_decimal) FROM finscale_uat.gold.fact_ledger "
            "WHERE status_code = 'SETTLED' AND calendar_month = '2026-11'"
        )
    )

    with Pyadomd(XMLA_CONN) as conn:
        with conn.cursor().execute(DAX_REGRESSION_QUERY) as cur:
            rows = cur.fetchall()

    assert len(rows) == 1, f"Expected 1 summary row, got {len(rows)}"
    actual_gross = Decimal(str(rows[0][1]))
    assert actual_gross == expected_gross, (
        f"XMLA DAX Gross Settled Volume {actual_gross} != Gold SQL {expected_gross}"
    )
```

---

## Stage 4 — CI/CD & Production Deployment

### Decoupled Semantic Model vs. Thin Report Delivery

FinScale strictly decouples **Semantic Model deployment** (`ws-finscale-model-{env}`) from **Thin Report deployment** (`ws-finscale-finance-app-{env}`):
* **Why:** Updating a visual tooltip or adding a KPI card in `Executive_PnL.Report` should **never** touch or trigger a memory reload of the 200M-row `FinScale_Treasury_Risk` semantic model.
* **How:** Every thin PBIR report points to the shared model via `definition.pbir` (`byConnection` referencing the target workspace dataset ID), parameterized dynamically during promotion via **`fabric-cicd`** (`parameter.yml`).

### Automated Azure DevOps YAML + `fabric-cicd` + Tabular Editor XMLA Promotion

Building on the zero-secret OIDC Workload Identity Federation pipeline in [`04_devops_yaml_cicd_story.md`](04_devops_yaml_cicd_story.md), Power BI CI/CD executes in two clean phases:
1. **CI Build & BPA Gate (Microsoft-Hosted / Windows Runner):** Runs `TabularEditor.exe` BPA (`-B -V`), validates `.pbip`/TMDL schema compilation, and publishes the immutable `.SemanticModel` + `.Report` folder artifact.
2. **CD Promotion (`UAT` → `PROD` via `fabric-cicd` + XMLA TMSL):**
   * **`fabric-cicd` Python SDK** (`FabricWorkspace` + `publish_all_items`) authenticates via `AzureCliCredential()` backed by the job's OIDC Federated Token (`AzureCLI@2`), swaps `SqlEndpointHost`, `TargetCatalog`, and `DirectLake` OneLake workspace/lakehouse GUIDs per `parameter.yml`, and deploys semantic models and thin reports deterministically.
   * For **Import/Hybrid tables**, a post-deploy **TMSL XMLA** command refreshes **only** the active `T-0` / `T-1` date partitions (`refresh: { type: "data" }`), avoiding full-history reprocessing.
   * **Instant Rollback:** Because Git + CI artifacts contain pure text TMDL/PBIR, rolling back a bad `PROD` semantic model release takes **under 90 seconds** by re-running the `N-1` pinned CI release artifact through `fabric-cicd` / Tabular Editor CLI (`-D`).

```yaml
# .azuredevops/templates/powerbi-deploy-steps.yml
parameters:
  - name: targetEnv # 'uat' | 'prod'
    type: string
  - name: serviceConnection
    type: string
  - name: modelWorkspaceName
    type: string
  - name: appWorkspaceName
    type: string

steps:
  - task: DownloadPipelineArtifact@2
    displayName: "Download immutable .pbip + TMDL artifact"
    inputs:
      artifactName: "finscale-pbi-bundle"
      targetPath: "$(Pipeline.Workspace)/pbi-bundle"

  - task: AzureCLI@2
    displayName: "Deploy Semantic Model & Thin Reports via fabric-cicd (OIDC)"
    inputs:
      azureSubscription: "${{ parameters.serviceConnection }}"
      scriptType: "bash"
      scriptLocation: "inlineScript"
      inlineScript: |
        set -euo pipefail
        python3 scripts/deploy_powerbi_fabric.py \
          --env "${{ parameters.targetEnv }}" \
          --model-workspace "${{ parameters.modelWorkspaceName }}" \
          --app-workspace "${{ parameters.appWorkspaceName }}" \
          --repo-dir "$(Pipeline.Workspace)/pbi-bundle"

  - task: AzureCLI@2
    displayName: "Trigger targeted TMSL T-0/T-1 partition refresh via XMLA"
    inputs:
      azureSubscription: "${{ parameters.serviceConnection }}"
      scriptType: "pscore"
      scriptLocation: "inlineScript"
      inlineScript: |
        $token = (az account get-access-token --resource https://analysis.windows.net/powerbi/api --query accessToken -o tsv)
        $tmsl = Get-Content -Raw "$(Pipeline.Workspace)/pbi-bundle/tmsl/refresh_active_partitions.json"
        Invoke-ASCmd -Server "powerbi://api.powerbi.com/v1.0/myorg/${{ parameters.modelWorkspaceName }}" `
          -Credential ([PSCredential]::new("app", (ConvertTo-SecureString $token -AsPlainText -Force))) `
          -Query $tmsl
```

```python
# scripts/deploy_powerbi_fabric.py — Zero-secret fabric-cicd promotion script
import argparse
from pathlib import Path
from azure.identity import AzureCliCredential
from fabric_cicd import FabricWorkspace, publish_all_items


def main() -> None:
    parser = argparse.ArgumentParser(description="Deploy FinScale Power BI artifacts via fabric-cicd")
    parser.add_argument("--env", required=True, choices=["dev", "uat", "prod"])
    parser.add_argument("--model-workspace", required=True)
    parser.add_argument("--app-workspace", required=True)
    parser.add_argument("--repo-dir", required=True, type=Path)
    args = parser.parse_args()

    # Uses the short-lived OIDC Federated Identity token from AzureCLI@2 (zero static secrets)
    credential = AzureCliCredential()

    # 1. Deploy Golden Semantic Models first so downstream reports bind to updated schemas
    model_ws = FabricWorkspace(
        workspace_name=args.model_workspace,
        environment=args.env,
        repository_directory=str(args.repo_dir / "semantic-models"),
        item_type_in_scope=["SemanticModel"],
        token_credential=credential,
    )
    publish_all_items(model_ws)

    # 2. Deploy decoupled Thin PBIR Reports bound via parameter.yml
    app_ws = FabricWorkspace(
        workspace_name=args.app_workspace,
        environment=args.env,
        repository_directory=str(args.repo_dir / "thin-reports"),
        item_type_in_scope=["Report"],
        token_credential=credential,
    )
    publish_all_items(app_ws)


if __name__ == "__main__":
    main()
```

---

## Stage 5 — Security & Governance Hardening

### Dynamic Row-Level Security (RLS) & Object-Level Security (OLS)

FinScale enforces fine-grained entitlement directly in the semantic layer so regional Finance controllers only see their authorized merchant portfolios while sensitive compliance attributes remain invisible to general analysts:

1. **Dynamic RLS (`USERPRINCIPALNAME()`):**
   * `DimSecurityBridge` maps `UserEmail` (lowercase UPN) to `MerchantRegionKey` and feeds `DimRegion` via a clean single-direction `1:*` (or tightly controlled `applySecurityFilterDirection`) relationship—never directly onto the 200M-row fact table with `Many-to-Many` cardinality.
   * **Direct Lake RLS Caveat:** Defining RLS in the Power BI Semantic Model preserves **Direct Lake** mode when using Fixed Identity. However, relying on T-SQL view RLS or OneLake/SQL Analytics Endpoint RLS without validated Direct Lake support silently forces **DirectQuery fallback** per user query, spiking `F64` CU usage and query latency.
2. **Object-Level Security (`OLS`):**
   * Defined in TMDL (`roles/*.tmdl`) or Tabular Editor on `DimMerchant[IBAN]`, `DimMerchant[TaxID]`, and `FactLedger[MerchantFeeOverride]` with `metadataPermission: none` for `StandardAnalyst`.
   * Because OLS completely removes column metadata for restricted roles, any report visual referencing an OLS-protected column throws a visual error for unauthorized users. FinScale isolates OLS columns onto a dedicated **Treasury Compliance Report** rather than mixing OLS fields into executive dashboards.

```tmdl
// FinScale_Treasury_Risk.SemanticModel/definition/roles/RegionalFinanceViewer.tmdl
role RegionalFinanceViewer
    modelPermission: read

    tablePermission DimSecurityBridge =
        'DimSecurityBridge'[UserEmail] == USERPRINCIPALNAME()

    tablePermission DimMerchant
        columnPermission IBAN = none
        columnPermission TaxID = none

    tablePermission FactLedger
        columnPermission MerchantFeeOverride = none
```

### Workspace RBAC, Service Principal Ownership & Purview Labels

* **Workspace Role Hygiene (`Viewer` / App Audience Only):** In `ws-finscale-model-prod` and `ws-finscale-finance-app-prod`, **zero human analysts** hold `Admin`, `Member`, or `Contributor` roles—because Power BI **`Contributor` and higher bypass RLS completely**. All 5,000+ consumers access reports exclusively via the **Power BI App** (or `Viewer` role on the App workspace with `Build` permission granted only for controlled Excel/Analyze-in-Excel cohorts).
* **Service Principal Ownership (No Personal Credentials):** `sp-ado-wif-finscale-prod` owns every semantic model and data-source connection (`Cloud Connection` / `VNet Gateway Connection`) in `PROD`. No scheduled refresh or XMLA deployment ever depends on an individual engineer's Entra ID account.
* **Entra ID SSO & Microsoft Purview Sensitivity Labels:** DirectQuery hybrid partitions use **Entra ID SSO** where per-user Databricks/SQL audit trails are required, and every certified semantic model inherits the **`Confidential — FinScale Finance`** Purview Sensitivity Label, automatically encrypting downstream `.xlsx` and `.pdf` exports.

---

## Stage 6 — Performance, Scale & FinOps Tuning

### Import (VertiPaq) vs. DirectQuery vs. Direct Lake Framing

Choosing the right storage mode on an `F64` capacity determines both P95 latency and monthly compute spend:

| Storage Mode | How Data Is Served | Memory & Refresh Profile | FinScale Production Role & Guardrails |
| :--- | :--- | :--- | :--- |
| **Import (VertiPaq)** | Data copied & compressed into columnar RAM using **Value Encoding** (bit-packed offset integers), **Hash/Dictionary Encoding** (32-bit dictionary IDs), and **Run-Length Encoding (RLE)** | Highest RAM footprint (`~20%` of raw size when well-sorted); requires scheduled/TMSL incremental refresh | Used for small Dimensions (`DimDate`, `DimMerchant`), Aggregations, and legacy on-prem SQL reconciliation datasets requiring sub-second SLA |
| **DirectQuery** | Zero VertiPaq storage; translates every DAX visual into native SQL pushed to Databricks SQL Warehouse / SQL Server | Minimal capacity RAM, but chatty queries hammer upstream SQL warehouses and explode DBU/CU spend | Restricted exclusively to the `T-0` real-time partition in **Hybrid Tables** and parameter-filtered drill-through detail reports |
| **Direct Lake** | Loads Delta/Parquet columns (`V-Order` encoded in Databricks/Fabric) **on demand** from OneLake straight into VertiPaq memory—zero Import duplication | Only queried columns are transcoded ("paged in") and evicted under LRU pressure; **Reframe** updates Delta log pointers in seconds | **Primary FinScale Gold mode** for `FactLedger` (200M+ rows); guarded against **DirectQuery fallback** (ban SQL views, verify `F64` `MaxMemory` / `MaxFiles` / `MaxRowGroups` limits) |

### Eliminating High-Cardinality Bloat (77% RAM Reduction) & Hybrid Tables

1. **Splitting Timestamps & Dropping GUIDs:** VertiPaq's compression collapses whenever a column approaches 1:1 uniqueness (eliminating RLE and inflating the Hash Dictionary). Splitting `TransactionTimestamp` (`datetime` down to milliseconds) into `DateKey` (`INT`, ~1,825 values) + `TimeMinuteKey` (`INT`, 1,440 values) and removing `TransactionGUID` from the fact table dropped FinScale's resident RAM from **`9.42 GB` to `2.08 GB` (`-77.9%`)**.
2. **Incremental Refresh & Hybrid Tables:** For datasets bridging SQL Server + Databricks, `RangeStart`/`RangeEnd` partitions archive `36 months` cold, refresh only `7 days` incrementally (`90 seconds` runtime instead of `45 minutes`), and optionally expose `T-0` intraday via a `DirectQuery` tail partition.
3. **User-Defined Aggregations & Visual Hygiene:** A compact Import table (`FactLedger_MonthlyAgg` at Month × Merchant × Currency grain) sits in front of `FactLedger` via `Manage Aggregations`, serving 80% of executive summary cards from pure RAM. Thin reports cap visuals at **`<= 8` per page**, use an **`Apply all slicers`** button on multi-filter pages, and avoid `ISBLANK()` wrappers inside `SUMX` that force dense zero-cell cross-join evaluation.

---

## Stage 7 — Production SEV-1 War Story (Incident & Recovery)

### Alert & Business Impact (`07:45 UTC` Month-End Monday Close)

At **`07:45 UTC`** on month-end Monday close, Treasury and Finance controllers opened the **Executive P&L & Merchant Settlement App** (`5,000+` active users). Within four minutes:
* Visuals spun for **`90+ seconds`** before crashing with:  
  `Resource governing: This query uses more memory than the configured limit (Memory limit exceeded for capacity F64)`.
* Simultaneously, the `06:00 UTC` hybrid partition refresh breached its **`120-minute` timeout**, leaving `T-1` settlement totals stale during regulatory close.

### Step-by-Step Triage & Diagnostic Evidence

1. **Power BI Performance Analyzer:** Isolated **`88,400 ms`** inside the `DAX Query` phase on the `NetMargin_Adj` KPI card (`Visual Display` was `< 150 ms`).
2. **DAX Studio (`Server Timings`):** Running the captured DAX query against `PROD` XMLA revealed catastrophic Formula Engine dominance:
   * `Total Duration: 89,120 ms`
   * **`FE (Formula Engine): 81,990 ms (92.0%)`** — single-threaded CPU bottleneck
   * **`SE (Storage Engine): 7,130 ms (8.0%)`** across **`184 SE queries`** and **`12 CallbackDataID`** calls
3. **VertiPaq Analyzer (`VPAX` Export):** Inspecting the semantic model's memory distribution exposed a **`9.42 GB`** footprint on `F64` (whose `25 GB` max model ceiling was saturated by concurrent query materialization + active refresh shadowing):
   * **`FactLedger[TransactionGUID]` alone consumed `6.41 GB` (`68.0%` of total model RAM)**—storing 210M distinct 36-character strings in an uncompressed Hash Dictionary with `0%` RLE savings.
4. **Power Query Folding Audit:** Opening `FactSettlement` in Power Query showed **`View Native Query` greyed out** on the `RangeStart`/`RangeEnd` step because a developer had inserted `Table.TransformColumns(..., Text.Upper)` *above* `Table.SelectRows(..., [updated_at_utc] >= RangeStart)`. Power BI was downloading all 210M historical rows on every morning refresh.

### Root Causes (3 Compounding Defects)

1. **Dictionary Bloat:** An unused `FactLedger[TransactionGUID]` column slipped into `PROD` (`6.41 GB`, `68%` RAM), starving `F64` working memory and triggering Direct Lake LRU eviction / capacity memory faults.
2. **Broken Query Folding:** An upstream `Text.Upper` M step above `RangeStart`/`RangeEnd` disabled Query Folding, turning a 90-second incremental partition refresh into a 210M-row full scan (`120-minute` timeout).
3. **Single-Threaded `FE` Iterator:** The `NetMargin_Adj` measure used `SUMX(FILTER(ALL(FactLedger), FactLedger[IsAdjusted] = "Y" && FactLedger[GrossAmount] > 0), FactLedger[NetRevenueAmount])`, forcing the single-threaded Formula Engine to materialize millions of rows (`92% FE` + `CallbackDataID`).

### Immediate Fix, Recovery Metrics & Permanent Guardrail

* **Immediate Mitigation & Fix (Deployed in 22 minutes via `.pbip` + XMLA):**
  1. Dropped `FactLedger[TransactionGUID]` from the semantic model (routing individual transaction lookups to a dedicated parameter-filtered **DirectQuery drill-through page**).
  2. Reordered Power Query M steps so `Table.SelectColumns` and `Table.SelectRows` (`RangeStart`/`RangeEnd`) execute first and fold cleanly (`View Native Query` verified).
  3. Rewrote `NetMargin_Adj` using a native Storage Engine filter on a small `DimAdjustmentFlag` dimension:
     ```dax
     NetMargin_Adj =
     CALCULATE(
         SUM(FactLedger[NetRevenueAmount]),
         KEEPFILTERS(DimAdjustmentFlag[FlagCode] = "Y"),
         KEEPFILTERS(FactLedger[GrossAmount] > 0)
     )
     ```
* **Verified Recovery Outcome:**
  * Resident model RAM dropped from **`9.42 GB` → `2.08 GB` (`-77.9%`)**.
  * `NetMargin_Adj` query time dropped from **`89,120 ms` → `410 ms`** (`96% SE`, `0 CallbackDataID`).
  * Morning refresh time fell from **`120 min (timeout)` → `3 min 15 s`**.
  * Executive P&L P95 end-to-end load time stabilized at **`1.4 s`**.
* **Permanent CI/CD Guardrail:** Added `FINSCALE_NO_HIGH_CARDINALITY_GUID_IN_FACT` (`Severity: 3`) to Tabular Editor BPA in Azure DevOps PR validation, plus an automated `UAT` **VertiPaq Analyzer (`VPAX`) gate** (`ModelRAM_GB <= 4.0`, `SE_Percentage >= 85%`) before any `PROD` approval can unlock.

---

## Stage 8 — Best Practices Checklist & Tough Interview Follow-Up Traps

### Pre-Production Hardening Checklist

| Gate | Requirement | Verification Tool |
| :--- | :--- | :--- |
| **Schema & Modeling** | `1:*` single-direction Star Schema; integer surrogate keys hidden (`isAvailableInMdx: false`); `DimDate` marked; `autoDateTime` off | Tabular Editor BPA (`-B -V`) |
| **M & Refresh** | `View Native Query` active on `RangeStart`/`RangeEnd` step; targeted TMSL partition refresh for `T-0`/`T-1` | Power Query Diagnostics + XMLA TMSL |
| **DAX & Memory** | Calculation Groups (`SELECTEDMEASURE()`) replace measure sprawl; `VAR`/`RETURN` caching; `SE >= 85%`; `0` `CallbackDataID`; zero GUIDs on facts | DAX Studio Server Timings + `VPAX` |
| **Security & CI/CD** | `.pbip` + TMDL + PBIR in Git; `fabric-cicd` OIDC deploy; Service Principal owns connections; `PROD` users strictly `Viewer`/App; OLS isolated | Azure DevOps YAML + Entra ID Audit |

### 7 Tough Interview Follow-Up Traps

1. **In DAX Studio Server Timings, what is the difference between the Storage Engine (`SE`) and the Formula Engine (`FE`), and why does `92% FE` with `CallbackDataID` destroy concurrency?**  
   *Answer:* The **Storage Engine (`SE`)** is multi-threaded, operates directly on compressed VertiPaq/Direct Lake columns (or pushes SQL in DirectQuery), and excels at fast aggregations, joins, and bitmap filters—caching results in the SE cache. The **Formula Engine (`FE`)** is **single-threaded**, handles complex DAX logic, and lacks a persistent cache across queries. When a measure forces `FILTER(ALL(FactTable), ...)` or calls an unsupported function inside an `SE` scan, `SE` issues a `CallbackDataID` callback back to the single-threaded `FE` for every row/group, blowing up CPU, bypassing the SE cache, and stalling concurrent users on the `F64` capacity.

2. **Explain Context Transition inside `SUMX`: what happens differently if you write `SUMX(DimMerchant, FactLedger[Qty] * FactLedger[Price])` vs. `SUMX(DimMerchant, [Total Sales])`?**  
   *Answer:* `SUMX` creates a **row context** over `DimMerchant`, not a filter context. In `FactLedger[Qty] * FactLedger[Price]`, there is no `CALCULATE` (no context transition), and `DimMerchant` does not even filter `FactLedger` without filter context—this fails or evaluates incorrectly across relationships. Conversely, referencing a measure `[Total Sales]` wraps it in an implicit `CALCULATE(...)`, triggering **Context Transition**: the current `DimMerchant` row is converted into a filter context (`DimMerchant[MerchantKey] = <current row>`), which propagates across the `1:*` relationship to filter `FactLedger` before summing. (And note: doing context transition over a 200M-row *fact* table inside `SUMX(FactLedger, [Total Sales])` creates 200M separate filter contexts and crushes performance—use `SUMX` on small dimensions or pure column arithmetic inside `Fact`!)

3. **Why do Bi-Directional (`Both`) cross-filtering relationships cause both semantic ambiguity and catastrophic performance collapse?**  
   *Answer:* First, **ambiguity**: in a multi-fact star schema (`FactLedger` and `FactSettlement` sharing `DimDate` and `DimMerchant`), enabling `Both` directions creates circular filter paths; Power BI disables or arbitrarily picks a path, producing silent wrong numbers when slicing across shared dimensions. Second, **performance**: propagating filters "uphill" from a 200M-row fact table to a dimension forces VertiPaq to materialize massive intermediate `MANY-TO-MANY` bitmaps on every slicer interaction, turning millisecond SE scans into multi-second stalls. Keep relationships `1:*` single-direction and use `TREATAS` or explicit `CROSSFILTER` inside isolated measures only.

4. **Compare Import, DirectQuery, and Direct Lake — how does Direct Lake framing work, and what silently triggers DirectQuery fallback?**  
   *Answer:* **Import** duplicates and compresses data into VertiPaq RAM on a schedule; **DirectQuery** holds zero RAM and sends SQL queries per visual; **Direct Lake** reads `V-Order` Parquet/Delta files from OneLake straight into VertiPaq memory structures on demand without scheduled copy-import, updating Delta transaction log pointers via **Reframe**. However, if a model references **T-SQL views** in the SQL Analytics Endpoint, uses unsupported **OneLake/SQL-endpoint RLS**, or exceeds your Fabric SKU's **Direct Lake guardrails** (`MaxMemory`, `MaxFiles`, `MaxRowGroups`—often caused by uncompacted small Delta files in Databricks), the engine silently falls back to **DirectQuery**, causing sudden latency spikes and capacity throttling.

5. **How does Query Folding break in Power Query (M), and why does a broken fold silently wreck Incremental Refresh (`RangeStart`/`RangeEnd`)?**  
   *Answer:* Power Query's `Incremental Refresh` injects `[Date] >= RangeStart and [Date] < RangeEnd` as a filter step intended to fold into a native `WHERE` clause so only a 1-day partition is read. If an author places a non-foldable M function (`Table.Buffer`, `Text.Upper` with unsupported locale, custom Python/M functions, or merging two disparate sources) *before* the `RangeStart`/`RangeEnd` filter—or breaks folding downstream without inspecting `View Native Query`—the mashup engine pulls the **entire multi-year table** across the gateway into memory for *every single partition* (`10` partitions = reading the full 200M-row table `10` times!).

6. **Why does `.pbip` + TMDL + PBIR beat monolithic `.pbix` in Git, and how do you deploy Semantic Models independently from thin reports?**  
   *Answer:* A `.pbix` is an opaque binary ZIP archive: two engineers cannot merge concurrent changes, Git diffs are unreadable, and CI cannot lint measures. **`.pbip` + TMDL** stores every table, column, measure, calculation group, and RLS role as clean YAML-like text files, while **PBIR** stores report pages as modular JSON. In CI/CD (`fabric-cicd` + `parameter.yml` or Tabular Editor CLI), we publish the `SemanticModel` folder to `ws-finscale-model-{env}` first, independently of thin `Report` items in `ws-finscale-finance-app-{env}` (which bind via `definition.pbir` `byConnection`). Report UI tweaks deploy in seconds without touching or reloading the 200M-row semantic model.

7. **What is the Dynamic RLS performance trap with `MANY-TO-MANY` security bridges, and how do you avoid slowing down visuals for 5,000 concurrent users?**  
   *Answer:* Joining a 100,000-row `DimSecurityBridge` (`UserEmail` × `MerchantKey`) directly to a 200M-row `FactLedger` via a `Many-to-Many` relationship forces VertiPaq to evaluate a massive bridge join on **every single DAX query**, disabling Storage Engine cache reuse across users with different UPNs. Instead: (1) bridge `DimSecurityBridge` cleanly to a compact **`DimRegion`** or **`DimMerchant`** dimension (`1:*` single-direction or minimized bridge cardinality), (2) keep `FactLedger` free of direct M:M RLS joins, and (3) ensure **`PROD` users never hold `Contributor`+ workspace roles** (which silently bypass all RLS checks).
