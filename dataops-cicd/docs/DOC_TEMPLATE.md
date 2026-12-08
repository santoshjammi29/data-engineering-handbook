# Documentation Verification Block Template

Copy this metadata block at the bottom (or top header) of every curriculum guide, module README, hands-on lab, architecture blueprint, and runbook:

```markdown
---

> **Last verified**: `YYYY-MM-DD` · **Verified tool versions**: [`versions.json`](../versions.json) (`Terraform 1.10.0`, `azurerm ~> 4.0`, `Microsoft.Build.Sql 2.4.0`, `SqlPackage 170.6.60`, `Node 20.x`, `Python 3.11`)
```

Adjust the relative path (`../versions.json` or `../../versions.json`) to match the file's directory depth.
