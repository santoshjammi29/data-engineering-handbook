# Security Policy & Vulnerability Disclosure

## Supported Versions

Security updates and content fixes apply to the active `main` branch of each handbook repository in the `santoshjammi29` ecosystem.

| Branch / Release | Supported |
|---|---|
| `main` (latest) | Supported |
| Archived branches / tags | Unsupported |

## Reporting a Vulnerability

If you discover a leaked credential, malicious dependency, workflow injection vector, or security inaccuracy:

- **Contact:** `santu.jammi@gmail.com`
- **Advisory Portal:** `https://moderndataengineer.uk/.well-known/security.txt`

Please **do not** open public issues or pull requests for sensitive security findings or exposed secrets.

## Hardening Standards

- All repositories enforce automated secret scanning and zero-credential commit policies.
- Use RFC-compliant mock identifiers (`example.com`, `00000000-0000-0000-0000-000000000000`) in all code patterns and tests.
- Never commit `.env` files, service principal keys, SAS tokens, or real cloud account IDs.
