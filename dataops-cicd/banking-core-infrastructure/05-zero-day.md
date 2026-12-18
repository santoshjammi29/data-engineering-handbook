# 05 · A zero-day in the statement worker

[Guide](README.md) · Previous [Operations](04-operations.md) · Next [Run the lab](05-lab.md)

**Friday, 17:00.** A vendor reports active exploitation of a previously unknown flaw in a PDF library. There is no patch yet. The application team updated the API yesterday. Does that protect customers?

The worker generates PDFs independently. Start with the worker's **running image digest** and its component inventory. Updating the API may have changed nothing in the worker.

```mermaid
flowchart TD
    A[Vendor advisory] --> B[Match live assets to SBOM]
    B --> C{Affected?}
    C -->|Unknown| D[Resolve inventory gaps]
    D --> B
    C -->|No| E[Document evidence]
    C -->|Yes| F{Patch available?}
    F -->|No| G[Reduce exposure]
    G --> H[Monitor and reassess]
    H --> F
    F -->|Yes| I[Rebuild and test]
    I --> J[Approve emergency change]
    J --> K[Verify live rollout]
    K --> L{Any gaps?}
    L -->|Yes| M[Keep incident open]
    M --> K
    L -->|No| N[Review and close]
```

## Decide what needs attention first

| Evidence | How to use it |
|---|---|
| CVE identifier and vendor advisory | Match product, version range and affected configuration |
| CVSS severity | Understand technical impact |
| EPSS estimate and CISA KEV listing | Distinguish estimated likelihood from evidence of known exploitation |
| SBOM and live inventory | Connect a direct or transitive dependency to an actual deployed build |
| Exposure and business impact | Prioritize accessible, critical services and sensitive data |

Missing inventory means **unknown**. Assign an owner and review time. If compromise is suspected, involve incident response immediately, preserve evidence and investigate in parallel. Installing a patch cannot establish that earlier activity was harmless.

## Before a correction exists

1. The incident lead records affected services, decision owners and the next update time.
2. Security reviews vendor guidance. The service owner weighs pausing new generation against customer impact. Keep prior downloads available only if their path is independently assessed as safe.
3. If generation pauses, bound the backlog, protect queued data and communicate the delay. Check message expiry and plan a controlled restart.
4. Track remaining exposure, approval authority and expiry of temporary measures. Reassess when vendor advice changes.

## Once a supported fix ships

| Step | Evidence to collect |
|---|---|
| Update the library or its parent dependency | Reviewed dependency diff and resolved version tree |
| Rebuild the worker | New digest, SBOM, dependency and image scan results |
| Test | Correct document totals, ownership checks, duplicate delivery and restart behaviour |
| Authorize | Emergency change ID, independent decision and safe recovery option |
| Deploy | Compare rollout speed against the risk of keeping affected replicas active |
| Verify | All regions, replicas, scheduled jobs, scaling templates and recovery images checked |
| Close | Rescan, service health, incident findings, temporary control review and follow-up owners |

**If the fix breaks generation**, pause rollout. A previous build containing the same flaw may reopen exposure. Consider a corrected forward release or temporary suspension with approved risk controls. Validate the recovery choice with the incident owner.

**If Nexus itself is affected**, identify the repository version separately from hosted packages. Coordinate a vendor-supported upgrade and consistent recovery point with tooling owners. Validate package integrity, publishing and downloads before resuming dependent builds.

## Example decision record

| Field | Illustrative entry |
|---|---|
| Service | Account Statements worker, production |
| Scope | Two replicas expected, one still using the old digest |
| Decision | Keep change open and hold expansion |
| Owner | Platform on-call with security lead |
| Next evidence | Fresh inventory, clean rescan and completed synthetic job |

[Zero-day definition](https://csrc.nist.gov/glossary/term/zero_day_attack) · [NIST patch management](https://doi.org/10.6028/NIST.SP.800-40r4) · [CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog)
