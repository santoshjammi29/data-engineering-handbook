# Kubernetes / AKS Zero-Trust Manifests

Hardened Kubernetes manifests for `bdeip-api` in the `banking-platform` namespace:

- [`deployment-api.yaml`](deployment-api.yaml): Non-root UID `10001`, `readOnlyRootFilesystem: true`, `allowPrivilegeEscalation: false`, `drop: ["ALL"]`, `RuntimeDefault` seccomp, bounded CPU/RAM, readiness & liveness probes, zero-downtime `maxUnavailable: 0`.
- [`service-api.yaml`](service-api.yaml): Internal `ClusterIP` service (never expose backend pods directly via public `LoadBalancer`).
- [`networkpolicy.yaml`](networkpolicy.yaml): Default-deny ingress/egress allowing only ingress gateway & frontend to port `8000`, DNS to `kube-system`, and private subnet `10.40.1.0/24` over TLS `443` / PostgreSQL `5432`.
- [`hpa.yaml`](hpa.yaml): Autoscaling 2 to 10 replicas at 70% CPU / 75% memory utilization.
