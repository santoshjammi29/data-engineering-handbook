# Banking core infrastructure · From first request to retirement

[Handbook](../../README.md) · [DataOps](../README.md) · [Interview drills](06-interview.md) · [Offline lab](05-lab.md)

A customer opens a banking app and asks for last month's statement. **Which services handle the request? Who can release a change? What if a library in the statement worker becomes unsafe overnight?**

Follow one fictional Azure service, **Account Statements**, through those decisions. Use it for banking interviews, including ABN AMRO preparation. Names, controls and recovery targets are examples. Each bank defines its own operating procedures.

## Choose your starting point

| Lesson | Question to answer | What you produce |
|---|---|---|
| [Coding path · Git and scripting](coding/README.md) | How do I diagnose and automate a release? | [Git incidents](coding/03-incidents.md), Bash, Python, PowerShell and Node.js labs |
| [01 · Design and networking](01-design.md) | Where does customer data travel? | A network flow and ownership map |
| [02 · Provisioning and identity](02-provision.md) | How do we set up a private service? | An infrastructure plan and access checks |
| [03 · Delivery and Nexus](03-release.md) | How do we know what reached production? | A release record linked to an immutable build |
| [04 · Operations and retirement](04-operations.md) | Can we recover safely and eventually shut down? | A tested recovery and retirement checklist |
| [05 · Zero-day response](05-zero-day.md) | What happens before and after a patch? | A decision log and closure evidence |
| [Practice · Python lab](05-lab.md) | Did every running replica receive the fix? | A local check with pass and fail cases |
| [Review · Interview drills](06-interview.md) | Can you defend the design? | Short answers and follow-up questions |

## Lifecycle at a glance

```mermaid
flowchart TD
    A[Day 0 · Design] --> B[Day 1 · Provision]
    B --> C[Release and verify]
    C --> D[Day 2 · Operate]
    D --> E{What changed?}
    E -->|New feature| F[Test new build]
    E -->|Security advisory| G[Assess exposure]
    G -->|Fix ready| F
    G -->|No patch| H[Reduce risk]
    H -->|Reassess| G
    F --> C
    E -->|Service replaced| I[Retire safely]
```

**Day 0** is the planning phase. **Zero-day** describes a security issue that can arise at any phase. Day 2 includes every subsequent release, incident and recovery exercise.

**Short on time?** Trace one request in lesson 01, follow the release digest in lesson 03, then run the lab. Explain why a green deployment can still leave a customer exposed.
