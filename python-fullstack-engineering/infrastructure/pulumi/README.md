# Pulumi Python-Native IaC Blueprint

Provides a typed Python alternative to Terraform HCL for teams standardizing on Python across application, data, and infrastructure code.

## Highlights

- Pure-Python `build_resource_plan(LandingZoneConfig(...))` can be unit-tested offline via `pytest` before touching Azure.
- Enforces ADLS Gen2 HNS, TLS 1.2, disabled public blob access, disabled shared-key access, and RBAC-only Key Vault.

## Usage

```bash
pulumi stack init dev
pulumi preview
pulumi up
# Always tear down sandbox stacks after testing:
pulumi destroy
```
