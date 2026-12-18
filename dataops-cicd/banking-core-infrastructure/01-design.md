# 01 · Follow a statement request

[Guide](README.md) · Next → [Provision the platform](02-provision.md)

## Day 0 decisions

The product owner wants customers to request a statement without waiting for PDF generation. The API accepts the job and returns a tracking ID. A background worker generates the document. The customer later downloads it through the API.

```mermaid
sequenceDiagram
    participant C as Customer
    participant A as API
    participant Q as Queue
    participant W as Worker
    participant S as SQL and Blob
    C->>A: Request statement
    A->>A: Check account access
    A->>Q: Queue job ID
    Q-->>A: Accepted
    A-->>C: 202 and tracking ID
    Q->>W: Deliver job
    W->>S: Read ledger snapshot
    W->>S: Save PDF and status
    W-->>Q: Complete job
    C->>A: Request download
    A->>A: Recheck ownership
    A->>S: Read document
    A-->>C: Return statement
```

**Why a queue?** A month-end spike can build a backlog without tying up every web request. Watch the oldest waiting job. A fast API can hide a stalled worker.

**What if the worker crashes after writing the PDF?** The queue may deliver the job again. Use a stable job ID, a unique database key and a deterministic document location. On retry, verify the existing document and complete any missing status update before acknowledging the message. Test this crash point explicitly.

## Map the network

```mermaid
flowchart TD
    C[Customer] --> G[Gateway and WAF]
    G --> A[API Management]
    A --> P[Private API]
    P --> Q[Service Bus]
    Q --> W[Statement worker]
    W --> S[SQL private endpoint]
    W --> B[Blob private endpoint]
    P --> B
    H[Hub DNS resolver] -.->|Name resolution| P
    H -.->|Name resolution| W
```

Solid arrows show the logical request or message path. The worker opens the connection to receive messages. Dashed lines show DNS support. The web application firewall (WAF) screens web requests. The API still checks whether the authenticated customer owns the requested account.

| Approved flow | Why it exists | What to verify |
|---|---|---|
| Gateway → API Management over HTTPS | Route API requests | Hostname, certificate and backend health |
| API → Service Bus over TLS | Submit work | Sender role scoped to the queue |
| Worker → SQL over encrypted SQL connection | Read an approved snapshot | Private DNS and database permissions |
| Worker → Blob over HTTPS | Write results | Scoped write access and retention |
| API → Blob over HTTPS | Download results | Read access and per-request ownership check |

## Place the service in Azure

A shared **hub** provides hybrid connectivity, central DNS and firewall services. Give each workload environment a separate **spoke** with non-overlapping address ranges. Peering alone does not connect two spokes through a hub. Review the intended route and return path.

- **CIDR** describes the address range. A standard Azure /24 subnet has 256 addresses, 251 usable after Azure reservations. Size for upgrades as well as normal demand.
- **NSG** rules filter traffic at a subnet or network interface. **User-defined routes** select a next hop. Review both when a connection times out.
- A **private endpoint** gives a service a private address. Configure private DNS and review public access separately. Validate from the actual agent or workload network.
- **ExpressRoute** provides private hybrid connectivity. A **VPN** provides an encrypted tunnel. Choose connectivity and encryption against the approved design.

## Onboarding record

| Owner | Decision before provisioning |
|---|---|
| Product owner | Who may access statements, acceptable delay, business impact of downtime |
| Data owner | Classification, retention, legal holds and permitted regions |
| Infrastructure team | Subscription, IP allocation, capacity, cost centre, support rota |
| Security team | Trust boundaries, identities, audit events and exception process |
| Service owner | Recovery targets, dependency owners, incident escalation and retirement criteria |

Record dependencies and owners in the configuration management database (CMDB). Use synthetic customer data in training and lower environments.

**Practice:** If generation fails, can customers still retrieve previously generated PDFs? Identify the components shared by the two paths before answering.

[Microsoft private endpoint DNS guidance](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns)
