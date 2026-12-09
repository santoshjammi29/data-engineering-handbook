# SAST, Linting & Dependency Vulnerability Gates

Every pull request runs three layered static checks before merge:

1. **Ruff (`ruff check`)**: Fast AST linting (`E`, `F`, `W`, `B`, `UP`, plus optional `S` flake8-bandit rules) catching bugbear patterns, unused imports, and unsafe constructs.
2. **Bandit (`bandit -r flagship-platform/src -ll`)**: Python security AST scanner flagging `eval`/`exec`, `yaml.load`, `subprocess(..., shell=True)`, hardcoded credentials, and weak hashes (`MD5`/`SHA1`).
3. **pip-audit (`pip-audit --strict`)**: Audits locked dependencies against OSV and PyPI vulnerability advisories; fails CI on any High/Critical CVE without an approved VEX exception.

```bash
uv run ruff check --select E,F,W,B,UP --ignore E501 .
bandit -r flagship-platform/src -ll
pip-audit --strict
```
