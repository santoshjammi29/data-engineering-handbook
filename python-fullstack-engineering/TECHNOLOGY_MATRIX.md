# Master Technology & Capability Matrix

> **Auto-generated** from [`datasets/catalog/technologies.json`](datasets/catalog/technologies.json) via `scripts/generate_matrices.py` | **Total Technologies**: 210 | **Categories**: 21 | **Last Verified**: 2026-12-09

## Priority Distribution

| Priority | Count | Meaning |
| :--- | ---: | :--- |
| **P0** | 110 | Core production & banking standard — master first |
| **P1** | 68 | High-value enterprise & specialist capability |
| **P2** | 32 | Situational / emerging alternative — know trade-offs |

## Coverage by Category

| Category | Layer | Count |
| :--- | :--- | ---: |
| [Frontend](#frontend) | Presentation | 10 |
| [Backend](#backend) | Application | 10 |
| [Core Python](#core-python) | Runtime & Language | 10 |
| [Processing](#processing) | Compute & Analytics | 10 |
| [Ingestion](#ingestion) | Data Movement | 10 |
| [Streaming](#streaming) | Event & Real-Time | 10 |
| [Orchestration](#orchestration) | Workflow & Scheduling | 10 |
| [Storage](#storage) | Persistence & Lakehouse | 10 |
| [Governance](#governance) | Catalog & Lineage | 10 |
| [Quality](#quality) | Validation & Reconciliation | 10 |
| [Security](#security) | Identity & Cryptography | 10 |
| [Network and API](#network-and-api) | Edge & Connectivity | 10 |
| [DevSecOps](#devsecops) | CI/CD & Release | 10 |
| [Supply chain](#supply-chain) | Artifact & Dependency Integrity | 10 |
| [Infrastructure](#infrastructure) | Cloud & IaC | 10 |
| [Testing](#testing) | Verification | 10 |
| [Code quality](#code-quality) | Static Analysis & Standards | 10 |
| [Observability](#observability) | Telemetry & Alerting | 10 |
| [Profiling](#profiling) | Performance Diagnostics | 10 |
| [AI engineering](#ai-engineering) | LLM & ML Systems | 10 |
| [Documentation](#documentation) | Knowledge & Contracts | 10 |

## Frontend

| Technology | Priority | Maturity | Python SDK | License | Deployment | Problem Solved | Controls | Docs |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Streamlit** | `P0` | Mature | `streamlit` | Apache-2.0 | Container / Cloud | Build analyst dashboards without JavaScript boilerplate | CTRL-02, CTRL-16, CTRL-27 | [Docs](https://docs.streamlit.io) |
| **Next.js** | `P0` | Mature | `N/A (TypeScript)` | MIT | Cloud / Edge / Container | Production web portals with SEO, auth, and rich interactivity | CTRL-02, CTRL-16, CTRL-27 | [Docs](https://nextjs.org/docs) |
| **React** | `P0` | Mature | `N/A (TypeScript)` | MIT | Browser / SSR | Maintainable stateful browser interfaces at scale | CTRL-02, CTRL-16, CTRL-27 | [Docs](https://react.dev) |
| **TypeScript** | `P0` | Mature | `N/A (JS Superset)` | Apache-2.0 | Build-time | Catch UI/API contract mismatches at compile time | CTRL-02, CTRL-16, CTRL-27 | [Docs](https://www.typescriptlang.org/docs) |
| **Tailwind CSS** | `P1` | Mature | `N/A (CSS)` | MIT | Build-time | Consistent responsive styling without CSS cascade drift | CTRL-02, CTRL-16, CTRL-27 | [Docs](https://tailwindcss.com/docs) |
| **Plotly** | `P0` | Mature | `plotly` | MIT | Browser / Python | Exploratory and executive visual analytics in Python and JS | CTRL-02, CTRL-16, CTRL-27 | [Docs](https://plotly.com/python) |
| **Dash** | `P1` | Mature | `dash` | MIT | Container / Cloud | Stateful multi-callback analytical workbenches in Python | CTRL-02, CTRL-16, CTRL-27 | [Docs](https://dash.plotly.com) |
| **Altair** | `P1` | Mature | `altair` | BSD-3-Clause | Browser / Notebook | Concise reproducible statistical charts from DataFrames | CTRL-02, CTRL-16, CTRL-27 | [Docs](https://altair-viz.github.io) |
| **NiceGUI** | `P2` | Growing | `nicegui` | MIT | Container / Self-hosted | Real-time reactive Python tools with WebSocket updates | CTRL-02, CTRL-16, CTRL-27 | [Docs](https://nicegui.io/documentation) |
| **HTMX** | `P2` | Mature | `jinja2 + fastapi` | BSD-2-Clause | Browser / Server | Interactive server-rendered pages without SPA build complexity | CTRL-02, CTRL-16, CTRL-27 | [Docs](https://htmx.org/docs) |

## Backend

| Technology | Priority | Maturity | Python SDK | License | Deployment | Problem Solved | Controls | Docs |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **FastAPI** | `P0` | Mature | `fastapi` | MIT | Container / Serverless | High-throughput typed Python REST APIs with automatic docs | CTRL-01, CTRL-02, CTRL-05, CTRL-15 | [Docs](https://fastapi.tiangolo.com) |
| **Uvicorn** | `P0` | Mature | `uvicorn` | BSD-3-Clause | Container / VM | Serve async Python web applications in dev and production | CTRL-01, CTRL-02, CTRL-05, CTRL-15 | [Docs](https://www.uvicorn.org) |
| **Gunicorn** | `P1` | Mature | `gunicorn` | MIT | Container / VM | Manage multi-worker lifecycle and graceful restarts on Linux | CTRL-01, CTRL-02, CTRL-05, CTRL-15 | [Docs](https://docs.gunicorn.org) |
| **Django** | `P1` | Mature | `django` | BSD-3-Clause | Container / VM | Full-featured transactional web applications and internal portals | CTRL-01, CTRL-02, CTRL-05, CTRL-15 | [Docs](https://docs.djangoproject.com) |
| **Flask** | `P1` | Mature | `flask` | BSD-3-Clause | Container / Serverless | Minimal HTTP services and legacy Python web APIs | CTRL-01, CTRL-02, CTRL-05, CTRL-15 | [Docs](https://flask.palletsprojects.com) |
| **Litestar** | `P2` | Growing | `litestar` | MIT | Container / Cloud | Enterprise async APIs with built-in caching and OpenAPI | CTRL-01, CTRL-02, CTRL-05, CTRL-15 | [Docs](https://docs.litestar.dev) |
| **Celery** | `P1` | Mature | `celery` | BSD-3-Clause | Container / Worker pool | Offload long-running background jobs and scheduled tasks | CTRL-01, CTRL-02, CTRL-05, CTRL-15 | [Docs](https://docs.celeryq.dev) |
| **gRPC** | `P1` | Mature | `grpcio` | Apache-2.0 | Container / Mesh | Low-latency strongly typed microservice-to-microservice calls | CTRL-01, CTRL-02, CTRL-05, CTRL-15 | [Docs](https://grpc.io/docs) |
| **Strawberry GraphQL** | `P2` | Mature | `strawberry-graphql` | MIT | Container / Cloud | Flexible typed API queries aggregating multiple domain models | CTRL-01, CTRL-02, CTRL-05, CTRL-15 | [Docs](https://strawberry.rocks/docs) |
| **Starlette** | `P1` | Mature | `starlette` | BSD-3-Clause | Container / Serverless | Custom middleware, WebSockets, and minimal async services | CTRL-01, CTRL-02, CTRL-05, CTRL-15 | [Docs](https://www.starlette.io) |

## Core Python

| Technology | Priority | Maturity | Python SDK | License | Deployment | Problem Solved | Controls | Docs |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **CPython 3.11+** | `P0` | Mature | `stdlib` | PSF-2.0 | Local / Container / Cloud | General-purpose execution runtime for APIs and data pipelines | CTRL-08, CTRL-12 | [Docs](https://docs.python.org/3/) |
| **Pydantic v2** | `P0` | Mature | `pydantic` | MIT | Library | Enforce strict domain schemas at API and pipeline boundaries | CTRL-08, CTRL-12 | [Docs](https://docs.pydantic.dev) |
| **pydantic-settings** | `P0` | Mature | `pydantic-settings` | MIT | Library | 12-factor validated application settings without ad-hoc os.getenv | CTRL-08, CTRL-12 | [Docs](https://docs.pydantic.dev/latest/concepts/pydantic_settings/) |
| **SQLAlchemy 2.0** | `P0` | Mature | `sqlalchemy` | MIT | Library | Safe parameterized SQL access and unit-of-work persistence | CTRL-08, CTRL-12 | [Docs](https://docs.sqlalchemy.org) |
| **Alembic** | `P0` | Mature | `alembic` | MIT | CLI / CI | Repeatable, auditable forward and rollback DDL migrations | CTRL-08, CTRL-12 | [Docs](https://alembic.sqlalchemy.org) |
| **HTTPX** | `P0` | Mature | `httpx` | BSD-3-Clause | Library | Resilient outbound API calls with timeouts and connection pools | CTRL-08, CTRL-12 | [Docs](https://www.python-httpx.org) |
| **Tenacity** | `P0` | Mature | `tenacity` | Apache-2.0 | Library | Recover cleanly from transient network and cloud API faults | CTRL-08, CTRL-12 | [Docs](https://tenacity.readthedocs.io) |
| **Typer** | `P1` | Mature | `typer` | MIT | CLI | ergonomic operational CLIs with auto-generated help and validation | CTRL-08, CTRL-12 | [Docs](https://typer.tiangolo.com) |
| **uv** | `P0` | Mature | `uv (CLI)` | Apache-2.0 / MIT | Local / CI / Container | Deterministic reproducible Python environments and fast CI builds | CTRL-08, CTRL-12 | [Docs](https://docs.astral.sh/uv/) |
| **attrs** | `P2` | Mature | `attrs` | MIT | Library | High-performance immutable domain objects beyond stdlib dataclasses | CTRL-08, CTRL-12 | [Docs](https://www.attrs.org) |

## Processing

| Technology | Priority | Maturity | Python SDK | License | Deployment | Problem Solved | Controls | Docs |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Polars** | `P0` | Mature | `polars` | MIT | Local / Container / Cloud | Fast single-node columnar ETL with low memory footprint | CTRL-09, CTRL-10, CTRL-22 | [Docs](https://docs.pola.rs) |
| **DuckDB** | `P0` | Mature | `duckdb` | MIT | In-process / Container | Zero-infrastructure SQL analytics over local and cloud Parquet files | CTRL-09, CTRL-10, CTRL-22 | [Docs](https://duckdb.org/docs) |
| **Apache Spark (PySpark)** | `P0` | Mature | `pyspark` | Apache-2.0 | Databricks / K8s / Cloud | Terabyte-scale medallion ETL and lakehouse transformations | CTRL-09, CTRL-10, CTRL-22 | [Docs](https://spark.apache.org/docs/latest/api/python/) |
| **Pandas** | `P0` | Mature | `pandas` | BSD-3-Clause | Local / Notebook | Exploratory analytics, legacy ETL scripts, and ML feature prep | CTRL-09, CTRL-10, CTRL-22 | [Docs](https://pandas.pydata.org/docs) |
| **Apache Arrow (PyArrow)** | `P0` | Mature | `pyarrow` | Apache-2.0 | Library | Interchange columnar buffers across Polars, DuckDB, Spark, and Pandas | CTRL-09, CTRL-10, CTRL-22 | [Docs](https://arrow.apache.org/docs/python/) |
| **NumPy** | `P0` | Mature | `numpy` | BSD-3-Clause | Library | Fast numerical arrays, linear algebra, and vectorized simulation | CTRL-09, CTRL-10, CTRL-22 | [Docs](https://numpy.org/doc) |
| **dbt Core** | `P0` | Mature | `dbt-core` | Apache-2.0 | CLI / CI / Cloud | Modular version-controlled SQL models for analytics engineering | CTRL-09, CTRL-10, CTRL-22 | [Docs](https://docs.getdbt.com) |
| **SQLMesh** | `P1` | Growing | `sqlmesh` | Apache-2.0 | CLI / CI / Cloud | Safe blue-green SQL transformations with column-level impact checks | CTRL-09, CTRL-10, CTRL-22 | [Docs](https://sqlmesh.readthedocs.io) |
| **Ray Data** | `P2` | Mature | `ray` | Apache-2.0 | Cluster / K8s / Cloud | Scale Python UDFs and GPU/CPU batch inference across clusters | CTRL-09, CTRL-10, CTRL-22 | [Docs](https://docs.ray.io/en/latest/data/data.html) |
| **Dask** | `P2` | Mature | `dask` | BSD-3-Clause | Local / Cluster | Scale existing Python numerical workflows across cores or clusters | CTRL-09, CTRL-10, CTRL-22 | [Docs](https://docs.dask.org) |

## Ingestion

| Technology | Priority | Maturity | Python SDK | License | Deployment | Problem Solved | Controls | Docs |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **dlt (data load tool)** | `P0` | Growing | `dlt` | Apache-2.0 | Container / Serverless | Extract REST APIs and databases into Parquet, DuckDB, or warehouses | CTRL-09, CTRL-11, CTRL-14 | [Docs](https://dlthub.com/docs) |
| **Databricks Auto Loader** | `P0` | Mature | `pyspark (cloudFiles)` | Proprietary | Databricks | Exactly-once ingestion of arriving JSON/CSV/Parquet files on ADLS/S3 | CTRL-09, CTRL-11, CTRL-14 | [Docs](https://docs.databricks.com/en/ingestion/cloud-object-storage/auto-loader/) |
| **Azure Data Factory** | `P0` | Mature | `azure-mgmt-datafactory` | Proprietary | Azure PaaS | Enterprise hybrid ingestion from on-prem RDBMS into ADLS Gen2 | CTRL-09, CTRL-11, CTRL-14 | [Docs](https://learn.microsoft.com/en-us/azure/data-factory/) |
| **Debezium** | `P0` | Mature | `confluent-kafka consumer` | Apache-2.0 | Kafka Connect / K8s | Stream row-level inserts/updates/deletes from OLTP DBs with low overhead | CTRL-09, CTRL-11, CTRL-14 | [Docs](https://debezium.io/documentation) |
| **Airbyte** | `P1` | Mature | `pyairbyte` | ELv2 / MIT | Container / Cloud | Standardized connector catalog for SaaS and database sources | CTRL-09, CTRL-11, CTRL-14 | [Docs](https://docs.airbyte.com) |
| **Apache NiFi** | `P2` | Mature | `nipyapi` | Apache-2.0 | VM / K8s | Auditable file and protocol routing across regulated network zones | CTRL-09, CTRL-11, CTRL-14 | [Docs](https://nifi.apache.org/docs.html) |
| **Meltano** | `P2` | Mature | `meltano` | MIT | CLI / Container | Version-controlled declarative Singer ingestion pipelines | CTRL-09, CTRL-11, CTRL-14 | [Docs](https://docs.meltano.com) |
| **Fivetran** | `P1` | Mature | `REST API` | Proprietary | SaaS | Zero-maintenance SaaS ingestion when build effort is not justified | CTRL-09, CTRL-11, CTRL-14 | [Docs](https://fivetran.com/docs) |
| **Lakeflow Connect** | `P1` | Growing | `databricks-sdk` | Proprietary | Databricks SaaS | Governed low-ops ingestion from SQL Server, Salesforce, and Workday | CTRL-09, CTRL-11, CTRL-14 | [Docs](https://docs.databricks.com/en/ingestion/lakeflow-connect/) |
| **SFTPGo / Paramiko SFTP** | `P1` | Mature | `paramiko` | LGPL-2.1 / AGPL | Container / VM | Secure batch file pickup and PGP verification with counterparties | CTRL-09, CTRL-11, CTRL-14 | [Docs](https://docs.paramiko.org) |

## Streaming

| Technology | Priority | Maturity | Python SDK | License | Deployment | Problem Solved | Controls | Docs |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Apache Kafka (KRaft)** | `P0` | Mature | `confluent-kafka` | Apache-2.0 | K8s / Managed Cloud | Decouple producers and consumers with replayable ordered partitions | CTRL-11, CTRL-18, CTRL-25 | [Docs](https://kafka.apache.org/documentation/) |
| **Azure Event Hubs** | `P0` | Mature | `azure-eventhub` | Proprietary | Azure PaaS | Enterprise cloud event streaming integrated with Azure RBAC and Private Link | CTRL-11, CTRL-18, CTRL-25 | [Docs](https://learn.microsoft.com/en-us/azure/event-hubs/) |
| **Apache Flink** | `P0` | Mature | `apache-flink (PyFlink)` | Apache-2.0 | K8s / Managed Cloud | Sub-second windowed fraud detection and exactly-once stream joins | CTRL-11, CTRL-18, CTRL-25 | [Docs](https://nightlies.apache.org/flink/flink-docs-stable/) |
| **Spark Structured Streaming** | `P0` | Mature | `pyspark` | Apache-2.0 | Databricks / K8s | Streaming medallion ingestion directly into Delta Lake tables | CTRL-11, CTRL-18, CTRL-25 | [Docs](https://spark.apache.org/docs/latest/structured-streaming-programming-guide.html) |
| **Confluent Schema Registry** | `P0` | Mature | `confluent-kafka[schemaregistry]` | Confluent Community | Managed / Self-hosted | Prevent breaking producer schema changes from crashing downstream consumers | CTRL-11, CTRL-18, CTRL-25 | [Docs](https://docs.confluent.io/platform/current/schema-registry/) |
| **Redpanda** | `P1` | Mature | `confluent-kafka` | BSL-1.1 | K8s / Cloud | Low tail-latency Kafka workloads with simpler operational footprint | CTRL-11, CTRL-18, CTRL-25 | [Docs](https://docs.redpanda.com) |
| **Redis Streams** | `P1` | Mature | `redis` | RSALv2 / SSPL | Managed / Container | Lightweight intra-service event queues and real-time feature buffers | CTRL-11, CTRL-18, CTRL-25 | [Docs](https://redis.io/docs/latest/develop/data-types/streams/) |
| **NATS JetStream** | `P2` | Mature | `nats-py` | Apache-2.0 | K8s / Edge | Low-overhead microservice messaging and edge telemetry | CTRL-11, CTRL-18, CTRL-25 | [Docs](https://docs.nats.io) |
| **Bytewax** | `P2` | Growing | `bytewax` | Apache-2.0 | Container / K8s | Write real-time Python/ML streaming pipelines without JVM overhead | CTRL-11, CTRL-18, CTRL-25 | [Docs](https://docs.bytewax.io) |
| **RabbitMQ** | `P1` | Mature | `pika / aio-pika` | MPL-2.0 | Container / Managed | Transactional work queues and complex message routing topologies | CTRL-11, CTRL-18, CTRL-25 | [Docs](https://www.rabbitmq.com/docs) |

## Orchestration

| Technology | Priority | Maturity | Python SDK | License | Deployment | Problem Solved | Controls | Docs |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Apache Airflow** | `P0` | Mature | `apache-airflow` | Apache-2.0 | K8s / Managed Cloud | Orchestrate complex cross-cloud batch data pipelines and SLAs | CTRL-13, CTRL-18, CTRL-28 | [Docs](https://airflow.apache.org/docs/) |
| **Dagster** | `P0` | Mature | `dagster` | Apache-2.0 | K8s / Cloud | Asset-centric data engineering with built-in unit testability | CTRL-13, CTRL-18, CTRL-28 | [Docs](https://docs.dagster.io) |
| **Databricks Lakeflow Jobs** | `P0` | Mature | `databricks-sdk` | Proprietary | Databricks SaaS | Schedule notebooks, Python wheels, dbt, and DLT with serverless compute | CTRL-13, CTRL-18, CTRL-28 | [Docs](https://docs.databricks.com/en/jobs/) |
| **Prefect** | `P1` | Mature | `prefect` | Apache-2.0 | Cloud / Self-hosted | Resilient Python data and ML workflows without rigid DAG constraints | CTRL-13, CTRL-18, CTRL-28 | [Docs](https://docs.prefect.io) |
| **Temporal** | `P0` | Mature | `temporalio` | MIT | Cloud / K8s | Fault-tolerant payment sagas, approvals, and compensating transactions | CTRL-13, CTRL-18, CTRL-28 | [Docs](https://docs.temporal.io) |
| **Argo Workflows** | `P1` | Mature | `hera-workflows` | Apache-2.0 | Kubernetes | Run isolated containerized ML/ETL steps directly on AKS/EKS | CTRL-13, CTRL-18, CTRL-28 | [Docs](https://argo-workflows.readthedocs.io) |
| **Azure Durable Functions** | `P2` | Mature | `azure-functions-durable` | MIT | Azure Serverless | Event-driven cloud orchestrations and human approval timeouts | CTRL-13, CTRL-18, CTRL-28 | [Docs](https://learn.microsoft.com/en-us/azure/azure-functions/durable/) |
| **Databricks Lakeflow SDP** | `P0` | Mature | `dlt (Databricks)` | Proprietary | Databricks SaaS | Managed bronze-silver-gold pipelines with built-in quality rules | CTRL-13, CTRL-18, CTRL-28 | [Docs](https://docs.databricks.com/en/dlt/) |
| **Kestra** | `P2` | Growing | `REST API` | Apache-2.0 | Container / K8s | Polyglot infrastructure and data automation with rich triggers | CTRL-13, CTRL-18, CTRL-28 | [Docs](https://kestra.io/docs) |
| **Mage** | `P2` | Growing | `mage-ai` | Apache-2.0 | Container / Cloud | Rapid pipeline prototyping combining notebooks and scheduling | CTRL-13, CTRL-18, CTRL-28 | [Docs](https://docs.mage.ai) |

## Storage

| Technology | Priority | Maturity | Python SDK | License | Deployment | Problem Solved | Controls | Docs |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **PostgreSQL** | `P0` | Mature | `psycopg / asyncpg` | PostgreSQL | Managed Cloud / Container | Primary OLTP store for banking ledgers, API state, and audit logs | CTRL-06, CTRL-07, CTRL-19, CTRL-20 | [Docs](https://www.postgresql.org/docs/) |
| **Delta Lake** | `P0` | Mature | `delta-spark / deltalake` | Apache-2.0 | ADLS / S3 / GCS | Reliable transactional analytics over cloud object storage | CTRL-06, CTRL-07, CTRL-19, CTRL-20 | [Docs](https://docs.delta.io) |
| **Apache Iceberg** | `P0` | Mature | `pyiceberg` | Apache-2.0 | S3 / ADLS / GCS | Multi-engine lakehouse interoperability across Spark, Trino, Snowflake | CTRL-06, CTRL-07, CTRL-19, CTRL-20 | [Docs](https://iceberg.apache.org/docs/latest/) |
| **Azure Data Lake Storage Gen2** | `P0` | Mature | `azure-storage-file-datalake` | Proprietary | Azure PaaS | Petabyte-scale durable lakehouse storage with POSIX ACLs and CMK | CTRL-06, CTRL-07, CTRL-19, CTRL-20 | [Docs](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-introduction) |
| **SQLite** | `P0` | Mature | `sqlite3 (stdlib)` | Public Domain | Embedded | Zero-dependency local testing, edge caches, and portable demos | CTRL-06, CTRL-07, CTRL-19, CTRL-20 | [Docs](https://www.sqlite.org/docs.html) |
| **Redis** | `P0` | Mature | `redis` | RSALv2 / SSPL | Managed Cloud / Container | Sub-millisecond API response caching and distributed idempotency keys | CTRL-06, CTRL-07, CTRL-19, CTRL-20 | [Docs](https://redis.io/docs/) |
| **Valkey** | `P1` | Growing | `valkey / redis` | BSD-3-Clause | Managed / Container | Permissive open-source in-memory cache and data structure server | CTRL-06, CTRL-07, CTRL-19, CTRL-20 | [Docs](https://valkey.io/documentation/) |
| **ClickHouse** | `P1` | Mature | `clickhouse-connect` | Apache-2.0 | Cloud / K8s | Sub-second aggregations over billions of telemetry and trade rows | CTRL-06, CTRL-07, CTRL-19, CTRL-20 | [Docs](https://clickhouse.com/docs) |
| **pgvector** | `P1` | Mature | `pgvector` | PostgreSQL | PostgreSQL Extension | Co-locate RAG embeddings with transactional metadata in PostgreSQL | CTRL-06, CTRL-07, CTRL-19, CTRL-20 | [Docs](https://github.com/pgvector/pgvector) |
| **Microsoft OneLake** | `P1` | Growing | `azure-storage-file-datalake` | Proprietary | Microsoft Fabric SaaS | Single-copy enterprise analytics across Fabric workspaces and shortcuts | CTRL-06, CTRL-07, CTRL-19, CTRL-20 | [Docs](https://learn.microsoft.com/en-us/fabric/onelake/) |

## Governance

| Technology | Priority | Maturity | Python SDK | License | Deployment | Problem Solved | Controls | Docs |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Databricks Unity Catalog** | `P0` | Mature | `databricks-sdk` | Proprietary | Databricks SaaS | Fine-grained RBAC, row/column masking, and automated column lineage | CTRL-03, CTRL-07, CTRL-12, CTRL-21 | [Docs](https://docs.databricks.com/en/data-governance/unity-catalog/) |
| **OpenLineage** | `P0` | Mature | `openlineage-python` | Apache-2.0 | Spec / Sidecar | Cross-tool lineage graph across Airflow, Spark, dbt, and Python ETL | CTRL-03, CTRL-07, CTRL-12, CTRL-21 | [Docs](https://openlineage.io/docs) |
| **Microsoft Purview** | `P0` | Mature | `azure-purview-catalog` | Proprietary | Azure SaaS | Regulatory asset inventory, sensitivity labels, and DLP policies | CTRL-03, CTRL-07, CTRL-12, CTRL-21 | [Docs](https://learn.microsoft.com/en-us/purview/) |
| **DataHub** | `P1` | Mature | `acryl-datahub` | Apache-2.0 | K8s / Cloud | Unified search, ownership, and glossary across heterogeneous stacks | CTRL-03, CTRL-07, CTRL-12, CTRL-21 | [Docs](https://datahubproject.io/docs/) |
| **OpenMetadata** | `P1` | Mature | `openmetadata-ingestion` | Apache-2.0 | K8s / Container | Centralized schema catalog, data quality tests, and ownership tracking | CTRL-03, CTRL-07, CTRL-12, CTRL-21 | [Docs](https://docs.open-metadata.org) |
| **Open Data Contract Standard (ODCS)** | `P0` | Growing | `datacontract-cli` | Apache-2.0 | Git / CI | Formalize schema, quality, security, and support expectations in Git | CTRL-03, CTRL-07, CTRL-12, CTRL-21 | [Docs](https://bitol-io.github.io/open-data-contract-standard/) |
| **Apache Polaris (Incubating)** | `P1` | Growing | `pyiceberg` | Apache-2.0 | Container / K8s | Vendor-neutral multi-engine governance for Apache Iceberg tables | CTRL-03, CTRL-07, CTRL-12, CTRL-21 | [Docs](https://polaris.apache.org) |
| **Microsoft Presidio** | `P0` | Mature | `presidio-analyzer` | MIT | Library / Container | Detect and redact PAN, IBAN, SSN, and emails before logs or LLMs | CTRL-03, CTRL-07, CTRL-12, CTRL-21 | [Docs](https://microsoft.github.io/presidio/) |
| **Open Policy Agent (OPA)** | `P1` | Mature | `REST API / opa-python` | Apache-2.0 | Sidecar / Library / CI | Decouple policy-as-code authorization and compliance guardrails | CTRL-03, CTRL-07, CTRL-12, CTRL-21 | [Docs](https://www.openpolicyagent.org/docs/) |
| **Marquez** | `P2` | Mature | `openlineage-python` | Apache-2.0 | Container / K8s | Store and visualize job runs, dataset versions, and lineage graphs | CTRL-03, CTRL-07, CTRL-12, CTRL-21 | [Docs](https://marquezproject.ai/docs/) |

## Quality

| Technology | Priority | Maturity | Python SDK | License | Deployment | Problem Solved | Controls | Docs |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Pandera** | `P0` | Mature | `pandera` | MIT | Library | Enforce column types, bounds, and domain invariants in Python ETL | CTRL-09, CTRL-10, CTRL-23 | [Docs](https://pandera.readthedocs.io) |
| **Great Expectations** | `P0` | Mature | `great-expectations` | Apache-2.0 | Library / CI | Audit-ready validation reports and quarantine routing for batch data | CTRL-09, CTRL-10, CTRL-23 | [Docs](https://docs.greatexpectations.io) |
| **Soda Core** | `P1` | Mature | `soda-core` | Apache-2.0 | CLI / Library | Readable freshness, volume, and schema checks embedded in pipelines | CTRL-09, CTRL-10, CTRL-23 | [Docs](https://docs.soda.io) |
| **dbt Tests & Elementary** | `P0` | Mature | `dbt-core` | Apache-2.0 | CLI / Warehouse | Catch null keys, referential breaks, and metric drift in warehouse models | CTRL-09, CTRL-10, CTRL-23 | [Docs](https://docs.getdbt.com/docs/build/data-tests) |
| **Datafold / data-diff** | `P1` | Mature | `data-diff` | MIT | CLI / CI | Prove zero discrepancy during legacy warehouse cutovers and refactors | CTRL-09, CTRL-10, CTRL-23 | [Docs](https://docs.datafold.com) |
| **Patito** | `P2` | Growing | `patito` | MIT | Library | Reuse Pydantic domain models directly on Polars DataFrames | CTRL-09, CTRL-10, CTRL-23 | [Docs](https://patito.readthedocs.io) |
| **JSON Schema** | `P0` | Mature | `jsonschema` | MIT | Library / CI | Language-agnostic API and event contract verification | CTRL-09, CTRL-10, CTRL-23 | [Docs](https://json-schema.org/specification) |
| **Monte Carlo** | `P2` | Mature | `pycarlo` | Proprietary | SaaS | Automated incident triage across large multi-team warehouses | CTRL-09, CTRL-10, CTRL-23 | [Docs](https://docs.getmontecarlo.com) |
| **Apache Deequ / PyDeequ** | `P2` | Mature | `pydeequ` | Apache-2.0 | Spark / Databricks | Compute scalable completeness and distribution constraints on petabyte tables | CTRL-09, CTRL-10, CTRL-23 | [Docs](https://pydeequ.readthedocs.io) |
| **Frictionless Framework** | `P2` | Mature | `frictionless` | MIT | Library / CLI | Validate partner file drops against declarative tabular schemas | CTRL-09, CTRL-10, CTRL-23 | [Docs](https://framework.frictionlessdata.io) |

## Security

| Technology | Priority | Maturity | Python SDK | License | Deployment | Problem Solved | Controls | Docs |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Microsoft Entra ID (OIDC)** | `P0` | Mature | `azure-identity / msal` | Proprietary | Azure SaaS | Keyless OIDC authentication for users, APIs, and GitHub/Azure pipelines | CTRL-01, CTRL-04, CTRL-06, CTRL-24 | [Docs](https://learn.microsoft.com/en-us/entra/identity/) |
| **Azure Key Vault** | `P0` | Mature | `azure-keyvault-secrets` | Proprietary | Azure PaaS | Centralize secret lifecycle, CMK encryption keys, and rotation audit logs | CTRL-01, CTRL-04, CTRL-06, CTRL-24 | [Docs](https://learn.microsoft.com/en-us/azure/key-vault/) |
| **HashiCorp Vault** | `P1` | Mature | `hvac` | BSL-1.1 | K8s / Cloud | Issue ephemeral DB credentials and transit encryption across hybrid clouds | CTRL-01, CTRL-04, CTRL-06, CTRL-24 | [Docs](https://developer.hashicorp.com/vault/docs) |
| **Python cryptography** | `P0` | Mature | `cryptography` | Apache-2.0 / BSD | Library | Implement envelope encryption, digital signatures, and TLS cert verification | CTRL-01, CTRL-04, CTRL-06, CTRL-24 | [Docs](https://cryptography.io/en/latest/) |
| **PyJWT** | `P0` | Mature | `pyjwt` | MIT | Library | Verify stateless bearer tokens with strict algorithm and audience checks | CTRL-01, CTRL-04, CTRL-06, CTRL-24 | [Docs](https://pyjwt.readthedocs.io) |
| **Authlib** | `P1` | Mature | `authlib` | BSD-3-Clause | Library | Build standards-compliant OAuth2/OIDC clients and resource servers | CTRL-01, CTRL-04, CTRL-06, CTRL-24 | [Docs](https://docs.authlib.org) |
| **Keycloak** | `P1` | Mature | `python-keycloak` | Apache-2.0 | Container / K8s | Self-hosted identity provider for local dev parity and air-gapped estates | CTRL-01, CTRL-04, CTRL-06, CTRL-24 | [Docs](https://www.keycloak.org/documentation) |
| **Argon2 (argon2-cffi)** | `P1` | Mature | `argon2-cffi` | MIT | Library | Hash local service credentials resistant to GPU/ASIC brute-force attacks | CTRL-01, CTRL-04, CTRL-06, CTRL-24 | [Docs](https://argon2-cffi.readthedocs.io) |
| **SOPS (Secrets OPerationS)** | `P2` | Mature | `CLI` | MPL-2.0 | CLI / CI | Store encrypted non-prod config safely in GitOps repositories | CTRL-01, CTRL-04, CTRL-06, CTRL-24 | [Docs](https://getsops.io) |
| **External Secrets Operator** | `P1` | Mature | `K8s CRD` | Apache-2.0 | Kubernetes | Avoid committing Kubernetes Secret manifests while keeping rotation automated | CTRL-01, CTRL-04, CTRL-06, CTRL-24 | [Docs](https://external-secrets.io) |

## Network and API

| Technology | Priority | Maturity | Python SDK | License | Deployment | Problem Solved | Controls | Docs |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Azure Private Link** | `P0` | Mature | `azure-mgmt-network` | Proprietary | Azure Networking | Eliminate public internet exposure for ADLS, Key Vault, and PostgreSQL | CTRL-05, CTRL-15, CTRL-29 | [Docs](https://learn.microsoft.com/en-us/azure/private-link/) |
| **Azure API Management** | `P0` | Mature | `azure-mgmt-apimanagement` | Proprietary | Azure PaaS | Centralize external and partner banking API policies and developer portals | CTRL-05, CTRL-15, CTRL-29 | [Docs](https://learn.microsoft.com/en-us/azure/api-management/) |
| **Cloudflare WAF & Zero Trust** | `P0` | Mature | `cloudflare` | Proprietary | Edge SaaS | Protect public web portals and APIs at the network edge | CTRL-05, CTRL-15, CTRL-29 | [Docs](https://developers.cloudflare.com) |
| **NGINX** | `P1` | Mature | `N/A (C)` | BSD-2-Clause | Container / VM / K8s | Ingress routing, static asset serving, and rate limiting | CTRL-05, CTRL-15, CTRL-29 | [Docs](https://nginx.org/en/docs/) |
| **Envoy Proxy** | `P1` | Mature | `N/A (C++)` | Apache-2.0 | K8s / Sidecar | Programmable service mesh data plane and resilient API ingress | CTRL-05, CTRL-15, CTRL-29 | [Docs](https://www.envoyproxy.io/docs/) |
| **Cilium** | `P1` | Mature | `K8s CNI` | Apache-2.0 | Kubernetes | Enforce zero-trust pod-to-pod identity policies with low kernel overhead | CTRL-05, CTRL-15, CTRL-29 | [Docs](https://docs.cilium.io) |
| **Kong Gateway** | `P2` | Mature | `REST Admin API` | Apache-2.0 | K8s / Container | Self-hosted or hybrid API management across Kubernetes clusters | CTRL-05, CTRL-15, CTRL-29 | [Docs](https://docs.konghq.com) |
| **OpenAPI 3.1** | `P0` | Mature | `fastapi / openapi-core` | Apache-2.0 | Spec | Generate SDKs, contract tests, and interactive API docs from code | CTRL-05, CTRL-15, CTRL-29 | [Docs](https://spec.openapis.org/oas/latest.html) |
| **AsyncAPI** | `P1` | Mature | `Spec / CLI` | Apache-2.0 | Spec | Document and validate event topics, schemas, and consumer contracts | CTRL-05, CTRL-15, CTRL-29 | [Docs](https://www.asyncapi.com/docs) |
| **Tailscale / WireGuard** | `P2` | Mature | `CLI / API` | BSD-3-Clause / GPL-2.0 | Endpoint / Cloud | Secure developer access to private bastion or staging networks | CTRL-05, CTRL-15, CTRL-29 | [Docs](https://tailscale.com/kb) |

## DevSecOps

| Technology | Priority | Maturity | Python SDK | License | Deployment | Problem Solved | Controls | Docs |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **GitHub Actions** | `P0` | Mature | `REST / gh CLI` | Proprietary | SaaS / Self-hosted runners | Automate lint, test, security scans, and gated production deployments | CTRL-17, CTRL-26, CTRL-30 | [Docs](https://docs.github.com/en/actions) |
| **Azure Pipelines** | `P0` | Mature | `azure-devops` | Proprietary | Azure DevOps / Self-hosted | Multi-stage banking releases with maker-checker environment approvals | CTRL-17, CTRL-26, CTRL-30 | [Docs](https://learn.microsoft.com/en-us/azure/devops/pipelines/) |
| **Argo CD** | `P0` | Mature | `REST / argocd CLI` | Apache-2.0 | Kubernetes | Continuously reconcile cluster manifests against signed Git commits | CTRL-17, CTRL-26, CTRL-30 | [Docs](https://argo-cd.readthedocs.io) |
| **Bandit** | `P0` | Mature | `bandit` | Apache-2.0 | CLI / CI | Detect hardcoded secrets, unsafe pickle/yaml, and SQL injection patterns | CTRL-17, CTRL-26, CTRL-30 | [Docs](https://bandit.readthedocs.io) |
| **Semgrep** | `P0` | Mature | `semgrep` | LGPL-2.1 | CLI / CI | Enforce custom banking security invariants across Python, SQL, and IaC | CTRL-17, CTRL-26, CTRL-30 | [Docs](https://semgrep.dev/docs/) |
| **Gitleaks** | `P0` | Mature | `CLI / pre-commit` | MIT | Local / CI | Block accidental commits of API keys, tokens, and private keys | CTRL-17, CTRL-26, CTRL-30 | [Docs](https://github.com/gitleaks/gitleaks) |
| **Checkov** | `P0` | Mature | `checkov` | Apache-2.0 | CLI / CI | Catch public storage buckets, root containers, and missing encryption pre-apply | CTRL-17, CTRL-26, CTRL-30 | [Docs](https://www.checkov.io) |
| **SonarQube** | `P1` | Mature | `REST API` | LGPL-3.0 / Commercial | Self-hosted / Cloud | Centralized enterprise quality gates and audit reporting across repos | CTRL-17, CTRL-26, CTRL-30 | [Docs](https://docs.sonarsource.com/sonarqube/) |
| **ServiceNow Change API** | `P0` | Mature | `REST API` | Proprietary | Enterprise SaaS | Enforce regulated change tickets and freeze windows in CD pipelines | CTRL-17, CTRL-26, CTRL-30 | [Docs](https://developer.servicenow.com) |
| **Flagger** | `P2` | Mature | `K8s CRD` | Apache-2.0 | Kubernetes | Automate metric-driven traffic shifting and instant rollback on SLO breach | CTRL-17, CTRL-26, CTRL-30 | [Docs](https://docs.flagger.app) |

## Supply chain

| Technology | Priority | Maturity | Python SDK | License | Deployment | Problem Solved | Controls | Docs |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Trivy** | `P0` | Mature | `CLI` | Apache-2.0 | CLI / CI / K8s | Scan container images, lockfiles, and Kubernetes manifests in CI | CTRL-17, CTRL-26, CTRL-31 | [Docs](https://trivy.dev/latest/) |
| **Sigstore Cosign** | `P0` | Mature | `CLI` | Apache-2.0 | CI / Admission | Guarantee deployed container images were built by trusted CI workflows | CTRL-17, CTRL-26, CTRL-31 | [Docs](https://docs.sigstore.dev/cosign/overview/) |
| **Syft** | `P0` | Mature | `CLI` | Apache-2.0 | CLI / CI | Produce auditable software bills of materials for every release artifact | CTRL-17, CTRL-26, CTRL-31 | [Docs](https://github.com/anchore/syft) |
| **pip-audit** | `P0` | Mature | `pip-audit` | Apache-2.0 | CLI / CI | Fail CI builds when direct or transitive Python packages carry known CVEs | CTRL-17, CTRL-26, CTRL-31 | [Docs](https://pypi.org/project/pip-audit/) |
| **CycloneDX** | `P0` | Mature | `cyclonedx-bom` | Apache-2.0 | Spec / Library | Standardize dependency and vulnerability disclosure for enterprise audits | CTRL-17, CTRL-26, CTRL-31 | [Docs](https://cyclonedx.org/docs/) |
| **SLSA Provenance** | `P1` | Mature | `GitHub attest-build-provenance` | Apache-2.0 | CI / Registry | Provide tamper-evident attestation linking binaries to source commits | CTRL-17, CTRL-26, CTRL-31 | [Docs](https://slsa.dev) |
| **Renovate** | `P1` | Mature | `App / CLI` | AGPL-3.0 | CI / SaaS | Keep pinned actions, base images, and Python packages patched continuously | CTRL-17, CTRL-26, CTRL-31 | [Docs](https://docs.renovatebot.com) |
| **Dependabot** | `P1` | Mature | `GitHub native` | Proprietary | GitHub SaaS | Low-friction dependency security patching for GitHub repositories | CTRL-17, CTRL-26, CTRL-31 | [Docs](https://docs.github.com/en/code-security/dependabot) |
| **Grype** | `P2` | Mature | `CLI` | Apache-2.0 | CLI / CI | Scan Syft-generated SBOMs offline without re-pulling container layers | CTRL-17, CTRL-26, CTRL-31 | [Docs](https://github.com/anchore/grype) |
| **Kyverno** | `P1` | Mature | `K8s CRD` | Apache-2.0 | Kubernetes | Block unsigned images and privileged pods at AKS admission time | CTRL-17, CTRL-26, CTRL-31 | [Docs](https://kyverno.io/docs/) |

## Infrastructure

| Technology | Priority | Maturity | Python SDK | License | Deployment | Problem Solved | Controls | Docs |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Docker** | `P0` | Mature | `docker` | Apache-2.0 | Local / CI / Cloud | Package reproducible non-root Python API and UI runtime images | CTRL-19, CTRL-20, CTRL-29 | [Docs](https://docs.docker.com) |
| **Kubernetes (AKS)** | `P0` | Mature | `kubernetes` | Apache-2.0 | Azure AKS / Cloud | Run stateless APIs, workers, and ingress with HPA and NetworkPolicies | CTRL-19, CTRL-20, CTRL-29 | [Docs](https://kubernetes.io/docs/) |
| **Terraform** | `P0` | Mature | `CLI / CDKTF` | BSL-1.1 | CLI / CI | Provision auditable Azure Key Vault, ADLS Gen2, and Private Endpoints | CTRL-19, CTRL-20, CTRL-29 | [Docs](https://developer.hashicorp.com/terraform/docs) |
| **OpenTofu** | `P1` | Mature | `CLI` | MPL-2.0 | CLI / CI | Open-source HCL IaC with state encryption and Terraform compatibility | CTRL-19, CTRL-20, CTRL-29 | [Docs](https://opentofu.org/docs/) |
| **Pulumi** | `P0` | Mature | `pulumi` | Apache-2.0 | CLI / CI / Cloud | Provision cloud resources using Python typing, loops, and pytest unit tests | CTRL-19, CTRL-20, CTRL-29 | [Docs](https://www.pulumi.com/docs/) |
| **Azure Bicep** | `P0` | Mature | `az bicep CLI` | MIT | Azure CLI / CI | Zero-state-file Azure resource provisioning with day-zero API coverage | CTRL-19, CTRL-20, CTRL-29 | [Docs](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/) |
| **Databricks Asset Bundles (DABs)** | `P0` | Mature | `databricks CLI` | Apache-2.0 | Databricks / CI | Promote versioned Databricks pipelines cleanly across dev, stage, and prod | CTRL-19, CTRL-20, CTRL-29 | [Docs](https://docs.databricks.com/en/dev-tools/bundles/) |
| **Helm** | `P1` | Mature | `CLI` | Apache-2.0 | Kubernetes / CI | Version and parameterize multi-environment Kubernetes releases | CTRL-19, CTRL-20, CTRL-29 | [Docs](https://helm.sh/docs/) |
| **Azure Container Apps** | `P1` | Mature | `azure-mgmt-appcontainers` | Proprietary | Azure PaaS | Run APIs and event consumers without managing AKS control-plane upgrades | CTRL-19, CTRL-20, CTRL-29 | [Docs](https://learn.microsoft.com/en-us/azure/container-apps/) |
| **Kustomize** | `P1` | Mature | `kubectl -k` | Apache-2.0 | Kubernetes / CI | Maintain clean base-plus-environment Kubernetes patches without Go templates | CTRL-19, CTRL-20, CTRL-29 | [Docs](https://kustomize.io) |

## Testing

| Technology | Priority | Maturity | Python SDK | License | Deployment | Problem Solved | Controls | Docs |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **pytest** | `P0` | Mature | `pytest` | MIT | Local / CI | Primary test runner for unit, integration, security, and benchmark suites | CTRL-09, CTRL-17, CTRL-32 | [Docs](https://docs.pytest.org) |
| **Hypothesis** | `P0` | Mature | `hypothesis` | MPL-2.0 | Library | Discover boundary bugs in Decimal ledger math, parsers, and state machines | CTRL-09, CTRL-17, CTRL-32 | [Docs](https://hypothesis.readthedocs.io) |
| **pytest-asyncio** | `P0` | Mature | `pytest-asyncio` | Apache-2.0 | Library | Test async endpoints, background coroutines, and concurrency limits cleanly | CTRL-09, CTRL-17, CTRL-32 | [Docs](https://pytest-asyncio.readthedocs.io) |
| **pytest-cov** | `P0` | Mature | `pytest-cov` | MIT | Library / CI | Enforce test coverage thresholds in CI quality gates | CTRL-09, CTRL-17, CTRL-32 | [Docs](https://pytest-cov.readthedocs.io) |
| **Testcontainers Python** | `P0` | Mature | `testcontainers` | Apache-2.0 | Local / CI | Run real PostgreSQL, Redis, or Kafka integration tests without mocks | CTRL-09, CTRL-17, CTRL-32 | [Docs](https://testcontainers-python.readthedocs.io) |
| **Locust** | `P1` | Mature | `locust` | MIT | Local / Container | Measure API throughput, p95/p99 latency, and connection pool saturation | CTRL-09, CTRL-17, CTRL-32 | [Docs](https://docs.locust.io) |
| **Playwright** | `P1` | Mature | `playwright` | Apache-2.0 | Local / CI | Verify critical analyst and banking portal workflows end-to-end | CTRL-09, CTRL-17, CTRL-32 | [Docs](https://playwright.dev/python/) |
| **Schemathesis** | `P1` | Mature | `schemathesis` | MIT | CLI / Library | Detect 500 errors and schema violations across FastAPI routes automatically | CTRL-09, CTRL-17, CTRL-32 | [Docs](https://schemathesis.readthedocs.io) |
| **respx** | `P1` | Mature | `respx` | BSD-3-Clause | Library | Simulate upstream partner APIs, retries, and 429/503 failures offline | CTRL-09, CTRL-17, CTRL-32 | [Docs](https://lundberg.github.io/respx/) |
| **Faker** | `P1` | Mature | `faker` | MIT | Library | Generate non-production synthetic banking datasets with zero real PII | CTRL-09, CTRL-17, CTRL-32 | [Docs](https://faker.readthedocs.io) |

## Code quality

| Technology | Priority | Maturity | Python SDK | License | Deployment | Problem Solved | Controls | Docs |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Ruff** | `P0` | Mature | `ruff` | MIT | Local / CI | Enforce consistent style, bugbear checks, and modern Python syntax in ms | CTRL-17, CTRL-26 | [Docs](https://docs.astral.sh/ruff/) |
| **Mypy** | `P0` | Mature | `mypy` | MIT | Local / CI | Prevent NoneType dereferences and contract bugs before runtime | CTRL-17, CTRL-26 | [Docs](https://mypy.readthedocs.io) |
| **Pyright** | `P1` | Mature | `pyright` | MIT | IDE / CI | Instant IDE type diagnostics and strict CI type verification | CTRL-17, CTRL-26 | [Docs](https://microsoft.github.io/pyright/) |
| **pre-commit** | `P0` | Mature | `pre-commit` | MIT | Local / CI | Shift quality and security checks left before commits enter Git history | CTRL-17, CTRL-26 | [Docs](https://pre-commit.com) |
| **SQLFluff** | `P0` | Mature | `sqlfluff` | MIT | CLI / CI | Keep large SQL analytics codebases consistent and reviewable | CTRL-17, CTRL-26 | [Docs](https://docs.sqlfluff.com) |
| **Radon** | `P2` | Mature | `radon` | MIT | CLI / CI | Flag overly complex business logic functions for refactoring | CTRL-17, CTRL-26 | [Docs](https://radon.readthedocs.io) |
| **Vulture** | `P2` | Mature | `vulture` | MIT | CLI / CI | Eliminate dead code that increases audit and maintenance surface | CTRL-17, CTRL-26 | [Docs](https://github.com/jendrikseipp/vulture) |
| **Deptry** | `P1` | Mature | `deptry` | MIT | CLI / CI | Keep pyproject.toml lean and prevent missing runtime dependency bugs | CTRL-17, CTRL-26 | [Docs](https://deptry.com) |
| **EditorConfig** | `P1` | Mature | `Config file` | BSD-2-Clause | Repo root | Eliminate noisy whitespace diffs across macOS, Linux, and Windows devs | CTRL-17, CTRL-26 | [Docs](https://editorconfig.org) |
| **Codespell** | `P2` | Mature | `codespell` | GPL-2.0 | CLI / CI | Keep public documentation and API field names free of spelling defects | CTRL-17, CTRL-26 | [Docs](https://github.com/codespell-project/codespell) |

## Observability

| Technology | Priority | Maturity | Python SDK | License | Deployment | Problem Solved | Controls | Docs |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **OpenTelemetry** | `P0` | Mature | `opentelemetry-sdk` | Apache-2.0 | Library / Collector | Instrument FastAPI, SQLAlchemy, and ETL jobs without vendor lock-in | CTRL-13, CTRL-14, CTRL-28 | [Docs](https://opentelemetry.io/docs/languages/python/) |
| **structlog** | `P0` | Mature | `structlog` | Apache-2.0 / MIT | Library | Emit machine-parseable audit logs with request IDs and PII redaction | CTRL-13, CTRL-14, CTRL-28 | [Docs](https://www.structlog.org) |
| **Prometheus** | `P0` | Mature | `prometheus-client` | Apache-2.0 | K8s / Cloud | Track golden signals (latency, traffic, errors, saturation) and SLOs | CTRL-13, CTRL-14, CTRL-28 | [Docs](https://prometheus.io/docs/) |
| **Grafana** | `P0` | Mature | `REST API` | AGPL-3.0 | Cloud / K8s | Executive SLO dashboards, incident drill-downs, and alert routing | CTRL-13, CTRL-14, CTRL-28 | [Docs](https://grafana.com/docs/) |
| **Azure Monitor / Log Analytics** | `P0` | Mature | `azure-monitor-opentelemetry` | Proprietary | Azure PaaS | Centralize AKS, Key Vault, ADLS, and Databricks audit logs in Azure | CTRL-13, CTRL-14, CTRL-28 | [Docs](https://learn.microsoft.com/en-us/azure/azure-monitor/) |
| **Grafana Loki** | `P1` | Mature | `OTLP / Promtail` | AGPL-3.0 | K8s / Cloud | Query structured JSON application logs alongside Prometheus metrics | CTRL-13, CTRL-14, CTRL-28 | [Docs](https://grafana.com/docs/loki/latest/) |
| **Grafana Tempo / Jaeger** | `P1` | Mature | `opentelemetry-exporter-otlp` | AGPL-3.0 / Apache-2.0 | K8s / Cloud | Diagnose cross-service latency bottlenecks across API, DB, and queues | CTRL-13, CTRL-14, CTRL-28 | [Docs](https://grafana.com/docs/tempo/latest/) |
| **Sentry** | `P1` | Mature | `sentry-sdk` | FSL-1.1 | SaaS / Self-hosted | Catch unhandled Python and frontend exceptions with release context | CTRL-13, CTRL-14, CTRL-28 | [Docs](https://docs.sentry.io/platforms/python/) |
| **PagerDuty** | `P1` | Mature | `pdpyras` | Proprietary | SaaS | Route critical SLO breaches and failed regulatory batch cutoffs to SREs | CTRL-13, CTRL-14, CTRL-28 | [Docs](https://developer.pagerduty.com) |
| **Vector** | `P2` | Mature | `N/A (Rust)` | MPL-2.0 | Sidecar / DaemonSet | Scrub PII fields and route logs/metrics to SIEM and archive storage | CTRL-13, CTRL-14, CTRL-28 | [Docs](https://vector.dev/docs/) |

## Profiling

| Technology | Priority | Maturity | Python SDK | License | Deployment | Problem Solved | Controls | Docs |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **cProfile & pstats** | `P0` | Mature | `cProfile (stdlib)` | PSF-2.0 | Local / CLI | Identify CPU-hot functions and call-graph bottlenecks with zero deps | CTRL-22, CTRL-25 | [Docs](https://docs.python.org/3/library/profile.html) |
| **tracemalloc** | `P0` | Mature | `tracemalloc (stdlib)` | PSF-2.0 | Local / CI | Measure peak KiB allocations and pinpoint memory leaks in tests/CI | CTRL-22, CTRL-25 | [Docs](https://docs.python.org/3/library/tracemalloc.html) |
| **py-spy** | `P0` | Mature | `py-spy` | MIT | CLI / Container | Profile production-like APIs and ETL workers without code changes | CTRL-22, CTRL-25 | [Docs](https://github.com/benfred/py-spy) |
| **Memray** | `P0` | Mature | `memray` | Apache-2.0 | Linux / macOS CLI | Diagnose native extension leaks in PyArrow, Polars, or NumPy workloads | CTRL-22, CTRL-25 | [Docs](https://bloomberg.github.io/memray/) |
| **Scalene** | `P1` | Mature | `scalene` | Apache-2.0 | CLI | Reveal whether bottlenecks live in Python loops or C/Rust kernels | CTRL-22, CTRL-25 | [Docs](https://github.com/plasma-umass/scalene) |
| **pytest-benchmark** | `P1` | Mature | `pytest-benchmark` | BSD-2-Clause | Local / CI | Detect performance regressions across PRs with reproducible histograms | CTRL-22, CTRL-25 | [Docs](https://pytest-benchmark.readthedocs.io) |
| **Spark UI / Event Logs** | `P0` | Mature | `Spark History Server` | Apache-2.0 | Databricks / Cluster | Triage skew, broadcast traps, and Executor OOM 137 in lakehouse jobs | CTRL-22, CTRL-25 | [Docs](https://spark.apache.org/docs/latest/web-ui.html) |
| **EXPLAIN ANALYZE (SQL)** | `P0` | Mature | `psycopg / duckdb` | Standard | RDBMS / OLAP | Verify index scans, join strategies, and eliminate full table scans | CTRL-22, CTRL-25 | [Docs](https://www.postgresql.org/docs/current/sql-explain.html) |
| **hyperfine** | `P2` | Mature | `CLI` | Apache-2.0 / MIT | Local / CI | Compare CLI scripts, data pipelines, and build tools accurately | CTRL-22, CTRL-25 | [Docs](https://github.com/sharkdp/hyperfine) |
| **SnakeViz** | `P2` | Mature | `snakeviz` | BSD-3-Clause | Local Browser | Explore deep Python call hierarchies visually during optimization | CTRL-22, CTRL-25 | [Docs](https://jiffyclub.github.io/snakeviz/) |

## AI engineering

| Technology | Priority | Maturity | Python SDK | License | Deployment | Problem Solved | Controls | Docs |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **PydanticAI** | `P0` | Growing | `pydantic-ai` | MIT | Library / API | Build auditable banking assistants with strict Pydantic response schemas | CTRL-16, CTRL-24, CTRL-32 | [Docs](https://ai.pydantic.dev) |
| **LangGraph** | `P1` | Mature | `langgraph` | MIT | Library / Cloud | Control deterministic human-in-the-loop approvals and tool routing | CTRL-16, CTRL-24, CTRL-32 | [Docs](https://langchain-ai.github.io/langgraph/) |
| **OpenAI / Azure OpenAI SDK** | `P0` | Mature | `openai` | MIT (SDK) | Azure PaaS / SaaS | Access frontier LLMs inside Azure enterprise compliance boundaries | CTRL-16, CTRL-24, CTRL-32 | [Docs](https://learn.microsoft.com/en-us/azure/ai-services/openai/) |
| **Google GenAI SDK** | `P0` | Mature | `google-genai` | Apache-2.0 | Cloud / Vertex AI | Build multimodal document analysis and grounded enterprise assistants | CTRL-16, CTRL-24, CTRL-32 | [Docs](https://googleapis.github.io/python-genai/) |
| **MLflow** | `P0` | Mature | `mlflow` | Apache-2.0 | Databricks / Self-hosted | Govern prompt versions, eval metrics, and model lineage in Databricks | CTRL-16, CTRL-24, CTRL-32 | [Docs](https://mlflow.org/docs/latest/) |
| **Promptfoo** | `P0` | Mature | `CLI` | MIT | Local / CI | Test prompt-injection defenses, hallucination rates, and latency in CI | CTRL-16, CTRL-24, CTRL-32 | [Docs](https://www.promptfoo.dev/docs/intro/) |
| **Langfuse** | `P1` | Mature | `langfuse` | MIT | Self-hosted / Cloud | Audit every prompt, retrieved chunk, token count, and user feedback | CTRL-16, CTRL-24, CTRL-32 | [Docs](https://langfuse.com/docs) |
| **Ragas** | `P1` | Growing | `ragas` | Apache-2.0 | Library / CI | Quantify faithfulness, context recall, and answer relevancy automatically | CTRL-16, CTRL-24, CTRL-32 | [Docs](https://docs.ragas.io) |
| **Qdrant** | `P1` | Mature | `qdrant-client` | Apache-2.0 | Container / Cloud | Low-latency hybrid dense+sparse retrieval for enterprise knowledge bases | CTRL-16, CTRL-24, CTRL-32 | [Docs](https://qdrant.tech/documentation/) |
| **Azure AI Search** | `P0` | Mature | `azure-search-documents` | Proprietary | Azure PaaS | Enterprise RAG retrieval honoring Entra ID document permissions | CTRL-16, CTRL-24, CTRL-32 | [Docs](https://learn.microsoft.com/en-us/azure/search/) |

## Documentation

| Technology | Priority | Maturity | Python SDK | License | Deployment | Problem Solved | Controls | Docs |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Markdown & Mermaid** | `P0` | Mature | `Git / Static renderers` | MIT | Repo / Web | Keep architecture specs, runbooks, and sequence diagrams next to code | CTRL-12, CTRL-21, CTRL-30 | [Docs](https://mermaid.js.org/intro/) |
| **MkDocs Material** | `P0` | Mature | `mkdocs-material` | MIT | Static / CI | Publish internal engineering handbooks and API guides from Markdown | CTRL-12, CTRL-21, CTRL-30 | [Docs](https://squidfunk.github.io/mkdocs-material/) |
| **Sphinx** | `P1` | Mature | `sphinx` | BSD-2-Clause | Static / CI | Generate deep library API reference sites for internal Python packages | CTRL-12, CTRL-21, CTRL-30 | [Docs](https://www.sphinx-doc.org) |
| **Architecture Decision Records (ADR)** | `P0` | Mature | `adr-tools / Markdown` | CC0 / MIT | Repo | Preserve institutional rationale for audits and onboarding engineers | CTRL-12, CTRL-21, CTRL-30 | [Docs](https://adr.github.io) |
| **Swagger UI / Redoc** | `P0` | Mature | `fastapi (built-in)` | Apache-2.0 / MIT | Web / Static | Let internal consumers inspect and test versioned REST endpoints live | CTRL-12, CTRL-21, CTRL-30 | [Docs](https://swagger.io/tools/swagger-ui/) |
| **Jupyter Notebooks** | `P0` | Mature | `jupyterlab / nbformat` | BSD-3-Clause | Local / Databricks | Reproducible data explorations, reconciliations, and training labs | CTRL-12, CTRL-21, CTRL-30 | [Docs](https://jupyter.org/documentation) |
| **Marimo** | `P1` | Growing | `marimo` | Apache-2.0 | Local / Web | Eliminate hidden notebook cell state and noisy JSON merge conflicts | CTRL-12, CTRL-21, CTRL-30 | [Docs](https://docs.marimo.io) |
| **Quarto** | `P2` | Mature | `quarto CLI` | MIT | CLI / CI | Render reproducible executive risk reports from Python and DuckDB | CTRL-12, CTRL-21, CTRL-30 | [Docs](https://quarto.org/docs/guide/) |
| **Docusaurus** | `P2` | Mature | `N/A (Node.js)` | MIT | Static / Cloud | Developer portals requiring rich interactive React components | CTRL-12, CTRL-21, CTRL-30 | [Docs](https://docusaurus.io/docs) |
| **C4 Model** | `P0` | Mature | `Mermaid / Structurizr` | CC-BY-4.0 | Methodology | Communicate banking system boundaries clearly to architects and auditors | CTRL-12, CTRL-21, CTRL-30 | [Docs](https://c4model.com) |
