# Environment Configuration (`flagship-platform/configuration/`)

Declarative environment profiles loaded by `PlatformSettings` (`banking_platform/config.py`) and CI promotion workflows.

- **Zero Secrets in Git**: `environments.yaml` stores non-sensitive operational parameters and RFC-compliant placeholders only.
- **Secret Injection**: Cloud environments retrieve signing keys and database credentials from Azure Key Vault via Managed Identity / OIDC federation.
