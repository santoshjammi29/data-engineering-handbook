# SBOM Generation & Keyless Cosign Artifact Signing

Banking software supply-chain controls (`CTRL-26`, `CTRL-31`) require verifiable provenance from source commit to deployed container digest:

1. **Build Immutable Digest**: Build OCI image and capture `IMAGE_DIGEST=ghcr.io/org/bdeip-api@sha256:...`.
2. **Generate CycloneDX SBOM**:
   ```bash
   syft "$IMAGE_DIGEST" -o cyclonedx-json=sbom.cdx.json
   ```
3. **Vulnerability Gate (Zero Critical/High)**:
   ```bash
   trivy image --severity HIGH,CRITICAL --exit-code 1 "$IMAGE_DIGEST"
   ```
4. **Keyless OIDC Signing & Attestation (Sigstore Cosign)**:
   ```bash
   cosign sign --yes "$IMAGE_DIGEST"
   cosign attest --yes --predicate sbom.cdx.json --type cyclonedx "$IMAGE_DIGEST"
   ```
5. **Admission Verification (Kyverno / AKS)**: Reject any pod manifest whose image digest fails `cosign verify` against the trusted GitHub OIDC issuer.
