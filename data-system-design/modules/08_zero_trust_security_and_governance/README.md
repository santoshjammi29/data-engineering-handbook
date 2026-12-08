# Module 08: Zero-Trust Security, ABAC & Column Masking

[Previous module](../07_data_mesh_domain_decomposition/README.md) · [Handbook](../../README.md) · [Roadmap](../../docs/ROADMAP.md) · [Next module](../09_multicloud_and_disaster_recovery/README.md)

![Lakehouse Fine-Grained Access Control, Dynamic Masking & Entra/ABAC Enforcement](../../../assets/whiteboards/lakehouse_access_masking_lifecycle_architecture.webp)
> *Architectural Blueprint: [Lakehouse Fine-Grained Access Control, Dynamic Masking & Entra/ABAC Enforcement](../../docs/whiteboard_diagrams/README.md#lakehouse-access-masking-lifecycle). View full multi-persona breakdown and engine mechanisms in the master index.*

## 1. Attribute-Based Access Control (ABAC)
Zero-trust data platforms evaluate access policies dynamically based on user attributes, dataset classifications, and session context:
- **Dynamic Column Masking**: PII (SSN, credit card, email) masked at query time based on user role (`has_role('compliance_officer')`).
- **Row-Level Security**: Filters rows based on user geographical jurisdiction (`user_region = row_region`).
